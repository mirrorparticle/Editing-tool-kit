#!/usr/bin/env python3
"""voedit - edit a voiceover through its transcript. Waveform + transcript + playback in a browser; cuts are
non-destructive (edl.json) and exported with quiet-point snapping and tiny fades.

Project folder:  audio.wav  words.json [{"t0","t1","w"}]   (made by `init`)
  edl.json       {"rev":n,"cuts":[{"a","b","why"}],"keep":[{"a","b"}]}      cuts = removed, keep = protected
  ui_state.json  where the user is (playhead, selection)   commands.json  Claude -> UI (seek / select)

  python voedit.py init  <dir> <audio>            copy audio in + transcribe (faster-whisper) -> words.json
  python voedit.py serve <dir> [--port 8765]      open http://localhost:8765
  python voedit.py read  <dir> [a b]              transcript with times, [[cut]] marks, silences
  python voedit.py find  <dir> "phrase"           where is it (word index + times)
  python voedit.py where <dir>                    what the user has selected / is at right now
  python voedit.py goto  <dir> <sec|word:N|"phrase">   move the user's UI there (and highlight)
  python voedit.py cut|uncut|keep|unkeep <dir> a b
  python voedit.py silences <dir> [--min 0.8]
  python voedit.py trim  <dir> --over 1.0 --to 0.45     shorten long real silences, skips protected ones
  python voedit.py marks <dir> file.json|(none=clear)   suggest cuts (repeat/silence); the owner accepts them in the UI
  python voedit.py move  <dir> selection|A-B|"phrase" start|end|SEC|word:N|"phrase" [--after]   shift a chunk to another place
  python voedit.py moves <dir> | unmove <dir> ID (0 = all)
  python voedit.py note  <dir> playhead|SEC|word:N|"phrase" "text"   pin a note for the VIDEO edit at that point
  python voedit.py notes <dir> [--all]            open notes in order, with edited-VO time + words; note-done/reopen/del/edit ID
  python voedit.py update <dir> [out.wav]        "update the timeline": snapshot the round, export edited audio + map, write CHANGES.txt
  python voedit.py history <dir> | snapshot <dir> [label] | restore <dir> ID | restore-kind <dir> silences|repeat|all
  python voedit.py forget <dir> --yes             delete the saved versions (ask the owner ONCE, when the VO is final)
  python voedit.py export <dir> out.wav          renders the edit + out.map.json (source->edited times)
"""
import argparse, base64, bisect, json, os, re, shutil, struct, sys, threading, time, wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SIL_MIN = 0.30          # gaps shorter than this are not shown as silences


# ------------------------------------------------------------------ project files
def P(d, *n): return os.path.join(d, *n)

def jload(path, default):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except Exception: return default

def jsave(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False)
    os.replace(tmp, path)

def load_edl(d):
    e = jload(P(d, "edl.json"), {"rev": 0, "cuts": [], "keep": []})
    e.setdefault("cuts", []); e.setdefault("keep", []); e.setdefault("rev", 0); e.setdefault("marks", []); e.setdefault("moves", []); return e

# ------------------------------------------------------------------ arrangement: cuts + moved chunks -> ordered source pieces
def arrange(cuts, moves, dur):
    """ordered list of source pieces [a,b] that make the edited voiceover.
    moves = [{a,b,to}]: the chunk [a,b] is lifted out and played right before the material at source time `to`."""
    L, t = [], 0.0
    for c in sorted(cuts, key=lambda c: c["a"]):
        if c["a"] > t: L.append([t, c["a"]])
        t = max(t, c["b"])
    if t < dur: L.append([t, dur])
    for m in moves:
        if m["a"] - 1e-6 <= m["to"] <= m["b"] + 1e-6: continue
        chunk, N = [], []
        for s in L:
            if s[0] < m["a"]: N.append([s[0], min(s[1], m["a"])])
            lo, hi = max(s[0], m["a"]), min(s[1], m["b"])
            if hi > lo: chunk.append([lo, hi])
            if s[1] > m["b"]: N.append([max(s[0], m["b"]), s[1]])
        N = [s for s in N if s[1] - s[0] > 1e-6]
        i = next((k for k, s in enumerate(N) if s[0] < m["to"] < s[1]), None)
        if i is not None: N[i:i + 1] = [[N[i][0], m["to"]], [m["to"], N[i][1]]]; i += 1
        else:
            after = [k for k, s in enumerate(N) if s[0] >= m["to"] - 1e-9]
            i = min(after, key=lambda k: N[k][0]) if after else len(N)
        L = N[:i] + chunk + N[i:]
    out = []
    for s in L:
        if out and abs(out[-1][1] - s[0]) < 1e-6: out[-1][1] = s[1]
        else: out.append(list(s))
    return out

def wav_dur(d):
    with wave.open(P(d, "audio.wav"), "rb") as w: return w.getnframes() / w.getframerate()

def plan_for(d):
    e = load_edl(d); return arrange(e["cuts"], e["moves"], wav_dur(d))

def edit_pos(plan, t):
    """source time -> time in the edited voiceover (a point inside a cut maps to the next piece in source order)"""
    pos = 0.0
    for a, b in plan:
        if a <= t < b: return pos + t - a
        pos += b - a
    p, best = 0.0, None
    for a, b in plan:
        if a >= t and (best is None or a < best[0]): best = (a, p)
        p += b - a
    return best[1] if best else pos

def merge(rs, eps=0.002):
    rs = sorted(({"a": float(r["a"]), "b": float(r["b"]), "why": r.get("why", "")} for r in rs if r["b"] - r["a"] > 1e-4), key=lambda r: r["a"])
    out = []
    for r in rs:   # touching cuts of different kinds stay separate (so "restore the silences" can be exact)
        if out and r["a"] <= out[-1]["b"] + eps and (r["why"] == out[-1]["why"] or r["a"] < out[-1]["b"] - 1e-6):
            out[-1]["b"] = max(out[-1]["b"], r["b"]); out[-1]["why"] = out[-1]["why"] or r["why"]
        else: out.append(dict(r))
    return out

def subtract(rs, a, b):
    out = []
    for r in rs:
        if r["b"] <= a or r["a"] >= b: out.append(r); continue
        if r["a"] < a: out.append({**r, "b": a})
        if r["b"] > b: out.append({**r, "a": b})
    return out

# ------------------------------------------------------------------ notes: "at this point do X in the video edit"
def load_notes(d): return jload(P(d, "notes.json"), [])

def edited_time(cuts, t):
    """source time -> time in the edited voiceover (a point inside a cut maps to where the cut closes up)"""
    return t - sum(max(0.0, min(t, c["b"]) - c["a"]) for c in cuts)

def note_context(words, t, n=3):
    if not words: return 0, ""
    k = min(range(len(words)), key=lambda i: abs((words[i]["t0"] + words[i]["t1"]) / 2 - t))
    return k, " ".join(w["w"] for w in words[max(0, k - n):k + n + 1])

def note_op(d, b):
    ns = load_notes(d); words = jload(P(d, "words.json"), []); op = b["op"]
    if op == "add":
        k, ctx = note_context(words, float(b["t"]))
        ns.append({"id": max([n["id"] for n in ns], default=0) + 1, "t": round(float(b["t"]), 3), "w": k, "ctx": ctx,
                   "text": b["text"].strip(), "done": False, "how": "", "time": time.time()})
    else:
        n = next((x for x in ns if x["id"] == int(b["id"])), None)
        if n is None: raise SystemExit(f"no note {b['id']}")
        if op == "del": ns.remove(n)
        elif op == "edit": n["text"] = b["text"].strip()
        elif op == "done": n["done"] = True; n["how"] = b.get("how", "")
        elif op == "reopen": n["done"] = False
        elif op == "move": n["t"] = round(float(b["t"]), 3); n["w"], n["ctx"] = note_context(words, n["t"])
    ns.sort(key=lambda n: n["t"]); jsave(P(d, "notes.json"), ns); return ns

# ------------------------------------------------------------------ history (snapshots of the edit; small, prunable)
SNAP_MAX = 30
SILENCE_KINDS = ("silence", "trim")

def snap_dir(d):
    p = P(d, "snapshots"); os.makedirs(p, exist_ok=True); return p

def list_snaps(d):
    p = snap_dir(d); out = []
    for f in sorted(os.listdir(p)):
        if f.endswith(".json"): out.append(jload(os.path.join(p, f), None))
    return [s for s in out if s]

def removed_s(edl): return sum(c["b"] - c["a"] for c in edl["cuts"])

def take_snapshot(d, label="", auto=False):
    e = load_edl(d); snaps = list_snaps(d); last = snaps[-1] if snaps else None
    same = last and last["edl"]["cuts"] == e["cuts"] and last["edl"]["keep"] == e["keep"] and last["edl"].get("marks") == e["marks"] and last["edl"].get("moves", []) == e["moves"]
    if same and auto: return last
    sid = (last["id"] + 1) if last else 1
    s = {"id": sid, "time": time.time(), "label": label, "auto": auto, "removed": round(removed_s(e), 2),
         "edl": {"cuts": e["cuts"], "keep": e["keep"], "marks": e["marks"], "moves": e["moves"]}}
    jsave(os.path.join(snap_dir(d), f"{sid:04d}.json"), s)
    snaps.append(s)
    while len(snaps) > SNAP_MAX:                      # keep it light: drop old automatic ones first
        old = next((x for x in snaps if x["auto"]), snaps[0]); snaps.remove(old)
        os.remove(os.path.join(snap_dir(d), f"{old['id']:04d}.json"))
    return s

def restore_snapshot(d, sid):
    s = next((x for x in list_snaps(d) if x["id"] == sid), None)
    if not s: raise SystemExit(f"no snapshot {sid}")
    take_snapshot(d, f"before restoring #{sid}", auto=True)
    e = load_edl(d); e["cuts"], e["keep"], e["marks"] = s["edl"]["cuts"], s["edl"]["keep"], s["edl"].get("marks", [])
    e["moves"] = s["edl"].get("moves", [])
    return save_edl(d, e)

def restore_kinds(d, kinds, everything=False):
    """put back what was cut: kinds=('silence','trim') = only silences; everything=True = all cuts."""
    take_snapshot(d, "before restore " + ("all" if everything else "/".join(kinds)), auto=True)
    e = load_edl(d); n = len(e["cuts"])
    e["cuts"] = [] if everything else [c for c in e["cuts"] if c.get("why") not in kinds]
    save_edl(d, e); return n - len(e["cuts"])

def diff_ranges(A, B):
    """parts of cut list A that are not in cut list B"""
    out = []
    for r in A:
        parts = [dict(r)]
        for b in B: parts = [q for p in parts for q in subtract([p], b["a"], b["b"])]
        out += parts
    return [r for r in out if r["b"] - r["a"] > 0.02]

def words_in(words, a, b): return " ".join(w["w"] for w in words if a <= (w["t0"] + w["t1"]) / 2 <= b)

def changes_report(d, base):
    e = load_edl(d); words = jload(P(d, "words.json"), []); prev = base["edl"]["cuts"] if base else []
    add, back = diff_ranges(e["cuts"], prev), diff_ranges(prev, e["cuts"])
    lines = [f"Changes since {'the last update (#%d)' % base['id'] if base else 'the start'}: "
             f"{len(add)} cuts added ({sum(r['b'] - r['a'] for r in add):.1f}s), {len(back)} restored ({sum(r['b'] - r['a'] for r in back):.1f}s)", ""]
    pm = {m["id"]: m for m in (base["edl"].get("moves", []) if base else [])}
    for m in e["moves"]:
        if m["id"] not in pm or pm[m["id"]] != m:
            lines.append(f"MOVED     {fmt_t(m['a'])}-{fmt_t(m['b'])} ({m['b'] - m['a']:.1f}s) to before {fmt_t(m['to'])}: \"{words_in(words, m['a'], m['b'])}\"")
    for i in pm:
        if i not in [m["id"] for m in e["moves"]]: lines.append(f"MOVE UNDONE #{i}")
    for tag, rs in (("CUT", add), ("RESTORED", back)):
        for r in sorted(rs, key=lambda r: r["a"]):
            t = words_in(words, r["a"], r["b"])
            lines.append(f"{tag:9} {fmt_t(r['a'])}-{fmt_t(r['b'])} ({r['b'] - r['a']:.1f}s, {r.get('why', '')}): " + (f"\"{t}\"" if t else "(silence)"))
    return "\n".join(lines)

def save_edl(d, edl, bump=True):
    edl["cuts"] = merge(edl["cuts"]); edl["keep"] = merge(edl["keep"])
    if bump: edl["rev"] = int(edl.get("rev", 0)) + 1
    jsave(P(d, "edl.json"), edl); return edl


# ------------------------------------------------------------------ audio
class Audio:
    def __init__(self, path):
        with wave.open(path, "rb") as w:
            self.sr, self.ch, sw, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
            raw = w.readframes(n)
        assert sw == 2, "audio.wav must be 16-bit PCM"
        self.x = np.frombuffer(raw, "<i2").reshape(-1, self.ch)
        self.mono = np.abs(self.x.astype(np.float32) / 32768).max(1)
        self.dur = len(self.x) / self.sr
        hop = int(self.sr * 0.005)                                   # 5 ms rms envelope for quiet-point search
        m = self.x.astype(np.float32).mean(1) / 32768
        k = len(m) // hop
        self.env = np.sqrt((m[:k * hop].reshape(k, hop) ** 2).mean(1)); self.hop = hop
        # gated recordings have exact-zero pauses, so never let the floor be 0
        self.floor = max(float(np.percentile(self.env, 8)), 0.0006)

    def peaks(self, t0, t1, n):
        a, b = max(0, int(t0 * self.sr)), min(len(self.x), int(t1 * self.sr))
        if b - a < 2: return [0] * n, [0] * n
        seg = self.x[a:b].astype(np.float32).mean(1) / 32768
        edges = np.linspace(0, len(seg), n + 1).astype(int)
        mn = [float(seg[edges[i]:max(edges[i] + 1, edges[i + 1])].min()) for i in range(n)]
        mx = [float(seg[edges[i]:max(edges[i] + 1, edges[i + 1])].max()) for i in range(n)]
        return [round(v, 3) for v in mn], [round(v, 3) for v in mx]

    def quiet_point(self, t, lo, hi):
        """sample time of the quietest spot in [lo,hi] (prefers near t): cuts land in valleys, not in speech."""
        i0, i1 = max(0, int(lo / 0.005)), min(len(self.env) - 1, int(hi / 0.005))
        if i1 <= i0: return t
        idx = np.arange(i0, i1 + 1)
        cost = self.env[i0:i1 + 1] / (self.floor * 4 + 1e-6) + 0.004 * np.abs(idx * 0.005 - t) / 0.005 * 0.1
        return float(idx[int(np.argmin(cost))] * 0.005 + 0.0025)


def refine_words(au, words):
    """Whisper stretches words across pauses. Pull each word's edges in to where the sound really is
    (energy above the noise floor), never past its neighbours. Original times kept as o0/o1. Runs once."""
    if not words or "o0" in words[0]: return words, False
    thr = au.floor * 3.5; n = len(au.env)
    i = 0
    while i < len(words) - 1:                       # Whisper sometimes squeezes a word to ~0 s: pool it with the next
        if words[i]["t1"] - words[i]["t0"] < 0.06:
            j = i + 1
            while j < len(words) - 1 and words[j]["t1"] - words[j]["t0"] < 0.06: j += 1
            a, b = words[i]["t0"], words[j]["t1"]; ws = words[i:j + 1]
            tot = sum(len(w["w"]) + 1 for w in ws); t = a
            for w in ws:
                d = (b - a) * (len(w["w"]) + 1) / tot; w["t0"], w["t1"] = round(t, 3), round(t + d, 3); t += d
            i = j + 1
        else: i += 1
    for i, w in enumerate(words):
        w["o0"], w["o1"] = w["t0"], w["t1"]
        lo, hi = int(max(0, w["t0"]) / 0.005), min(n - 1, int(w["t1"] / 0.005))
        if hi <= lo: continue
        loud = np.nonzero(au.env[lo:hi + 1] > thr)[0]
        if len(loud):
            w["t0"] = round(max(w["t0"], (lo + loud[0]) * 0.005 - 0.015), 3)
            w["t1"] = round(min(w["t1"], (lo + loud[-1] + 1) * 0.005 + 0.015), 3)
    return words, True


def snap_edge(au, words, x, spread=0.12):
    """move an edge to the quietest spot nearby, but never into a word: the search is clamped to the gap the edge sits in.
    An edge the owner deliberately put inside a word is left exactly where it is."""
    if not words or not (0 < x < au.dur): return x
    t0s = [w["t0"] for w in words]
    k = bisect.bisect_right(t0s, x) - 1                      # last word starting at/before x
    if k >= 0 and words[k]["t0"] + 0.01 < x < words[k]["t1"] - 0.01: return x
    lo, hi = x - spread, x + spread
    if k >= 0 and words[k]["t1"] <= x + 1e-6: lo = max(lo, words[k]["t1"])
    if k + 1 < len(words): hi = min(hi, words[k + 1]["t0"])
    if hi <= lo: return x
    return au.quiet_point(x, lo, hi)


def snap_cuts(au, cuts, words, spread=0.12):
    """move each cut edge to the nearest quiet valley (searching +-spread s, inside its gap), never past a neighbouring cut."""
    out = []
    for c in cuts:
        a = snap_edge(au, words, c["a"], spread)
        b = snap_edge(au, words, c["b"], spread)
        if b - a > 0.01: out.append({**c, "a": a, "b": b})
    return merge(out)


def silence_runs(au, words, g0, g1, thr=None):
    """the real quiet stretches inside a word gap [g0,g1] (energy-based, so breaths/noise are not 'silence')."""
    thr = thr or au.floor * 3.5
    i0, i1 = int(g0 / 0.005), int(g1 / 0.005)
    q = au.env[i0:i1] < thr; runs = []; s = None
    for k, v in enumerate(q):
        if v and s is None: s = k
        if (not v or k == len(q) - 1) and s is not None:
            e = k + (1 if v and k == len(q) - 1 else 0)
            runs.append((g0 + s * 0.005, g0 + e * 0.005)); s = None
    return runs


def gaps(words, au, min_gap=SIL_MIN):
    out = []
    for i in range(len(words) - 1):
        g0, g1 = words[i]["t1"], words[i + 1]["t0"]
        if g1 - g0 >= min_gap: out.append((i, g0, g1))
    if words and words[0]["t0"] >= min_gap: out.insert(0, (-1, 0.0, words[0]["t0"]))
    return out


# ------------------------------------------------------------------ export
def render(d, out, fade=0.008):
    au = Audio(P(d, "audio.wav")); words = jload(P(d, "words.json"), []); edl = load_edl(d)
    cuts = snap_cuts(au, edl["cuts"], words)
    qp = lambda x: snap_edge(au, words, x)
    moves = [{**m, "a": qp(m["a"]), "b": qp(m["b"]), "to": qp(m["to"])} for m in edl["moves"]]
    keep = [tuple(s) for s in arrange(cuts, moves, au.dur)]
    pieces, mapping, pos = [], [], 0.0
    nf = int(fade * au.sr)
    for (a, b) in keep:
        seg = au.x[int(a * au.sr):int(b * au.sr)].astype(np.float32)
        if len(seg) > 2 * nf:
            if a > 0: seg[:nf] *= np.linspace(0, 1, nf)[:, None]
            if b < au.dur: seg[-nf:] *= np.linspace(1, 0, nf)[:, None]
        pieces.append(seg); mapping.append({"src": [round(a, 4), round(b, 4)], "out": [round(pos, 4), round(pos + len(seg) / au.sr, 4)]})
        pos += len(seg) / au.sr
    y = np.concatenate(pieces) if pieces else au.x[:0].astype(np.float32)
    with wave.open(out, "wb") as w:
        w.setnchannels(au.ch); w.setsampwidth(2); w.setframerate(au.sr)
        w.writeframes(np.clip(y, -32768, 32767).astype("<i2").tobytes())
    jsave(os.path.splitext(out)[0] + ".map.json", {"duration": pos, "source_duration": au.dur, "segments": mapping, "moves": edl["moves"],
                                                  "cuts": [{"a": round(c["a"], 4), "b": round(c["b"], 4), "why": c["why"]} for c in cuts]})
    return pos, au.dur, len(cuts)


# ------------------------------------------------------------------ server
class State:
    def __init__(self, d):
        self.d = d; self.au = Audio(P(d, "audio.wav")); self.lock = threading.Lock()
        w, changed = refine_words(self.au, jload(P(d, "words.json"), []))
        if changed: jsave(P(d, "words.json"), w); print("word times tightened to the actual sound", flush=True)

    def words(self): return jload(P(self.d, "words.json"), [])


def make_handler(S):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def send(self, code, body, ctype="application/json", extra=None):
            if not isinstance(body, (bytes, bytearray)): body = json.dumps(body).encode()
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items(): self.send_header(k, v)
            self.end_headers(); self.wfile.write(body)

        def body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(n) or b"{}")

        def do_GET(self):
            u = urlparse(self.path); q = parse_qs(u.query)
            if u.path in ("/", "/index.html"):
                return self.send(200, open(P(HERE, "ui.html"), "rb").read(), "text/html; charset=utf-8")
            if u.path == "/api/project":
                return self.send(200, {"name": os.path.basename(os.path.abspath(S.d)), "dur": S.au.dur, "sr": S.au.sr,
                                       "words": S.words(), "edl": load_edl(S.d), "floor": S.au.floor, "sil_min": SIL_MIN})
            if u.path == "/api/edl": return self.send(200, load_edl(S.d))
            if u.path == "/api/notes": return self.send(200, load_notes(S.d))
            if u.path == "/api/timeline": return self.send(200, jload(P(S.d, "updated", "summary.json"), {}))
            if u.path == "/api/history":
                return self.send(200, [{"id": s["id"], "time": s["time"], "label": s["label"], "auto": s["auto"], "removed": s["removed"],
                                        "cuts": len(s["edl"]["cuts"])} for s in reversed(list_snaps(S.d))])
            if u.path == "/api/peaks":
                mn, mx = S.au.peaks(float(q["t0"][0]), float(q["t1"][0]), min(4000, int(q["n"][0])))
                return self.send(200, {"min": mn, "max": mx})
            if u.path == "/api/command":
                c = jload(P(S.d, "commands.json"), {}); return self.send(200, c)
            if u.path == "/audio":
                path = P(S.d, "audio.wav"); size = os.path.getsize(path); rng = self.headers.get("Range")
                a, b = 0, size - 1
                if rng:
                    m = re.match(r"bytes=(\d*)-(\d*)", rng)
                    if m.group(1): a = int(m.group(1))
                    if m.group(2): b = int(m.group(2))
                    b = min(b, size - 1)
                with open(path, "rb") as f:
                    f.seek(a); data = f.read(b - a + 1)
                return self.send(206 if rng else 200, data, "audio/wav",
                                 {"Accept-Ranges": "bytes", "Content-Range": f"bytes {a}-{b}/{size}"})
            self.send(404, {"error": "not found"})

        def do_POST(self):
            u = urlparse(self.path); b = self.body()
            with S.lock:
                if u.path == "/api/edl":
                    cur = load_edl(S.d)
                    if int(b.get("base", -1)) != cur["rev"]: return self.send(409, cur)
                    sn = list_snaps(S.d)                      # automatic safety snapshot of the state BEFORE this change, every 10 min
                    if not sn or time.time() - sn[-1]["time"] > 600: take_snapshot(S.d, "auto", auto=True)
                    cur["moves"] = b.get("moves", cur.get("moves", []))
                    cur["cuts"] = b["cuts"]; cur["keep"] = b["keep"]; cur["marks"] = b.get("marks", cur.get("marks", []))
                    return self.send(200, save_edl(S.d, cur))
                if u.path == "/api/note": return self.send(200, note_op(S.d, b))
                if u.path == "/api/update": return self.send(200, do_update(S.d))
                if u.path == "/api/snapshot":
                    s = take_snapshot(S.d, b.get("label", ""), bool(b.get("auto"))); return self.send(200, {"id": s["id"]})
                if u.path == "/api/restore":
                    if "id" in b: restore_snapshot(S.d, int(b["id"])); n = None
                    else: n = restore_kinds(S.d, tuple(b.get("kinds", [])), bool(b.get("all")))
                    return self.send(200, {"edl": load_edl(S.d), "restored": n})
                if u.path == "/api/state":
                    b["time"] = time.time(); jsave(P(S.d, "ui_state.json"), b); return self.send(200, {"ok": 1})
                if u.path == "/api/ack":
                    c = jload(P(S.d, "commands.json"), {})
                    if c.get("id") == b.get("id"): c["done"] = True; jsave(P(S.d, "commands.json"), c)
                    return self.send(200, {"ok": 1})
                if u.path == "/api/word":
                    w = S.words(); w[int(b["i"])]["w"] = b["w"]; jsave(P(S.d, "words.json"), w); return self.send(200, {"ok": 1})
                if u.path == "/api/export":
                    out = b.get("out") or P(S.d, "voiceover_edited.wav")
                    dur, src, n = render(S.d, out); return self.send(200, {"out": out, "duration": dur, "source": src, "cuts": n})
            self.send(404, {"error": "not found"})
    return H


def cmd_serve(a):
    S = State(a.dir); srv = ThreadingHTTPServer(("127.0.0.1", a.port), make_handler(S))
    print(f"voedit: http://localhost:{a.port}  ({a.dir})", flush=True); srv.serve_forever()


# ------------------------------------------------------------------ CLI helpers (for Claude)
def norm(s): return re.sub(r"[^a-z0-9' ]", "", s.lower())

def find_phrase(words, phrase):
    toks = norm(phrase).split(); ws = [norm(w["w"]) for w in words]; hits = []
    for i in range(len(ws) - len(toks) + 1):
        if all(ws[i + k] == toks[k] for k in range(len(toks))): hits.append((i, i + len(toks) - 1))
    return hits

def fmt_t(t): return f"{int(t // 60)}:{t % 60:05.2f}"

def cmd_read(a):
    words = jload(P(a.dir, "words.json"), []); edl = load_edl(a.dir); cuts = edl["cuts"]
    lo, hi = (a.a or 0), (a.b if a.b is not None else 1e9)
    line, t_line, last = [], None, None
    for i, w in enumerate(words):
        if w["t1"] < lo or w["t0"] > hi: continue
        if last is not None and w["t0"] - last >= SIL_MIN:
            line.append(f"<{w['t0'] - last:.1f}s>")
        cut = any(c["a"] <= (w["t0"] + w["t1"]) / 2 <= c["b"] for c in cuts)
        if t_line is None: t_line = w["t0"]
        line.append(("[[" + w["w"] + "]]") if cut else w["w"]); last = w["t1"]
        if w["w"][-1:] in ".?!" or len(line) > 28:
            print(f"{fmt_t(t_line)} #{i - len(line) + 1 if False else i}  " + " ".join(line)); line, t_line = [], None
    if line: print(f"{fmt_t(t_line)}  " + " ".join(line))

def cmd_find(a):
    words = jload(P(a.dir, "words.json"), [])
    for i, j in find_phrase(words, a.phrase):
        ctx = " ".join(w["w"] for w in words[max(0, i - 4):j + 5])
        print(f"word {i}-{j}  {fmt_t(words[i]['t0'])}..{fmt_t(words[j]['t1'])}  ({words[i]['t0']:.2f}-{words[j]['t1']:.2f})  ...{ctx}...")

def cmd_where(a):
    st = jload(P(a.dir, "ui_state.json"), None); words = jload(P(a.dir, "words.json"), [])
    if not st: print("no UI state yet (open the page)"); return
    print(f"age {time.time() - st['time']:.0f}s  playhead {st['t']:.2f} ({fmt_t(st['t'])})  playing={st.get('playing')}")
    def around(t, n=8):
        k = min(range(len(words)), key=lambda i: abs((words[i]['t0'] + words[i]['t1']) / 2 - t))
        return k, " ".join(w["w"] for w in words[max(0, k - n):k + n + 1])
    k, txt = around(st["t"]); print(f"nearest word #{k}: ...{txt}...")
    if st.get("sel"):
        s, e = st["sel"]; ws = [i for i, w in enumerate(words) if w["t1"] > s and w["t0"] < e]
        print(f"selection {s:.2f}-{e:.2f} ({e - s:.2f}s)  words {ws[0] if ws else '-'}..{ws[-1] if ws else '-'}: "
              + (" ".join(words[i]["w"] for i in ws) if ws else "(silence only)"))

def cmd_goto(a):
    words = jload(P(a.dir, "words.json"), []); sel = None
    if a.where.startswith("word:"):
        i = int(a.where[5:]); t = words[i]["t0"]; sel = [words[i]["t0"], words[i]["t1"]]
    elif re.fullmatch(r"[\d.]+", a.where): t = float(a.where)
    else:
        h = find_phrase(words, a.where)
        if not h: print("phrase not found"); return
        i, j = h[0]; t = words[i]["t0"]; sel = [words[i]["t0"], words[j]["t1"]]; print(f"{len(h)} match(es); going to first: word {i}-{j}")
    jsave(P(a.dir, "commands.json"), {"id": int(time.time() * 1000), "seek": t, "select": sel, "done": False}); print("sent seek", round(t, 2))

def edit_ranges(a, kind):
    e = load_edl(a.dir)
    if kind == "cut": e["cuts"].append({"a": a.a, "b": a.b, "why": "claude"})
    elif kind == "uncut": e["cuts"] = subtract(e["cuts"], a.a, a.b)
    elif kind == "keep": e["keep"].append({"a": a.a, "b": a.b})
    elif kind == "unkeep": e["keep"] = subtract(e["keep"], a.a, a.b)
    save_edl(a.dir, e); print(kind, a.a, a.b, "-> cuts", len(load_edl(a.dir)["cuts"]))

def silence_list(d, min_len):
    au = Audio(P(d, "audio.wav")); words, ch = refine_words(au, jload(P(d, "words.json"), [])); res = []
    if ch: jsave(P(d, "words.json"), words)
    for i, g0, g1 in gaps(words, au, SIL_MIN):
        for s, e in silence_runs(au, words, g0, g1):
            if e - s >= min_len: res.append((i, s, e))
    return au, words, res

def cmd_silences(a):
    au, words, res = silence_list(a.dir, a.min); edl = load_edl(a.dir)
    for i, s, e in res:
        prot = any(k["a"] <= s and e <= k["b"] + 0.01 or (k["a"] < e and k["b"] > s) for k in edl["keep"])
        before = words[i]["w"] if i >= 0 else "(start)"; after = words[i + 1]["w"] if i + 1 < len(words) else "(end)"
        print(f"{s:7.2f}-{e:7.2f}  {e - s:4.1f}s  {before} _ {after}" + ("   [protected]" if prot else ""))
    print(len(res), "silences >=", a.min, "s")

def cmd_trim(a):
    take_snapshot(a.dir, "before trim", auto=True)
    au, words, res = silence_list(a.dir, a.over); e = load_edl(a.dir); n = 0
    for i, s, t in res:
        if any(k["a"] < t and k["b"] > s for k in e["keep"]): continue
        ca, cb = s + a.to / 2, t - a.to / 2
        if cb - ca > 0.05: e["cuts"].append({"a": ca, "b": cb, "why": "silence"}); n += 1
    save_edl(a.dir, e); print("trimmed", n, "silences (protected ones skipped)")

def cmd_marks(a):
    """marks <dir> file.json  -> replace suggestions (list of {a,b,kind,note}); the owner accepts/dismisses them in the UI.
       marks <dir> (no file)  -> clear them"""
    take_snapshot(a.dir, "before marks", auto=True)
    e = load_edl(a.dir)
    e["marks"] = [] if a.file is None else [{"a": float(m["a"]), "b": float(m["b"]), "kind": m.get("kind", "repeat"), "note": m.get("note", "")}
                                           for m in json.load(open(a.file, encoding="utf-8"))]
    e["marks"].sort(key=lambda m: m["a"]); save_edl(a.dir, e); print(len(e["marks"]), "marks")

def resolve_where(d, where):
    """seconds | word:N | 'playhead' | phrase  ->  source time"""
    words = jload(P(d, "words.json"), [])
    if where == "playhead":
        st = jload(P(d, "ui_state.json"), None)
        if not st: raise SystemExit("no playhead known (open the page)")
        return float(st["t"])
    if where.startswith("word:"): return words[int(where[5:])]["t0"]
    if re.fullmatch(r"[\d.]+", where): return float(where)
    h = find_phrase(words, where)
    if not h: raise SystemExit("phrase not found")
    return words[h[0][0]]["t0"]

def resolve_range(d, what):
    """'selection' | 'A-B' seconds | phrase -> (a, b); a phrase takes half of the pauses around it so the delivery stays natural"""
    words = jload(P(d, "words.json"), [])
    if what == "selection":
        st = jload(P(d, "ui_state.json"), None)
        if not st or not st.get("sel"): raise SystemExit("nothing selected in the editor")
        return tuple(st["sel"])
    m = re.fullmatch(r"([\d.]+)-([\d.]+)", what)
    if m: return float(m.group(1)), float(m.group(2))
    h = find_phrase(words, what)
    if not h: raise SystemExit("phrase not found")
    i, j = h[0]
    a = (words[i - 1]["t1"] + words[i]["t0"]) / 2 if i > 0 else words[i]["t0"]
    b = (words[j]["t1"] + words[j + 1]["t0"]) / 2 if j + 1 < len(words) else words[j]["t1"]
    return a, b

def add_move(d, a, b, to):
    e = load_edl(d)
    if a - 1e-6 <= to <= b + 1e-6: raise SystemExit("destination is inside the chunk being moved")
    mid = max([m["id"] for m in e["moves"]], default=0) + 1
    e["moves"].append({"id": mid, "a": round(a, 3), "b": round(b, 3), "to": round(to, 3)}); save_edl(d, e); return mid

def cmd_move(a):
    take_snapshot(a.dir, "before move", auto=True)
    words = jload(P(a.dir, "words.json"), []); x, y = resolve_range(a.dir, a.what)
    if a.where == "start": to = 0.0
    elif a.where == "end": to = wav_dur(a.dir)
    elif a.where.startswith("word:"):
        w = words[int(a.where[5:])]; to = w["t1"] if a.after else w["t0"]
    elif re.fullmatch(r"[\d.]+", a.where): to = float(a.where)
    else:
        h = find_phrase(words, a.where)
        if not h: raise SystemExit("destination phrase not found")
        i, j = h[0]
        to = (words[j]["t1"] + words[j + 1]["t0"]) / 2 if a.after and j + 1 < len(words) else words[j]["t1"] if a.after else \
             ((words[i - 1]["t1"] + words[i]["t0"]) / 2 if i > 0 else words[i]["t0"])
    mid = add_move(a.dir, x, y, to); plan = plan_for(a.dir)
    print(f"move #{mid}: \"{words_in(words, x, y)}\" ({y - x:.1f}s) now plays before {fmt_t(to)} (edit {fmt_t(edit_pos(plan, x))})")

def cmd_moves(a):
    words = jload(P(a.dir, "words.json"), []); plan = plan_for(a.dir)
    for m in load_edl(a.dir)["moves"]:
        print(f"#{m['id']:<3} {fmt_t(m['a'])}-{fmt_t(m['b'])} ({m['b'] - m['a']:.1f}s) -> before {fmt_t(m['to'])}  edit {fmt_t(edit_pos(plan, m['a']))}  \"{words_in(words, m['a'], m['b'])}\"")
    if not load_edl(a.dir)["moves"]: print("no moves")

def cmd_unmove(a):
    take_snapshot(a.dir, "before unmove", auto=True)
    e = load_edl(a.dir); e["moves"] = [] if a.id == 0 else [m for m in e["moves"] if m["id"] != a.id]; save_edl(a.dir, e); print("moves left:", len(e["moves"]))

def cmd_note(a):
    t = resolve_where(a.dir, a.where); ns = note_op(a.dir, {"op": "add", "t": t, "text": a.text})
    n = next(x for x in ns if abs(x["t"] - round(t, 3)) < 1e-6 and x["text"] == a.text.strip())
    print(f"note #{n['id']} at {fmt_t(t)}  ...{n['ctx']}...  : {n['text']}")

def cmd_notes(a):
    plan = plan_for(a.dir); ns = load_notes(a.dir); shown = 0
    for n in ns:
        if n["done"] and not a.all: continue
        shown += 1
        print(f"#{n['id']:<3} {'[done]' if n['done'] else '[open]'}  edit {fmt_t(edit_pos(plan, n['t']))} (source {fmt_t(n['t'])})  ...{n['ctx']}...\n       {n['text']}"
              + (f"\n       done: {n['how']}" if n["done"] and n["how"] else ""))
    print(f"{shown} note(s)" + ("" if a.all else " open"))

def cmd_note_op(a, op):
    note_op(a.dir, {"op": op, "id": a.id, "how": getattr(a, "how", ""), "text": getattr(a, "text", "")}); print(op, a.id)

def cmd_snapshot(a):
    s = take_snapshot(a.dir, a.label or "", False); print("snapshot", s["id"], s["label"])

def cmd_history(a):
    for s in reversed(list_snaps(a.dir)):
        print(f"#{s['id']:<3} {time.strftime('%d %b %H:%M', time.localtime(s['time']))}  {len(s['edl']['cuts']):3} cuts  -{s['removed']:6.1f}s  "
              f"{s['label'] or ('(auto)' if s['auto'] else '')}")

def cmd_restore(a): restore_snapshot(a.dir, a.id); print("restored version", a.id, "(current state saved as a snapshot first)")

def cmd_restore_kind(a):
    kinds = tuple(a.kinds.split(","))
    if a.kinds == "all": n = restore_kinds(a.dir, (), True)
    else: n = restore_kinds(a.dir, SILENCE_KINDS if a.kinds == "silences" else kinds)
    print("restored", n, "cuts")

def edited_words(d, mp):
    """every spoken word that survives, with its time in the EDITED voiceover (from the exact, snapped segments of the render)"""
    words = jload(P(d, "words.json"), []); segs = mp["segments"]; out = []
    for i, w in enumerate(words):
        m = (w["t0"] + w["t1"]) / 2
        for s in segs:
            (a, b), (o0, _) = s["src"], s["out"]
            if a <= m < b:
                t0, t1 = max(w["t0"], a), min(w["t1"], b)
                full = (t1 - t0) / max(1e-6, w["t1"] - w["t0"])
                out.append({"i": i, "w": w["w"], "t0": round(o0 + t0 - a, 3), "t1": round(o0 + t1 - a, 3), "partial": full < 0.9}); break
    return sorted(out, key=lambda x: x["t0"])        # moved parts play out of recording order: sort by edited time

def srt_t(t): return f"{int(t // 3600):02}:{int(t % 3600 // 60):02}:{int(t % 60):02},{int(round((t % 1) * 1000)) % 1000:03}"

def do_update(d, out=None, gap_min=0.35):
    """'update the timeline': version the round, export the edited audio + exact time map, and write the updated transcript,
    silences, notes and a change report into <dir>/updated/. Returns the summary the panel shows."""
    snaps = list_snaps(d); base = next((s for s in reversed(snaps) if s["label"].startswith("update")), None)
    rep = changes_report(d, base); snapd = take_snapshot(d, "update", False)
    ud = P(d, "updated"); os.makedirs(ud, exist_ok=True)
    out = out or P(ud, "voiceover_edited.wav"); dur, src, ncuts = render(d, out)
    mp = jload(os.path.splitext(out)[0] + ".map.json", {"segments": []})
    ew = edited_words(d, mp); edl = load_edl(d); plan = plan_for(d)
    # lines: break at a pause >= 0.7s or after sentence-ending punctuation
    lines, cur = [], []
    for k, w in enumerate(ew):
        cur.append(w)
        nxt = ew[k + 1] if k + 1 < len(ew) else None
        if nxt is None or nxt["t0"] - w["t1"] >= 0.7 or re.search(r"[.?!][\"')]*$", w["w"]): lines.append(cur); cur = []
    txt_t = "\n".join(f"[{fmt_t(l[0]['t0'])}] " + " ".join(x["w"] for x in l) for l in lines)
    txt_n = "\n".join(" ".join(x["w"] for x in l) for l in lines)
    srt = "\n".join(f"{n + 1}\n{srt_t(l[0]['t0'])} --> {srt_t(l[-1]['t1'])}\n" + " ".join(x["w"] for x in l) + "\n" for n, l in enumerate(lines))
    # silences in the edited timeline (gaps between kept words, incl. the joins)
    sil = []
    for a_, b_ in zip(ew, ew[1:]):
        g = b_["t0"] - a_["t1"]
        if g >= gap_min: sil.append({"t": round(a_["t1"], 3), "len": round(g, 2), "after": a_["w"], "before": b_["w"]})
    if ew and ew[0]["t0"] >= gap_min: sil.insert(0, {"t": 0.0, "len": round(ew[0]["t0"], 2), "after": "(start)", "before": ew[0]["w"]})
    sil_txt = "\n".join(f"{fmt_t(s['t'])}  {s['len']:>5.2f}s   ...{s['after']} | {s['before']}..." for s in sil) or "none"
    notes = [n for n in load_notes(d) if not n["done"]]
    nt = "\n".join(f"  #{n['id']} edit {fmt_t(edit_pos(plan, n['t']))}  ...{n['ctx']}...  {n['text']}" for n in notes)
    partial = [w for w in ew if w["partial"]]
    full = (rep + (f"\n\nOpen notes (times in the NEW edited voiceover):\n{nt}" if nt else "") +
            f"\n\nEdited voiceover: {dur:.1f}s (from {src:.1f}s), {len(ew)} words, {len(sil)} pauses of {gap_min}s or more, "
            f"longest {max([s['len'] for s in sil], default=0):.1f}s. Snapshot #{snapd['id']}.\n"
            + (f"Check by ear: {len(partial)} word(s) are clipped at a join: " + ", ".join(f'\"{w["w"]}\" {fmt_t(w["t0"])}' for w in partial[:12]) + "\n" if partial else ""))
    for name, body in (("transcript_timed.txt", txt_t), ("transcript.txt", txt_n), ("transcript.srt", srt), ("silences.txt", sil_txt), ("CHANGES.txt", full)):
        open(P(ud, name), "w", encoding="utf-8").write(body + "\n")
    jsave(P(ud, "edited_words.json"), ew)
    summary = {"time": time.time(), "rev": edl["rev"], "snapshot": snapd["id"], "audio": out, "duration": round(dur, 2), "source": round(src, 2), "cuts": ncuts,
               "moves": len(edl["moves"]), "words": len(ew), "pauses": len(sil), "longest_pause": max([s["len"] for s in sil], default=0),
               "clipped": [{"w": w["w"], "t": w["t0"]} for w in partial], "open_notes": len(notes), "silences": sil[:200],
               "changes": rep, "folder": ud}
    for dest in jload(P(d, "project.json"), {}).get("publish", []):      # e.g. the copy the video build reads
        try: shutil.copy2(out, dest); shutil.copy2(os.path.splitext(out)[0] + ".map.json", os.path.splitext(dest)[0] + ".map.json"); summary.setdefault("published", []).append(dest)
        except Exception as ex: summary.setdefault("publish_errors", []).append(f"{dest}: {ex}")
    jsave(P(ud, "summary.json"), summary); return summary

def cmd_update(a):
    s = do_update(a.dir, a.out)
    print(s["changes"]); print(f"\nupdated timeline -> {s['folder']}\n  voiceover_edited.wav {s['duration']:.1f}s (from {s['source']:.1f}s), {s['words']} words, {s['pauses']} pauses, longest {s['longest_pause']:.1f}s, snapshot #{s['snapshot']}")
    if s["clipped"]: print(f"  {len(s['clipped'])} word(s) clipped at a join (check by ear): " + ", ".join(f"{c['w']} {fmt_t(c['t'])}" for c in s["clipped"][:10]))

def cmd_forget(a):
    if not a.yes: print("this deletes all saved versions. Ask the owner once, then re-run with --yes"); return
    import shutil as sh; sh.rmtree(snap_dir(a.dir), ignore_errors=True); print("history cleared")

def cmd_export(a):
    dur, src, n = render(a.dir, a.out); print(f"wrote {a.out}  {dur:.1f}s (from {src:.1f}s, {n} cuts)")

def cmd_init(a):
    os.makedirs(a.dir, exist_ok=True)
    dst = P(a.dir, "audio.wav")
    import subprocess, imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-i", a.audio, "-c:a", "pcm_s16le", dst], check=True)
    from faster_whisper import WhisperModel
    import subprocess as sp
    raw = sp.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", dst, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    segs, _ = WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(np.frombuffer(raw, np.float32), language="en",
              word_timestamps=True, condition_on_previous_text=False, beam_size=5, initial_prompt=a.prompt)
    words = [{"t0": round(w.start, 3), "t1": round(w.end, 3), "w": w.word.strip()} for s in segs for w in s.words]
    jsave(P(a.dir, "words.json"), words); print("words", len(words))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    def add(name, fn, *args, **kw):
        p = sp.add_parser(name); p.add_argument("dir"); p.set_defaults(fn=fn)
        for x, k in args: p.add_argument(x, **k)
        return p
    add("serve", cmd_serve, ("--port", dict(type=int, default=8765)))
    add("read", cmd_read, ("a", dict(type=float, nargs="?")), ("b", dict(type=float, nargs="?")))
    add("find", cmd_find, ("phrase", {}))
    add("where", cmd_where)
    add("goto", cmd_goto, ("where", {}))
    for k in ("cut", "uncut", "keep", "unkeep"):
        add(k, (lambda kk: lambda a: edit_ranges(a, kk))(k), ("a", dict(type=float)), ("b", dict(type=float)))
    add("silences", cmd_silences, ("--min", dict(type=float, default=0.8)))
    add("trim", cmd_trim, ("--over", dict(type=float, default=1.0)), ("--to", dict(type=float, default=0.45)))
    add("marks", cmd_marks, ("file", dict(nargs="?")))
    add("move", cmd_move, ("what", {}), ("where", {}), ("--after", dict(action="store_true")))
    add("moves", cmd_moves)
    add("unmove", cmd_unmove, ("id", dict(type=int)))
    add("note", cmd_note, ("where", {}), ("text", {}))
    add("notes", cmd_notes, ("--all", dict(action="store_true")))
    add("note-done", lambda a: cmd_note_op(a, "done"), ("id", dict(type=int)), ("--how", dict(default="")))
    add("note-reopen", lambda a: cmd_note_op(a, "reopen"), ("id", dict(type=int)))
    add("note-del", lambda a: cmd_note_op(a, "del"), ("id", dict(type=int)))
    add("note-edit", lambda a: cmd_note_op(a, "edit"), ("id", dict(type=int)), ("text", {}))
    add("snapshot", cmd_snapshot, ("label", dict(nargs="?")))
    add("history", cmd_history)
    add("restore", cmd_restore, ("id", dict(type=int)))
    add("restore-kind", cmd_restore_kind, ("kinds", {}))
    add("update", cmd_update, ("out", dict(nargs="?")))
    add("forget", cmd_forget, ("--yes", dict(action="store_true")))
    add("export", cmd_export, ("out", {}))
    add("init", cmd_init, ("audio", {}), ("--model", dict(default="medium")), ("--prompt", dict(default="")))
    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()


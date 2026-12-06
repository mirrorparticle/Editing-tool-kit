"""Seven Samurai FULL EDIT v1 (owner's rough VO of 2026-12-07, sequence "Samurai 1st reel Copy 01").

0 - 74.033 s: exactly as the owner cut it (TV open A, night streets, ring light, intro VO).
After 74.033 s: the gaps in the owner's voiceover are cut down (never inside a word; audio-checked), a few
CHOSEN pauses become music moments (pictures + music only), the owner's pictures stay locked to the words they
sat under, and stretches with no picture yet get the best unused screenshots for what is being said.
The rec1912 talk video and 19-25-29 are NEVER shown (audio only). The ring-light clip is shown where placed.

Stages:  python build_full.py plan      -> edit_plan.json (+ printout)
         python build_full.py audio     -> mix_full.wav, voice_studio_new.wav, music_new.wav
         python build_full.py captions  -> captions_full_v1.srt
         python build_full.py render    -> seven_samurai_full_v1.mp4
         python build_full.py xml       -> seven_samurai_full_v1.xml (FCP XML for Premiere)
"""
import csv, json, os, re, subprocess, sys, wave
import numpy as np

import imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS, SR = 30, 48000
PICS = r"C:\Users\user\Pictures\Seven Samurai Screenshots"
RING = r"C:\Users\user\Videos\2026-09-04 19-31-59.mp4"
KEEP_UNTIL = 74.033          # owner: don't touch the timing of the opening
VIS0 = 37.767                # renderer takes over from the TV-open render here
END_CARD = "vlcsnap-2026-09-07-02h14m57s049.png"   # the film's çµ‚ card (owner's choice) -> moved to the very end
LAST_FRAME = "vlcsnap-2026-09-07-02h14m26s338.png"

# ---- chosen music moments: old-timeline gap (any time inside it) -> new length + what plays ----
# "user" = the owner's own pictures from that gap, condensed (their holds kept, whole chunks only)
MOMENTS = [
    (150.0, 8.0, "user"),        # after "...wanted to watch Akira Kurosawa": the film begins, music alone
    (237.0, 3.0, "user"),        # after "...appreciate the frame."
    (359.0, 2.4, "user"),        # after "He's the moving force of the film."
    (373.0, 2.0, "user"),        # after "What a wild, unkempt character."
    (510.0, 4.5, "user"),        # after "His face, his smile."
    (700.0, 9.0, "rain"),        # after "...and that's the film": the rain battle, music alone
    (832.5, 2.8, "mounds"),      # after "...you're really moved": the burial mounds
]
UNUSED = json.load(open("unused.json"))
RAIN = list(range(630, 651)) + [659, 660] + list(range(661, 679))
MOUNDS = list(range(768, 778))

# ---- pictures for stretches of voice that have none yet (owner's "do what remains"), by old time ----
FILLS = [
    (74.0, 519.0, [143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 162, 163, 164, 165, 166]),
    (519.0, 538.9, [12, 13, 14, 15, 16, 17, 18]),                                       # the monk
    (538.9, 575.0, [405, 406, 407, 408, 409, 410, 411, 412, 757, 758, 763, 764, 765, 766, 767]),  # laughing comrades
    (575.0, 600.0, [604, 605, 606, 607, 608, 609, 610, 611, 336, 337, 338, 339, 553, 554, 555, 556, 557]),  # soundscape
    (600.0, 655.0, [0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 204, 205, 206, 207, 208, 209, 210, 218, 219, 220,
                    221, 222, 253, 254, 255, 256, 257, 162, 163, 164, 165, 166, 25, 26]),  # bandits, hire samurai
    (730.0, 738.0, [198, 199, 104]),                                                     # the flowers
    (738.0, 774.0, [91, 92, 93, 94, 95, 96, 97, 98, 99, 274, 275, 276, 277, 86, 87,
                    35, 36, 37, 38, 39, 40, 41, 42, 43]),                                # serenity, the swordsman
    (774.0, 802.0, [100, 101, 102, 103, 221, 222, 177, 178, 179, 180, 181, 406, 407]),   # the flower, lovable samurai
    (802.0, 833.0, [204, 205, 206, 207, 208, 209, 210, 62, 63, 64, 183, 184, 253, 254, 255, 256, 257, 233, 234,
                    235, 344, 345, 346, 347, 348, 349, 360, 361, 362, 363, 364, 365, 585, 586, 587, 588, 598, 599,
                    600, 601, 602, 603, 520, 521, 522, 523, 741, 742, 743]),            # build-up, battle, deaths
    (833.0, 880.0, [679, 680, 681, 682, 683, 684, 685, 686, 687, 688, 689, 690, 691, 692, 693, 694, 695, 699, 700, 701]),
]


# ------------------------------------------------------------------------------------------ helpers
def read_wav(path):
    with wave.open(path) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return x.reshape(-1, w.getnchannels()), w.getframerate()


def write_wav(path, x, sr=SR):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    if x.ndim == 1: x = x[:, None]
    with wave.open(path, "wb") as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def pic_runs(idxs):
    """Group consecutive unused indices into runs (= flipbooks of near-identical frames)."""
    runs, cur = [], [idxs[0]]
    for i in idxs[1:]:
        if i == cur[-1] + 1: cur.append(i)
        else: runs.append(cur); cur = [i]
    runs.append(cur)
    return runs


def flip_frames(run, fast=False, hold=None):
    """Owner's pulse: 8 frames a picture (4 for fast action), then a hold on the last one."""
    out = []
    for i in run[:-1]:
        out += [UNUSED[i]] * (4 if fast else 8)
    h = hold if hold is not None else (36 if len(run) > 1 else 54)
    out += [UNUSED[run[-1]]] * h
    return out


class Pool:
    def __init__(self, idxs):
        self.runs = pic_runs(idxs); self.k = 0; self.buf = []

    def take(self, n):
        out = []
        while len(out) < n:
            if not self.buf:
                r = self.runs[self.k % len(self.runs)]; self.k += 1
                self.buf = flip_frames(r, fast=len(r) > 6, hold=42 if len(r) > 1 else 60)
            m = min(n - len(out), len(self.buf))
            out += self.buf[:m]; self.buf = self.buf[m:]
        return out


# ------------------------------------------------------------------------------------------ plan
def old_visible():
    """Per-frame top-most visible item on the owner's timeline, VIS0..900 s: ('png', name) / ('ring', src_t) / None."""
    rows = list(csv.DictReader(open("timeline_video_v2.csv", encoding="utf-8-sig")))
    n = int((900 - VIS0) * FPS)
    vis = [None] * n
    for r in sorted(rows, key=lambda r: int(r["track"][1:])):
        s, e, nm = float(r["start"]), float(r["end"]), r["name"]
        if nm.endswith(".png"): item = ("png", nm)
        elif nm.startswith("2026-09-04 19-31-59"): item = ("ring", float(r["in"]), s)
        else: item = None  # rec1912 talk, 19-25-29, titles: never shown -> hole
        a, b = int(round((s - VIS0) * FPS)), int(round((e - VIS0) * FPS))
        for i in range(max(0, a), min(n, b)):
            vis[i] = item
    for i, it in enumerate(vis):
        if it and it[0] == "png" and it[1] in (END_CARD, LAST_FRAME): vis[i] = None
        if it and it[0] == "ring": vis[i] = ("ring", round(it[1] + (VIS0 + i / FPS - it[2]), 4))
    return vis


def quiet_mask():
    x, sr = read_wav("vo_timeline.wav")
    x = x[:, 0]; hop = sr // 100                       # 10 ms
    rms = np.sqrt(np.convolve(x ** 2, np.ones(hop * 3) / (hop * 3), "same")[::hop] + 1e-12)
    db = 20 * np.log10(rms)
    # the owner's VO is gated (pauses sit at about -90 dBFS); breaths sit near -50
    return db < -48, 100                                # True = quiet; frames per second


def plan():
    words = json.load(open("vo_words.json", encoding="utf-8"))
    quiet, qps = quiet_mask()
    words = [w for w in words if w["t1"] > KEEP_UNTIL - 0.5]
    segs = []        # ("keep", old_a, old_b) | ("moment", length, kind, old_gap_a, old_gap_b)
    cur = 0.0
    for w, nx in zip(words, words[1:] + [None]):
        a_w = w["t1"]
        b_w = nx["t0"] if nx else 872.0
        if a_w < KEEP_UNTIL or b_w - a_w <= 0.9:
            continue
        # audio check: find the real silence inside the word gap
        qa, qb = int(a_w * qps), int(b_w * qps)
        q = quiet[qa:qb]
        if not q.any():
            continue
        # longest unbroken quiet run (an "um" or breath in the middle is never cut through)
        d = np.diff(np.concatenate([[0], q.astype(np.int8), [0]]))
        st, en = np.flatnonzero(d == 1), np.flatnonzero(d == -1)
        k = np.argmax(en - st)
        s0, s1 = (qa + st[k]) / qps, (qa + en[k]) / qps                 # quiet span
        g = s1 - s0
        mom = next((m for m in MOMENTS if a_w <= m[0] <= b_w), None)
        if nx is None:
            segs.append(("keep", cur, s0 + 0.6)); cur = None; break
        if mom:
            segs.append(("keep", cur, s0 + 0.25))
            segs.append(("moment", mom[1], mom[2], s0 + 0.25, s1 - 0.2))
            cur = s1 - 0.2
            continue
        L = 0.55 if g < 4 else 1.1
        if g <= L + 0.1:
            continue
        segs.append(("keep", cur, s0 + L * 0.55))
        cur = s1 - L * 0.45
    if cur is not None:
        segs.append(("keep", cur, 870.6))
    segs.append(("outro", 7.0))

    # ---- frames ----
    vis = old_visible()
    def vis_at(t):
        i = int(round((t - VIS0) * FPS)); return vis[i] if 0 <= i < len(vis) else None
    chunks = json.load(open("chunks.json"))
    pools = [(a, b, Pool(ix)) for a, b, ix in FILLS]
    frames = []      # per new frame from VIS0: ('png', name) / ('ring', src_t)
    newt = []        # (new_t0, kind, info) for captions/audio
    t_new = 0.0
    edl_audio = []   # (new_t0, old_a, old_b) voice pieces
    for s in segs:
        if s[0] == "keep":
            a, b = s[1], s[2]
            edl_audio.append((t_new, a, b))
            fa, fb = int(round(a * FPS)), int(round(b * FPS))
            piece = [vis_at(f / FPS) if f / FPS >= VIS0 else "pre" for f in range(fa, fb)]
            # holes -> fill by topic; short holes (<0.6 s) just extend the previous picture
            i = 0
            while i < len(piece):
                if piece[i] is None:
                    j = i
                    while j < len(piece) and piece[j] is None: j += 1
                    t_old = (fa + i) / FPS
                    if j - i < 18 and (frames or i > 0):
                        prev = piece[i - 1] if i > 0 else frames[-1]
                        for k in range(i, j): piece[k] = prev
                    else:
                        pool = next(p for a0, b0, p in pools if a0 <= t_old < b0)
                        for k, nm in zip(range(i, j), pool.take(j - i)): piece[k] = ("png", nm)
                    i = j
                else:
                    i += 1
            frames += [p for p in piece if p != "pre"] if a >= VIS0 else [p for p in piece if p != "pre"]
            t_new += (fb - fa) / FPS
        elif s[0] == "moment":
            L, kind, ga, gb = s[1], s[2], s[3], s[4]
            n = int(round(L * FPS))
            if kind == "user":
                cs = [c for c in chunks if ga - 0.5 <= c["t0"] < gb and not set(c["pics"]) & {END_CARD, LAST_FRAME}]
                # whole chunks, in the owner's order, spread across the gap, until the moment is full
                fl = []
                order = sorted(cs, key=lambda c: -c["n"])  # flipbooks first, then keep timeline order
                pick = []
                tot = 0
                for c in order:
                    if tot >= n: break
                    pick.append(c); tot += sum(c["holds"])
                for c in sorted(pick, key=lambda c: c["t0"]):
                    for p, h in zip(c["pics"], c["holds"]): fl += [("png", p)] * min(h, 75)
                if not fl: fl = [frames[-1]]
                fl = (fl + [fl[-1]] * n)[:n]
            elif kind == "rain":
                seq = []
                for r in pic_runs(RAIN): seq += flip_frames(r, fast=True, hold=20)
                fl = [("png", x) for x in (seq + [seq[-1]] * n)[:n]]
            elif kind == "mounds":
                fl = [("png", UNUSED[768])] * n
            frames += fl
            newt.append((t_new, "moment", kind))
            t_new += n / FPS
        elif s[0] == "outro":
            n = int(s[1] * FPS)
            fl = [("png", LAST_FRAME)] * 60 + [("png", END_CARD)] * (n - 60)
            frames += fl
            newt.append((t_new, "outro", ""))
            t_new += n / FPS
    plan = {"segs": segs, "edl_audio": edl_audio, "frames_from": VIS0, "frames": frames, "end": t_new,
            "moments": newt}
    json.dump(plan, open("edit_plan.json", "w"))
    old_len = 872.0
    print(f"new length {t_new:.1f} s ({t_new/60:.1f} min) vs voice end {old_len:.0f} s; {len(segs)} segments")
    for s in segs:
        if s[0] != "keep": print("  ", s)
    cut = sum(1 for s in segs if s[0] == "keep")
    print("keep pieces:", cut, " frames:", len(frames), "expected", int((t_new - VIS0) * FPS))


# ------------------------------------------------------------------------------------------ audio
STUDIO = ("highpass=f=70,afftdn=nr=8:nf=-45,equalizer=f=250:t=q:w=1:g=-2,"
          "equalizer=f=4200:t=q:w=1.2:g=2,acompressor=threshold=-24dB:ratio=2.2:attack=12:release=160:makeup=1")


def load_seg(path, a, b, af=None):
    cmd = [FF, "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", path, "-ac", "1", "-ar", str(SR)]
    if af: cmd += ["-af", af]
    raw = subprocess.run(cmd + ["-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def speech_level(x):
    h = SR // 50
    e = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same"))
    act = e > 10 ** (-38 / 20)
    return np.sqrt((x[act] ** 2).mean()) if act.any() else 1e-4


def audio():
    sys.path.insert(0, ".")
    import vo_words as V, opening_mix as O
    p = json.load(open("edit_plan.json"))
    end = p["end"]
    # 1) studio voice, in OLD time: each clip cleaned (no pitch/timbre change), levelled to the same speech loudness
    old = np.zeros(int(900 * SR), np.float32)
    for src, start, a, b in V.CLIPS:
        x = load_seg(V.SRC[src], max(0, a - 0.3), b + 0.3, STUDIO)        # pad so filters settle
        cut = int(round((a - max(0, a - 0.3)) * SR))
        x = x[cut:cut + int(round((b - a) * SR))]
        x *= 10 ** (-19 / 20) / speech_level(x)                             # same speech level everywhere
        f = int(0.008 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        i = int(round(start * SR)); old[i:i + len(x)] += x[:len(old) - i]
    # 2) cut to NEW time (8 ms fades at every cut)
    voice = np.zeros(int((end + 1) * SR), np.float32)
    for t_new, a, b in p["edl_audio"]:
        x = old[int(round(a * SR)):int(round(b * SR))].copy()
        f = int(0.008 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
        i = int(round(t_new * SR)); voice[i:i + len(x)] += x[:len(voice) - i]
    # soft peak limit for the voice
    voice = np.tanh(voice * 1.25) / 1.25
    # 3) location sound of the opening (night streets, ring light), unchanged times (< 74 s)
    amb = np.zeros_like(voice)
    for src, start, a, b, g in O.CLIPS:
        if src in ("rgv", "script", "intro", "rec1912"): continue
        x = load_seg(O.SRC[src], a, b) * g
        i = int(round(start * SR)); amb[i:i + len(x)] += x[:len(amb) - i]
    # 4) music: the owner's High Noon edit + loop, continued to the end
    music = np.zeros_like(voice)
    for s, a, b in O.MUSIC:
        if s >= end: break
        x = load_seg(O.SRC["music"], a, b)
        i = int(round(s * SR)); music[i:i + len(x)] += x[:len(music) - i]
    # duck under the voice: -8 dB while speaking (held across short breaths), back up in the music moments
    h = SR // 100
    env = np.sqrt(np.convolve(voice ** 2, np.ones(h) / h, "same")[::h]) > 10 ** (-40 / 20)
    w = 70                                          # hold 0.7 s across breaths
    env = np.convolve(env.astype(np.float32), np.ones(w), "same") > 0
    g = np.empty(len(env), np.float32); cur = 0.0
    for k, on in enumerate(env):                    # attack 80 ms, release 450 ms
        cur += (float(on) - cur) * (0.12 if on else 0.022); g[k] = cur
    g = np.repeat(g, h)[:len(music)]
    music *= 0.35 * (1 - 0.6 * g)
    fo = int(4 * SR); e = int(end * SR)
    music[e - fo:e] *= np.linspace(1, 0, fo); music[e:] = 0
    # 5) one effect only: the TV switching on (5.533 s) - thump + static, synthesized (copyright-free)
    sfx = np.zeros_like(voice)
    t = np.arange(int(0.35 * SR)) / SR
    rng = np.random.default_rng(7)
    thump = np.sin(2 * np.pi * 55 * t) * np.exp(-t / 0.07) * 0.5
    stat = rng.standard_normal(len(t)) * np.exp(-t / 0.09) * 0.12
    stat = np.convolve(stat, [1, -0.9], "same")      # brighter static
    i = int(5.533 * SR); sfx[i:i + len(t)] += (thump + stat).astype(np.float32) * 0.5
    write_wav("voice_studio_new.wav", voice); write_wav("music_new.wav", music); write_wav("sfx_new.wav", sfx)
    mix = voice + amb + music + sfx
    pk = np.abs(mix).max()
    mix = np.tanh(mix * 1.1) / 1.1 if pk > 0.95 else mix
    write_wav("mix_full_v1.wav", np.stack([mix, mix], 1))
    print("audio written; peak", round(float(pk), 3), "length", round(len(mix) / SR, 1))


# ------------------------------------------------------------------------------------------ captions
FIX = [  # whisper mishearings -> what the owner says (token sequences, punctuation ignored when matching)
    (["kiku", "chiyo"], ["Kikuchiyo"]), (["kikuchi"], ["Kikuchiyo"]), (["kikuchiya"], ["Kikuchiyo"]),
    (["kurusawa"], ["Kurosawa"]), (["gurusawa's"], ["Kurosawa's"]), (["re's"], ["Ray's"]),
    (["7th"], ["Seven"]), (["summer", "i"], ["Samurai,", "I"]), (["summarize"], ["samurai"]),
    (["summer", "eyes"], ["samurai"]), (["samurai's"], ["samurai"]),
    (["ka", "ka", "ka", "ka", "and", "the", "film"], []), (["kar", "shana"], ["Karshana"]),
    (["maya", "bazaar"], ["Mayabazar"]), (["five", "scenes"], ["fight", "scenes"]),
    (["your", "really", "moved", "points"], ["you're", "really", "moved."]),
]


def norm(s):
    return re.sub(r"[^\w']", "", s.lower())


def fix_words(ws):
    out, i = [], 0
    while i < len(ws):
        for pat, rep in FIX:
            if [norm(w["w"]) for w in ws[i:i + len(pat)]] == pat:
                tail = re.sub(r"[\w']+$", "", ws[i + len(pat) - 1]["w"]) if rep else ""
                punct = ws[i + len(pat) - 1]["w"][len(ws[i + len(pat) - 1]["w"].rstrip(",.?!")):]
                for k, r in enumerate(rep):
                    w = dict(ws[i + min(k, len(pat) - 1)]); w["w"] = r
                    if k == len(rep) - 1 and punct and not r[-1] in ",.?!": w["w"] += punct
                    if k == len(rep) - 1: w["t1"] = ws[i + len(pat) - 1]["t1"]
                    out.append(w)
                i += len(pat); break
        else:
            out.append(ws[i]); i += 1
    return out


def fmt(t):
    ms = int(round(t * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"


def captions():
    sys.path.insert(0, ".")
    from tv_open_preview import parse_srt
    p = json.load(open("edit_plan.json"))
    words = json.load(open("vo_words.json", encoding="utf-8"))
    words = fix_words([w for w in words if w["clip"] >= 10])
    mapped = []
    for w in words:
        for t_new, a, b in p["edl_audio"]:
            if a - 0.05 <= w["t0"] < b:
                mapped.append({"t0": t_new + w["t0"] - a, "t1": t_new + min(w["t1"], b) - a, "w": w["w"]}); break
    cues = [c for c in parse_srt("captions_opening_v1.srt") if c[0] < KEEP_UNTIL]
    cur = []
    def flush():
        if cur:
            cues.append((cur[0]["t0"], min(cur[-1]["t1"] + 0.15, cur[0]["t0"] + 0.45 * len(cur) + 0.9),
                         " ".join(x["w"] for x in cur)))
    for w in mapped:
        txt = " ".join(x["w"] for x in cur + [w])
        brk = cur and (w["t0"] - cur[-1]["t1"] > 0.35 or len(txt) > 40 or
                       (cur[-1]["w"][-1] in ".?!," and len(" ".join(x["w"] for x in cur)) >= 16))
        if brk: flush(); cur = []
        cur.append(w)
    flush()
    cues.sort()
    with open("captions_full_v1.srt", "w", encoding="utf-8") as f:
        for k, (a, b, t) in enumerate(cues):
            b = min(b, cues[k + 1][0] - 0.02) if k + 1 < len(cues) else b
            b = max(b, a + 0.6)
            f.write(f"{k+1}\n{fmt(a)} --> {fmt(b)}\n{t}\n\n")
    print(len(cues), "cues")


# ------------------------------------------------------------------------------------------ render
def fit_pic(path, cache):
    import cv2
    if path not in cache:
        im = cv2.imread(os.path.join(PICS, path))
        if im is None: im = np.zeros((1080, 1920, 3), np.uint8)
        h, w = im.shape[:2]; s = min(1920 / w, 1080 / h)
        r = cv2.resize(im, (int(round(w * s)), int(round(h * s))), interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
        out = np.zeros((1080, 1920, 3), np.uint8)
        y, x = (1080 - r.shape[0]) // 2, (1920 - r.shape[1]) // 2
        out[y:y + r.shape[0], x:x + r.shape[1]] = r
        if len(cache) > 60: cache.pop(next(iter(cache)))
        cache[path] = out
    return cache[path]


def render():
    sys.path.insert(0, ".")
    from tv_open_preview import Reader, Captions, W, H
    out = sys.argv[2] if len(sys.argv) > 2 else "seven_samurai_full_v1.mp4"
    p = json.load(open("edit_plan.json"))
    end = p["end"]
    caps = Captions("captions_full_v1.srt")
    opening = Reader("seven_samurai_opening_v5.mp4", 0)
    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", "mix_full_v1.wav", "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                            "-af", "volume=3dB,alimiter=limit=0.89:level=false", "-c:a", "aac", "-b:a", "192k",
                            "-shortest", out], stdin=subprocess.PIPE)
    cache, ring, ring_t = {}, None, None
    n0 = int(round(VIS0 * FPS))
    for fi in range(n0):
        enc.stdin.write(opening.next().tobytes())
    for k, it in enumerate(p["frames"]):
        t = VIS0 + k / FPS
        if it[0] == "png":
            frame = fit_pic(it[1], cache).copy()
        else:
            if ring is None or abs(it[1] - ring_t) > 0.05:
                ring = Reader(RING, it[1])
            frame = ring.next().copy(); ring_t = it[1] + 1 / FPS
        frame = caps.draw(np.ascontiguousarray(frame), t)
        enc.stdin.write(frame.tobytes())
        if k % 3000 == 0: print("frame", k, "/", len(p["frames"]), flush=True)
    enc.stdin.close(); enc.wait()
    print("wrote", out)


# ------------------------------------------------------------------------------------------ Premiere XML
def xml():
    from urllib.parse import quote
    from xml.sax.saxutils import escape
    p = json.load(open("edit_plan.json"))
    W_ = os.path.abspath(".")
    end_f = int(round(p["end"] * FPS))
    files, out = {}, []

    def url(path):
        return "file://localhost/" + quote(path.replace("\\", "/"), safe="/").replace("%3A", "%3a") \
            if ":" not in path[:2] else "file://localhost/" + path[0] + "%3a" + quote(path[2:].replace("\\", "/"))

    def fileref(path, kind, dur, w=1920, h=1080, ch=2):
        if path in files: return f'<file id="{files[path]}"/>'
        fid = f"file-{len(files) + 1}"; files[path] = fid
        if kind == "still":
            med = f"<video><samplecharacteristics><width>{w}</width><height>{h}</height></samplecharacteristics></video>"
        elif kind == "video":
            med = (f"<video><samplecharacteristics><width>{w}</width><height>{h}</height></samplecharacteristics></video>"
                   f"<audio><channelcount>2</channelcount></audio>")
        else:
            med = (f"<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate>"
                   f"</samplecharacteristics><channelcount>{ch}</channelcount></audio>")
        return (f'<file id="{fid}"><name>{escape(os.path.basename(path))}</name><pathurl>{url(path)}</pathurl>'
                f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><duration>{dur}</duration>"
                f"<media>{med}</media></file>")

    cid = [0]
    def clip(path, kind, start, end_, in_, dur_file, name=None, w=1920, h=1080, ch=2, enabled=True):
        cid[0] += 1
        return (f'<clipitem id="clip-{cid[0]}"><name>{escape(name or os.path.basename(path))}</name>'
                f"<enabled>{'TRUE' if enabled else 'FALSE'}</enabled><duration>{dur_file}</duration>"
                f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><start>{start}</start><end>{end_}</end>"
                f"<in>{in_}</in><out>{in_ + end_ - start}</out>{fileref(path, kind, dur_file, w, h, ch)}"
                + ("<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>" if kind == "audio" else "")
                + "</clipitem>")

    # V1: opening (TV open render, 0-37.767) + pictures / ring light, one clip per run
    v1 = [clip(os.path.join(W_, "seven_samurai_opening_v5.mp4"), "video", 0, int(round(VIS0 * FPS)), 0,
               int(round(VIS0 * FPS)) + 30, "OPENING (TV open render)")]
    f0 = int(round(VIS0 * FPS)); fr = p["frames"]; i = 0
    while i < len(fr):
        j = i
        if fr[i][0] == "png":
            while j < len(fr) and fr[j] == fr[i]: j += 1
            v1.append(clip(os.path.join(PICS, fr[i][1]), "still", f0 + i, f0 + j, 0, 108000, w=1440, h=1080))
        else:
            while j < len(fr) and fr[j][0] == "ring" and (j == i or abs(fr[j][1] - fr[j - 1][1] - 1 / FPS) < 0.02): j += 1
            v1.append(clip(RING, "video", f0 + i, f0 + j, int(round(fr[i][1] * FPS)), 20000))
        i = j
    # A1 studio voice, one clip per kept piece; A2 music (ducked); A3 TV sound; A4 full mix (reference, off)
    vo = os.path.join(W_, "voice_studio_new.wav")
    a1 = [clip(vo, "audio", int(round(t * FPS)), int(round(t * FPS)) + int(round((b - a) * FPS)),
               int(round(t * FPS)), end_f + 30, f"VO {a:.1f}-{b:.1f}", ch=1) for t, a, b in p["edl_audio"]]
    a1 = [c for c in a1 if "<start>" in c]
    a2 = [clip(os.path.join(W_, "music_new.wav"), "audio", 0, end_f, 0, end_f + 30, "MUSIC High Noon (ducked)", ch=1)]
    a3 = [clip(os.path.join(W_, "sfx_new.wav"), "audio", 0, end_f, 0, end_f + 30, "SFX TV on", ch=1)]
    a4 = [clip(os.path.join(W_, "mix_full_v1.wav"), "audio", 0, end_f, 0, end_f + 30, "FULL MIX (reference)",
               enabled=False)]
    tr = lambda cs: "<track>" + "".join(cs) + "</track>"
    seq = (f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="seq-1">'
           f"<name>Seven Samurai FULL v1 (Claude)</name><duration>{end_f}</duration>"
           f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><media><video><format><samplecharacteristics>"
           f"<rate><timebase>{FPS}</timebase><ntsc>FALSE</ntsc></rate><width>1920</width><height>1080</height>"
           f"<pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>{tr(v1)}</video>"
           f"<audio>{tr(a1)}{tr(a2)}{tr(a3)}{tr(a4)}</audio></media></sequence></xmeml>")
    open("seven_samurai_full_v1.xml", "w", encoding="utf-8").write(seq)
    print("xml:", len(v1), "video clips,", len(a1), "voice clips")


if __name__ == "__main__":
    globals()[sys.argv[1]]()

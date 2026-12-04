#!/usr/bin/env python3
"""Part 1b SCORE: the music SCORES THE EMOTION of each beat (owner rule 2026-12-03), quiet, never over the words.

  python3 p1b_score.py --voice vo1b.wav --out-dir stems_1b/      -> music.wav, sfx.wav, mix_preview.wav

All synthesized (tools/sound_kit.py) = copyright-free. Voice untouched, its timing final.
Continuity: Part 1a ended in silence after "0." -> 1b re-enters with a scratch into the same desi lo-fi
(D "Bhairav" colour, 100 BPM). Under speech = texture only (drone, pulse, tabla, bass); MELODY ONLY IN THE GAPS
(K.speech_gaps); the speech band of the music is carved while the voice talks (K.carve).
  beat / feeling        music                                                  one sound ON the hit word
  0.00 turn             scratch back in as the scene shrinks into the gag box  (whoosh under the shrink)
  0.83 31% IRONIC       bouncy groove, wrong-note plucks (Eb) in the gaps       stab on "majority"; STOP on "own"
  8.59 (owner's pause)  silence
 10.42 ECI/ADR/1949     DETECTIVE: tick pulse, walking pizz bass, tanpura,      swish on "numbers", page riffle
       CURIOUS          brushed tabla, sitar phrases in the gaps                on "56-page", dust poof on "1949"
 24.34 REVEAL           groove gone, low drone + soft heartbeat; SILENT pause;  sub boom + stamp on "accident"
 29.19 designed WEIGHT  half-time: low tanpura, long sub, sparse minor sitar    soft stamp on "designed"
 33.72 WHO? MYSTERY     lone sitar note with meend + echo, faint tick           -
 37.36 FIX  HOPE        warm major pad (D add9), plucks rise, groove returns    sparkle on "fix"
 43.14 shelf DEFLATE    the hope groove tape-stops ON "shelf"                   thunk on "shelf"
 44.95 CHAPTER CARD     silence + one small racecourse bell as the card lands
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_1b"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = sf.info(VOICE).duration; N = int(DUR * SR)
music = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)
vx, vsr = sf.read(VOICE); vx = vx.mean(1) if vx.ndim > 1 else vx
if vsr != SR: vx = ss.resample_poly(vx, SR, vsr)
MASK = K.speech_mask(vx.astype(np.float32), N); GAPS = K.speech_gaps(MASK, 0.3)
print("voice gaps:", " ".join(f"{a:.2f}-{b:.2f}" for a, b in GAPS))

def add(bus, x, t, pan=0.0, gain=1.0):
    x = np.asarray(x, np.float32); x = K.stereo(x, pan) if x.ndim == 1 else x
    s = int(t * SR); e = min(N, s + len(x))
    if 0 <= s < N: bus[s:e] += x[:e - s] * gain
def S(t): return int(t * SR)
def cut(bus, t, fade=0.02):
    s = S(t); f = int(fade * SR); bus[s:s + f] *= np.linspace(1, 0, f)[:, None][:len(bus[s:s + f])]; bus[s + f:] = 0
def window(bus, a, b, fi=0.03, fo=0.03):
    """keep bus only between a and b (with short fades)"""
    g = np.zeros(N, np.float32); sa, sb = S(a), S(b); g[sa:sb] = 1
    fi_, fo_ = int(fi * SR), int(fo * SR); g[sa:sa + fi_] = np.linspace(0, 1, fi_)[:len(g[sa:sa + fi_])]
    if sb - fo_ > 0: g[sb - fo_:sb] = np.linspace(1, 0, fo_)[:len(g[sb - fo_:sb])]
    return bus * g[:, None]

BPM = 100; STEP = 60 / BPM / 4
def swing(st): return st * STEP + (0.18 * STEP if st % 2 else 0)
KEHERWA = {0: "dha", 2: "ge", 4: "na", 6: "tin", 8: "na", 10: "ka", 12: "dhin", 14: "na"}
MOTIF = [(0, "D5"), (3, "A4"), (6, "F#4"), (8, "G4"), (10, "A4"), (14, "Eb5"), (16, "D5"), (19, "C#5"), (22, "Bb4"), (24, "A4"), (27, "F#4"), (28, "G4")]
MEEND = {14: "D5", 19: "D5", 27: "G4"}
def melody(bus, t0, t1, notes=MOTIF, inst="sitar", gain=0.75, bars_every=32):
    """melodic notes ONLY where the owner is not talking"""
    b = 0
    while True:
        base = t0 + b * bars_every * STEP
        if base >= t1: return
        for st, n in notes:
            t = base + swing(st)
            if t >= t1: break
            if not K.in_gap(t, 0.5, GAPS): continue
            x = K.sitar(n, 1.0, gain, MEEND.get(st)) if inst == "sitar" else K.pluck(n, 0.35, gain * 0.5, 0.9)
            add(bus, x, t, -0.25 + 0.25 * (st % 3))
        b += 1

def groove(bus, t0, t1, kick=True, snare=True, hats=True, tabla=True, bass=True, kick_g=0.7, tabla_g=0.38):
    bars = int((t1 - t0) / (32 * STEP)) + 2
    for b in range(bars):
        for st in range(32):
            t = t0 + b * 32 * STEP + swing(st)
            if t >= t1: break
            if kick and st % 16 in (0, 7, 10): add(bus, K.kick(kick_g), t)
            if snare and st % 16 in (4, 12): add(bus, K.clap(0.25), t, 0.05)
            if hats and st % 4 == 2: add(bus, K.hat(0.09), t, 0.35)
            if tabla and st % 16 in KEHERWA: add(bus, K.tabla(KEHERWA[st % 16], "D4", tabla_g), t, -0.2)
        for st, n in ((0, "D2"), (7, "D2"), (10, "A1"), (16, "D2"), (23, "F#2"), (26, "G2")):
            t = t0 + b * 32 * STEP + swing(st)
            if bass and t < t1: add(bus, K.sub808(n, 0.45, 0.42), t)

# ---- 0.00 turn: scratch back in (Part 1a ended silent) ----
add(sfx, K.whoosh(0.55, 0.16, 250, 2200), 0.28, -0.3)                  # the scene shrinks into the box
src = np.concatenate([K.stab(["D4", "F#4", "A4"], 1.0), K.stab(["A3", "D4", "F#4"], 1.0)])
add(sfx, K.scratch(src, 0.32, 0.9), 0.48)

# ---- 0.83 IRONIC: bouncy groove, wrong-note plucks in the gaps ----
b = np.zeros((N, 2), np.float32)
groove(b, 0.80, 8.55)
PLAY = [(0, "D5"), (2, "Eb5"), (4, "D5"), (6, "A4"), (8, "F#4"), (9, "G4"), (12, "Eb5"), (14, "D5")]   # the "wrong" Eb, staccato
melody(b, 0.80, 8.55, PLAY, inst="pluck", gain=0.9, bars_every=16)
cut(b, 8.55); music += b
add(sfx, K.paper_tick(0.5), 0.95)                                       # the owner's photo lands on the pile
add(sfx, K.stab(["D4", "F#4", "A4", "D5"], 0.9), 7.48)                  # "majority"

# ---- 10.42 CURIOUS / DETECTIVE ----
c = np.zeros((N, 2), np.float32)
for k, t in enumerate(np.arange(10.42, 23.6, 2 * STEP)): add(c, K.tick(0.16, k % 2 == 0), t, 0.25)       # detective pulse
for k, t in enumerate(np.arange(10.42, 23.6, 4 * STEP)):                                                     # walking pizz bass
    add(c, K.pluck(["D2", "F#2", "A2", "C#3", "D3", "A2", "F#2", "Eb2"][k % 8], 0.4, 0.5, 0.2), t)
add(c, K.tanpura(("A2", "D3", "D3", "D2"), 13.2, 0.22), 10.42)
groove(c, 10.42, 23.6, kick=False, snare=False, hats=False, bass=False, tabla_g=0.22)                        # brushed tabla
melody(c, 10.42, 24.0, MOTIF, gain=0.7)
c = window(c, 10.40, 24.0, 0.05, 0.6); music += c * 2.2
add(sfx, K.swish(0.30), 12.95, 0.5)                                      # "numbers": the numbers fly past
for j in range(9): add(sfx, K.paper_tick(0.22), 14.0 + j * 0.055, -0.3 + 0.07 * j)   # "56-page": the riffle
add(sfx, K.thud(0.45), 20.75)                                           # the old volume thumps down (under "and the")
add(sfx, K.poof(0.6), 22.46)                                            # "1949": dust

# ---- 24.34 REVEAL ----
d = np.zeros((N, 2), np.float32)
add(d, K.tanpura(("D2", "A1", "D2", "D2"), 1.6, 0.35), 24.2)
for t in (24.34, 24.95): add(d, K.sub808("D1", 0.35, 0.5), t); add(d, K.sub808("D1", 0.25, 0.3), t + 0.22)   # soft heartbeat
d = window(d, 24.2, 25.62, 0.05, 0.2); music += d                      # the owner's pause 25.66-26.28 stays SILENT
add(sfx, K.boom(1.6, 0.8), 27.32); add(sfx, K.thud(0.6), 27.34)         # "accident" + the stamp

# ---- 29.19 WEIGHT ----
e = np.zeros((N, 2), np.float32)
add(e, K.tanpura(("A1", "D2", "D2", "D1"), 4.6, 0.4), 29.19)
add(e, K.sub808("D1", 2.5, 0.35), 29.19)
for t, n in ((32.25, "D5"), (32.75, "C5"), (33.15, "Bb4")): add(e, K.sitar(n, 1.2, 0.6, "Eb5" if n == "D5" else None), t, -0.2)   # sinks, in the gap
e = window(e, 29.15, 33.6, 0.1, 0.5); music += e * 2.0
add(sfx, K.thud(0.35), 31.14)                                           # "designed": WORKING AS DESIGNED stamp

# ---- 33.72 MYSTERY ----
f = np.zeros((N, 2), np.float32)
add(f, K.reverb(K.sitar("A4", 1.6, 0.8, "G4"), 0.6, 0.45), 33.45)
for k, t in enumerate(np.arange(33.72, 36.2, 4 * STEP)): add(f, K.tick(0.12, k % 2 == 0), t, 0.3)
add(f, K.reverb(K.sitar("Eb5", 1.6, 0.75, "D5"), 0.6, 0.45), 36.25)     # the question hangs, in the gap
f = window(f, 33.4, 37.3, 0.02, 0.3); music += f

# ---- 37.36 HOPE ----
g = np.zeros((N, 2), np.float32)
add(g, K.pad(["D3", "F#3", "A3", "E4"], 7.2, 0.22), 37.3)
add(g, K.tanpura(("A2", "D3", "D3", "D2"), 7.0, 0.2), 37.3)
groove(g, 39.2, 44.55, snare=False, kick_g=0.5, tabla_g=0.3)
UP = [(0, "D5"), (2, "F#5"), (4, "A5"), (6, "E5"), (8, "F#5"), (10, "A5"), (12, "B5"), (14, "D6")]
melody(g, 37.3, 44.5, UP, inst="pluck", gain=0.8, bars_every=16)
seg = g[S(44.40):S(44.40) + int(0.55 * SR)].mean(1)
cut(g, 44.40); music += g; add(music, K.tape_stop(seg, 0.5), 44.40)    # the hope tape-stops into "shelf"
for k, n in enumerate(["A5", "D6", "F#6"]): add(sfx, K.pluck(n, 0.5, 0.25, 1.0), 41.18 + k * 0.07, 0.3 * k)   # "fix": sparkle
add(sfx, K.thud(0.7), 44.54)                                            # "shelf"

# ---- 44.95 the chapter card ----
add(sfx, K.swish(0.25), 44.92, 0.2); add(sfx, K.bell(0.5), 45.02, 0.1)

# ---- bus FX, silences, levels ----
music = (K.hall(K.lofi(music, 0.0, 16000, 0.004), 1.6, 0.14) if os.environ.get("MODERN") else K.lofi(music)).astype(np.float32)   # MODERN (remaster 2026-12-04): no tape wobble, open top, short hall
for a_, b_ in ((8.57, 10.40), (25.64, 26.30), (27.9, 29.15), (44.92, DUR)):   # silence stays silent (after the tape bus)
    music[S(a_):S(b_)] = 0
music = K.carve(music, MASK)                                            # out of the voice's band while it talks
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 15 - rms_db(music, 0.9, 8.5)) / 20)
loud = max(rms_db(sfx, 27.32, 27.9), rms_db(sfx, 7.48, 8.0))
sfx *= 10 ** ((v_db - 6 - loud) / 20)
print(f"voice {v_db:.1f} dBFS -> music bed {v_db - 15:.1f}, loudest SFX {v_db - 6:.1f}")
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
mp, sp = w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VOICE, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]aresample=48000,asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", mp, sp, "| preview ->", mix)

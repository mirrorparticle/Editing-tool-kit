#!/usr/bin/env python3
"""Part 2a SCORE: MELLOW + MODERN groove with DJ vinyl scratches (owner, 2026-12-03: "mellow the groove a bit.
use those scratch disc music. make it modern from the next section"). Emotion + the theme build stay.

  python3 p2a_score.py --voice vo2a.wav --out-dir stems_2a/ --trim-head 0.366667 --end 92.0

Bed = K.lofi_beat (86 BPM, lazy swing, soft kick + rim, round bass, Rhodes Dmaj9-Bm9-Gmaj9-A13; minor turn for
"against"); the theme (D F# A E F# A B D) only in the owner's gaps; scratches ONLY in gaps / on the card.
  beat / feeling                 music                                                   one sound ON the hit word
  0.72 OFTEN  curious            Rhodes alone + the theme's first notes                  -
  6.25 CARD   (pause)            a DJ scratch into the card + one Rhodes chord           (scratch, bell on landing)
  7.78 331    investigative      the beat comes in (bass, rim, kick); scratch fills      thud on "331", stamp on "61%"
 31.76 2024   steady             + hats                                                  soft bell on "half"
 39.82 PARTY  building           fuller beat                                             paper tick per number, stamp
 55.04 AGAINST unfair            the chords turn MINOR, thinner                          low thud on "against"
 66.80 WORSE  suspense           drums out, a clock ticks; a rewind scratch in the gap   -
 76.24 ALL    build              beat back, rising energy, a riser into "4"              sparkle on "4"
 89.07        (pause)            the needle is ripped off: silence
 90.52 FOUR   punchline          one sub boom + a low chord rings out alone              boom on "Four"
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_2a"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = sf.info(VOICE).duration; N = int(DUR * SR)
music = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)
vx, vsr = sf.read(VOICE); vx = vx.mean(1) if vx.ndim > 1 else vx
if vsr != SR: vx = ss.resample_poly(vx, SR, vsr)
MASK = K.speech_mask(vx.astype(np.float32), N); GAPS = K.speech_gaps(MASK, 0.3)

def add(bus, x, t, pan=0.0, gain=1.0):
    x = np.asarray(x, np.float32); x = K.stereo(x, pan) if x.ndim == 1 else x
    s = int(t * SR); e = min(N, s + len(x))
    if 0 <= s < N: bus[s:e] += x[:e - s] * gain
def S(t): return int(t * SR)
def window(bus, a, b, fi=0.03, fo=0.03):
    g = np.zeros(N, np.float32); sa, sb = S(a), min(N, S(b)); g[sa:sb] = 1
    fi_, fo_ = int(fi * SR), int(fo * SR); g[sa:sa + fi_] = np.linspace(0, 1, fi_)[:len(g[sa:sa + fi_])]
    if sb - fo_ > 0: g[sb - fo_:sb] = np.linspace(1, 0, fo_)[:len(g[sb - fo_:sb])]
    return bus * g[:, None]
def beat(bus, t0, t1, **kw): K.lofi_beat(t0, t1, lambda x, t, pan=0.0: add(bus, x, t, pan), **kw)

STEP = 60 / 86 / 4
def swing(st): return st * STEP + (0.22 * STEP if st % 2 else 0)
THEME = [(0, "D5"), (2, "F#5"), (4, "A5"), (6, "E5"), (8, "F#5"), (10, "A5"), (12, "B5"), (14, "D6")]
def melody(bus, t0, t1, notes=THEME, gain=0.7, up=0, inst="pluck", pan=0.0):
    b = 0
    while t0 + b * 16 * STEP < t1:
        for st, n in notes:
            t = t0 + b * 16 * STEP + swing(st)
            if t >= t1 or not K.in_gap(t, 0.4, GAPS): continue
            n = n[:-1] + str(int(n[-1]) + up)
            add(bus, K.pluck(n, 0.5, gain * 0.5, 0.7) if inst == "pluck" else K.rhodes((n,), 0.6, gain * 0.6), t, pan - 0.2 + 0.2 * (st % 3))
        b += 1
SCR_SRC = np.concatenate([K.rhodes(("D4", "F#4", "A4", "C#5"), 0.5, 0.8), K.rhodes(("B3", "D4", "F#4", "A4"), 0.5, 0.8)])
def scratch_fill(bus, t, d=0.3, g=0.5):                   # a DJ scratch, ONLY where the owner is not talking
    if K.in_gap(t, d, GAPS): add(bus, K.scratch(SCR_SRC, d, g), t, 0.15)

# ---- 0.72 OFTEN: Rhodes alone, curious ----
a = np.zeros((N, 2), np.float32)
beat(a, 0.72, 6.25, energy=0.2, drums=False, bass=False)
melody(a, 0.72, 6.25, THEME[:4], gain=0.6, inst="rhodes")
music += window(a, 0.7, 6.25, 0.4, 0.05)
# ---- 6.25 CARD: the scratch + one chord (in the owner's pause, it IS the card's sound) ----
add(sfx, K.scratch(SCR_SRC, 0.34, 0.8), 6.28, 0.1)
add(music, K.rhodes(("D3", "A3", "D4", "F#4", "A4", "E5"), 1.6, 0.32), 6.58)
add(sfx, K.bell(0.3, 1568), 6.56, 0.2)

# ---- 7.78 331 / 2014: the beat comes in ----
b = np.zeros((N, 2), np.float32)
beat(b, 7.78, 31.76, energy=0.55)
melody(b, 7.78, 31.76, THEME, gain=0.7)
for t in (13.80, 26.05): scratch_fill(b, t, 0.28, 0.45)
music += window(b, 7.78, 31.76, 0.1, 0.1)
add(sfx, K.thud(0.4), 15.06)                                              # "331": the seats turn red
add(sfx, K.thud(0.6), 28.22); add(sfx, K.stab(["D4", "F#4", "A4"], 0.35), 28.22)   # "61%": the stamp

# ---- 31.76 2024 / 39.82 EVERY PARTY ----
c = np.zeros((N, 2), np.float32)
beat(c, 31.76, 39.82, energy=0.7)
beat(c, 39.82, 55.04, energy=0.85)
melody(c, 31.76, 55.04, THEME, gain=0.7)
for t in (30.40, 54.25): scratch_fill(c, t, 0.3, 0.45)
music += window(c, 31.76, 55.04, 0.05, 0.1)
add(sfx, K.bell(0.25, 1760), 38.44, 0.2)                                  # "half"
for t in (43.30, 45.70, 49.20): add(sfx, K.paper_tick(0.45), t, 0.2)       # 58 / 86 / 31 land
add(sfx, K.thud(0.5), 52.60)                                              # IT'S EVERY PARTY stamp

# ---- 55.04 AGAINST: minor, thinner ----
d = np.zeros((N, 2), np.float32)
beat(d, 55.04, 66.8, energy=0.5, chords=K.LOFI_MINOR)
melody(d, 55.04, 66.8, [(0, "B4"), (4, "D5"), (8, "F#5"), (12, "E5")], gain=0.6, inst="rhodes")
music += window(d, 55.04, 66.8, 0.1, 0.2) * 0.75
add(sfx, K.thud(0.4), 60.50)                                              # "against"

# ---- 66.80 EVEN WORSE: drums out, a clock; rewind scratch in the gap; the beat creeps back ----
e = np.zeros((N, 2), np.float32)
beat(e, 66.8, 70.0, energy=0.2, drums=False, chords=K.LOFI_MINOR)
for k, t in enumerate(np.arange(66.8, 70.0, 2 * STEP)): add(e, K.tick(0.14, k % 2 == 0), t, 0.25)
beat(e, 70.76, 76.24, energy=0.4, chords=K.LOFI_MINOR)
music += window(e, 66.8, 76.24, 0.1, 0.1)
add(sfx, K.scratch(SCR_SRC[::-1].copy(), 0.5, 0.6), 70.0, -0.1)           # the rewind, in the owner's pause

# ---- 76.24 ALL -> 4: the build ----
f = np.zeros((N, 2), np.float32)
beat(f, 76.24, 82.0, energy=0.7)
beat(f, 82.0, 89.07, energy=0.95)
melody(f, 76.24, 89.07, THEME, gain=0.75, up=1, pan=0.2)
add(f, K.pad(["D3", "F#3", "A3", "E4"], 12.8, 0.18), 76.24)
add(f, K.riser(2.6, 0.18), 79.42)
seg = None
music += window(f, 76.24, 89.07, 0.2, 0.02)
for k, n in enumerate(["A5", "D6", "F#6"]): add(sfx, K.pluck(n, 0.5, 0.25, 1.0), 82.02 + k * 0.07, 0.3 * k)   # "4": sparkle
add(sfx, K.needle_rip(SCR_SRC, 0.38, 0.5), 89.10, 0.1)                    # the needle is ripped off -> silence

# ---- bus FX, silences, levels ----
music = K.lofi(music).astype(np.float32)
music[S(89.08):] = 0
music = K.carve(music, MASK)
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 17 - rms_db(music, 7.8, 31.7)) / 20)             # mellow: a touch lower than Part 1c
peak = rms_db(music, 82.0, 89.0)
if peak > v_db - 14: music *= 10 ** ((v_db - 14 - peak) / 20)
# "Four.": one boom + a low chord that rings alone
ch = K.reverb(K.rhodes(("D2", "A2", "D3", "F#3", "E4"), 2.2, 0.5), 0.7, 0.4)
add(music, ch * 10 ** ((v_db - 16 - 20 * np.log10(np.sqrt((ch[:SR] ** 2).mean()) + 1e-9)) / 20), 90.52)
add(sfx, K.boom(1.4, 0.7), 90.52)
loud = max(rms_db(sfx, 28.22, 28.7), rms_db(sfx, 90.52, 91.0))
sfx *= 10 ** ((v_db - 6 - loud) / 20)
for nm, (a_, b_) in dict(often=(0.8, 6.2), d2014=(7.8, 31.7), party=(39.9, 55.0), against=(55.1, 66.7), worse=(66.9, 76.2), build=(82.0, 89.0)).items():
    print(f"  music {nm:8s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
HEAD, END = float(arg("trim-head", 0)), float(arg("end", DUR))           # owner rule: only head/tail silence trimmed
music, sfx, vo = music[S(HEAD):S(END)], sfx[S(HEAD):S(END)], vx[S(HEAD):S(END)]
f_ = int(0.25 * SR); fade = np.linspace(1, 0, f_)
for x in (music, sfx): x[-f_:] *= fade[:, None]
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("Voice_over_part_2a (head+tail trimmed).wav", vo), w("music.wav", music), w("sfx.wav", sfx)
print(f"trim: head {HEAD:.3f} s, end at {END:.2f} s (only silence removed; the words are untouched)")
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", OUTD)

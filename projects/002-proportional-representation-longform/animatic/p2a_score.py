#!/usr/bin/env python3
"""Part 2a SCORE v3: CINEMATIC SUSPENSE (owner, 2026-12-03: "I want a much suspenseful serious kind of music here
because it's a serious issue. Some tension please, maybe cinematic.")
(v2 hip-hop was "engaging" but too playful for the subject; v1 lo-fi was too sleepy.)

  python3 p2a_score.py --voice vo2a.wav --out-dir stems_2a/ --trim-head 0.366667 --end 92.0

Bed = K.tension (D minor, i-VI-iv-V, 100 BPM): spiccato string pulse (3-3-2), bowed drone, taikos by energy, clock,
heartbeat, a high semitone cluster when it tightens. The THEME turns minor (D F A E F A Bb D) on a dark piano, only
in the owner's gaps. One sound ON the hit word; nothing in his pauses except the score itself.
  beat / feeling                 music                                                   ON the hit word
  0.72 OFTEN  unease             drone + heartbeat + clock                               -
  6.25 CARD   (pause)            a braam + taiko as the card lands                       (braam)
  7.78 331    investigation      the pulse starts (energy 0.5)                           taiko on "331", braam on "61%"
 31.76 2024   tightening         + taikos, the high cluster                              low piano on "half"
 39.82 PARTY  pressure           energy 0.75                                             a low hit per number, braam on EVERY PARTY
 55.04 AGAINST unfair            Phrygian (Eb over D), darker, heartbeat                 taiko on "against"
 66.80 WORSE  dread              everything drops: drone + clock + heartbeat; pulse returns at 70.76
 76.24 ALL    build              energy 0.8 -> 1.0, riser, everything in                 one high piano note on "4"
 89.07        (pause)            hard cut to SILENCE
 90.52 FOUR   punchline          the biggest braam + boom, rings out alone               boom on "Four"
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

def tn(bus, t0, t1, **kw): K.tension(t0, t1, lambda x, t, pan=0.0: add(bus, x, t, pan), **kw)
TSTEP = 60 / 100 / 4
MTHEME = [(0, "D4"), (2, "F4"), (4, "A4"), (6, "E4"), (8, "F4"), (10, "A4"), (12, "Bb4"), (14, "D5")]   # the theme, in minor
def dark_theme(bus, t0, t1, gain=0.5, up=0):
    b = 0
    while t0 + b * 32 * TSTEP < t1:
        for st, n in MTHEME:
            t = t0 + b * 32 * TSTEP + st * 2 * TSTEP
            if t < t1 and K.in_gap(t, 0.45, GAPS): add(bus, K.piano(n[:-1] + str(int(n[-1]) + up), 2.0, gain * 0.5), t, 0.2)
        b += 1

# ---- 0.72 OFTEN: unease ----
a = np.zeros((N, 2), np.float32)
tn(a, 0.72, 6.25, energy=0.3, pulse=False, perc=False, clock=True, heart=True)
music += window(a, 0.4, 6.25, 0.4, 0.1) * 0.7
# ---- 6.25 CARD ----
add(sfx, K.braam(("D1", "D2", "A2"), 2.2, 0.5), 6.56); add(sfx, K.taiko(0.6), 6.56)
add(music, K.reverse_swell(0.9, 0.25), 7.78 - 0.92)

# ---- 7.78 331 / 2014: the investigation pulse ----
b = np.zeros((N, 2), np.float32)
tn(b, 7.78, 31.76, energy=0.5, clock=True)
dark_theme(b, 7.78, 31.76)
music += window(b, 7.78, 31.76, 0.05, 0.1)
add(sfx, K.taiko(0.7), 15.06)                                             # "331"
add(sfx, K.braam(("D1", "A1", "D2", "F2"), 2.4, 0.6), 28.22)              # "61%": the stamp

# ---- 31.76 2024 / 39.82 EVERY PARTY: tightening ----
c = np.zeros((N, 2), np.float32)
tn(c, 31.76, 39.82, energy=0.62, high=True)
tn(c, 39.82, 55.04, energy=0.76)
dark_theme(c, 31.76, 55.04, 0.55)
add(c, K.riser(1.0, 0.18), 38.83)
music += window(c, 31.76, 55.04, 0.05, 0.12)
add(sfx, K.piano("D2", 2.5, 0.5), 38.44)                                   # "half"
for t in (43.30, 45.70, 49.20): add(sfx, K.taiko(0.35, False), t, 0.1)     # 58 / 86 / 31 land
add(sfx, K.braam(("D1", "D2", "A2", "F3"), 2.4, 0.55), 52.60)              # IT'S EVERY PARTY

# ---- 55.04 AGAINST: unfair, Phrygian ----
d = np.zeros((N, 2), np.float32)
tn(d, 55.04, 66.8, energy=0.6, chords=K.DARK, heart=True)
music += window(d, 55.04, 66.8, 0.1, 0.25) * 0.65
add(sfx, K.taiko(0.55), 60.50)                                            # "against"

# ---- 66.80 EVEN WORSE: dread, then the pulse creeps back ----
e = np.zeros((N, 2), np.float32)
tn(e, 66.8, 70.76, energy=0.25, chords=K.DARK, pulse=False, perc=False, clock=True, heart=True, high=True)
tn(e, 70.76, 76.24, energy=0.58, chords=K.DARK, clock=True)
music += window(e, 66.8, 76.24, 0.15, 0.1)

# ---- 76.24 ALL -> 4: the build ----
f = np.zeros((N, 2), np.float32)
tn(f, 76.24, 82.0, energy=0.82, high=True)
tn(f, 82.0, 89.07, energy=1.0, high=True, heart=True)
dark_theme(f, 76.24, 89.07, 0.6, 1)
add(f, K.riser(3.0, 0.22), 86.07)
music += window(f, 76.24, 89.07, 0.05, 0.02) * 0.62
add(sfx, K.piano("D6", 2.5, 0.35), 82.02, 0.2)                             # "4": one cold high note

# ---- bus FX, silences, levels ----
music[S(89.08):] = 0
music = K.carve(music, MASK, depth_db=9)                                # deeper carve: the bed is more present
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 15 - rms_db(music, 7.8, 31.7)) / 20)             # present, tense, never over the words
peak = rms_db(music, 82.0, 89.0)
if peak > v_db - 12: music *= 10 ** ((v_db - 12 - peak) / 20)
# "Four.": one boom + a low chord that rings alone
ch = K.strings(("D2", "A2", "D3", "F3", "A3"), 3.2, 0.5, att=0.05, rel=2.0)
add(music, ch * 10 ** ((v_db - 16 - 20 * np.log10(np.sqrt((ch[:SR] ** 2).mean()) + 1e-9)) / 20), 90.52)
add(sfx, K.boom(1.4, 0.7), 90.52); add(sfx, K.braam(("D1", "D2", "A2", "D3"), 3.0, 0.7), 90.52)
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

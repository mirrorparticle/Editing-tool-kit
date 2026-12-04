#!/usr/bin/env python3
"""Part 2a SCORE v4: EPIC + EMOTIONAL + MODERN, the Part 2b language (owner, 2026-12-04: "this music is good. Now I want
this kind of music for 2a as well"). v3 cinematic suspense / v2 hip-hop / v1 lo-fi are in git history.
K.epic (Zimmer-style layered build: piano/spiccato ostinato, sub pump, hybrid drums, choir) + Rahman colours (bansuri
in the owner's pauses only, tanpura, dhol). The arc and hit words are unchanged; darker chords (K.DARK) for "against",
a dread drop (K.tension) for "even worse", silence before "Four.". 104 BPM like Part 2b, so the join flows.

  python3 p2a_score.py --voice vo2a.wav --out-dir stems_2a/ --trim-head 0.366667 --end 92.0

  0.72 OFTEN    unease          tanpura + a sparse piano ostinato, no drums
  6.25 CARD     (pause)         wide chord + choir, taiko as the card lands, the theme's opening on bansuri
  7.78 331      investigation   the build starts; taiko on "331", braam on "61%"; bansuri licks in the gaps
 31.76 2024     tightening      + layers; low piano on "half"
 39.82 PARTY    pressure        + dhol + trailer drums; a hit per number; braam on EVERY PARTY
 55.04 AGAINST  unfair          dark chords (Eb over D), choir 'ooh'
 66.80 WORSE    dread           drops to drone + clock + heartbeat; the ostinato creeps back at 70.76
 76.24 ALL -> 4 the build       everything in, riser; one cold high note on "4"
 89.07          (pause)         hard cut to silence
 90.52 FOUR     punchline       braam + boom + a low string chord rings alone
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_2a"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = sf.info(VOICE).duration; N = int(DUR * SR)
music = np.zeros((N, 2), np.float32); lead = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)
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
def ep(bus, t0, t1, **kw): K.epic(t0, t1, lambda x, t, pan=0.0: add(bus, x, t, pan), **kw)
def flute(phrase, t0, gain=0.32, check=True):
    """phrase = [(offset, note, dur, slide_from)] ; each note plays only if it fits in the owner's pause"""
    for off, n, d, sl in phrase:
        t = t0 + off
        if not check or K.in_gap(t, d * 0.8, GAPS): add(lead, K.bansuri(n, d, gain, sl), t, 0.15)
WIDE = ("D2", "A2", "D3", "F#3", "A3", "E4")
def tn(bus, t0, t1, **kw): K.tension(t0, t1, lambda x, t, pan=0.0: add(bus, x, t, pan), **kw)

# ---- 0.72 OFTEN ----
a = np.zeros((N, 2), np.float32)
add(a, K.tanpura(("A2", "D3", "D3", "D2"), 6.0, 0.25), 0.5)
ep(a, 0.72, 6.25, energy=0.3, drums=False, sub=False, pulse=False, bars_per_chord=2)
music += window(a, 0.5, 6.4, 0.4, 0.2)
# ---- 6.25 CARD ----
add(music, K.strings(WIDE, 2.2, 0.3, att=0.15, rel=0.9, bright=3200) * 4, 6.30)
add(music, K.choir(WIDE[2:], 2.0, 0.2, "a", att=0.15) * 4, 6.30)
add(sfx, K.taiko(0.6), 6.56); add(sfx, K.boom(1.2, 0.4), 6.56)
flute([(0.0, "D5", 0.35, "C#5"), (0.35, "F#5", 0.35, None), (0.7, "A5", 0.6, "G5")], 6.65, 0.34, check=False)

# ---- 7.78 331 / 2014 ----
b = np.zeros((N, 2), np.float32)
ep(b, 7.78, 20.0, energy=0.5)
ep(b, 20.0, 31.76, energy=0.58)
music += window(b, 7.78, 31.76, 0.05, 0.1)
add(sfx, K.taiko(0.6), 15.06); add(sfx, K.braam(("D1", "A1", "D2", "F#2"), 2.2, 0.5), 28.22)
flute([(0.0, "E5", 0.3, None), (0.3, "F#5", 0.3, None), (0.6, "A5", 0.5, "F#5")], 13.85)
flute([(0.0, "B5", 0.35, "A5"), (0.35, "A5", 0.5, None)], 25.95)
flute([(0.0, "D5", 0.3, "C#5"), (0.3, "F#5", 0.3, None), (0.6, "A5", 0.6, None)], 30.45)

# ---- 31.76 2024 / 39.82 EVERY PARTY ----
c = np.zeros((N, 2), np.float32)
ep(c, 31.76, 39.82, energy=0.66)
ep(c, 39.82, 55.04, energy=0.8, dhol_on=True)
add(c, K.riser(1.0, 0.18), 38.83)
music += window(c, 31.76, 55.04, 0.05, 0.12)
add(sfx, K.piano("D2", 2.5, 0.5), 38.44)
for t in (43.30, 45.70, 49.20): add(sfx, K.taiko(0.32, False), t, 0.1)
add(sfx, K.braam(("D1", "D2", "A2", "F#3"), 2.4, 0.55), 52.60)
flute([(0.0, "E5", 0.3, "F#5"), (0.3, "D5", 0.5, None)], 33.45)
flute([(0.0, "F#5", 0.3, None), (0.3, "A5", 0.5, "F#5")], 38.90)
flute([(0.0, "B5", 0.3, "A5"), (0.3, "D6", 0.45, "B5")], 54.25)

# ---- 55.04 AGAINST ----
d = np.zeros((N, 2), np.float32)
ep(d, 55.04, 66.8, energy=0.6, chords=K.DARK, choir_on=True)
music += window(d, 55.04, 66.8, 0.1, 0.25) * 0.85
add(sfx, K.taiko(0.55), 60.50)
flute([(0.0, "F5", 0.3, "E5"), (0.3, "D5", 0.5, None)], 63.40)

# ---- 66.80 EVEN WORSE ----
e = np.zeros((N, 2), np.float32)
tn(e, 66.8, 70.76, energy=0.25, chords=K.DARK, pulse=False, perc=False, clock=True, heart=True, high=True)
ep(e, 70.76, 76.24, energy=0.55, chords=K.DARK, drums=False)
music += window(e, 66.8, 76.24, 0.15, 0.1)

# ---- 76.24 ALL -> 4 ----
f = np.zeros((N, 2), np.float32)
ep(f, 76.24, 82.0, energy=0.85)
ep(f, 82.0, 89.07, energy=1.0, dhol_on=True)
add(f, K.riser(3.0, 0.22), 86.07)
music += window(f, 76.24, 89.07, 0.05, 0.02) * 1.15
add(sfx, K.piano("D6", 2.5, 0.35), 82.02, 0.2)
flute([(0.0, "A5", 0.25, None), (0.25, "B5", 0.4, "A5")], 85.50)

# ---- bus FX, levels ----
music = K.hall(music, 2.6, 0.26); lead = K.hall(lead, 3.2, 0.42, seed=5)
music[S(89.08):] = 0; lead[S(89.6):] = 0
music = K.carve(music, MASK, depth_db=8)
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 15 - rms_db(music, 7.8, 31.7)) / 20)
lead *= 10 ** ((v_db - 9 - rms_db(lead, 6.6, 7.8)) / 20)
music = music + lead
peak = rms_db(music, 82.0, 89.0)
if peak > v_db - 11: music *= 10 ** ((v_db - 11 - peak) / 20)
# "Four.": braam + boom + a low string chord rings alone
ch = K.strings(("D2", "A2", "D3", "F#3", "A3"), 3.2, 0.5, att=0.05, rel=2.0)
add(music, ch * 10 ** ((v_db - 16 - 20 * np.log10(np.sqrt((ch[:SR] ** 2).mean()) + 1e-9)) / 20), 90.52)
add(sfx, K.boom(1.4, 0.7), 90.52); add(sfx, K.braam(("D1", "D2", "A2", "D3"), 3.0, 0.7), 90.52)
loud = max(rms_db(sfx, 28.22, 28.7), rms_db(sfx, 90.52, 91.0)); sfx *= 10 ** ((v_db - 6 - loud) / 20)
for nm, (a_, b_) in dict(often=(0.8, 6.2), card=(6.3, 7.7), d2014=(7.8, 31.7), y2024=(31.8, 39.8), party=(39.9, 55.0),
                         against=(55.1, 66.7), worse=(66.9, 76.2), build=(76.3, 89.0)).items():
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

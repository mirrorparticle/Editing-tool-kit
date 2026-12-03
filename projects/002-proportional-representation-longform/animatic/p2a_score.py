#!/usr/bin/env python3
"""Part 2a SCORE v2 (owner: "not engaging ... my voice is a bit dull, the music should be covering for it"):
K.hiphop_beat (bouncy, trap hat rolls, 808 glides, switch-up every 4th bar), a hook riff in the gaps, a fill /
scratch / swell INTO every section, a drop after the chapter card, bed ~14 dB under the voice (deeper carve).
v1: MELLOW + MODERN groove with DJ vinyl scratches (owner, 2026-12-03: "mellow the groove a bit.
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

def hb(bus, t0, t1, **kw): K.hiphop_beat(t0, t1, lambda x, t, pan=0.0: add(bus, x, t, pan), **kw)
HOOK = [(0, "F#5"), (3, "A5"), (6, "B5"), (8, "A5"), (10, "D6"), (12, "B5"), (14, "A5")]   # the catchy riff (gaps only)
def hook(bus, t0, t1, gain=0.6, up=0):
    b = 0
    while t0 + b * 32 * STEP < t1:
        for st, n in HOOK:
            t = t0 + b * 32 * STEP + swing(st)
            if t < t1 and K.in_gap(t, 0.35, GAPS): add(bus, K.bell_hook(n[:-1] + str(int(n[-1]) + up), 0.5, gain * 0.5), t, 0.3 - 0.1 * (st % 3))
        b += 1
def transition(t_in, kind="roll"):                       # ear candy INTO a new section, inside the owner's gap
    if kind == "roll": add(music, K.snare_roll(0.45, 0.3, 8), t_in - 0.47, 0.05)
    elif kind == "scratch": add(music, K.scratch(SCR_SRC, 0.36, 0.55), t_in - 0.4, 0.15)
    elif kind == "rise": add(music, K.reverse_swell(0.7, 0.3), t_in - 0.72, 0.0)

# ---- 0.72 OFTEN (curious, but already moving): keys + 808 + soft kick, the theme's first notes ----
a = np.zeros((N, 2), np.float32)
hb(a, 0.72, 6.25, energy=0.4, hats=False)
melody(a, 0.72, 6.25, THEME[:4], gain=0.6, inst="rhodes")
music += window(a, 0.7, 6.25, 0.3, 0.05)
# ---- 6.25 CARD: scratch + chord + bell, then THE DROP on "The ADR report" ----
add(sfx, K.scratch(SCR_SRC, 0.34, 0.8), 6.28, 0.1)
add(music, K.rhodes(("D3", "A3", "D4", "F#4", "A4", "E5"), 1.2, 0.32), 6.58)
add(sfx, K.bell(0.3, 1568), 6.56, 0.2)
transition(7.78, "rise")

# ---- 7.78 331 / 2014: the full beat drops ----
b = np.zeros((N, 2), np.float32)
hb(b, 7.78, 31.76, energy=0.8)
melody(b, 7.78, 31.76, THEME, gain=0.7); hook(b, 7.78 + 16 * STEP, 31.76)
for t in (13.80, 26.05): scratch_fill(b, t, 0.28, 0.5)
music += window(b, 7.78, 31.76, 0.02, 0.1)
add(sfx, K.stab(["D4", "F#4", "A4", "D5"], 0.3), 7.80)                   # the drop
add(sfx, K.thud(0.4), 15.06)                                              # "331": the seats turn red
add(sfx, K.thud(0.6), 28.22); add(sfx, K.stab(["D4", "F#4", "A4"], 0.35), 28.22)   # "61%": the stamp
transition(31.76, "scratch")

# ---- 31.76 2024 / 39.82 EVERY PARTY: brighter, busier ----
c = np.zeros((N, 2), np.float32)
hb(c, 31.76, 39.82, energy=0.82)
hb(c, 39.82, 55.04, energy=0.95)
melody(c, 31.76, 55.04, THEME, gain=0.7, up=0); hook(c, 39.82, 55.04, 0.65, 0)
scratch_fill(c, 54.25, 0.3, 0.5)
music += window(c, 31.76, 55.04, 0.02, 0.1)
add(sfx, K.bell(0.25, 1760), 38.44, 0.2)                                  # "half"
for t in (43.30, 45.70, 49.20): add(sfx, K.paper_tick(0.45), t, 0.2)       # 58 / 86 / 31 land
add(sfx, K.thud(0.5), 52.60)                                              # IT'S EVERY PARTY stamp
transition(39.82, "roll")

# ---- 55.04 AGAINST (unfair): minor, darker, but still bouncing ----
d = np.zeros((N, 2), np.float32)
hb(d, 55.04, 66.8, energy=0.65, chords=K.LOFI_MINOR)
melody(d, 55.04, 66.8, [(0, "B4"), (4, "D5"), (8, "F#5"), (12, "E5")], gain=0.6, inst="rhodes")
music += window(d, 55.04, 66.8, 0.05, 0.2) * 0.85
add(sfx, K.thud(0.4), 60.50)                                              # "against"

# ---- 66.80 EVEN WORSE: BREAKDOWN (keys + 808 + a clock), rewind scratch, the beat sneaks back ----
e = np.zeros((N, 2), np.float32)
hb(e, 66.8, 70.0, energy=0.28, drums=False, hats=False, chords=K.LOFI_MINOR)
for k, t in enumerate(np.arange(66.8, 70.0, 2 * STEP)): add(e, K.tick(0.16, k % 2 == 0), t, 0.25)
hb(e, 70.76, 76.24, energy=0.6, chords=K.LOFI_MINOR, switch=False)
music += window(e, 66.8, 76.24, 0.1, 0.1)
add(sfx, K.scratch(SCR_SRC[::-1].copy(), 0.5, 0.6), 70.0, -0.1)           # the rewind, in the owner's pause
transition(76.24, "roll")

# ---- 76.24 ALL -> 4: THE BUILD, the hook an octave up, everything in ----
f = np.zeros((N, 2), np.float32)
hb(f, 76.24, 82.0, energy=0.85)
hb(f, 82.0, 89.07, energy=1.0, switch=False)
melody(f, 76.24, 89.07, THEME, gain=0.75, up=1, pan=0.2); hook(f, 82.0, 89.07, 0.7, 0)
add(f, K.pad(["D3", "F#3", "A3", "E4"], 12.8, 0.18), 76.24)
add(f, K.riser(2.6, 0.2), 79.42)
music += window(f, 76.24, 89.07, 0.05, 0.02)
for k, n in enumerate(["A5", "D6", "F#6"]): add(sfx, K.pluck(n, 0.5, 0.25, 1.0), 82.02 + k * 0.07, 0.3 * k)   # "4": sparkle
add(sfx, K.needle_rip(SCR_SRC, 0.38, 0.5), 89.10, 0.1)                    # the needle is ripped off -> silence

# ---- bus FX, silences, levels ----
music = K.lofi(music).astype(np.float32)
music[S(89.08):] = 0
music = K.carve(music, MASK, depth_db=9)                                # deeper carve: the bed is more present
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 14 - rms_db(music, 7.8, 31.7)) / 20)             # owner: the music must carry this part
peak = rms_db(music, 82.0, 89.0)
if peak > v_db - 12: music *= 10 ** ((v_db - 12 - peak) / 20)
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

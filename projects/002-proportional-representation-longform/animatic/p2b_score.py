#!/usr/bin/env python3
"""Part 2b SCORE: EPIC + EMOTIONAL + MODERN (owner, 2026-12-03: "engaging cinematic, like Hans Zimmer's or
A R Rahman's ... much engaging ... emotionally connecting ... and also modern").
The STYLE of a Zimmer layered build (one ostinato that keeps adding layers, sub pulse, hybrid drums, braams) fused
with Rahman colours (bansuri with meend, choir, tanpura, dhol), on OUR theme (D F# A E F# A B D) and vi-IV-I-V.
Melody (bansuri) ONLY in the owner's gaps. One sound ON the hit word. Voice untouched (clip already tight: no trim).

  python3 p2b_score.py --voice vo2b.wav --out-dir stems_2b/

  time   beat / feeling                     music
  0.00   ZOOM OUT (wonder, scale)           reverse swell -> wide D chord + choir + boom on "country"; title stamp in the gap
  3.94   2014 / 2019 (momentum)             the ostinato starts (piano 8ths + sub + kick), layers added each year; bansuri licks in gaps
 18.10   2024 -> "seats fall" (the turn)    full; on "fall" an 808 glide down and the drums drop out
 25.26   SAME VOTES, DIFFERENT POWER        strings + choir only (held breath); a hit on "power"
 30.20   NOT ONE PARTY                      tanpura drone; the bansuri sings the theme's first half in the gap
 34.30   1984 (memory)                      dhol groove + strings (Rahman colour); taiko on "400"; choir on "three quarters"
 45.34   (owner's 2.8 s pause)              THE EMOTIONAL MOMENT: the whole theme on bansuri over choir + strings
 48.14   EVERY SIDE / BOTH ENDS (resolve)   everything in (energy 0.9), dhol + trailer drums + choir 'aah'
 52.36   THE NEXT QUESTION (rise)           riser + toms, building
 56.74   "who chose this system?"           drop to a high string + choir hush; braam on "system?" -> an UNRESOLVED A-sus
                                            chord + a bansuri slide upward: a cliffhanger into Part 3
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_2b"); os.makedirs(OUTD, exist_ok=True)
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
WIDE_D = ("D2", "A2", "D3", "F#3", "A3", "E4")

# ---- 0.00 ZOOM OUT: wonder ----
a = np.zeros((N, 2), np.float32)
add(a, K.reverse_swell(2.2, 0.3), 0.30)
add(a, K.strings(("G2", "D3", "G3", "B3"), 2.3, 0.14, att=1.6, rel=0.3), 0.2)
add(a, K.strings(WIDE_D, 3.0, 0.3, att=0.08, rel=1.0, bright=3200), 2.50)
add(a, K.choir(WIDE_D[2:], 3.0, 0.22, "a", att=0.1), 2.50)
music += window(a, 0, 4.2, 0.2, 0.4) * 6.0
add(sfx, K.boom(1.6, 0.55), 2.50)                                          # "country": the map arrives
add(sfx, K.taiko(0.55), 3.15); add(sfx, K.big_snare(0.35), 3.15)           # title stamp (in the owner's gap)

# ---- 3.94 2014 -> 2019 -> 2024: the layered build ----
b = np.zeros((N, 2), np.float32)
ep(b, 3.94, 11.46, energy=0.5)
ep(b, 11.46, 18.10, energy=0.66)
ep(b, 18.10, 22.84, energy=0.82)
ep(b, 22.84, 25.26, energy=0.35, drums=False, ost=False, chords=[K.EPIC[0]])
music += window(b, 3.94, 25.26, 0.05, 0.2)
for t in (3.94, 11.46, 18.10): add(sfx, K.taiko(0.5), t)                   # each year lands
add(sfx, K.pluck("A5", 0.6, 0.22, 0.8), 9.16, 0.2); add(sfx, K.pluck("B5", 0.6, 0.22, 0.8), 15.34, 0.2)   # 52% / 56%: up
add(sfx, K.glide808("D2", "A0", 1.0, 0.6, 0.6), 22.84)                     # "seats FALL"
flute([(0.0, "D5", 0.25, "C#5"), (0.25, "F#5", 0.45, None)], 10.75)
flute([(0.0, "E5", 0.25, None), (0.25, "A5", 0.4, "F#5")], 14.70)
flute([(0.0, "B5", 0.3, "A5"), (0.3, "A5", 0.45, None)], 17.35)

# ---- 25.26 SAME VOTES, DIFFERENT POWER: held breath ----
c = np.zeros((N, 2), np.float32)
add(c, K.strings(("G1", "D2", "G2", "B2", "D3"), 3.4, 0.24, att=0.4, rel=1.2), 25.26)
add(c, K.choir(("G3", "B3", "D4"), 3.4, 0.14, "o", att=0.8), 25.26)
add(c, K.cluster(3.0, 0.04), 25.6)
music += window(c, 25.26, 30.2, 0.2, 1.2) * 6.0
add(sfx, K.taiko(0.6), 28.36); add(sfx, K.sub808("D1", 1.2, 0.5), 28.36)   # "power"

# ---- 30.20 NOT ONE PARTY -> 1984 ----
d = np.zeros((N, 2), np.float32)
add(d, K.tanpura(("A2", "D3", "D3", "D2"), 4.2, 0.22), 30.10)
add(d, K.strings(("B1", "F#2", "B2", "D3"), 4.2, 0.12, att=1.5, rel=0.8), 30.10)
music += window(d, 30.1, 34.5, 0.5, 0.3) * 3.0
flute([(0.0, "D5", 0.4, "C#5"), (0.4, "F#5", 0.4, None), (0.8, "A5", 0.8, "G5"), (1.62, "E5", 0.55, "F#5")], 32.05)
add(music, K.reverse_swell(0.8, 0.3), 34.30 - 0.82)
e = np.zeros((N, 2), np.float32)
ep(e, 34.30, 45.34, energy=0.6, dhol_on=True, drums=False, bars_per_chord=2)
add(e, K.tanpura(("A2", "D3", "D3", "D2"), 11.0, 0.16), 34.30)
music += window(e, 34.30, 45.34, 0.03, 0.15)
add(sfx, K.taiko(0.55), 34.50)                                             # "1984"
add(sfx, K.taiko(0.6), 41.82); add(sfx, K.dhol(0.4), 41.82)                # "400"
add(music, K.choir(("D4", "F#4", "A4"), 2.2, 0.16, "a", att=0.4), 43.70)   # "three quarters"

# ---- 45.34 the owner's pause: THE EMOTIONAL MOMENT ----
f = np.zeros((N, 2), np.float32)
add(f, K.strings(("G1", "D2", "G2", "B2", "D3", "G3"), 1.5, 0.3, att=0.3, rel=0.4), 45.34)
add(f, K.strings(("D2", "A2", "D3", "F#3", "A3"), 1.6, 0.3, att=0.2, rel=0.5), 46.70)
add(f, K.choir(("B3", "D4", "G4"), 1.5, 0.2, "a", att=0.3), 45.34); add(f, K.choir(("A3", "D4", "F#4"), 1.7, 0.2, "a", att=0.2), 46.70)
add(f, K.sub808("G1", 1.3, 0.4), 45.34); add(f, K.sub808("D2", 1.4, 0.4), 46.70)
music += window(f, 45.3, 48.3, 0.15, 0.2)
flute([(0.00, "D5", 0.30, "C#5"), (0.30, "F#5", 0.30, None), (0.60, "A5", 0.45, None), (1.05, "E5", 0.30, "F#5"),
       (1.35, "F#5", 0.30, None), (1.65, "A5", 0.30, None), (1.95, "B5", 0.35, "A5"), (2.30, "D6", 0.50, "B5")], 45.42, 0.36, check=False)

# ---- 48.14 EVERY SIDE, BOTH ENDS -> THE NEXT QUESTION ----
g = np.zeros((N, 2), np.float32)
ep(g, 48.14, 52.36, energy=0.9, dhol_on=True)
ep(g, 52.36, 56.70, energy=1.0, dhol_on=True)
add(g, K.riser(3.0, 0.22), 53.70)
music += window(g, 48.14, 56.72, 0.05, 0.03)

# ---- 56.74 "who chose this system?": hush -> braam -> unresolved ----
h = np.zeros((N, 2), np.float32)
add(h, K.strings(("A4", "E5"), 1.5, 0.12, att=0.05, rel=0.4, bright=5000, trem=6.0), 56.72)
add(h, K.choir(("A3", "E4"), 1.5, 0.12, "u", att=0.05), 56.72)
SUS = ("A1", "E2", "A2", "D3", "E3", "A3")                                  # A sus4: the question hangs
add(h, K.strings(SUS, 2.0, 0.3, att=0.03, rel=1.2), 58.08); add(h, K.choir(SUS[2:], 2.0, 0.2, "a", att=0.05), 58.08)
music += h
add(sfx, K.braam(("A0", "A1", "E2", "A2"), 2.2, 0.6), 58.08); add(sfx, K.boom(1.4, 0.5), 58.08)
flute([(0.0, "A5", 0.5, "F#5"), (0.5, "B5", 0.55, "A5")], 58.78, 0.3, check=False)

# ---- bus FX, levels ----
music = K.hall(music, 2.6, 0.26); lead = K.hall(lead, 3.2, 0.42, seed=5)
music = K.carve(music, MASK, depth_db=8)
music += lead * 0.0                                                       # (lead is levelled separately below)
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 15 - rms_db(music, 3.9, 25.2)) / 20)
lead *= 10 ** ((v_db - 9 - rms_db(lead, 45.4, 48.0)) / 20)                # the bansuri sings in the pauses
music = music + lead
peak = rms_db(music, 48.2, 56.6)
if peak > v_db - 11: music *= 10 ** ((v_db - 11 - peak) / 20)
loud = rms_db(sfx, 58.08, 58.6); sfx *= 10 ** ((v_db - 7 - loud) / 20)
for nm, (a_, b_) in dict(zoom=(0.2, 3.9), years=(3.9, 18.1), y2024=(18.1, 25.2), power=(25.3, 30.1), party=(30.2, 34.2), y1984=(34.3, 45.3),
                         pause=(45.4, 48.1), every=(48.2, 52.3), question=(52.4, 56.7)).items():
    print(f"  music {nm:9s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
f_ = int(0.25 * SR); fade = np.linspace(1, 0, f_)
for x in (music, sfx): x[-f_:] *= fade[:, None]
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("Voice_over_part_2b.wav", vx), w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", OUTD)

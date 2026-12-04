#!/usr/bin/env python3
"""Part 5 SCORE: CHAPTER 6 · WOULD IT WORK HERE? Owner: "music is good (Part 4's synth-pop); can break that pattern as
well and get back." So the BASE stays synth-pop, and the breaks change the sound each time:
  0     synth-pop pad carries over from Part 4 (the open IV add9), the case file SLAMS, a stamp
  2.22  COURTROOM: plucked spiccato tick-tock + timpani, GAVEL on "no", then the room rings out
  5.60  WEATHER REPORT: TV static, then glossy weather-channel SMOOTH JAZZ; thunder under the storms (in the gaps),
        a bright bell for each sun
  22.38 back to the BASE synth-pop (threshold, literacy, EVM beep, madal for Nepal)
  40.18 VHS REWIND: tape-stop + rewind squeal, then the synth-pop restarts brighter for "the fix" (1999)
  59.28 the calendar: drums out, a ticking clock
  62.98 "Nothing happened.": EVERYTHING stops. Crickets.
  64.32 a dark news sting + riser into the real clip
  68.60 REAL FOOTAGE: the room's own sound (Sansad TV audio), no music
  84.20 synth-pop (dark) builds 543 -> 850, STOPS on "SAME SYSTEM" (punchline), a tiny plink on "PR seats: 0",
        an open pad to end (Part 6 starts on it)
Voice untouched (0.00-68.02, no trim); the stems are padded to the part length (tail only).
  python3 p5_score.py --voice vo5.wav --clip bill_cut.mov --out-dir stems_5/
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, CLIPA, OUTD = arg("voice"), arg("clip"), arg("out-dir", "stems_5"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = 93.0; N = int(DUR * SR); CL0, CL1 = 68.60, 84.20
sfx = np.zeros((N, 2), np.float32)
vx, vsr = sf.read(VOICE); vx = vx.mean(1) if vx.ndim > 1 else vx
if vsr != SR: vx = ss.resample_poly(vx, SR, vsr)
vx = np.pad(vx, (0, max(0, N - len(vx))))[:N].astype(np.float32)          # tail padding only
MASK = K.speech_mask(vx, N); GAPS = K.speech_gaps(MASK, 0.3)
def Z(): return np.zeros((N, 2), np.float32)
def add(bus, x, t, pan=0.0, gain=1.0):
    x = np.asarray(x, np.float32); x = K.stereo(x, pan) if x.ndim == 1 else x
    s = int(t * SR); e = min(N, s + len(x))
    if 0 <= s < N: bus[s:e] += x[:e - s] * gain
def S(t): return int(t * SR)
def A(bus): return lambda x, t, pan=0.0: add(bus, x, t, pan)
fr = int(0.05 * SR); v0 = vx[:S(68.1)]; rms = np.sqrt((v0[: len(v0) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
def level(bus, a, b, target):
    r = rms_db(bus, a, b)
    if r < -80: print("  (section empty: not levelled)", a, b); return bus * 0
    return bus * 10 ** ((v_db + target - r) / 20)
def cut(bus, a, b, fo=0.04):                                                  # hard stop of a bus at b (short fade)
    g = np.ones(N, np.float32); sb = S(b); f = int(fo * SR); g[sb:] = 0; g[max(0, sb - f):sb] = np.linspace(1, 0, min(f, sb))
    if a: sa = S(a); g[:sa] = 0
    return bus * g[:, None]
SECTIONS = []

# ---- 0 - 2.22 : continuity (Part 4's open pad), the case file ----
a = Z()
add(a, K.synth_pad(("G2", "D3", "A3", "E4"), 2.6, 0.2, 0.05, 1.0), 0.0)
add(a, K.poly_brass(("D4", "F#4", "A4", "D5"), 0.5, 0.45), 1.66)              # "here?" lands, in the gap
SECTIONS.append((K.hall(a, 1.6, 0.22), 0.0, 2.2, -16))
add(sfx, K.whoosh(0.35, 0.3, 300, 2500), 0.05); add(sfx, K.thud(0.6), 0.42)    # the file slams
add(sfx, K.thud(0.45), 1.34)                                                   # the stamp

# ---- 2.22 - 5.6 : COURTROOM ----
b = Z(); beat = 60 / 96
for k in range(int((4.10 - 2.30) / (beat / 2))):
    t = 2.30 + k * beat / 2; add(b, K.spiccato(["D3", "A3"][k % 2], 0.14, 0.3), t, 0.2 * (-1) ** k)
add(b, K.timpani("D2", 0.4, 0.6), 3.0)
add(b, K.strings(("D3", "A3", "D4"), 1.6, 0.18, att=0.05, rel=1.2), 4.18)    # the gavel's resonance
SECTIONS.append((K.hall(b, 2.2, 0.28), 2.3, 4.1, -16))
add(sfx, K.whoosh(0.3, 0.25, 2000, 400), 2.22)
add(sfx, K.gavel(0.8), 4.18)                                                   # ON "no"

# ---- 5.6 - 22.38 : WEATHER REPORT (smooth jazz) ----
c = Z()
add(sfx, K.static_burst(0.25, 0.25), 5.60)
K.smooth_jazz(5.84, 13.70, A(c), 92, 0.45, K.SMOOTH_DARK)
K.smooth_jazz(13.70, 22.38, A(c), 92, 0.6, K.SMOOTH)
SECTIONS.append((K.hall(c, 1.4, 0.2), 5.9, 22.3, -15))
for t in (8.58, 9.58): add(sfx, K.thunder(1.6, 0.35), t, -0.2)
add(sfx, K.thunder(1.2, 0.4, crack=True), 12.4, 0.2)                           # in the pause after "again and again"
for t, n in ((13.96, "A5"), (15.24, "C#6"), (16.58, "E6")): add(sfx, K.fm_bell(n, 0.9, 0.18), t, 0.2)
add(sfx, K.whoosh(0.5, 0.3, 3000, 300), 22.38)                                 # the forecast shrinks into the box

# ---- 22.9 - 40.18 : BASE synth-pop ----
d_ = Z(); bpm = 112
K.synthpop(22.90, 37.02, A(d_), bpm, 0.55)
K.synthpop(37.02, 40.18, A(d_), bpm, 0.4, drums=False)
bt = 60 / bpm
for k in range(int((40.1 - 37.02) / (bt / 2))):
    pat = [1, 0, 2, 0, 1, 1, 2, 0][k % 8]
    if pat: add(d_, K.madal(0.35, pat == 1), 37.02 + k * bt / 2, 0.15)         # Nepal: the madal callback
d_ = cut(d_, 0, 40.18)
SECTIONS.append((K.hall(d_, 1.3, 0.16), 23.0, 40.1, -15))
add(sfx, K.blip("A5", 0.12), 24.12); add(sfx, K.whoosh(0.45, 0.25, 2500, 200), 26.08); add(sfx, K.thud(0.35), 26.6)
for k in range(3): add(sfx, K.paper_tick(0.25), 32.28 + k * 0.17)              # 3 of 4 light up
add(sfx, K.beep(0.25, 1250, 0.3), 35.60)                                       # the EVM beep, ON "EVMs"
add(sfx, K.thud(0.35), 38.66); add(sfx, K.thud(0.35), 38.88)                    # the two ballot marks

# ---- 40.18 - 41.5 : VHS REWIND; 42.84 - 59.28 : "the fix", brighter synth-pop ----
add(sfx, K.tape_rewind(1.3, 0.28), 40.18)
e = Z()
K.synthpop(41.50, 42.84, A(e), 112, 0.3, drums=False)
K.synthpop(42.84, 59.28, A(e), 112, 0.62)
add(e, K.poly_brass(("D4", "F#4", "A4", "E5"), 0.5, 0.4), 49.46)               # "+25%"
SECTIONS.append((K.hall(e, 1.3, 0.16), 42.9, 59.2, -15))
add(sfx, K.fm_bell("D6", 0.9, 0.2), 49.46); add(sfx, K.thud(0.5), 57.50)       # stamp: A MIXED SYSTEM

# ---- 59.28 - 62.98 : the calendar: drums out, a clock ----
f = Z()
K.synthpop(59.28, 62.90, A(f), 112, 0.25, chords=K.POP_DARK, drums=False, arp=False)
SECTIONS.append((K.hall(f, 1.6, 0.22), 59.3, 62.9, -17))
for k in range(int((62.9 - 59.4) / 0.5)): add(sfx, K.tick(0.18, k % 2 == 0), 59.4 + k * 0.5)
for k in range(10): add(sfx, K.paper_tick(0.2), 60.30 + k * 0.11)               # pages flip 1999 -> 2026

# ---- 62.98 - 64.32 : "Nothing happened." silence + crickets ----
add(sfx, K.crickets(1.4, 0.06), 63.0, 0.3)

# ---- 64.32 - 68.6 : the news sting, riser into the clip ----
g = Z()
add(g, K.poly_brass(("B2", "F#3", "B3", "D4"), 0.6, 0.5), 64.46)               # BREAKING, on "something"
K.synthpop(65.0, 68.0, A(g), 118, 0.35, chords=K.POP_DARK, drums=False, arp=False)
add(g, K.riser(1.4, 0.4), 66.7)
SECTIONS.append((K.hall(g, 1.6, 0.22), 64.4, 68.0, -15))
add(sfx, K.whoosh(0.6, 0.35, 300, 5000), 68.02)

# ---- 68.6 - 84.2 : REAL FOOTAGE (the room's own sound, no music) ----
ca, csr = sf.read(CLIPA) if CLIPA.endswith(".wav") else (None, None)
if ca is None:
    tmp = os.path.join(OUTD, "_clip.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", CLIPA, "-t", str(CL1 - CL0), "-ac", "2", "-ar", str(SR), tmp], check=True)
    ca, csr = sf.read(tmp); os.remove(tmp)
ca = ca.astype(np.float32); ca = ca[: int((CL1 - CL0) * SR)]
f_ = int(0.15 * SR); ca[-f_:] *= np.linspace(1, 0, f_)[:, None]
c_db = 20 * np.log10(np.sqrt((ca.mean(1) ** 2).mean()) + 1e-9)
clip = Z(); add(clip, ca * 10 ** ((v_db - 4 - c_db) / 20), CL0)

# ---- 84.2 - 93 : 543 -> 850, SAME SYSTEM (stop), PR seats: 0, open pad ----
h = Z()
K.synthpop(84.30, 88.00, A(h), 112, 0.6, chords=K.POP_DARK)
add(h, K.riser(1.2, 0.4), 85.2)
add(h, K.poly_brass(("B2", "F#3", "B3", "D4"), 0.5, 0.5), 86.4)
h = cut(h, 0, 88.0)                                                            # the music STOPS on the punchline
add(h, K.synth_pad(("G2", "D3", "A3", "E4"), 4.4, 0.18, 0.6, 1.6), 89.8)        # the open question into Part 6
SECTIONS.append((K.hall(h, 1.6, 0.22), 84.3, 88.0, -15))
add(sfx, K.whoosh(0.35, 0.3, 4000, 400), CL1); add(sfx, K.thud(0.7), 88.0)      # the SAME SYSTEM stamp
add(sfx, K.fm_bell("B6", 0.6, 0.2, 7.0, 1.0), 89.6)                            # 'plink': PR seats 0

# ---- mix ----
music = Z()
for bus, a_, b_, tgt in SECTIONS: music += level(bus, a_, b_, tgt)
music = K.carve(music, MASK, depth_db=7) * 10 ** (4 / 20)
loud = rms_db(sfx, 4.18, 4.5); sfx *= 10 ** ((v_db - 6 - loud) / 20)
sfx += clip                                                                   # the Sansad TV sound rides on the EFFECTS layer
for nm, (a_, b_) in dict(court=(2.3, 4.1), weather=(5.9, 22.3), base=(23, 40.1), fix=(42.9, 59.2), cal=(59.3, 62.9),
                         sting=(64.4, 68), bill=(84.3, 88)).items():
    print(f"  music {nm:8s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
print(f"  clip audio {rms_db(sfx, CL0 + 0.5, CL1 - 0.5) - v_db:6.1f} dB re voice")
f_ = int(0.4 * SR); fade = np.linspace(1, 0, f_)
for x in (music, sfx): x[-f_:] *= fade[:, None]
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("Voice_over_part_5.wav", vx), w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", OUTD)

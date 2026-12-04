#!/usr/bin/env python3
"""Part 6a SCORE: CHAPTER 7 · THE THOUGHT. Breaks the sound pattern twice and comes back:
  0     Part 5's open pad rings on; a bell for the idea, a thud for STOP, a boing for the hop
  3.34  THOUGHT BUBBLE: harp glissando up, dream pad, a music-box chime in the owner's gaps
  6.40  POP-UP STORYBOOK: an alpine music-box WALTZ (3/4: new metre), alphorn answers, a cuckoo clock, paper pops;
        the waltz STOPS on "no single party rules alone" (stamp), an alphorn in the pause, the waltz back for "stable"
  23.6  back to the BASE synth-pop (mellow) for Baig; brass + bell on "proportional representation"; an open pad
Voice untouched (0.00-31.60, no trim).
  python3 p6a_score.py --voice vo6.wav --out-dir stems_6a/
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_6a"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = 32.61; N = int(DUR * SR)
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
fr = int(0.05 * SR); v0 = vx[:S(31.7)]; rms = np.sqrt((v0[: len(v0) // fr * fr].reshape(-1, fr) ** 2).mean(1))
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
# ---- 0 - 3.34 : Part 5's open pad rings on; the idea (bell), STOP, the hop ----
a = Z()
add(a, K.synth_pad(("G2", "D3", "A3", "E4"), 3.4, 0.18, 0.05, 1.2), 0.0)
SECTIONS.append((K.hall(a, 1.8, 0.25), 0.0, 3.0, -17))
add(sfx, K.fm_bell("E6", 1.0, 0.25), 1.66)                                      # ding: an idea
add(sfx, K.thud(0.35), 2.86)                                                    # the STOP sign plants
add(sfx, K.chip("D5", 0.25, 0.12, 0.5, 12), 3.00)                               # the hop (boing up)

# ---- 3.34 - 6.4 : BREAK, the thought bubble: harp gliss, music box, dream pad ----
b = Z()
add(b, K.harp_gliss(["D4", "E4", "F#4", "A4", "B4", "D5", "E5", "F#5", "A5", "B5", "D6"], 0.55, 0.22), 3.34)
add(b, K.synth_pad(("D3", "A3", "E4", "F#4", "B4"), 3.2, 0.14, 0.4, 1.0), 3.4)
for off, n in ((0.0, "A5"), (0.18, "F#5"), (0.36, "D6"), (0.6, "B5")):          # the title chime, in the gap
    add(b, K.music_box(n, 1.2, 0.22), 3.98 + off, 0.2)
for off, n in ((0.0, "E6"), (0.2, "D6"), (0.4, "A5")):
    add(b, K.music_box(n, 1.2, 0.2), 5.98 + off, -0.2)
SECTIONS.append((K.hall(b, 2.6, 0.32), 3.4, 6.3, -15))

# ---- 6.4 - 23.2 : BREAK, the pop-up storybook: alpine waltz, alphorn, cuckoo ----
c = Z()
add(sfx, K.whoosh(0.4, 0.25, 600, 3000), 6.40)                                  # the book flips open
K.waltz(6.76, 18.42, A(c), 150, 0.45)
add(c, K.alphorn("A2", 1.4, 0.3), 9.40)                                         # the alphorn answers in the pause
c = cut(c, 0, 18.42)                                                            # the waltz STOPS on "rules alone"
add(c, K.alphorn("D3", 1.0, 0.28), 19.20)
K.waltz(20.02, 23.20, A(c), 150, 0.6)
add(c, K.alphorn("D3", 1.2, 0.3), 23.10)
SECTIONS.append((K.hall(c, 1.8, 0.24), 6.8, 18.4, -15))
for t in [6.76, 6.96, 7.06] + [7.9 + i * 0.08 for i in range(7)] + [10.16, 20.02]:
    add(sfx, K.paper_tick(0.3), t, 0.2)                                         # cardboard pops up
for t in (10.50, 11.00, 11.50): add(sfx, K.cuckoo(0.25), t, -0.3)               # the cuckoo clock (1959 -> today)
add(sfx, K.thud(0.55), 18.42)                                                   # NO PARTY RULES ALONE
add(sfx, K.blip("A5", 0.1), 21.26)                                              # the bubble settles: level
add(sfx, K.thud(0.6), 23.40); add(sfx, K.whoosh(0.35, 0.3, 3000, 300), 23.20)   # the book claps shut

# ---- 23.6 - end : BASE synth-pop (mellow), Baig; an open pad into the closing ----
d_ = Z()
K.synthpop(23.60, 31.70, A(d_), 112, 0.45)
add(d_, K.poly_brass(("D4", "F#4", "A4", "E5"), 0.5, 0.4), 30.38)
add(d_, K.synth_pad(("G2", "D3", "A3", "E4"), 2.2, 0.18, 0.3, 1.0), 31.60)
SECTIONS.append((K.hall(d_, 1.4, 0.18), 23.7, 31.6, -15))
add(sfx, K.fm_bell("D6", 0.9, 0.18), 25.18); add(sfx, K.fm_bell("A6", 0.9, 0.18), 30.38)

# ---- mix ----
music = Z()
for bus, a_, b_, tgt in SECTIONS: music += level(bus, a_, b_, tgt)
music = K.carve(music, MASK, depth_db=7) * 10 ** (4 / 20)
loud = rms_db(sfx, 18.42, 18.8); sfx *= 10 ** ((v_db - 6 - loud) / 20)
for nm, (a_, b_) in dict(open=(0, 3), dream=(3.4, 6.3), waltz=(6.8, 18.4), base=(23.7, 31.6)).items():
    print(f"  music {nm:8s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
f_ = int(0.4 * SR); fade = np.linspace(1, 0, f_)
for x in (music, sfx): x[-f_:] *= fade[:, None]
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("Voice_over_part_6a.wav", vx), w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", OUTD)

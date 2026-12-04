#!/usr/bin/env python3
"""Part 6b SCORE: CLOSING + OUTRO. The last part pays the whole score off (docs/SOUND.md: the THEME builds across
the video to a climax near the end):
  0     Part 6a's pad, strings in; the board pull-back
  2.98  the recap: low strings in D minor, a heartbeat, the theme in MINOR on piano in the gaps; boom on "nobody"
  18.16 a newborn India: tanpura, bansuri, one timpani on 1947
  26.02 split screen: lift to D major + tabla for "changed"; dead STOP on "hasn't"
  30.74 Ambedkar: strings + choir; the WHOLE theme on bansuri in the long pause (40.7); unresolved
  42.2  the switch: ticking spiccato, a cluster on "can we", stop on "how?", plucks for the comments
  51.3  THE FINALE (music only): the theme four times over the Part 1 funk band + tabla + strings + choir, climbing,
        then a hush: the theme on a music box over ONE VOTE. ONE VALUE.; the TV switches off
  63.6  end card: a mellow lo-fi loop with the theme on bansuri twice (the earworm), the subscribe bell;
        75.6 click, the TV flickers on (YOUR MOVE.), click, one tabla "dha" + a music-box D.
Voice untouched (0.00-50.60, no trim); stems padded to 77 s (tail only).
  python3 p6b_score.py --voice vo7.wav --out-dir stems_6b/
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_6b"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = 78.2; N = int(DUR * SR)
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
fr = int(0.05 * SR); v0 = vx[:S(50.7)]; rms = np.sqrt((v0[: len(v0) // fr * fr].reshape(-1, fr) ** 2).mean(1))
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
STEP = 60 / 104 / 4
THEME = [(0, "D5"), (2, "F#5"), (4, "A5"), (6, "E5"), (8, "F#5"), (10, "A5"), (12, "B5"), (14, "D6")]
def up(n, k): return n[:-1] + str(int(n[-1]) + k)
def theme(bus, t0, inst, step=2 * STEP, gain=0.3, octave=0, check=True, notes=THEME, pan=0.1):
    for st, n in notes:
        t = t0 + st / 2 * step; n = up(n, octave)
        if check and not K.in_gap(t, 0.35, GAPS): continue
        add(bus, inst(n, step * 1.6, gain), t, pan)
def flute(n, d, g): return K.bansuri(n, max(0.35, d), g)
def mbox(n, d, g): return K.music_box(n, 1.4, g)
def pno(n, d, g): return K.piano(n, 2.0, g)

# ---- 0 - 2.98 : Part 6a's open pad; the camera pulls back to the whole board ----
a = Z()
add(a, K.synth_pad(("G2", "D3", "A3", "E4"), 3.2, 0.18, 0.05, 1.0), 0.0)
add(a, K.strings(("D3", "A3", "D4", "F#4"), 3.0, 0.16, att=1.2, rel=0.8), 0.3)
SECTIONS.append((K.hall(a, 2.4, 0.3), 0.0, 2.9, -16))
add(sfx, K.reverse_swell(1.2, 0.25), 1.5)

# ---- 2.98 - 17.9 : the recap: dark piano + low strings, a heartbeat; the theme in MINOR in the gaps ----
b = Z()
for t, ch in ((2.98, ("D2", "A2", "D3", "F3")), (8.6, ("Bb1", "F2", "Bb2", "D3")), (12.9, ("G1", "D2", "G2", "Bb2")), (16.4, ("A1", "E2", "A2", "C#3"))):
    add(b, K.strings(ch, 5.2, 0.17, att=0.6, rel=1.2, bright=1200), t)
for k in range(int((17.6 - 3.0) / 1.15)): add(b, K.heartbeat(0.35), 3.0 + k * 1.15)
theme(b, 8.45, pno, 0.22, 0.32, -1, True, [(0, "D5"), (2, "F5"), (4, "A5")])
theme(b, 16.55, pno, 0.26, 0.32, -1, True, [(0, "E5"), (2, "F5"), (4, "A5"), (6, "Bb5")])
SECTIONS.append((K.hall(b, 2.2, 0.3), 3.0, 17.6, -16))
add(sfx, K.thud(0.3), 6.10); add(sfx, K.boom(1.2, 0.5), 8.08)                    # the button ... nobody
add(sfx, K.stab(("D3", "F3", "A3"), 0.3), 12.6)                                  # 331

# ---- 18.16 - 26.0 : a newborn India: tanpura, a soft bansuri, one low gong on 1947 ----
c = Z()
add(c, K.tanpura(("A2", "D3", "D3", "D2"), 8.0, 0.2), 18.1)
add(c, K.strings(("D3", "A3", "D4"), 7.8, 0.12, att=1.5, rel=1.5), 18.2)
theme(c, 17.9, flute, 0.24, 0.3, -1, True, [(0, "A5"), (2, "D6")])
SECTIONS.append((K.hall(c, 2.4, 0.3), 18.2, 25.9, -16))
add(sfx, K.timpani("D2", 0.45), 23.82)

# ---- 26.02 - 29.24 : SPLIT SCREEN: lift to major, tabla in for "changed"; STOP dead on "hasn't" ----
d_ = Z()
add(d_, K.strings(("D3", "F#3", "A3", "D4", "F#4"), 3.4, 0.2, att=0.4, rel=0.3), 26.02)
for st in range(0, 24, 2):
    t = 26.1 + st * STEP
    bol = {0: "dha", 4: "na", 8: "tin", 12: "dhin", 16: "na", 20: "ka"}.get(st)
    if bol: add(d_, K.tabla(bol, "D4", 0.35), t, 0.1)
d_ = cut(d_, 0, 29.24)
SECTIONS.append((K.hall(d_, 1.6, 0.2), 26.1, 29.2, -15))
add(sfx, K.whoosh(0.3, 0.25, 500, 3000), 26.02); add(sfx, K.thud(0.6), 29.24)

# ---- 30.74 - 42.2 : AMBEDKAR: choir + strings; the THEME on bansuri in the long pause; unresolved ----
e = Z()
for t, ch in ((30.6, ("D3", "A3", "D4", "F#4")), (34.4, ("B2", "F#3", "B3", "D4")), (37.6, ("G2", "D3", "G3", "B3")), (40.4, ("A2", "D3", "E3", "A3"))):
    add(e, K.strings(ch, 4.2, 0.18, att=0.8, rel=1.4), t); add(e, K.choir(ch[1:], 4.0, 0.12, "a"), t)
theme(e, 40.72, flute, 0.24, 0.34, 0, True)                                       # the whole theme, in the pause
SECTIONS.append((K.hall(e, 2.8, 0.34), 30.7, 42.2, -15))
add(sfx, K.bell(0.2, 1175), 32.02); add(sfx, K.bell(0.14, 1175), 33.4)           # ONE VOTE / ONE VALUE (the 2nd softer)

# ---- 42.2 - 51.3 : THE SWITCH: a ticking pulse, tension on "can we", stop on "how?", bubbles ----
f = Z()
for k in range(int((48.5 - 42.3) / 0.5)): add(f, K.spiccato(["D3", "A3"][k % 2], 0.14, 0.3), 42.3 + k * 0.5, 0.2 * (-1) ** k)
add(f, K.cluster(2.2, 0.05), 46.3)
f = cut(f, 0, 49.1)
add(f, K.pluck("D5", 0.6, 0.25), 49.72); add(f, K.pluck("A5", 0.6, 0.2), 50.32)
SECTIONS.append((K.hall(f, 1.8, 0.24), 42.3, 49.0, -15))
add(sfx, K.thud(0.4), 42.3)
for i in range(4): add(sfx, K.paper_tick(0.25), 49.9 + i * 0.12)

# ---- 51.3 - 62.4 : THE FINALE (no voice): back out through the glass, the WHOLE THEME, the full band ----
g = Z()
add(g, K.reverse_swell(0.9, 0.4), 51.3)
F0 = 52.2; BAR = 16 * STEP
K.funk(F0, F0 + 4 * BAR - 0.05, A(g), 104, chords=(("D4", "F#4", "A4"), ("G4", "B4", "D5")), root=("D2", "G2"), energy=0.9)
for k in range(4):
    ch = (("D3", "A3", "D4", "F#4"), ("G2", "D3", "G3", "B3"))[k % 2]
    add(g, K.strings(ch, BAR + 0.3, 0.16 + 0.04 * k, att=0.2, rel=0.4), F0 + k * BAR)
    if k >= 1: add(g, K.choir(ch[1:], BAR + 0.2, 0.1 + 0.03 * k, "a"), F0 + k * BAR)
    for st in range(0, 16, 2):
        bol = {0: "dha", 2: "ge", 4: "na", 6: "tin", 8: "na", 10: "ka", 12: "dhin", 14: "na"}[st]
        add(g, K.tabla(bol, "D4", 0.3), F0 + k * BAR + st * STEP, 0.15)
theme(g, F0, flute, 2 * STEP, 0.4, 0, False)                                       # bar 1: bansuri
theme(g, F0 + BAR, flute, 2 * STEP, 0.4, 0, False); theme(g, F0 + BAR, lambda n, d, gg: K.bell_hook(n, 0.5, gg), 2 * STEP, 0.18, 0, False)
theme(g, F0 + 2 * BAR, flute, 2 * STEP, 0.42, 0, False); theme(g, F0 + 2 * BAR, lambda n, d, gg: K.strings((n,), 0.5, gg, att=0.05, rel=0.2), 2 * STEP, 0.16, -1, False)
for i, (st, n) in enumerate(THEME[:5]):                                         # bar 4: the phrase climbs and HOLDS
    add(g, K.bansuri(n if i < 4 else "D6", 0.6 if i < 4 else 2.4, 0.42), F0 + 3 * BAR + st / 2 * 2 * STEP)
g = cut(g, 0, 60.2, 0.25)
for i, (st, n) in enumerate(THEME):                                              # the hush: music box, slower, over ONE VOTE ONE VALUE
    add(g, K.music_box(up(n, 1) if i > 5 else n, 1.6, 0.28), 60.25 + i * 0.27, 0.15 * (-1) ** i)
SECTIONS.append((K.hall(g, 2.0, 0.24), 52.2, 60.2, -5))
add(sfx, K.tv_power_on(0.5)[::-1].copy() * 0.6, 62.35)                           # the TV switches OFF (power-on, reversed)
add(sfx, K.crackle(13.0, 0.03), 62.8)                                            # vinyl/room crackle under the end card

# ---- 63.6 - 77 : the end card: a mellow lo-fi loop of the theme that stays in the head; YOUR MOVE + click ----
h = Z()
K.lofi_beat(63.6, 75.4, A(h), 86, energy=0.45)
for k, t0 in enumerate((65.0, 70.6)):
    for st, n in THEME:
        add(h, K.bansuri(n, 0.5, 0.3), t0 + st * (60 / 86 / 4), 0.1)
add(h, K.synth_pad(("D3", "A3", "E4", "F#4"), 2.6, 0.14, 0.3, 1.2), 74.4)
fo = np.ones(N, np.float32); fo[S(73.4):S(75.4)] = np.linspace(1, 0.25, S(75.4) - S(73.4)); fo[S(75.4):] = 0.25; h = h * fo[:, None]
SECTIONS.append((K.hall(h, 1.6, 0.2), 63.7, 73.0, -7))
add(sfx, K.bell(0.25, 1568), 67.5)                                                 # the subscribe bell
add(sfx, K.static_burst(0.1, 0.12), 57.40); add(sfx, K.static_burst(0.1, 0.12), 59.06)   # the two flashes of the owner in the reel
add(sfx, K.reverse_swell(0.8, 0.18), 74.0)
add(sfx, K.tick(0.5, True), 74.8); add(sfx, K.tv_power_on(0.35), 74.82)           # click: THE GLIMPSE, the TV comes back on (the owner)
for i, (n, d) in enumerate((("D5", 0.5), ("F#5", 0.5), ("A5", 1.1))):          # the theme's first three notes, left hanging
    add(sfx, K.bansuri(n, d, 0.22), 75.05 + i * 0.42, 0.1)
add(sfx, K.reverse_swell(0.5, 0.15), 75.65)                                       # into YOUR MOVE. (76.15)
add(sfx, K.tick(0.5, False), 77.2); add(sfx, K.tabla("dha", "D4", 0.5), 77.22); add(sfx, K.music_box("D6", 1.4, 0.3), 77.22)   # click off; the theme resolves

# ---- mix ----
music = Z()
for bus, a_, b_, tgt in SECTIONS: music += level(bus, a_, b_, tgt)
music = K.carve(music, MASK, depth_db=7) * 10 ** (4 / 20)
loud = rms_db(sfx, 29.24, 29.6); sfx *= 10 ** ((v_db - 6 - loud) / 20)
for nm, (a_, b_) in dict(recap=(3, 17.6), born=(18.2, 25.9), split=(26.1, 29.2), amb=(30.7, 42.2), switch=(42.3, 49), finale=(52.2, 60.2), endcard=(63.7, 73)).items():
    print(f"  music {nm:8s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
f_ = int(0.4 * SR); fade = np.linspace(1, 0, f_)
for x in (music, sfx): x[-f_:] *= fade[:, None]
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("Voice_over_part_6b.wav", vx), w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", OUTD)

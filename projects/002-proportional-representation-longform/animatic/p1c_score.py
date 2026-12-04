#!/usr/bin/env python3
"""Part 1c SCORE: scores the emotion AND tells a story: THE THEME keeps building (owner, 2026-12-03:
"I need the music to build a story ... that note ... I need more of that").

  python3 p1c_score.py --voice vo1c.wav --out-dir stems_1c/      -> music.wav, sfx.wav, mix_preview.wav

THE THEME = the rising pluck phrase from Part 1b's hope build (D5 F#5 A5 E5 F#5 A5 B5 D6). It returns here and
gains ONE LAYER PER BEAT (layers, harmony and register grow, not volume). Melody only in the owner's gaps
(K.speech_gaps), the speech band carved while he talks (K.carve), bed 15 dB under the voice. All synthesized.
GROOVE (owner: "a bit boring ... make it funky ... keep the listener in a groove"): a desi-funk band (K.funk: slap
bass with ghost notes + octave pops, clav chops, wah wakka, tight snare + ghosts, 16th hats) runs under every beat;
its ENERGY follows the emotion (bass alone when curious, full band when playful, minor + heavy for injustice),
and it BREAKS (stops dead) on the punchlines. --trim-head S: removes the VO's leading silence (owner rule).
Continuity: Part 1b ended on the chapter card, in silence after the bell -> 1c stays silent until "Let's start".
  beat / feeling                 music (layer added)                                one sound ON the hit word
  1.23 START  curious            tanpura + the theme's first notes in the gap       whoosh under the shrink
  4.28 FPTP   playful            + tabla (the race)                                 flash click on "post"
  8.22 543    curious            + bass                                             slice on "cut"
 12.54 EACH   light              + hats                                             crown ting on "wins"
 17.62 NOT50  ironic             thins to tabla + bass, wrong-note Eb in the gap    stamp on "majority"
 23.18 RACE   playful counting   + soft kick; theme notes climb in the gaps         paper tick on each number
 36.00        (owner's pause)    SILENCE (punchline)
 38.14 AWINS  bright             one stab                                           stab on "wins"
 41.14 65%    injustice          half-time, low drone, the theme in MINOR, low      low thud on "nobody"
 47.88 GONE   absurd -> weight   a lone tick pulse                                  beep on "up", poof on "disappear"
 53.05        (owner's pause)    SILENCE
 55.16 x543   the build starts   pad + tanpura + the theme, a long quiet riser      copier chunk on "543"
 58.72 2ND    ironic weight      tabla returns, thin                                low note on "nothing"
 65.20 CLOSE  build to the peak  full groove + high theme + sitar answers           the chord lands ON "someone else"
 73.81        (end)              only the chord's tail rings out into the silence
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_1c"); os.makedirs(OUTD, exist_ok=True)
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
def window(bus, a, b, fi=0.03, fo=0.03):
    g = np.zeros(N, np.float32); sa, sb = S(a), min(N, S(b)); g[sa:sb] = 1
    fi_, fo_ = int(fi * SR), int(fo * SR); g[sa:sa + fi_] = np.linspace(0, 1, fi_)[:len(g[sa:sa + fi_])]
    if sb - fo_ > 0: g[sb - fo_:sb] = np.linspace(1, 0, fo_)[:len(g[sb - fo_:sb])]
    return bus * g[:, None]

BPM = 100; STEP = 60 / BPM / 4
def swing(st): return st * STEP + (0.18 * STEP if st % 2 else 0)
KEHERWA = {0: "dha", 2: "ge", 4: "na", 6: "tin", 8: "na", 10: "ka", 12: "dhin", 14: "na"}
THEME = [(0, "D5"), (2, "F#5"), (4, "A5"), (6, "E5"), (8, "F#5"), (10, "A5"), (12, "B5"), (14, "D6")]
THEME_MINOR = [(0, "D4"), (2, "F4"), (4, "A4"), (6, "E4"), (8, "F4"), (10, "A4"), (12, "Bb4"), (14, "A4")]
def melody(bus, t0, t1, notes, inst="pluck", gain=0.8, every=16, up=0, pan=0.0):
    """melodic notes ONLY where the owner is not talking"""
    b = 0
    while True:
        base = t0 + b * every * STEP
        if base >= t1: return
        for st, n in notes:
            t = base + swing(st)
            if t >= t1: break
            if not K.in_gap(t, 0.4, GAPS): continue
            n = n[:-1] + str(int(n[-1]) + up)
            x = K.pluck(n, 0.45, gain * 0.5, 0.9) if inst == "pluck" else K.sitar(n, 1.0, gain, None)
            add(bus, x, t, pan - 0.2 + 0.2 * (st % 3))
        b += 1

def groove(bus, t0, t1, kick=False, snare=False, hats=False, tabla=True, bass=False, kick_g=0.5, tabla_g=0.3, half=False):
    bars = int((t1 - t0) / (32 * STEP)) + 2
    for b in range(bars):
        for st in range(32):
            t = t0 + b * 32 * STEP + swing(st)
            if t >= t1: break
            if half and st % 2: continue
            if kick and st % 16 in ((0,) if half else (0, 7, 10)): add(bus, K.kick(kick_g), t)
            if snare and st % 16 in (4, 12): add(bus, K.clap(0.22), t, 0.05)
            if hats and st % 4 == 2: add(bus, K.hat(0.08), t, 0.35)
            if tabla and st % 16 in KEHERWA: add(bus, K.tabla(KEHERWA[st % 16], "D4", tabla_g), t, -0.2)
        for st, n in ((0, "D2"), (7, "D2"), (10, "A1"), (16, "D2"), (23, "F#2"), (26, "G2")):
            t = t0 + b * 32 * STEP + swing(st)
            if bass and t < t1 and (not half or st in (0, 16)): add(bus, K.sub808(n, 0.45, 0.4), t)

def fk(bus, t0, t1, gain=1.0, **kw):                     # the FUNK groove (sound_kit.funk) into a bus
    K.funk(t0, t1, lambda x, t, pan=0.0: add(bus, x, t, pan, gain), **kw)
MINOR = dict(chords=(("D4", "F4", "C5"), ("Bb3", "D4", "F4")), root=("D2", "Bb1"))

# ---- 1.23 START (curious): tanpura + the theme's first notes over a slap-bass-only groove ----
a = np.zeros((N, 2), np.float32)
add(a, K.tanpura(("A2", "D3", "D3", "D2"), 6.6, 0.2), 1.25)
fk(a, 1.25, 4.28, energy=0.2, drums=False, hats=False, clav_on=False, wah=False)
melody(a, 3.15, 4.25, THEME[:3], gain=0.7)                                # D F# A, in the owner's first breath
add(sfx, K.whoosh(0.6, 0.14, 250, 2200), 1.35, 0.3)                       # the card shrinks into the box (mirror of 1b)
# ---- 4.28 FPTP (playful): the band kicks in for the race (+ tabla on top: desi funk) ----
fk(a, 4.28, 8.2, energy=0.6, wah=False)
groove(a, 4.28, 8.2, tabla_g=0.26)
melody(a, 6.72, 8.2, THEME, gain=0.75)
music += window(a, 1.2, 8.2, 0.3, 0.05)
add(sfx, K.tick(0.5, True), 6.26); add(sfx, K.swish(0.18), 6.27, 0.3)    # "post": the photo-finish flash

# ---- 8.22 543 (curious) / 12.54 EACH (light): groove + wah ----
b = np.zeros((N, 2), np.float32)
fk(b, 8.2, 16.05, energy=0.75)
groove(b, 8.2, 16.05, tabla_g=0.24)
melody(b, 8.2, 16.05, THEME, gain=0.75)
music += window(b, 8.2, 16.05, 0.05, 0.25)
add(sfx, K.whoosh(0.28, 0.3, 3000, 9000), 9.10, -0.2)                    # "cut": the pizza cutter's slice
add(sfx, K.bell(0.35, 2093), 15.64, 0.2)                                  # "wins": the crown

# ---- 17.62 NOT50 (ironic): thins to bass + clav + ghost snares, wrong note in the gap ----
c = np.zeros((N, 2), np.float32)
fk(c, 16.05, 22.4, energy=0.4, hats=False, wah=False)
for t, n in ((18.62, "D5"), (18.9, "Eb5"), (19.15, "D5")): add(c, K.pluck(n, 0.3, 0.4, 0.9), t, 0.2)     # the "wrong" Eb
melody(c, 21.65, 22.4, THEME[:2], gain=0.6)
music += window(c, 16.05, 22.4, 0.1, 0.3)
add(sfx, K.thud(0.5), 18.0)                                               # "majority": NOT NEEDED stamp

# ---- 23.18 RACE (playful counting): FULL funk (wah, open hats) + tabla; the theme climbs per number ----
d = np.zeros((N, 2), np.float32)
fk(d, 22.4, 36.0, energy=0.95)
groove(d, 22.4, 36.0, tabla_g=0.24)
COUNT = [(28.65, "D5"), (30.75, "F#5"), (32.4, "A5"), (34.1, "B5")]
for t, n in COUNT: add(d, K.pluck(n, 0.45, 0.42, 0.9), t, 0.25)           # in the gaps right after each number
d = window(d, 22.4, 36.0, 0.1, 0.05); music += d
add(music, K.pluck("D6", 0.9, 0.42, 0.9), 36.02)                          # the last climb note, then the BREAK (silence)
for t in (28.22, 30.06, 31.84, 33.60, 35.38): add(sfx, K.paper_tick(0.45), t, 0.2)   # each number lands

# ---- 38.14 AWINS (bright): one stab, then a strutting bass walk off to parliament ----
add(sfx, K.stab(["D4", "F#4", "A4", "D5"], 0.8), 38.24)
e = np.zeros((N, 2), np.float32)
fk(e, 38.6, 40.98, energy=0.55, wah=False)
melody(e, 38.62, 40.98, THEME[4:], gain=0.7)
music += window(e, 38.6, 40.98, 0.02, 0.2)

# ---- 41.14 65% (injustice): the groove turns MINOR and heavy (still a groove), the theme in minor, low ----
f = np.zeros((N, 2), np.float32)
add(f, K.tanpura(("A1", "D2", "D2", "D1"), 7.0, 0.38), 40.98)
fk(f, 40.98, 47.88, energy=0.35, wah=False, hats=False, kick_g=0.55, **MINOR)
melody(f, 40.98, 47.9, THEME_MINOR, inst="sitar", gain=0.6, every=16)
music += window(f, 40.98, 47.88, 0.2, 0.3) * 0.8
add(sfx, K.thud(0.45), 45.38); add(sfx, K.sub808("D1", 0.5, 0.4), 45.38)  # "nobody"

# ---- 47.88 GONE (absurd): a sneaky bass-and-tick groove ... then poof, nothing ----
g = np.zeros((N, 2), np.float32)
fk(g, 47.88, 52.3, energy=0.25, drums=False, wah=False, clav_on=False, **MINOR)
for k, t in enumerate(np.arange(47.88, 52.3, 2 * STEP)): add(g, K.tick(0.16, k % 2 == 0), t, 0.25)
music += window(g, 47.85, 52.3, 0.05, 0.03) * 1.3
add(sfx, K.thud(0.3), 48.66)                                              # "forward": the ballots bump the sign
add(sfx, K.beep(0.35, 880, 0.3), 50.22)                                   # "up": ERROR
add(sfx, K.poof(0.7), 52.30)                                              # "disappear"

# ---- 55.16 x543: THE BUILD (pad + theme + riser over a bass-and-hats groove that keeps adding parts) ----
h = np.zeros((N, 2), np.float32)
add(h, K.pad(["D3", "F#3", "A3", "E4"], 10.3, 0.2), 55.04)
add(h, K.tanpura(("A2", "D3", "D3", "D2"), 18.8, 0.2), 55.04)
melody(h, 55.04, 73.12, THEME, gain=0.8)                                  # theme in every gap from here on
fk(h, 55.04, 58.71, energy=0.3, drums=False, wah=False)
fk(h, 58.71, 65.18, energy=0.65, wah=False)                               # 2ND: the band is back, still holding back
groove(h, 58.71, 65.18, tabla_g=0.22)
add(h, K.riser(10.0, 0.12), 55.2)
# ---- 65.20 CLOSE: the peak (full funk + tabla, high theme, sitar answers, the pad an octave up) ----
add(h, K.pad(["D3", "F#3", "A3", "E4", "A4", "D5"], 8.0, 0.22), 65.18)
fk(h, 65.18, 73.12, energy=1.0)
groove(h, 65.18, 73.12, tabla_g=0.26)
melody(h, 65.18, 73.12, THEME, gain=0.65, up=1, pan=0.3)                  # the theme an octave up, answering
for t, n in ((67.78, "A4"), (70.56, "B4")): add(h, K.sitar(n, 1.0, 0.55, "F#4"), t, -0.3)   # sitar answers in the gaps
music += window(h, 55.04, 73.12, 0.4, 0.02)
add(sfx, K.thud(0.35), 55.78)                                             # "543": the copier's chunk
add(sfx, K.sub808("D1", 0.9, 0.5), 63.92)                                 # "nothing": the low note

# ---- bus FX, silences, levels ----
music = (K.hall(K.lofi(music, 0.0, 16000, 0.004), 1.6, 0.14) if os.environ.get("MODERN") else K.lofi(music)).astype(np.float32)   # MODERN (remaster 2026-12-04): no tape wobble, open top, short hall
for a_, b_ in ((0, 1.2), (36.9, 38.2), (52.3, 55.02)):                     # silence stays silent (after the tape bus)
    music[S(a_):S(b_)] = 0
music = K.carve(music, MASK)                                              # out of the voice's band while it talks
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 16 - rms_db(music, 22.4, 36.0)) / 20)
peak = rms_db(music, 65.2, 73.1)
if peak > v_db - 13: music *= 10 ** ((v_db - 13 - peak) / 20)            # the peak may grow, never past -13
# the end: everything stops ON "someone else", only the chord rings out into the silence
_p = K.pad(["D3", "A3", "D4", "F#4", "A4", "E5"], 2.4, 0.3); _s = K.stab(["D4", "F#4", "A4", "D5"], 0.5)
_n = max(len(_p), len(_s)); chord = np.zeros(_n, np.float32); chord[:len(_p)] += _p; chord[:len(_s)] += _s
chord = K.reverb(chord, 0.6, 0.35)
music[S(73.12):] *= np.linspace(1, 0, N - S(73.12))[:, None] ** 8
add(music, chord * 10 ** ((v_db - 14 - 20 * np.log10(np.sqrt((chord[:SR] ** 2).mean()) + 1e-9)) / 20), 73.12)
loud = max(rms_db(sfx, 38.24, 38.7), rms_db(sfx, 52.3, 52.8))
sfx *= 10 ** ((v_db - 6 - loud) / 20)
for nm, (a_, b_) in dict(start=(1.2, 8.2), count=(22.4, 36.0), injustice=(41.0, 47.8), build=(55.1, 65.1), peak=(65.2, 73.1), tail=(73.9, 74.8)).items():
    print(f"  music {nm:9s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
HEAD = float(arg("trim-head", 0))                                         # owner rule: trim ONLY the VO's head/tail silence
H0 = S(HEAD); music, sfx = music[H0:], sfx[H0:]
vtrim = os.path.join(OUTD, "voice.wav"); sf.write(vtrim, vx[H0:].astype(np.float32), SR, subtype="PCM_24"); VOICE = vtrim
print(f"head trim {HEAD:.3f} s (voice itself untouched: only leading silence removed)")
mp, sp = w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VOICE, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]aresample=48000,asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", mp, sp, "| preview ->", mix)

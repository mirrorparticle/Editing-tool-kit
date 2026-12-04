#!/usr/bin/env python3
"""Part 4 SCORE: CHAPTER 5 · THE ALTERNATIVE. A NEW MOOD, quality high, quirk high (owner, 2026-12-04).
The solution chapter sounds bright and playful: 80s SYNTH-POP (octave synth bass, gated snare, FM bells, poly brass),
broken by an 8-bit CHIPTUNE band for the video-game top-up, a cheeky OOM-PAH brass band for "FPTP, made in Britain",
a stadium organ + buzzer for the NZ scoreboard, a dark synthwave scale-jump for the UK, madal for Nepal.
Melody/stingers only in the owner's gaps; one sound ON the hit word; the music stops on punchlines ("still LOST",
"5 seats"). Voice untouched (0.70-83.68: no trim needed).

  python3 p4_score.py --voice vo4.wav --out-dir stems_4/
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_4"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = sf.info(VOICE).duration; N = int(DUR * SR)
sfx = np.zeros((N, 2), np.float32)
vx, vsr = sf.read(VOICE); vx = vx.mean(1) if vx.ndim > 1 else vx
if vsr != SR: vx = ss.resample_poly(vx, SR, vsr)
MASK = K.speech_mask(vx.astype(np.float32), N); GAPS = K.speech_gaps(MASK, 0.3)
def Z(): return np.zeros((N, 2), np.float32)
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
def A(bus): return lambda x, t, pan=0.0: add(bus, x, t, pan)
def gap_lead(bus, phrase, t0, fn, check=True):
    """phrase = [(offset, note, dur, extra)] ; each note only if it sits in the owner's pause"""
    for off, n, d, ex in phrase:
        t = t0 + off
        if not check or K.in_gap(t, d * 0.8, GAPS): add(bus, fn(n, d, ex), t, 0.15)
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))
def rms_db(x, a, b): s_ = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((s_ ** 2).mean()) + 1e-9)
def level(bus, a, b, target):                     # each section is levelled on its own (lesson from 2b)
    r = rms_db(bus, a, b)
    if r < -80: print("  (section empty: not levelled)", a, b); return bus * 0
    return bus * 10 ** ((v_db + target - r) / 20)
def trumpet(n, d, ex): return K.muted_trumpet(n, d, 0.3, fall=(ex == "fall"))
def flute(n, d, ex): return K.bansuri(n, d, 0.32, ex)
SECTIONS = []
# ---- 0.00 continuity: Part 3's question hangs (A-sus), then the curtain ----
a = Z(); SUS = ("A1", "E2", "A2", "D3", "E3", "A3")
add(a, K.strings(SUS, 1.6, 0.25, att=0.02, rel=1.4), 0.0)
SECTIONS.append((K.hall(a, 2.4, 0.26), 0, 1.0, -18))
add(sfx, K.whoosh(0.6, 0.3, 400, 2000), 0.70)                                   # the curtain drops on "So,"
b = Z()
add(b, K.snare_roll(2.0, 0.3, 26), 1.28)                                        # game-show drum roll under the question
add(b, K.synth_pad(("D3", "A3", "E4"), 2.1, 0.12, 0.8, 0.2), 1.2)
for off, ch, d in ((0.0, ("D4", "F#4", "A4"), 0.14), (0.16, ("D4", "F#4", "A4"), 0.14), (0.32, ("E4", "G4", "B4"), 0.14),
                   (0.48, ("F#4", "A4", "D5"), 0.6)):                          # the TA-DA in the gap (3.28 - 4.46)
    add(b, K.poly_brass(ch, d + 0.08, 0.45), 3.30 + off)
add(b, K.fm_bell("D6", 1.0, 0.25), 3.78); add(b, K.crash(0.25) if hasattr(K, "crash") else K.hat(0.3, True), 3.78)
SECTIONS.append((K.hall(b, 1.6, 0.25), 3.28, 4.4, -12))
add(sfx, K.applause(1.6, 0.25), 3.40)

# ---- 4.46 - 17.7 : BASE: synth-pop, the votes pour into seats ----
c = Z(); bpm = 112
K.synthpop(4.46, 15.60, A(c), bpm, 0.55)
K.synthpop(15.60, 17.70, A(c), bpm, 0.3, drums=False)
SECTIONS.append((K.hall(c, 1.3, 0.16), 4.5, 15.5, -15))
gl = np.concatenate([K.chip(n, 0.05, 0.1, 0.5, -2) for n in ("A4", "F#4", "D4", "A3", "F#3", "D3")])     # glug-glug
add(sfx, K.fft_filter(gl, 200, 2500), 8.80, 0.3)
add(sfx, K.fm_bell("A5", 0.8, 0.2), 11.56, -0.2); add(sfx, K.fm_bell("A5", 0.8, 0.2), 13.74, 0.2)      # "30%" ... "30%"
add(sfx, K.thud(0.4), 16.54); add(sfx, K.bell(0.15, 2093), 16.56)                                       # the bin lid: "away"

# ---- 18.0 - 35.9 : BREAK: CHIPTUNE ----
d_ = Z()
add(sfx, K.chip("A2", 0.35, 0.12, 0.5, 24), 18.0)                                # CRT power-on zap
K.chiptune(18.16, 25.90, A(d_), 140, 0.5)
K.chiptune(25.90, 35.20, A(d_), 140, 0.72)
for j in range(10): add(d_, K.blip(["D5", "E5", "F#5", "A5", "B5", "D6", "E6", "F#6", "A6", "B6"][j], 0.12), 26.6 + j * 0.30 + 0.28, 0.2)   # blocks land: a rising scale
add(sfx, K.coin(0.16), 18.16, -0.3); add(sfx, K.coin(0.16), 18.84, 0.3)          # the pins
add(sfx, K.blip("E6", 0.14), 23.14); add(sfx, K.blip("A6", 0.14), 24.82)         # the X marks
add(d_, K.level_up(0.2), 35.30)                                                    # LEVEL COMPLETE, in the gap
SECTIONS.append((d_, 18.2, 35.2, -15))

# ---- 35.9 - 41.9 : the crate: OOM-PAH (MADE IN BRITAIN) ----
e = Z()
K.oompah(36.0, 41.80, A(e), 112, energy=0.5)
SECTIONS.append((K.hall(e, 1.2, 0.18), 36.0, 41.8, -16))
add(sfx, K.thud(0.4), 39.26); add(sfx, K.thud(0.4), 40.42)                        # shipping labels slap on

# ---- 41.92 - 50.1 : the SCOREBOARD: stadium organ + groove; STOP + buzzer on "lost" ----
f = Z()
K.synthpop(41.92, 48.80, A(f), 120, 0.65, chords=K.POP_DARK, arp=False)
for t, ch in ((41.92, ("D4", "F#4", "A4")), (43.74, ("E4", "G4", "B4")), (46.2, ("F#4", "A4", "C#5"))):
    add(f, K.organ(ch, 0.5, 0.35), t, 0.2)                                         # da-da-DA (stadium)
SECTIONS.append((K.hall(f, 1.6, 0.25), 42.0, 48.7, -15))
add(sfx, K.buzzer(0.8, 0.35), 48.94)                                               # "still LOST"

# ---- 50.20 - 57.3 : angry: stomp-stomp-clap; 1993: the groove returns, a bright stab on "change" ----
g = Z(); beat = 60 / 96
for k in range(int((52.6 - 50.2) / beat)):
    t = 50.2 + k * beat
    add(g, K.kick(0.55) if k % 2 == 0 else K.clap(0.5), t, 0)
    if k % 2 == 0: add(g, K.kick(0.45), t + beat * 0.5, 0)
K.synthpop(52.6, 57.30, A(g), 112, 0.6)
add(g, K.poly_brass(("D4", "F#4", "A4", "D5"), 0.5, 0.45), 56.02)
SECTIONS.append((K.hall(g, 1.4, 0.2), 50.2, 57.2, -15))

# ---- 57.36 - 60.0 : "Even Britain": the oom-pah callback; RETURN TO SENDER stamp; whoosh into the jump ----
h = Z()
K.oompah(57.36, 59.60, A(h), 112, energy=0.6)
SECTIONS.append((K.hall(h, 1.2, 0.18), 57.4, 59.6, -15))
add(sfx, K.thud(0.6), 58.12); add(sfx, K.whoosh(0.5, 0.35, 300, 5000), 59.60)

# ---- 60.06 - 72.3 : BREAK: the SCALE JUMP (dark synthwave); stops on "5 seats" ----
i_ = Z()
K.synthpop(60.06, 65.02, A(i_), 118, 0.6, chords=K.POP_DARK)
add(i_, K.riser(1.2, 0.35), 63.82)
K.synthpop(65.02, 67.30, A(i_), 118, 0.85, chords=K.POP_DARK)
add(i_, K.poly_brass(("B3", "D4", "F#4", "B4"), 0.6, 0.5), 65.02)                 # "63%" lands
K.synthpop(67.30, 70.90, A(i_), 118, 0.3, chords=K.POP_DARK, drums=False)        # Reform: thin, the search
for k in range(8): add(i_, K.fm_bell(["B5", "D6", "F#6", "A6"][k % 4], 0.3, 0.08), 69.6 + k * 0.17, 0.3 * (-1) ** k)
SECTIONS.append((K.hall(i_, 1.6, 0.2), 60.1, 67.3, -14))
add(sfx, K.fm_bell("B6", 0.6, 0.22, 7.0, 1.0), 70.98)                              # a tiny 'plink': 5 seats
add(sfx, K.whoosh(0.4, 0.3, 4000, 300), 71.95)

# ---- 72.34 - end : right next door: madal + light synth-pop; an open question into Part 5 ----
j = Z()
add(sfx, K.creak(0.7, 0.3), 73.36)
K.synthpop(74.26, 83.60, A(j), 112, 0.45, drums=False)
beat = 60 / 112
for k in range(int((83.6 - 74.26) / (beat / 2))):
    t = 74.26 + k * beat / 2; pat = [1, 0, 2, 0, 1, 1, 2, 0][k % 8]
    if pat: add(j, K.madal(0.35, pat == 1), t, 0.15)
add(j, K.fm_bell("F#5", 1.0, 0.2), 77.26); add(j, K.fm_bell("A5", 1.0, 0.2), 80.78)    # "165" ... "110"
add(j, K.synth_pad(("G2", "D3", "A3", "E4"), 2.4, 0.2, 0.3, 1.2), 83.68)         # IV add9: no resolution, a question
SECTIONS.append((K.hall(j, 1.6, 0.25), 74.3, 83.6, -16))

# ---- mix ----
music = Z()
for bus, a_, b_, tgt in SECTIONS: music += level(bus, a_, b_, tgt)
music = K.carve(music, MASK, depth_db=7) * 10 ** (4 / 20)           # carve eats ~6 dB: net ~ -14..-18 re voice, like 2a/2b
loud = rms_db(sfx, 48.94, 49.5); sfx *= 10 ** ((v_db - 8 - loud) / 20)
for nm, (a_, b_) in dict(show=(3.3, 4.4), pop=(4.5, 15.5), chip=(18.2, 35.2), oompah=(36, 41.8), score=(42, 48.7), angry=(50.2, 57.2), uk=(60.1, 70.9), nepal=(74.3, 83.6)).items():
    print(f"  music {nm:9s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
f_ = int(0.25 * SR); fade = np.linspace(1, 0, f_)
for x in (music, sfx): x[-f_:] *= fade[:, None]
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("Voice_over_part_4.wav", vx), w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", OUTD)

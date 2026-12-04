#!/usr/bin/env python3
"""Part 3 SCORE: CHAPTER 4 · 1949. A NEW MOOD, the same quality (owner, 2026-12-04: "Music also can be in a different
mood now, but the quality same"). The picture turns into a 1940s NEWSREEL, so the music turns into the 1940s:
newsreel brass + timpani, a noir/swing jazz trio through an 'old radio', boxing-ring bells for the three reasons,
then the film BURNS and we are back in today: a modern jazz-hop beat, a lounge vibraphone gag, and for Ambedkar the
reverent strings + choir + bansuri of our theme (D F# A E F# A B D). Melody only in the owner's gaps; one sound ON the
hit word; the music stops on punchlines. Voice untouched (0.44-123.56: no trim needed).

  python3 p3_score.py --voice vo3.wav --out-dir stems_3/

  time    beat / feeling                       music
  0.00    (continuity) the answer is ...       2b's hanging A-sus strings fade; projector starts; leader ticks 3-2-1
  3.58    CHAPTER 4 · 1949 (ceremony)          newsreel FANFARE: timpani roll -> brass fanfare on our theme's head
  4.50    the Assembly, Baig (period, curious) noir swing trio through an old radio; muted-trumpet licks in the gaps
 14.16    his argument (reason)                 trio lighter; a brass stab on "wins"; the band drops out on "never a fair voice"
 26.78    January 1949 (stubborn)              intertitle sting; walking bass alone; ONE brass punch on "back anyway"
 35.88    "He lost." (the break)               TAPE-STOP to silence; one low piano note + the stamp
 37.30    serious reasons (gravity)            timpani roll under the voice
 40.08    ROUND 1/2/3 (fight)                  ring bell on each round; hard-swing fight groove, a brass hit on each title;
                                               a sad trombone-ish muted 'wah-wah' after "impossible"; crash on "falling";
                                               a padlock click on "lock"; the band thins for DIVISION
 74.60    reasonable fears (fairness)          the band stops; tender solo piano + a soft muted trumpet in the gaps
 78.22    THE END? -> the film burns           film jam + needle rip; then a MODERN jazz-hop beat (we are back today)
 84.80    "It used it." (the reveal)           the beat breaks for a beat, drops back on "used"; a bell ding per card
 93.64    the PR lounge (satire)               lounge vibraphone over a thinner beat; STOP on "for us"
 99.58    25 Nov 1949, Ambedkar (reverence)    strings + choir hush in D, the bansuri theme only in the gaps
116.36    ONE VOTE, ONE VALUE (conviction)     the swell: strings + choir + timpani
119.28    the elephant, 2 crore votes          the jazz-hop beat returns low; on "What was their value?" it stops on an
                                               unresolved A-sus + one muted-trumpet note: the question hangs into Part 4
"""
import os, sys, subprocess
import numpy as np, soundfile as sf, scipy.signal as ss
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems_3"); os.makedirs(OUTD, exist_ok=True)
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

# ---- 0.00 continuity: 2b's question still hangs, then the projector rolls ----
a = Z(); SUS = ("A1", "E2", "A2", "D3", "E3", "A3")
add(a, K.strings(SUS, 3.6, 0.3, att=0.02, rel=2.4), 0.0); add(a, K.choir(SUS[2:], 3.2, 0.16, "a", att=0.02, rel=2.2), 0.0)
SECTIONS.append((K.hall(a, 2.6, 0.26), 0, 3.4, -16))
proj = K.fft_filter(np.concatenate([np.sin(2 * np.pi * 24 * K.t_(2.6)) ** 16]) * K.rng.standard_normal(int(2.6 * SR)), 1500, 7000)
add(sfx, proj * 0.25 * np.minimum(1, K.t_(2.6) / 0.3), 1.0, 0.2)               # projector clatter (under the voice, quiet)
for t in (2.30, 2.73, 3.16): add(sfx, K.tick(0.12, False), t, 0.0)            # leader 3 - 2 - 1

# ---- 3.58 NEWSREEL FANFARE ----
b = Z()
add(b, K.timpani("A1", 0.5, roll=0.55), 3.03)
for off, ch, d in ((0.0, ("D4", "F#4", "A4", "D5"), 0.18), (0.2, ("D4", "F#4", "A4", "D5"), 0.12), (0.34, ("F#4", "A4", "D5", "F#5"), 0.2),
                   (0.56, ("A4", "D5", "F#5", "A5"), 0.75)):
    add(b, K.brass(ch, d + 0.1, 0.5), 3.58 + off, 0.0)
add(b, K.brass(("D3", "A3", "D4"), 1.2, 0.35, swell=False), 4.14)
SECTIONS.append((K.hall(b, 2.2, 0.3), 3.5, 4.5, -12))

# ---- 4.50 - 35.88 : noir swing, through an old radio ----
c = Z(); lc = Z(); bpm = 132
K.swing(4.40, 14.16, A(c), bpm, 0.55, K.JAZZ_NOIR)
K.swing(14.16, 23.26, A(c), bpm, 0.42, K.JAZZ_NOIR, comp=True)
add(c, K.brass(("D4", "F#4", "A4"), 0.3, 0.3), 21.84)                         # "biggest group WINS"
K.swing(23.26, 26.70, A(c), bpm, 0.2, [K.JAZZ_NOIR[3]], drums=False, comp=False)   # "never a fair voice": band drops out
add(c, K.jpiano(("D3", "F3", "A3"), 0.6, 0.3), 26.78)                         # intertitle sting
K.swing(27.6, 33.4, A(c), bpm, 0.3, K.JAZZ_NOIR, drums=False, comp=False)    # walking bass alone: stubborn
K.swing(33.4, 36.6, A(c), bpm, 0.65, K.JAZZ_NOIR)
add(c, K.brass(("D3", "A3", "D4", "F4"), 0.5, 0.5), 33.50)                    # "brought it BACK"
gap_lead(lc, [(0.0, "A4", 0.22, None), (0.22, "D5", 0.22, None), (0.44, "F5", 0.5, "fall")], 3.58 + 0.0, trumpet)   # (guarded by gaps)
gap_lead(lc, [(0.0, "D5", 0.2, None), (0.2, "F5", 0.2, None), (0.4, "A5", 0.45, None)], 7.70, trumpet)
gap_lead(lc, [(0.0, "E5", 0.2, None), (0.2, "F5", 0.2, None), (0.4, "A5", 0.2, None), (0.6, "Bb5", 0.5, "fall")], 13.30, trumpet)
gap_lead(lc, [(0.0, "A4", 0.3, None), (0.3, "F4", 0.5, None)], 15.70, trumpet)
gap_lead(lc, [(0.0, "D5", 0.25, None), (0.25, "C5", 0.25, None), (0.5, "A4", 0.6, "fall")], 25.70, trumpet)
cc = c + lc * 0.8
cc = K.old_radio(cc, 0.85, 0.012)
tsx = K.tape_stop(cc[S(35.62):S(36.6)].mean(1), 0.55)                        # TAPE-STOP on "He lost."
cc = window(cc, 4.4, 35.62, 0.4, 0.01)
add(cc, tsx[:int(0.55 * SR)], 35.62)
SECTIONS.append((K.hall(cc, 1.4, 0.18), 4.5, 26.7, -14))

add(sfx, K.piano("D2", 2.4, 0.5), 35.98); add(sfx, K.thud(0.7), 35.98)        # "He LOST.": one low note + the stamp

# ---- 37.30 - 74.60 : THREE ROUNDS ----
d_ = Z(); ld = Z()
add(d_, K.timpani("D2", 0.45, roll=2.6), 37.40)
for r0, w0, r1, en in ((40.08, 40.94, 51.64, 0.78), (51.64, 52.84, 61.26, 0.72), (61.26, 62.12, 74.40, 0.5)):
    add(sfx, K.ring_bell(0.45, 2), r0, 0.0)                                   # ROUND n
    add(d_, K.brass(("D4", "F4", "A4", "C5"), 0.35, 0.5), w0)                 # the title slam
    add(d_, K.timpani("D2", 0.5), w0)
    K.swing(w0 + 0.3, r1 - 0.25, A(d_), 152, en, K.JAZZ_NOIR)
gap_lead(ld, [(0.0, "A4", 0.35, None), (0.35, "Ab4", 0.35, None), (0.7, "G4", 0.35, None), (1.05, "F#4", 0.7, "fall")], 50.84, trumpet, check=False)  # wah-wah-wah-waah
add(sfx, K.boom(1.0, 0.25), 59.46); add(sfx, K.paper_tick(0.5), 59.50); add(sfx, K.paper_tick(0.4), 59.62); add(sfx, K.paper_tick(0.4), 59.78)   # "FALLING"
add(sfx, K.tick(0.35, False), 66.64); add(sfx, K.thud(0.35), 66.70)        # padlock: "LOCK"
dd = d_ + ld * 0.9
dd = K.old_radio(dd, 0.75, 0.012)
SECTIONS.append((K.hall(dd, 1.6, 0.2), 41.2, 51.6, -13))

# ---- 74.60 reasonable fears: tender ----
e = Z()
for t, ch in ((74.60, ("D3", "F#3", "A3", "C#4", "E4")), (76.30, ("B2", "D3", "F#3", "A3", "C#4"))):
    for i, n in enumerate(ch): add(e, K.piano_dry(n, 2.2, 0.16), t + 0.04 * i, -0.2 + 0.1 * i)
gap_lead(e, [(0.0, "F#4", 0.5, None)], 76.0, lambda n, d, ex: K.muted_trumpet(n, d, 0.22, bend_in=True))
gap_lead(e, [(0.0, "A4", 0.4, None), (0.4, "E4", 0.6, None)], 77.72, lambda n, d, ex: K.muted_trumpet(n, d, 0.22))
e = K.old_radio(e, 0.5, 0.01)
SECTIONS.append((K.hall(e, 2.4, 0.35), 74.6, 78.2, -17))

# ---- 78.22 THE END? -> burn -> today: modern jazz-hop ----
add(sfx, K.needle_rip(K.fft_filter(K.rng.standard_normal(SR), 300, 4000) * 0.3, 0.38, 0.5), 78.30)
add(sfx, K.whoosh(0.9, 0.35, 200, 2500), 78.55); add(sfx, K.crackle(0.8, 0.25), 78.6)   # the film burns
f = Z()
K.hiphop_beat(79.40, 84.70, A(f), bpm=88, energy=0.65, chords=K.JAZZ_BRIGHT)
K.hiphop_beat(85.22, 93.50, A(f), bpm=88, energy=0.72, chords=K.JAZZ_BRIGHT)
for t, n in ((86.56, "A5"), (91.28, "B5"), (92.40, "D6")): add(sfx, K.bell_hook(n, 0.5, 0.22), t, 0.2)    # one ding per PR card
SECTIONS.append((K.hall(f, 1.2, 0.12), 79.4, 93.5, -15))
add(sfx, K.scratch(f[S(80):S(81)].mean(1), 0.32, 0.35), 85.00)                 # drop back in on "used"

# ---- 93.64 the PR LOUNGE: vibraphone; STOP on "for us" ----
g = Z()
K.hiphop_beat(93.50, 97.50, A(g), bpm=88, energy=0.45, chords=K.JAZZ_BRIGHT, bass=True, keys=False)
for i, (o, n) in enumerate(((0.0, "F#5"), (0.36, "A5"), (0.72, "C#6"), (1.1, "E6"), (1.84, "D6"), (2.2, "B5"), (2.56, "A5"), (2.9, "F#5"))):
    add(g, K.vibes(n, 0.9, 0.2), 93.64 + o, 0.25)
g = window(g, 93.5, 97.54, 0.05, 0.02)
SECTIONS.append((K.hall(g, 1.8, 0.25), 93.6, 97.5, -16))
add(sfx, K.scratch(g[S(95):S(96)].mean(1), 0.3, 0.4), 97.54)                  # the rope: "for US"

# ---- 99.58 Ambedkar: reverence ----
h = Z(); lh = Z()
for t0, t1, ch in ((99.40, 106.6, ("D2", "A2", "D3", "F#3", "A3")), (106.6, 111.0, ("B1", "F#2", "B2", "D3", "F#3")),
                   (111.0, 116.3, ("G1", "D2", "G2", "B2", "D3"))):
    add(h, K.strings(ch, t1 - t0 + 0.8, 0.2, att=1.2, rel=1.0, bright=3000), t0)
    add(h, K.choir(ch[2:], t1 - t0 + 0.6, 0.1, "o", att=1.5, rel=1.0), t0)
add(h, K.tanpura(("A2", "D3", "D3", "D2"), 16.0, 0.1), 99.6)
gap_lead(lh, [(0.0, "D5", 0.25, "C#5"), (0.25, "F#5", 0.4, None)], 101.90, flute, check=False)    # placed by hand inside
gap_lead(lh, [(0.0, "E5", 0.25, None), (0.25, "F#5", 0.3, None)], 106.04, flute, check=False)      # the owner's pauses
gap_lead(lh, [(0.0, "A5", 0.4, None), (0.4, "B5", 0.7, "A5")], 115.00, flute, check=False)
SECTIONS.append((K.hall(h, 3.0, 0.3), 100.0, 115.0, -18))
SECTIONS.append((K.hall(lh, 3.2, 0.42, seed=5), 101.0, 116.0, -20))
# 116.36 ONE VOTE, ONE VALUE: the swell
i_ = Z(); W1 = ("D2", "A2", "D3", "F#3", "A3", "E4")
add(i_, K.strings(W1, 3.0, 0.3, att=0.05, rel=1.4, bright=4500), 116.36); add(i_, K.choir(W1[2:], 3.0, 0.2, "a", att=0.08), 116.36)
add(i_, K.strings(("D4", "F#4", "A4", "D5"), 1.8, 0.2, att=0.05, rel=1.0, bright=8000), 117.44, 0.3)
add(i_, K.timpani("D2", 0.6), 116.36); add(i_, K.timpani("A1", 0.6), 117.44)
SECTIONS.append((K.hall(i_, 2.8, 0.3), 116.4, 118.6, -16))

# ---- 119.28 callback: the elephant; the question hangs ----
j = Z()
K.hiphop_beat(119.28, 122.70, A(j), bpm=88, energy=0.5, chords=K.JAZZ_BRIGHT, keys=True)
add(j, K.strings(SUS, 2.2, 0.26, att=0.02, rel=1.4), 122.76); add(j, K.choir(SUS[2:], 2.0, 0.16, "a", att=0.05), 122.76)
add(j, K.muted_trumpet("B4", 0.9, 0.3, fall=False), 123.56, 0.15)              # after the last word: unresolved
SECTIONS.append((K.hall(j, 2.0, 0.2), 119.3, 122.7, -15))
add(sfx, K.boom(1.2, 0.35), 123.26)                                            # VALUE: 0

# ---- mix ----
music = Z()
for bus, a_, b_, tgt in SECTIONS: music += level(bus, a_, b_, tgt)
music = K.carve(music, MASK, depth_db=7) * 10 ** (4 / 20)           # carve eats ~6 dB: net ~ -14..-18 re voice, like 2a/2b
loud = rms_db(sfx, 35.98, 36.4); sfx *= 10 ** ((v_db - 8 - loud) / 20)
for nm, (a_, b_) in dict(cont=(0, 3.4), fanfare=(3.5, 4.5), noir=(4.5, 26.7), jan=(27.6, 35.5), rounds=(41.2, 74.4), fears=(74.6, 78.2),
                         today=(79.4, 93.5), lounge=(93.6, 97.5), ambedkar=(100, 115), onevote=(116.4, 118.6), elephant=(119.3, 124)).items():
    print(f"  music {nm:9s} {rms_db(music, a_, b_) - v_db:6.1f} dB re voice")
f_ = int(0.25 * SR); fade = np.linspace(1, 0, f_)
for x in (music, sfx): x[-f_:] *= fade[:, None]
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("Voice_over_part_3.wav", vx), w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", OUTD)

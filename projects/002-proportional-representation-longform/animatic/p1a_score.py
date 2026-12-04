#!/usr/bin/env python3
"""Part 1a SCORE: groove + sound design, 100 % synthesized (tools/sound_kit.py) = copyright-free.

  python3 p1a_score.py --voice vo_breath.wav --out-dir stems/      -> music.wav, sfx.wav, mix_preview.wav

Times are OUTPUT times (after the breathing space). Design rules (owner, 2026-12-03):
  modern + varied (scratch, tape-stop, riser, sub drop), a rhythm you can't stop listening to, SPARING (every
  sound earns its place), and the landing pauses stay silent: the music STOPS on the punchlines.
Sections (100 BPM, D "Bhairav" colour: D Eb F# G A Bb C#). DESI LO-FI: tabla keherwa, tanpura, sitar (meend),
tape wobble + crackle. HOOK at 0.0: the TV switches on (clunk, static, CRT bwong), "2014" lands on a tabla dha.
  A 0.00-2.95  TV        pluck motif through a tiny TV speaker, vinyl crackle, soft kick
    2.20-3.55            riser + reverse swell -> dive whoosh -> DROP at 3.55 (before "walked")
  C 3.55-6.70  groove    kick / clap / swung hats / 808 / pluck; STOP DEAD on the press -> BEEP alone -> silence
  D 8.70-11.16 scratch-in, lighter groove (no clap), plinks as the dots pour; TAPE-STOP on "Sri Lanka" -> silence
  E 13.36-15.30 half-time, dark pad, arpeggio climbing as the seats fill; HARD STOP + sub BOOM on "0" -> silence
  F 17.92-20.20 clock ticks, stab on "Not 2." / "Not 1.", swish on each chair yank
    20.20        needle-rip scratch on "0." -> thud as the elephant lands -> silence, soft typewriter
"""
import os, sys, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../tools"))
import sound_kit as K

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
VOICE, OUTD = arg("voice"), arg("out-dir", "stems"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR; DUR = sf.info(VOICE).duration + 0.3; N = int(DUR * SR)
music = np.zeros((N, 2), np.float32); sfx = np.zeros((N, 2), np.float32)

DESIGN_BREATHS = [(7.09, 8.03, 0.8), (10.86, 12.25, 0.3), (15.23, 15.84, 0.7)]   # timeline the cues below were written on
BREATHS = [tuple(float(v) for v in b.split(":")) for b in (arg("breaths") or "").split(",") if b]   # owner rule: none
def _warp(t, B):                                       # padded timeline -> original voice time
    off = 0.0
    for a, b, x in B:
        if t < a + off: return t - off
        if t < b + off + x: return a + (t - a - off) * (b - a) / (b - a + x)
        off += x
    return t - off
def _unwarp(t, B):
    off = 0.0
    for a, b, x in B:
        if t < a: return t + off
        if t < b: return a + off + (t - a) * (b - a + x) / (b - a)
        off += x
    return t + off
def T(t): return _unwarp(_warp(t, DESIGN_BREATHS), BREATHS)
def add(bus, x, t, pan=0.0, gain=1.0):
    t = T(t); x = np.asarray(x, np.float32); x = K.stereo(x, pan) if x.ndim == 1 else x
    s = int(t * SR); e = min(N, s + len(x))
    if s < N: bus[s:e] += x[:e - s] * gain

BPM = 100; STEP = 60 / BPM / 4                         # 16th note
def swing(step): return step * STEP + (0.18 * STEP if step % 2 else 0)
MOTIF = [(0, "D5"), (3, "A4"), (6, "F#4"), (8, "G4"), (10, "A4"), (14, "Eb5"),
         (16, "D5"), (19, "C#5"), (22, "Bb4"), (24, "A4"), (27, "F#4"), (28, "G4")]
BASS = [(0, "D2"), (7, "D2"), (10, "A1"), (16, "D2"), (23, "F#2"), (26, "G2")]

KEHERWA = {0: "dha", 2: "ge", 4: "na", 6: "tin", 8: "na", 10: "ka", 12: "dhin", 14: "na"}   # 8-beat theka on 8ths
MEEND = {14: "D5", 19: "D5", 27: "G4"}                 # sitar notes that slide in from a neighbour (from-note)
def groove(bus, t0, t1, kick_=True, clap_=True, hats=True, bass=True, plk=True, pgain=0.5, tabla_=True):
    """desi lo-fi: lo-fi kick + soft snare, tabla keherwa, light hats, 808, sitar motif (with meend slides)"""
    t0, t1 = T(t0), T(t1)
    bars = int((t1 - t0) / (32 * STEP)) + 2
    for b in range(bars):
        for st in range(32):
            t = t0 + b * 32 * STEP + swing(st)
            if t >= t1: return
            if kick_ and st % 16 in (0, 7, 10): _add(bus, K.kick(0.8), t)
            if clap_ and st % 16 in (4, 12): _add(bus, K.clap(0.32), t, 0.05)
            if hats and st % 4 == 2: _add(bus, K.hat(0.10), t, 0.35)
            if tabla_ and st % 16 in KEHERWA: _add(bus, K.tabla(KEHERWA[st % 16], "D4", 0.42), t, -0.2)
            if tabla_ and st % 32 == 31: _add(bus, K.tabla("te", "D4", 0.3), t, -0.2); _add(bus, K.tabla("te", "D4", 0.25), t + STEP / 2, -0.2)
        for st, n in BASS:
            t = t0 + b * 32 * STEP + swing(st)
            if bass and t < t1: _add(bus, K.sub808(n, 0.45, 0.45), t)
        for st, n in MOTIF:
            t = t0 + b * 32 * STEP + swing(st)
            if plk and t < t1: _add(bus, K.sitar(n, 1.0, pgain * 1.6, MEEND.get(st)), t, -0.25 + 0.5 * (st % 3) / 2)

def _add(bus, x, t, pan=0.0, gain=1.0):                 # raw time (already mapped)
    x = np.asarray(x, np.float32); x = K.stereo(x, pan) if x.ndim == 1 else x
    s = int(t * SR); e = min(N, s + len(x))
    if s < N: bus[s:e] += x[:e - s] * gain
def S(t): return int(T(t) * SR)                         # sample index of a (design) time
def cut(bus, t, fade=0.02):                           # hard stop: everything after t is silent
    s = S(t); f = int(fade * SR); bus[s:s + f] *= np.linspace(1, 0, f)[:, None][:len(bus[s:s + f])]; bus[s + f:] = 0

# ---- A: the TV (through a tiny speaker) ----
tv = np.zeros((N, 2), np.float32)
groove(tv, 0.30, 3.4, kick_=False, clap_=False, hats=False, bass=False, pgain=0.55)
add(tv, K.tanpura(("A2", "D3", "D3", "D2"), 3.4, 0.35), 0.25)
add(tv, K.crackle(3.4, 0.06), 0.25)
tv_m = K.tv_speaker(tv.mean(1)); music += 5.0 * K.stereo(tv_m * np.r_[np.ones(int(3.0 * SR)), np.linspace(1, 0, int(0.55 * SR)), np.zeros(N)][:N])
add(sfx, K.tv_power_on(0.9), 0.0)                      # THE HOOK: the TV switches on (clunk, static, CRT bwong)
add(sfx, K.tabla("dha", "D3", 0.9), 0.40); add(sfx, K.boom(0.7, 0.35), 0.40)   # "2014" slams in
add(sfx, K.riser(1.35, 0.32), 2.20)
add(sfx, K.reverse_swell(0.7, 0.28), 2.85)
add(sfx, K.whoosh(0.6, 0.35, 250, 4000), 2.98, -0.4)   # through the glass

# ---- C: the drop ----
c = np.zeros((N, 2), np.float32); groove(c, 3.55, 6.70); cut(c, 6.70); music += c
add(sfx, K.boom(0.8, 0.45), 3.55)                      # weight under the drop
add(sfx, K.whoosh(0.45, 0.18, 400, 2500), 4.85, 0.5)   # queue photo flies onto the desk (soft)
add(sfx, K.beep(0.7, 1250, 0.32), 6.72)                # the EVM, alone in the silence

# ---- D: scratch back in, the pour, tape-stop ----
d = np.zeros((N, 2), np.float32); groove(d, 8.88, 12.0, clap_=False, pgain=0.42)
src = np.concatenate([K.stab(["D4", "F#4", "A4"], 1.0), K.stab(["A3", "D4", "F#4"], 1.0)])   # bright "ahh" stab to scratch
_add(sfx, K.scratch(src, 0.32, 1.0), T(8.88) - 0.32)             # the record scratches back in under "That's"
pour = d.copy(); pour[:S(8.88)] = 0; pour[S(11.16):] = 0
seg = d[S(11.16):S(11.16) + int(0.74 * SR)].mean(1); ts = K.tape_stop(seg, 0.62)
music += pour; add(music, ts, 11.16)
scale = ["D5", "Eb5", "F#5", "G5", "A5", "Bb5", "C#6", "D6"]
for k, t in enumerate(np.arange(T(9.35), T(11.1), 0.125)):   # plinks while the dots pour (climbing)
    _add(sfx, K.pluck(scale[min(7, k // 2)], 0.35, 0.16, 0.9), t, np.sin(k) * 0.6)

# ---- E: parliament, half-time ----
e = np.zeros((N, 2), np.float32)
for b in range(4):
    t = 13.36 + b * 16 * STEP * 2
    if t < 15.30:
        add(e, K.kick(0.9), t); add(e, K.clap(0.45), t + 16 * STEP)
        add(e, K.sub808("D2", 0.9, 0.5), t)
        for k, bol in ((4, "ge"), (8, "tin"), (12, "na"), (20, "ge"), (24, "tin"), (28, "ka")):
            if t + k * STEP < 15.30: add(e, K.tabla(bol, "D4", 0.35), t + k * STEP, -0.2)
add(e, K.pad(["D3", "F#3", "A3", "C#4"], 2.2, 0.14), 13.36); add(e, K.tanpura(("A2", "D3", "D3", "D2"), 2.0, 0.3), 13.36)
arp = ["D4", "F#4", "A4", "D5", "F#5", "A5", "D6"]
for k, t in enumerate(np.arange(T(13.42), T(14.6), 0.17)): _add(e, K.pluck(arp[k % 7], 0.4, 0.22, 0.8), t, -0.3 + 0.1 * k)
cut(e, 15.30); music += e
add(sfx, K.boom(1.8, 0.85), 15.30)                     # "0" MPs: one deep hit, then let it hang

# ---- F: Not 2. Not 1. 0. ----
for k, t in enumerate(np.arange(T(17.92), T(20.15), 2 * STEP)): _add(sfx, K.tick(0.3, k % 2 == 0), t, 0.2)  # tension clock
add(sfx, K.stab(["D3", "F#3", "A3"], 1.1), 18.00)
add(sfx, K.swish(0.6), 18.25, 0.6)
add(sfx, K.stab(["C#3", "E3", "G3"], 1.1), 19.08)
add(sfx, K.swish(0.6), 19.25, 0.6)
rip_src = np.concatenate([K.stab(["D4", "G4", "Bb4"], 1.0), K.stab(["D4", "F#4", "A4"], 1.0)])
add(sfx, K.needle_rip(rip_src, 0.38, 1.0), 20.18)     # "0."
add(sfx, K.thud(0.8), 20.42)                           # the elephant hits the floor
for k, t in enumerate([21.1, 21.22, 21.31, 21.47, 21.58, 21.72, 21.8, 21.95]): add(sfx, K.type_click(0.12), t)

# ---- write stems + preview mix (voice untouched; music ducks under the voice) ----
music = (K.hall(K.lofi(music, 0.0, 16000, 0.004), 1.6, 0.14) if os.environ.get("MODERN") else K.lofi(music)).astype(np.float32)   # MODERN (remaster 2026-12-04): no tape wobble, open top, short hall
for a_, b_ in ((6.72, 8.86), (15.32, 17.9), (11.80, 13.34)):   # keep the hard stops hard after the tape bus
    music[S(a_):S(b_)] = 0
# levels are set RELATIVE TO THE VOICE (which is never touched): music bed ~15 dB under the speech,
# the loudest SFX hits ~6 dB under it, so the voice always leads.
import scipy.signal as ss
vx, vsr = sf.read(VOICE); vx = vx.mean(1) if vx.ndim > 1 else vx
if vsr != SR: vx = ss.resample_poly(vx, SR, vsr)
fr = int(0.05 * SR); rms = np.sqrt((vx[: len(vx) // fr * fr].reshape(-1, fr) ** 2).mean(1))
v_db = 20 * np.log10(np.sqrt((rms[rms > np.percentile(rms, 60)] ** 2).mean()))     # speech level
def rms_db(x, a, b): seg = x[S(a):S(b)].mean(1); return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9)
music *= 10 ** ((v_db - 15 - rms_db(music, 3.6, 6.6)) / 20)
loud = max(rms_db(sfx, 15.3, 15.9), rms_db(sfx, 20.18, 20.8), rms_db(sfx, 3.55, 3.9))
sfx *= 10 ** ((v_db - 6 - loud) / 20)
print(f"voice speech level {v_db:.1f} dBFS -> music bed {v_db - 15:.1f}, loudest SFX {v_db - 6:.1f}")
def w(name, x):
    sf.write(os.path.join(OUTD, name), np.clip(x, -1, 1), SR, subtype="PCM_24"); return os.path.join(OUTD, name)
mp, sp = w("music.wav", music), w("sfx.wav", sfx)
mix = os.path.join(OUTD, "mix_preview.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VOICE, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]aresample=48000,asplit=2[v][key];"
                "[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]",
                "-map", "[a]", "-c:a", "pcm_s24le", mix], check=True)
print("stems ->", mp, sp, "| preview mix ->", mix)

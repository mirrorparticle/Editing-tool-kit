#!/usr/bin/env python3
"""REMASTER audio of the early parts: the same compositions, a modern finish like Parts 3-6, and a SOUND BREAK on
every visual break of remaster_early.py (each different, then the groove comes back).

  python3 remaster_audio.py --part 1b --music music.wav --sfx sfx.wav --voice vo.wav --out-dir stems_v2/

Modern finish (music bus): 30 Hz high-pass, a smile EQ (+sub, -mud, +air), M/S width on the top, soft parallel
saturation, short glue hall; level matched to the old bed so the mix balance stays as approved.
Sound breaks:  PHOTO = the band goes under water (low-pass) + whoosh in/out + a reverse swell back
               ZOOM  = crash whoosh + sub hit, the bed dips;     FREEZE = DJ scratch, the music STOPS, scratch back in
               TEXT  = tape-stop into silence + one sub;        FLIP = the music spins down and back (varispeed)
               FINISH = camera shutter + scratch, silence.      Voice untouched.
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../tools"))
import sound_kit as K
def ffilt(x, lo, hi): return np.stack([K.fft_filter(x[:, c], lo, hi) for c in range(2)], 1) if x.ndim == 2 else K.fft_filter(x, lo, hi)

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
PART, OUTD = arg("part"), arg("out-dir"); os.makedirs(OUTD, exist_ok=True)
SR = K.SR
def load(p):
    x, sr = sf.read(p, dtype="float32", always_2d=True)
    if sr != SR:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    return x if x.shape[1] == 2 else np.repeat(x, 2, 1)
music, sfx, vo = load(arg("music")), load(arg("sfx")), load(arg("voice"))
N = len(music); sfx = np.pad(sfx, ((0, max(0, N - len(sfx))), (0, 0)))[:N]; vo = np.pad(vo, ((0, max(0, N - len(vo))), (0, 0)))[:N]
BREAKS = json.loads(subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "remaster_early.py"),
                                    "--part", PART, "--assets", ".", "--list"], capture_output=True, text=True).stdout)
def S(t): return int(np.clip(t * SR, 0, N))
def rms(x): return float(np.sqrt((x ** 2).mean()) + 1e-9)

# ---------- modern finish ----------
def eq(x):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)[:, None]
    g_db = (-24 * np.clip((30 - f) / 30, 0, 1)                       # high-pass ~30 Hz
            + 2.5 * np.exp(-((np.log2(np.maximum(f, 1) / 70)) ** 2) / 0.6)   # sub
            - 2.0 * np.exp(-((np.log2(np.maximum(f, 1) / 320)) ** 2) / 0.5)  # mud
            + 3.5 / (1 + np.exp(-(f - 9000) / 1500)))                # air
    return np.fft.irfft(X * 10 ** (g_db / 20), n=len(x), axis=0).astype(np.float32)
ref = rms(music)
m = eq(music)
mid, side = (m[:, 0] + m[:, 1]) / 2, (m[:, 0] - m[:, 1]) / 2
side = side + 0.4 * K.fft_filter(side, 900, None); m = np.stack([mid + side, mid - side], 1)
pk = np.abs(m).max() + 1e-9; m = 0.75 * m + 0.25 * np.tanh(2.2 * m / pk) * pk / 2.2 * 1.6
m = K.hall(m, 1.3, 0.08).astype(np.float32)[:N]
m *= ref / rms(m)

# ---------- sound breaks ----------
v_db = 20 * np.log10(rms(vo[np.abs(vo).mean(1) > 0.01]))
fx = np.zeros_like(m)
def add(x, t, g_db=-8.0):
    if x.ndim == 1: x = np.stack([x, x], 1)
    x = x * 10 ** ((v_db + g_db - 20 * np.log10(rms(x[: SR // 3]) + 1e-9)) / 20)
    a = S(t); b = min(N, a + len(x)); fx[a:b] += x[: b - a]
def env(a, b, ramp=0.12, floor=0.0):                                 # 1 outside [a,b], floor inside, smooth ramps
    e = np.ones(N, np.float32); r = int(ramp * SR); ia, ib = S(a), S(b)
    e[ia:ib] = floor
    e[max(0, ia - r):ia] = np.linspace(1, floor, ia - max(0, ia - r)); e[ib:min(N, ib + r)] = np.linspace(floor, 1, min(N, ib + r) - ib)
    return e[:, None]
for B in BREAKS:
    k, a, b = B["k"], B["a"], B["b"]
    if k == "PHOTO":
        lp = ffilt(m, None, 650) * 1.25; e = env(a + 0.05, b - 0.2, 0.18); m = m * e + lp * (1 - e)
        add(K.whoosh(0.45, 0.4, 300, 3500), a - 0.15, -12); add(K.whoosh(0.4, 0.35, 3500, 400), b - 0.3, -14)
        add(K.reverse_swell(0.7, 0.3), b - 0.7, -16)
    elif k == "ZOOM":
        add(K.whoosh(0.3, 0.5, 400, 5000), a - 0.05, -9); add(K.boom(0.9, 0.6), a + 0.25, -10)
        add(K.whoosh(0.3, 0.4, 5000, 400), b - 0.3, -15); m = m * env(a + 0.3, b - 0.3, 0.1, 0.55)
    elif k in ("FREEZE", "FINISH"):
        src = m[S(a) - SR:S(a), :].mean(1)
        if k == "FINISH": add(K.tick(0.6, True), a, -6); add(K.tick(0.5, False), a + 0.05, -8)
        add(K.scratch(src, 0.3, 0.9), a - 0.05, -9); m = m * env(a + 0.08, b - 0.05, 0.05)
        add(K.scratch(m[S(b):S(b) + SR, :].mean(1), 0.28, 0.7), b - 0.3, -12)
    elif k == "TEXT":
        ts = K.tape_stop(m[S(a) - SR // 2:S(a) + SR, :].mean(1), 0.5)
        m = m * env(a - 0.5, b - 0.1, 0.02); add(ts, a - 0.5, -12); add(K.sub808("D1", 0.9, 0.8), a + 0.08, -9)
        add(K.reverse_swell(0.6, 0.3), b - 0.6, -14)
    elif k == "FLIP":
        d = b - a; seg = m[S(a):S(b), :].mean(1); tt = np.arange(len(seg)) / SR
        rate = 1 - 0.35 * np.sin(np.pi * np.clip(tt / d, 0, 1))      # spins down, then back up
        y = K.varispeed(np.concatenate([seg, seg]), np.concatenate([[0], rate[1:]]))[:len(seg)]
        m[S(a):S(a) + len(y)] = np.stack([y, y], 1) * 0.9
        add(K.whoosh(0.35, 0.4, 2500, 300), a, -12); add(K.whoosh(0.35, 0.4, 300, 2500), b - 0.35, -12)

sfx = sfx + fx
def w(name, x): p = os.path.join(OUTD, name); sf.write(p, np.clip(x, -1, 1), SR, subtype="PCM_24"); return p
vp, mp, sp = w("voice.wav", vo), w("music.wav", m), w("sfx.wav", sfx)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vp, "-i", mp, "-i", sp, "-filter_complex",
                "[0:a]asplit=2[v][key];[1:a][key]sidechaincompress=threshold=0.02:ratio=3:attack=20:release=300[md];"
                "[v][md][2:a]amix=inputs=3:normalize=0:duration=first[a]", "-map", "[a]", "-c:a", "pcm_s24le",
                os.path.join(OUTD, "mix_preview.wav")], check=True)
print(PART, "breaks", [(B["k"], B["a"]) for B in BREAKS], "->", OUTD)

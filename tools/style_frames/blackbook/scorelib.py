"""scorelib.py - shared helpers for the Black Book scores (everything synthesized by tools/sound_kit.py = copyright-free)."""
import sys, os, json, wave, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..'))
import sound_kit as k
SR = k.SR
rng = np.random.default_rng(21)
def timeline(short): return json.load(open(os.path.join(HERE, 'timeline.json')))[short]
def add(b, x, at, g=1.0):
    s = int(at * SR)
    if s < 0: x = x[-s:]; s = 0
    m = min(len(b) - s, len(x))
    if m > 0: b[s:s + m] += x[:m] * g
def env(d, a, r):
    tt = np.arange(int(d * SR)) / SR; return np.minimum(1, tt / max(a, 1e-4)) * np.clip((d - tt) / max(r, 1e-4), 0, 1)
def noise(d, lo, hi): return k.fft_filter(rng.standard_normal(int(d * SR)), lo, hi)
def ramp(t, a, b): return np.clip((t - a) / (b - a), 0, 1)
def key_strike(gain=1.0):
    """one typewriter key: the key click, the typebar slapping the platen (a short woody knock), a tiny ring of the bell-metal"""
    d = 0.18; tt = np.arange(int(d * SR)) / SR
    click = k.fft_filter(rng.standard_normal(len(tt)), 1800, 7000) * np.exp(-tt / 0.003)
    slap = np.zeros(len(tt)); o = int(0.012 * SR)
    slap[o:] = (k.fft_filter(rng.standard_normal(len(tt) - o), 250, 3000) * np.exp(-np.arange(len(tt) - o) / SR / 0.012) * 1.6
               + np.sin(2 * np.pi * 210 * np.arange(len(tt) - o) / SR) * np.exp(-np.arange(len(tt) - o) / SR / 0.02))
    ring = np.sin(2 * np.pi * 2650 * tt) * np.exp(-tt / 0.05) * 0.06
    return (click * 0.7 + slap + ring) * gain * 0.6
def write(path, L, R, peak=0.89):
    st = np.stack([L, R], 1); st = st / (np.abs(st).max() + 1e-9) * peak
    w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

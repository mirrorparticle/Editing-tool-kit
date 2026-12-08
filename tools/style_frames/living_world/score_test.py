#!/usr/bin/env python3
"""score_test.py <out.wav> - sound for the living-world test (10 s, synthesized). The wind leads, the music is light.
0-3.4 rush through the grass (close wind, blades whipping the lens) | 3.4 cut wide: open gusty wind, leaves rustle,
music arrives (warm major pad + sparse plucks) | 6.8 cut to the figure: wind drops, the tune opens, one high note."""
import sys, os, numpy as np, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import sound_kit as k
SR, D = k.SR, 10.0; n = int(D * SR); t = np.arange(n) / SR
rng = np.random.default_rng(3)
def add(b, x, at, g=1.0):
    s = int(at * SR); m = min(len(b) - s, len(x)); b[s:s + m] += x[:m] * g
def gusts(rate, depth, ph=0.0):                      # slow random-ish swell, like the grass waves
    return 1 - depth + depth * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t + ph)) ** 2 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.31 * t))
wind_lo = k.fft_filter(rng.standard_normal(n), 80, 700) * gusts(0.38, 0.7)
wind_hi = k.sweep_bp(rng.standard_normal(n), 900, 2600, 3.0) * gusts(0.38, 0.8, 0.6)       # the whistle
rustle = k.fft_filter(rng.standard_normal(n), 2500, 9000) * gusts(0.9, 0.9, 1.3)
close = np.where(t < 3.4, 1.0, np.where(t < 6.8, 0.65, 0.45))       # close, then open, then hushed
wind = (wind_lo * 0.9 + wind_hi * 0.35) * close + rustle * np.where(t < 3.4, 0.35, 0.22)
for at in np.arange(0.15, 3.3, 0.37):                                # blades whipping past the lens
    add(wind, k.swish(0.12 + 0.08 * rng.random()), at + 0.05 * rng.random())
fx = np.zeros(n)
add(fx, k.whoosh(0.55, 0.3, 300, 2500), 3.05); add(fx, k.whoosh(0.5, 0.2, 400, 3000), 6.5)
mus = np.zeros(n)
add(mus, k.pad(("D3", "A3", "F#4"), 3.5, 0.5), 3.3); add(mus, k.pad(("B2", "F#3", "D4"), 3.4, 0.5), 6.6)
for at, nt in [(3.45, "A4"), (4.3, "F#4"), (4.75, "D5"), (5.6, "E5"), (6.85, "F#5"), (7.7, "D5"), (8.2, "A4"), (8.9, "B4")]:
    add(mus, k.pluck(nt, 1.6, 0.35, 0.35), at)
add(mus, k.bell(0.12, 1480), 6.85)
mix = wind * 0.5 / np.abs(wind).max() + k.reverb(mus, 0.9, 0.3)[:n] * 0.55 + fx * 0.6
fade = np.minimum(1, t / 0.08) * np.minimum(1, (D - t) / 0.6); mix *= fade
L = mix + k.fft_filter(np.roll(wind, 900), 200, 6000) * 0.06; R = mix
st = np.stack([L, R], 1); st = st / np.abs(st).max() * 0.89
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

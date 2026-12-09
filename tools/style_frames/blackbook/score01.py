#!/usr/bin/env python3
"""score01.py <out.wav> - Short 1 (no words). A typewriter typing by itself in the dark: every key, type-bar slap and carriage
step from timeline.json, the margin bell, the carriage return. A low breath of dark air that swells as the swirls press in;
the typing falters; two hesitant keys alone; the candle catches; ONE bell; silence."""
import sys, numpy as np
from scorelib import *
T = timeline('s01'); D = T['total']; n = int(D * SR); t = np.arange(n) / SR
amb, fx, mus = np.zeros(n), np.zeros(n), np.zeros(n)
C = T['candle']; press = np.clip((t - 9.2) / 2.2, 0, 1) ** 2 * (1 - np.clip((t - C) / 1.5, 0, 1))
air = k.fft_filter(rng.standard_normal(n), 60, 600) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t)) * (0.05 + 0.09 * press) + k.fft_filter(rng.standard_normal(n), 2000, 7000) * 0.004
amb += air * ramp(t, 0, 0.8)
rumble = k.fft_filter(rng.standard_normal(n), 25, 120) * press * 0.25; amb += rumble
def ratchet(d=0.4):                                       # the carriage sliding back: a fast run of tiny escapement clicks, then a thunk
    out = np.zeros(int((d + 0.15) * SR)); x = 0.0; step = 0.006
    while x < d: c = key_strike(0.12)[:int(0.01 * SR)]; add(out, c, x); x += step; step *= 1.06
    add(out, k.thud(0.35), d); return out
for s in T['strikes']:
    ts = s['t'] + (0.32 if s.get('slow') else 0)
    if s["k"] < 0: add(fx, k.fft_filter(key_strike(0.6), 80, 1500), ts)   # the space bar: a softer, duller knock
    else: add(fx, key_strike(1.25 if s.get('slow') else 1.0), ts)
    add(fx, key_strike(0.1)[:int(0.008 * SR)], ts + 0.05)                                     # the escapement steps the carriage
for b in T['marginBells']: add(fx, k.bell(0.35, 2100), b)
for r in T['returns']: add(fx, ratchet(0.38), r)
# a felt drone under it, D minor, darkening as the dark presses in, cut by the candle
add(mus, k.pad(("D2", "A2"), 9.5, 0.4), 0.4); add(mus, k.pad(("Bb1", "F2", "Db3"), 5.0, 0.5), 9.0)
mus *= np.where(t < C, 1.0, np.clip(1 - (t - C) / 0.4, 0, 1))
# the candle catches: a breath of flame, a low whump, a crackle; then warm and still
add(fx, noise(0.45, 300, 2500) * env(0.45, 0.04, 0.35), C - 0.06, 0.35); add(fx, k.thud(0.25), C - 0.02, 0.5); add(fx, k.crackle(3.5, 0.015), C + 0.1)
add(mus, k.pad(("D3", "F#3", "A3"), 2.0, 0.2), C + 0.2)
# the bell, alone. then silence
cut = T['bell']; add(fx, k.bell(0.9, 2100), cut); add(fx, k.bell(0.25, 3150), cut + 0.002)
amb *= np.where(t < cut, 1.0, np.clip(1 - (t - cut) / 0.6, 0.12, 1)); mus *= np.where(t < cut, 1.0, np.clip(1 - (t - cut) / 0.3, 0, 1))
mix = amb + k.reverb(fx, 0.6, 0.22)[:n] * 0.9 + k.reverb(mus, 1.4, 0.4)[:n] * 0.5
mix *= np.minimum(1, (D - t) / 0.05)
write(sys.argv[1], mix + np.roll(air, 900) * 0.3, mix + np.roll(air, 300) * 0.3)

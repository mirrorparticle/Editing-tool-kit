#!/usr/bin/env python3
"""score01.py <out.wav> - Short 1 "Because I am a liar". Near-silence and a low breath of air; one typewriter key per line;
a felt drone that swells very slowly; the candle catches (a soft flare); ONE bell on "liar"; everything else stops: silence."""
import sys, numpy as np
from scorelib import *
T = timeline('s01'); D = T['total']; n = int(D * SR); t = np.arange(n) / SR
amb, fx, mus = np.zeros(n), np.zeros(n), np.zeros(n)
air = k.fft_filter(rng.standard_normal(n), 60, 600) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t)) * 0.05 + k.fft_filter(rng.standard_normal(n), 2000, 7000) * 0.004
amb += air * ramp(t, 0, 0.8)
for c in T['cues']: add(fx, key_strike(1.0), c['t0'] + 0.01)
# the drone: D minor, low, almost felt; a little higher and closer each line (the Silence is listening)
add(mus, k.pad(("D2", "A2"), 7.0, 0.5), 0.5); add(mus, k.pad(("D2", "A2", "F3"), 5.0, 0.5), 6.6); add(mus, k.pad(("Bb1", "F2", "D3"), 5.0, 0.55), 11.2)
add(mus, k.pad(("A1", "E2", "C#3"), 1.2, 0.6), 15.2)
cut = T['bell']; mus *= np.where(t < cut, 1.0, np.clip(1 - (t - cut) / 0.05, 0, 1))
# the candle catches: a soft breath of flame, a low whump, a crackle
c0 = T['candle']; add(fx, noise(0.45, 300, 2500) * env(0.45, 0.04, 0.35), c0 - 0.06, 0.35); add(fx, k.thud(0.25), c0 - 0.02, 0.5)
add(fx, k.crackle(1.8, 0.02), c0 + 0.1)
# the bell on "liar", then silence
add(fx, k.bell(0.9, 880), cut); add(fx, k.bell(0.25, 1320), cut + 0.002)
amb *= np.where(t < cut, 1.0, np.clip(1 - (t - cut) / 0.6, 0.15, 1))
mix = amb + k.reverb(fx, 1.0, 0.3)[:n] * 0.9 + k.reverb(mus, 1.4, 0.4)[:n] * 0.5
mix *= np.minimum(1, (D - t) / 0.05)
write(sys.argv[1], mix + np.roll(air, 900) * 0.3, mix + np.roll(air, 300) * 0.3)

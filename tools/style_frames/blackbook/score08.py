#!/usr/bin/env python3
"""score08.py <out.wav> - Short 8 "Check all your pockets before you panic" (times from timeline.json s08).
Heavy sideways monsoon rain: a roar of rain on leaves and the street, rain drumming on wet wood, drops plinking into the
open ink bottles (pitched by how full each is), wind gusts, a gutter pouring; footsteps on wet planks; the day blinks
twice - each flash followed right away by thunder; on the last line the world goes quiet (silence on the last line)."""
import sys, numpy as np
from scorelib import *
E = timeline('s08'); D = E['total']; n = int(D * SR); t = np.arange(n) / SR
def ssm(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
roar = k.fft_filter(rng.standard_normal(n), 400, 9000) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.21 * t))
hiss = k.fft_filter(rng.standard_normal(n), 5000, 14000) * 0.4
gust = (0.55 + 0.45 * np.sin(2 * np.pi * 0.13 * t + 1) ** 2)
wind = k.fft_filter(rng.standard_normal(n), 80, 700) * gust
# rain drumming on wet wood: dense random taps, woody band
wood = np.zeros(n); idx = rng.integers(0, n, int(D * 420)); wood[idx] = rng.uniform(-1, 1, len(idx))
wood = k.fft_filter(np.convolve(wood, np.exp(-np.arange(200) / 25), mode='same'), 300, 3500)
# drops into the bottles: little pitched plinks (each bottle its own note; fuller = higher)
plink = np.zeros(n)
for b in range(9):
    f0 = 900 + b * 170 + rng.random() * 60
    for s0 in np.cumsum(rng.uniform(0.18, 0.7, 80)):
        if s0 > D: break
        L = int(0.12 * SR); x = np.arange(L) / SR; f = f0 * (1 + 0.6 * np.exp(-x / 0.01))
        add(plink, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / 0.035) * (0.5 + rng.random() * 0.5), s0, 0.05)
gutter = k.fft_filter(rng.standard_normal(n), 200, 2200) * (0.7 + 0.3 * np.sin(2 * np.pi * 3.3 * t) * np.sin(2 * np.pi * 1.1 * t))
# footsteps on wet planks while walking (stop before the flashes)
steps = np.zeros(n)
for s0 in np.arange(0.4, E['flash1'] - 0.6, 0.55):
    add(steps, k.fft_filter(k.thud(0.4), 60, 900), s0); add(steps, noise(0.12, 600, 4000) * env(0.12, 0.005, 0.1), s0 + 0.01, 0.15)
# the lightning: a crack right on each flash, thunder rolling in right after
fx = np.zeros(n)
for f0, g in ((E['flash1'], 1.0), (E['flash2'], 0.9)):
    add(fx, noise(0.25, 1500, 12000) * env(0.25, 0.002, 0.2), f0, 0.7 * g)
    d = 3.2; x = np.arange(int(d * SR)) / SR
    th = k.fft_filter(rng.standard_normal(len(x)), 25, 380) * (np.exp(-x / 1.1) * np.minimum(1, x / 0.08)) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.3 * x) ** 2)
    add(fx, np.tanh(th * 3) * g, f0 + 0.12, 0.9); add(fx, k.boom(2.0, 0.7), f0 + 0.1, g)
for c in E['cues']: add(fx, key_strike(0.8), c['t0'] + 0.01)
mus = np.zeros(n); add(mus, k.pad(("D2", "A2", "F3"), 9.0, 0.25), 2.0); add(mus, k.pad(("Bb1", "F2", "D3"), 6.0, 0.25), 9.0)
mus *= np.where(t < E['flash1'], 1.0, 0.0)
# silence on the last line: the storm pulls far away (low-passed, quiet), then the cut
last = E['cues'][-1]['t0']; quiet = 1 - 0.93 * ssm(last - 0.6, last + 0.4, t)
world = (roar * 0.18 + hiss * 0.04 + wind * 0.25 + wood * 0.06 + plink + gutter * 0.03) * quiet + steps * 0.5
world += k.fft_filter(roar, 80, 600) * 0.05 * (1 - quiet)          # what is left: a far, low hush
mix = world + k.reverb(fx, 1.6, 0.3)[:n] * 0.9 + k.reverb(mus, 1.4, 0.35)[:n] * 0.35
mix *= np.minimum(1, (D - t) / 0.08)
write(sys.argv[1], mix + np.roll(roar, 500) * 0.04 * quiet, mix + np.roll(hiss, 900) * 0.03 * quiet)

#!/usr/bin/env python3
"""score.py <out.wav> - sound for THE DARK ROOM (15.5 s, everything synthesized = copyright-free).
0 near-silence, one heartbeat | 1.0 he wakes: a gasp, heart racing | 2.85/3.2 the memory: two flashes, a sub hit,
ears ringing | 3.4-9 breathing in the dark, a drone you feel more than hear | 9.0 claws on wood, 9.35 the shutter
CREAKS open: wind, leaves and crickets pour in with the light, one cold chord | 12.2 the cat jumps, lands soft, paws
| 14.0 the eyes: a glint, the heart stops, the music cuts | 15.0 black, one low note."""
import sys, os, numpy as np, wave
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import sound_kit as k
SR, D = k.SR, 15.5; n = int(D * SR); t = np.arange(n) / SR
rng = np.random.default_rng(12)
def add(b, x, at, g=1.0):
    s = int(at * SR); m = min(len(b) - s, len(x)); b[s:s + m] += x[:m] * g
def env(d, a, r):                                     # attack / release envelope of length d
    tt = np.arange(int(d * SR)) / SR; return np.minimum(1, tt / a) * np.minimum(1, (d - tt) / r).clip(0)
def noise(d, lo, hi): return k.fft_filter(rng.standard_normal(int(d * SR)), lo, hi)
def heart(g):                                         # lub-dub, felt more than heard
    return (k.kick(1.0) * g, k.kick(.6) * g)
amb, fx, mus, body = (np.zeros(n) for _ in range(4))
# room tone: almost nothing, a low hum + air
amb += k.fft_filter(rng.standard_normal(n), 40, 220) * 0.05 + np.sin(2 * np.pi * 50 * t) * 0.004
# heartbeat: one, then racing after waking, slowing in the dark, stopping at the eyes
beats = [0.45] + list(np.arange(1.15, 3.4, 0.55)) + list(np.arange(3.4, 9.0, 0.78)) + list(np.arange(9.0, 14.0, 0.62))
for b in beats:
    if b >= 14.0: break
    l, d = heart(0.55 if b < 3.4 else 0.4); add(body, k.fft_filter(l, 30, 160), b); add(body, k.fft_filter(d, 30, 160), b + 0.2)
# the gasp, then breathing
add(body, noise(0.5, 500, 3500) * env(0.5, 0.35, 0.12), 1.0, 0.5)
for b0 in np.arange(3.6, 15.0, 3.0):
    add(body, noise(1.1, 300, 1800) * env(1.1, 0.6, 0.4), b0, 0.12)            # in
    add(body, noise(1.5, 200, 1200) * env(1.5, 0.15, 1.0), b0 + 1.2, 0.10)     # out
# the memory: swell, two flashes, sub hit, ringing ears
add(fx, k.reverse_swell(0.4, 0.4), 2.45); add(fx, k.boom(1.8, 0.9), 2.85); add(fx, k.whoosh(0.3, 0.25, 2000, 9000), 3.12)
ring = np.sin(2 * np.pi * 3900 * np.arange(int(3.2 * SR)) / SR) * env(3.2, 0.05, 2.6) * 0.05
add(fx, ring, 2.87)
# the drone in the dark (D minor, very low, creeping)
add(mus, k.pad(("D2", "A2"), 6.0, 0.6), 3.4)
# outside: claws, then the creak (stick-slip: a pulse train with a wandering rate through a wooden band-pass)
for c in (9.02, 9.12, 9.2): add(fx, noise(0.06, 1500, 6000) * env(0.06, 0.005, 0.05), c, 0.35)
cd = 1.1; ct = np.arange(int(cd * SR)) / SR
rate = 38 + 30 * np.sin(2 * np.pi * 1.3 * ct) + 18 * np.sin(2 * np.pi * 3.7 * ct) + rng.standard_normal(len(ct)).cumsum() * 0.02
ph = np.cumsum(rate) / SR; pulses = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
creak = np.convolve(pulses, np.exp(-np.arange(400) / 60) * np.sin(2 * np.pi * 900 * np.arange(400) / SR))[:len(ct)]
creak = k.fft_filter(creak, 350, 2500) * env(cd, 0.05, 0.25)
add(fx, k.norm(creak, 0.5), 9.35)
add(fx, k.thud(0.15), 10.42)                                                 # the shutter knocks the outside wall
# the night comes in: wind, leaves, crickets
open_ = np.clip((t - 9.4) / 1.0, 0, 1)
wind = k.fft_filter(rng.standard_normal(n), 100, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * .35 * t) ** 2)
leaves = k.fft_filter(rng.standard_normal(n), 3000, 9000) * (0.3 + 0.7 * np.sin(2 * np.pi * .6 * t + 1) ** 4)
crick = np.zeros(n)
for c0 in np.arange(9.8, 15.4, 0.42):
    for j in range(3):
        s = c0 + j * 0.045 + rng.random() * 0.01; seg = np.arange(int(0.03 * SR)) / SR
        add(crick, np.sin(2 * np.pi * 4300 * seg) * np.sin(np.pi * seg / 0.03), s, 0.03)
amb += (wind * 0.22 + leaves * 0.05) * open_ + crick * open_
add(fx, noise(0.9, 200, 3000) * env(0.9, 0.5, 0.35), 9.5, 0.22)              # the gust as it opens
add(mus, k.pad(("D3", "F3", "A3", "E4"), 4.2, 0.55), 10.4)                  # cold moon chord
add(mus, k.bell(0.07, 1760), 10.45)
# the cat
add(fx, k.swish(0.18), 12.25); add(fx, k.thud(0.22), 12.76)
for p in np.arange(12.9, 13.6, 0.17): add(fx, noise(0.04, 1200, 5000) * env(0.04, 0.003, 0.03), p, 0.06)
# the eyes: glint; heart and music stop dead
add(fx, k.bell(0.05, 2637), 14.02); add(fx, k.bell(0.03, 3951), 14.05)
cut = np.where(t < 14.0, 1.0, np.clip(1 - (t - 14.0) / 0.08, 0, 1))
mus *= cut
add(mus, k.pad(("D1", "A1"), 1.8, 0.7), 15.0)                              # black: one low note under
amb *= np.where(t < 14.0, 1.0, np.clip(1 - (t - 14.0) / 0.4, 0.35, 1))     # the world holds its breath
mix = amb * 0.5 + k.reverb(fx, 0.9, 0.25)[:n] * 0.8 + k.reverb(mus, 1.2, 0.35)[:n] * 0.6 + body * 0.9
mix *= np.minimum(1, (D - t) / 0.4)
L = mix + np.roll(wind * open_, 700) * 0.04; R = mix + np.roll(crick, 300) * 0.4
st = np.stack([L, R], 1); st = st / np.abs(st).max() * 0.89
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()

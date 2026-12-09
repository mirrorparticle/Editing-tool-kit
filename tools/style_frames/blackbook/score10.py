#!/usr/bin/env python3
"""score10.py <out.wav> - Short 10 "The way water goes out of a basin" (times from timeline.json s10).
Silence -> a match strikes, the candle catches -> green catches in the cone (hiss), steam in the pipes, the turbine turns:
tuck, tuck, tuck (one per turn of the rotor, same speed curve as the picture) -> a riser into a HUGE sound -> a bright,
held chord while all is light -> the sound drains with the light: pitch sinks, a swirl, a gurgle, then nothing ->
near-silence, a heartbeat, a breath -> eyes open: wind, curtains, crickets, a cold moon chord -> the cat: a soft push, gone
-> the mirror: high strings rub, a glassy glint, a page -> a key, two stopwatch beeps, cut."""
import sys, numpy as np
from scorelib import *
E = timeline('s10'); D = E['total']; n = int(D * SR); t = np.arange(n) / SR
def ssm(a, b, x): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
amb, fx, mus, body = (np.zeros(n) for _ in range(4))
room = k.fft_filter(rng.standard_normal(n), 40, 260) * 0.04 + np.sin(2 * np.pi * 50 * t) * 0.003
for c in E['cues']: add(fx, key_strike(0.9), c['t0'] + 0.01)
# 1. the match and the candle
m = E['match']; add(fx, noise(0.09, 2000, 9000) * env(0.09, 0.003, 0.08), m, 0.6); add(fx, noise(0.6, 250, 4000) * env(0.6, 0.02, 0.5), m + 0.05, 0.45)
add(fx, k.crackle(1.6, 0.03), m + 0.1)
c0 = E['candle']; add(fx, noise(0.5, 200, 2200) * env(0.5, 0.05, 0.4), c0 - 0.05, 0.3); add(fx, k.thud(0.2), c0, 0.5)
candle_on = ssm(c0, c0 + .4, t) * (1 - ssm(E['drain1'] - 1.2, E['drain1'], t))
amb += k.fft_filter(rng.standard_normal(n), 120, 900) * 0.012 * candle_on                     # a flame breathes
add(mus, k.pad(("D2", "A2"), 4.5, 0.35), 1.6)
# 2. the machine wakes
g = E['green']; add(fx, noise(0.7, 1500, 9000) * env(0.7, 0.02, 0.6), g, 0.35); add(fx, k.thud(0.3), g + 0.02, 0.5); add(fx, k.bell(0.12, 2349), g + 0.05)
steam = ssm(E['steam'], E['steam'] + .6, t) * (1 - ssm(E['drain0'], E['drain1'] - 1, t))
hiss = k.fft_filter(rng.standard_normal(n), 2500, 9000) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t) ** 2)
whistle = np.sin(2 * np.pi * (1900 + 60 * np.sin(2 * np.pi * 0.7 * t)) * t) * 0.15
fx += (hiss * 0.05 + whistle * 0.02) * steam
speed = 3.2 * ssm(E['gears'], E['gears'] + 2.4, t) * (1 - ssm(E['drain0'], E['drain1'], t)) + .6 * ssm(E['gears'], E['gears'] + .4, t) * (1 - ssm(7, 9, t))
rev = np.cumsum(speed) / SR; turns = np.nonzero(np.diff(np.floor(rev)) > 0)[0]
tuck = lambda: (k.fft_filter(rng.standard_normal(int(0.06 * SR)), 400, 3000) * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.008) +
                np.sin(2 * np.pi * 320 * np.arange(int(0.06 * SR)) / SR) * np.exp(-np.arange(int(0.06 * SR)) / SR / 0.015))
for i in turns:
    tt = i / SR
    if tt < E['drain0'] + 3: add(fx, tuck(), tt, 0.45 * (1 - 0.5 * ssm(E['huge'], E['white'], tt)))
whir = np.sin(2 * np.pi * np.cumsum(60 + speed * 70) / SR) * 0.5 + k.fft_filter(rng.standard_normal(n), 300, 1500) * 0.5
fx += whir * 0.03 * np.clip(speed / 3.2, 0, 1)
# the light builds: a riser, the HUGE sound, a held bright chord while all is light
add(fx, k.riser(E['huge'] - 5.8 + 0.0, 0.5), 5.8); add(fx, k.reverse_swell(0.7, 0.5), E['huge'] - 0.7)
h = E['huge']; add(fx, k.boom(2.5, 1.0), h); add(fx, k.braam(("D1", "D2", "A2", "D3"), 3.2, 0.8), h); add(fx, noise(2.5, 80, 6000) * env(2.5, 0.01, 2.2), h, 0.5)
roar = k.fft_filter(rng.standard_normal(n), 200, 5000) * ssm(h, E['white'], t) * (1 - ssm(E['drain0'], E['drain0'] + 2, t))
fx += roar * 0.08
add(mus, k.strings(("D4", "A4", "E5", "F#5"), E['drain0'] - h + 1.5, 0.3, att=1.5, rel=1.0, bright=4000), h + 0.4)
add(mus, k.choir(("D4", "A4", "D5"), E['drain0'] - h + 1.0, 0.18, att=1.2), h + 0.8)
# 3. the drain: everything pitches down and swirls away, a gurgle, then nothing
d0, d1 = E['drain0'], E['drain1']; dd = d1 - d0; tt = np.arange(int(dd * SR)) / SR
f = 220 * np.exp(-tt / dd * 2.6); swirl = np.sin(2 * np.pi * np.cumsum(f) / SR) * (1 - tt / dd) * 0.5
swirl += k.fft_filter(rng.standard_normal(len(tt)), 100, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * (2 + 6 * tt / dd) * tt)) * 0.4
add(fx, swirl * np.minimum(1, tt / 1.0), d0, 0.5)
gl = np.zeros(int(1.6 * SR))
for j in range(9):
    s = int((0.1 + j * 0.15 + rng.random() * 0.05) * SR); L = int(0.08 * SR); x = np.arange(L) / SR
    gl[s:s + L] += np.sin(2 * np.pi * (180 + 300 * x / 0.08 + j * 20) * x) * np.exp(-x / 0.03)
add(fx, gl, d1 - 1.7, 0.4)
drainmask = np.where(t < d0, 1.0, np.where(t < d1, 1 - ssm(d0, d1, t) ** 0.7, 0.0))
fx_pre = fx.copy(); mus *= drainmask
fx = np.where(t < d1, fx, 0)                                                                 # the light takes the sound with it
# 4. black: almost nothing; a heartbeat felt, a breath; the eyes open with an in-breath
for b in np.arange(d1 + 1.0, E['eyes'], 0.9): add(body, k.fft_filter(k.kick(0.5), 30, 140), b); add(body, k.fft_filter(k.kick(0.3), 30, 140), b + 0.22)
add(body, noise(1.0, 300, 1800) * env(1.0, 0.5, 0.4), d1 + 2.5, 0.06); add(body, noise(1.3, 200, 1200) * env(1.3, 0.1, 1.0), d1 + 3.6, 0.05)
add(body, noise(0.7, 400, 3000) * env(0.7, 0.3, 0.3), E['eyes'] - 0.1, 0.18)
# 5. the moon: wind, curtains, crickets, a cold chord and one bell
mo = E['moon']; open_ = ssm(mo, mo + 2, t)
wind = k.fft_filter(rng.standard_normal(n), 100, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * .3 * t) ** 2)
flap = k.fft_filter(rng.standard_normal(n), 300, 2500) * np.clip(np.sin(2 * np.pi * 1.3 * t) * np.sin(2 * np.pi * .7 * t + 2), 0, 1) ** 2
leaves = k.fft_filter(rng.standard_normal(n), 3000, 9000) * (0.3 + 0.7 * np.sin(2 * np.pi * .5 * t + 1) ** 4)
crick = np.zeros(n)
for cc in np.arange(mo + 1.0, D, 0.45):
    for j in range(3):
        s0 = cc + j * 0.045 + rng.random() * 0.01; seg = np.arange(int(0.03 * SR)) / SR
        add(crick, np.sin(2 * np.pi * 4300 * seg) * np.sin(np.pi * seg / 0.03), s0, 0.025)
amb += (wind * 0.2 + flap * 0.07 + leaves * 0.04) * open_ + crick * open_
add(mus, k.pad(("D3", "F3", "A3", "E4"), 7.0, 0.45), mo + 0.8); add(mus, k.bell(0.06, 1760), mo + 1.0)
cg = E['catgo']; add(fx, noise(0.12, 800, 4000) * env(0.12, 0.01, 0.1), cg - 0.35, 0.12); add(fx, k.swish(0.14), cg); add(fx, k.fft_filter(k.thud(0.15), 60, 600), cg + 0.6, 0.4)
# 6. the mirror: high strings rubbing, a glassy glint (reversed), paper, then gone
tu = E['turn']; add(mus, k.cluster(E['face1'] - tu + 0.4, 0.05), tu + 0.1)
sp = E['spark']; gli = k.bell(0.12, 3951)[::-1][-int(0.6 * SR):]; add(fx, gli, sp - 0.55); add(fx, k.bell(0.07, 5274), sp)
add(fx, noise(0.35, 2000, 8000) * env(0.35, 0.05, 0.25), E['face0'] + 0.1, 0.05)
add(body, k.fft_filter(k.kick(0.45), 30, 120), E['face0'])
mus *= np.where((t > E['face1']) & (t < E['face1'] + 0.06), np.clip(1 - (t - E['face1']) / 0.06, 0, 1), 1.0) * np.where(t >= E['face1'] + 0.06, 0.25, 1.0)
# 7. the stopwatch: two short digital beeps, then cut to silence
for b in (E['beep'], E['beep'] + 0.16): add(fx, k.beep(0.09, 3100, 0.4), b)
mix = room * (1 - (t > d1 - .5) * (t < E['eyes']) * 0.7) + amb * 0.55 + k.reverb(fx, 0.9, 0.22)[:n] * 0.85 + k.reverb(mus, 1.4, 0.35)[:n] * 0.55 + body * 0.8
mix *= np.where(t >= E['end'], 0.0, 1.0)
L = mix + np.roll(wind * open_, 700) * 0.04; R = mix + np.roll(crick, 300) * 0.4
L *= np.where(t >= E['end'], 0.0, 1.0); R *= np.where(t >= E['end'], 0.0, 1.0)
write(sys.argv[1], L, R)

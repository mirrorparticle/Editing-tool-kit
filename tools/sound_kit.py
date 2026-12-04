#!/usr/bin/env python3
"""sound_kit.py - our own synthesized sound kit: every sound is generated from maths, so it is 100 % ours
(copyright-free, no licence, no attribution). Import it from a score script (see projects/*/animatic/*_score.py).

Instruments : kick, clap, hat, sub808, pluck (Karplus-Strong), pad, stab (brass-ish chord hit), tick (clock)
Explainer FX: riser, whoosh, swish (fast whip), reverse_swell, boom (sub drop), thud, beep, typewriter click,
              crackle (vinyl), paper tick
Bus FX      : scratch (varispeed back-and-forth of the music itself), needle_rip, tape_stop, tv_speaker (band-pass,
              mono, crackle), lowpass, sidechain is done in ffmpeg against the untouched voice.
All functions return float32 mono or stereo arrays at SR = 48000.
"""
import numpy as np

SR = 48000
rng = np.random.default_rng(7)

def t_(d): return np.arange(int(d * SR)) / SR
def env_exp(d, tau): return np.exp(-t_(d) / tau)
def norm(x, peak=0.9): m = np.abs(x).max(); return x * (peak / m) if m > 0 else x
def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc = (1 - a) * v + a * acc; y[i] = acc
    return y
def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); m = np.ones_like(f)
    if lo: m *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: m *= 1 / (1 + (f / hi) ** 4)
    return np.fft.irfft(X * m, len(x)).astype(np.float32)
def sweep_bp(x, f0, f1, q=2.0, chunk=512):
    """time-varying band-pass by chunked FFT (cheap, smooth enough for noise sweeps)"""
    y = np.zeros_like(x); n = len(x); win = np.hanning(chunk * 2)
    for s in range(0, n, chunk):
        seg = x[s:s + chunk * 2];
        if len(seg) < 8: break
        fc = f0 * (f1 / f0) ** (s / max(1, n))
        y[s:s + len(seg)] += fft_filter(seg * win[:len(seg)], fc / q, fc * q)
    return y
def stereo(x, pan=0.0):
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4); return np.stack([x * l, x * r], 1)
def reverb(x, size=0.35, mix=0.25):
    ir = rng.standard_normal(int(size * SR)) * np.exp(-t_(size) / (size / 5)); ir = fft_filter(ir, 200, 7000)
    wet = np.convolve(x, ir)[:len(x) + len(ir)]; y = np.zeros(len(wet)); y[:len(x)] = x * (1 - mix)
    return (y + norm(wet, np.abs(x).max()) * mix).astype(np.float32)

# ---------- drums ----------
def kick(gain=1.0):
    d = 0.45; tt = t_(d); f = 48 + 100 * np.exp(-tt / 0.03)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.16)
    click = fft_filter(rng.standard_normal(len(tt)), 1500, 8000) * env_exp(d, 0.003) * 0.4
    return np.tanh(1.6 * (body + click)) * gain
def clap(gain=0.6):
    d = 0.3; n = rng.standard_normal(int(d * SR)); e = np.zeros(len(n))
    for k, o in enumerate((0, 0.011, 0.022)): s = int(o * SR); e[s:] += np.exp(-(np.arange(len(e) - s) / SR) / (0.006 if k < 2 else 0.09))
    return reverb(fft_filter(n * e, 900, 3500), 0.25, 0.2)[:len(n)] * gain
def hat(gain=0.25, open_=False):
    d = 0.25 if open_ else 0.06; return fft_filter(rng.standard_normal(int(d * SR)), 7000, None) * env_exp(d, 0.08 if open_ else 0.015) * gain
def tick(gain=0.3, hi=True):
    d = 0.05; tt = t_(d); return (np.sin(2 * np.pi * (2400 if hi else 1700) * tt) * env_exp(d, 0.006) + fft_filter(rng.standard_normal(len(tt)), 3000, 9000) * env_exp(d, 0.002) * 0.5) * gain

# ---------- tonal ----------
def hz(note):  # "D4", "F#4", "Eb5"
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    n = names[note[0]] + (1 if "#" in note else -1 if "b" in note[1:2] else 0); o = int(note[-1])
    return 440 * 2 ** ((n + 12 * (o + 1) - 69) / 12)
def pluck(note, d=0.9, gain=0.5, bright=0.5):
    f = hz(note) if isinstance(note, str) else note; N = int(SR / f); buf = rng.uniform(-1, 1, N)
    buf = onepole_lp(buf, 2000 + 6000 * bright); out = np.empty(int(d * SR)); i = 0
    for k in range(len(out)):
        out[k] = buf[i]; nxt = buf[(i + 1) % N]; buf[i] = 0.996 * 0.5 * (buf[i] + nxt); i = (i + 1) % N
    return out * gain
def sub808(note, d=0.5, gain=0.7):
    f = hz(note); tt = t_(d); x = np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.005) * env_exp(d, d * 0.6)
    return np.tanh(2.2 * x) * gain                    # saturation = harmonics audible on phone speakers
def pad(notes, d=2.0, gain=0.18):
    tt = t_(d); x = np.zeros(len(tt))
    for n in notes:
        for det in (-0.12, 0.0, 0.11):
            ph = 2 * np.pi * hz(n) * 2 ** (det / 12) * tt; x += 2 * ((ph / (2 * np.pi)) % 1) - 1
    x = fft_filter(x, 120, 1800); a = np.minimum(1, tt / 0.4) * np.minimum(1, (d - tt) / 0.5)
    return x / len(notes) * a * gain
def stab(notes, gain=0.55):
    d = 0.6; tt = t_(d); x = np.zeros(len(tt))
    for n in notes:
        for det in (-0.08, 0.07):
            ph = hz(n) * 2 ** (det / 12) * tt; x += 2 * (ph % 1) - 1
    x = x / len(notes) * env_exp(d, 0.14); x = fft_filter(x, 150, 4000)
    return reverb(np.tanh(1.5 * x), 0.5, 0.3)[:int(0.9 * SR)] * gain

# ---------- explainer FX ----------
def riser(d=1.2, gain=0.4):
    tt = t_(d); n = sweep_bp(rng.standard_normal(len(tt)), 400, 7000, 1.6)
    f = 200 * (12 ** (tt / d)); tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    return norm((n + tone) * (tt / d) ** 2.2, 1) * gain
def reverse_swell(d=0.8, gain=0.35):
    tt = t_(d); x = fft_filter(rng.standard_normal(len(tt)), 2000, 12000) * np.exp(-tt / 0.25)
    return norm(reverb(x, 0.6, 0.6)[:len(tt)][::-1], 1) * gain
def whoosh(d=0.6, gain=0.35, f0=300, f1=3000):
    tt = t_(d); x = sweep_bp(rng.standard_normal(len(tt)), f0, f1, 1.8); bell = np.sin(np.pi * tt / d) ** 2
    return norm(x * bell, 1) * gain
def swish(gain=0.35): return whoosh(0.22, gain, 1500, 7000)
def boom(d=1.6, gain=0.9):
    tt = t_(d); f = 30 + 40 * np.exp(-tt / 0.12); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.55)
    hit = fft_filter(rng.standard_normal(len(tt)), 60, 900) * env_exp(d, 0.05) * 0.6
    return np.tanh(2.0 * (x + hit)) * gain
def thud(gain=0.8):
    d = 0.7; tt = t_(d); f = 60 + 60 * np.exp(-tt / 0.02)
    return np.tanh(2.5 * (np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.12) + fft_filter(rng.standard_normal(len(tt)), 80, 1200) * env_exp(d, 0.04))) * gain
def beep(d=0.7, f=1250, gain=0.35):
    tt = t_(d); return np.sin(2 * np.pi * f * tt) * np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.06) * gain
def type_click(gain=0.25):
    d = 0.06; tt = t_(d); return (fft_filter(rng.standard_normal(len(tt)), 1200, 6000) * env_exp(d, 0.004) + np.sin(2 * np.pi * 180 * tt) * env_exp(d, 0.01) * 0.6) * gain
def paper_tick(gain=0.2): return fft_filter(rng.standard_normal(int(0.08 * SR)), 2500, 9000) * env_exp(0.08, 0.01) * gain
def crackle(d, gain=0.05):
    x = np.zeros(int(d * SR)); idx = rng.integers(0, len(x), int(d * 40)); x[idx] = rng.uniform(-1, 1, len(idx))
    return (fft_filter(x, 1500, 9000) * 3 + fft_filter(rng.standard_normal(len(x)), 100, 2000) * 0.08) * gain

# ---------- bus FX (operate on a rendered music bus) ----------
def varispeed(x, rate):
    """play x with a per-sample playback-rate curve (can go negative = backwards)"""
    pos = np.clip(np.cumsum(rate), 0, len(x) - 2); i = pos.astype(int); fr = pos - i
    return x[i] * (1 - fr) + x[i + 1] * fr
def scratch(src, d=0.35, gain=0.8):
    """DJ scratch: back-and-forth over a slice of the music (baby-scratch shape)"""
    tt = t_(d); rate = 2.6 * np.sin(2 * np.pi * tt / d * 2)        # forward, back, forward, back
    start = np.full(len(tt), 0.0); start[0] = int(0.05 * SR)
    y = varispeed(np.concatenate([src, src]), np.concatenate([[start[0]], rate[1:]]))
    return fft_filter(y, 200, 6000) * np.sin(np.pi * tt / d) ** 0.5 * gain
def needle_rip(src, d=0.38, gain=0.8):
    """needle dragged across the record: fast forward-then-stop, scratchy"""
    tt = t_(d); rate = 3.5 * (1 - tt / d) ** 2 - 0.6 * np.sin(2 * np.pi * tt / d * 3)
    y = varispeed(np.concatenate([src, src, src]), np.concatenate([[0.02 * SR], rate[1:]]))
    return (fft_filter(y, 300, 5000) + fft_filter(rng.standard_normal(len(tt)), 2000, 8000) * 0.15 * (1 - tt / d)) * gain
def tape_stop(x, d=0.6):
    """slow the music down to a halt (pitch falls with it)"""
    tt = t_(d); rate = np.maximum(0, 1 - tt / d) ** 1.4
    return varispeed(x, np.concatenate([[0], rate[1:]])) * np.minimum(1, (d - tt) / 0.05)
def tv_speaker(x): return fft_filter(x, 350, 2800) * 1.4

# ---------- DESI (synthesized: ours) ----------
def tabla(bol, tonic="D4", gain=0.5):
    """tabla strokes: na / tin / te (dayan, tuned to the key), ge (bayan, with meend pitch-bend), ka (bayan slap),
    dha = ge + na, dhin = ge + tin. Dayan partials follow the real drum's near-harmonic modes (1, 2, 3, 4, 5)."""
    f0 = hz(tonic); out = np.zeros(int(0.7 * SR))
    def dayan(d, damp, bright):
        tt = t_(d); x = np.zeros(len(tt))
        for k, a in zip((1, 2, 3, 4, 5), (1.0, 0.55 * bright, 0.35 * bright, 0.2 * bright, 0.12 * bright)):
            x += a * np.sin(2 * np.pi * f0 * k * (1 + 0.004 * k) * tt) * np.exp(-tt / (damp / k ** 0.5))
        click = fft_filter(rng.standard_normal(len(tt)), 2000, 9000) * np.exp(-tt / 0.002) * 0.5
        return x + click
    def bayan(slap=False):
        d = 0.6; tt = t_(d)
        if slap: return fft_filter(rng.standard_normal(len(tt)), 150, 1500) * np.exp(-tt / 0.02) * 1.2
        f = 78 + 40 * (1 - np.exp(-tt / 0.12))                 # the gliding "ge" (palm pressure bend)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.28) * 1.1
    def mix(*xs):
        y = np.zeros(max(len(x) for x in xs))
        for x in xs: y[:len(x)] += x
        return y
    b = bol.lower()
    x = {"na": lambda: dayan(0.5, 0.25, 1.0), "tin": lambda: dayan(0.35, 0.09, 0.6), "te": lambda: dayan(0.12, 0.02, 0.4) * 0.7,
         "ge": lambda: bayan(), "ka": lambda: bayan(True), "dha": lambda: mix(bayan(), dayan(0.5, 0.25, 1.0)),
         "dhin": lambda: mix(bayan(), dayan(0.35, 0.09, 0.6))}[b]()
    return np.tanh(1.3 * x) * gain

def tanpura(notes=("A2", "D3", "D3", "D2"), d=4.0, gain=0.2):
    """tanpura drone: 4 strings plucked in turn, buzzy jawari (many harmonics, slowly 'blooming')"""
    tt = t_(d); y = np.zeros(len(tt)); per = 1.0
    for s, n in enumerate(notes * int(d / per / len(notes) + 1)):
        t0 = s * per                                    # one string every `per` seconds, in turn
        if t0 >= d: break
        f = hz(n); seg = t_(d - t0); x = np.zeros(len(seg))
        for k in range(1, 16):
            bloom = 0.5 + 0.5 * np.sin(2 * np.pi * (0.25 + 0.05 * k) * seg + k)   # jawari shimmer
            x += np.sin(2 * np.pi * f * k * seg) / k ** 0.9 * bloom
        x *= np.exp(-seg / 2.5) * np.minimum(1, seg / 0.02)
        s0 = int(t0 * SR); m = min(len(y) - s0, len(x)); y[s0:s0 + m] += x[:m]
    return fft_filter(y, 60, 5000) / 6 * gain

def sitar(note, d=1.1, gain=0.4, slide_from=None):
    """sitar-ish: plucked string + jawari buzz (waveshaped bright edge) + sympathetic shimmer; optional meend slide"""
    f1 = hz(note); f0 = hz(slide_from) if slide_from else f1; tt = t_(d)
    f = f1 + (f0 - f1) * np.exp(-tt / 0.06)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.7 * np.exp(-tt / (0.6 / k ** 0.35)) for k in range(1, 14))
    buzz = np.tanh(4 * x) - np.tanh(x)                                   # jawari: the buzzing edge
    symp = sum(np.sin(2 * np.pi * hz(n) * tt) for n in ("D5", "A4", "F#5")) * 0.05 * np.exp(-tt / 0.9) * np.minimum(1, tt / 0.15)
    y = (0.6 * x + 0.35 * buzz + symp) * np.minimum(1, tt / 0.003)
    return fft_filter(y, 150, 7000) / 4 * gain

def lofi(bus, wow=0.0025, cutoff=4800, crackle_gain=0.015):
    """lo-fi tape: wow & flutter (varispeed), warm low-pass, soft saturation, vinyl crackle. bus: (N,2)"""
    n = len(bus); tt = np.arange(n) / SR
    rate = 1 + wow * np.sin(2 * np.pi * 0.55 * tt) + 0.0008 * np.sin(2 * np.pi * 6.3 * tt)
    out = np.zeros_like(bus)
    for c in range(bus.shape[1]):
        y = varispeed(bus[:, c], np.concatenate([[0], rate[1:]]))
        y = fft_filter(np.tanh(1.4 * y) / 1.4, 35, cutoff); out[:len(y), c] = y
    cr = crackle(n / SR, crackle_gain)[:n]
    return out + np.stack([cr, cr], 1)

# ---------- THE SIGNATURE HOOK: the TV switches on ----------
def tv_power_on(gain=0.8):
    """0.0 heavy switch clunk -> static burst -> CRT degauss 'bwong' (50 Hz hum wobble) + faint flyback whine"""
    d = 1.0; tt = t_(d); y = np.zeros(len(tt))
    clunk = np.tanh(3 * (np.sin(2 * np.pi * np.cumsum(90 + 200 * np.exp(-tt / 0.008)) / SR) * np.exp(-tt / 0.03)
                         + fft_filter(rng.standard_normal(len(tt)), 400, 4000) * np.exp(-tt / 0.006)))
    y += clunk * 0.9
    st = fft_filter(rng.standard_normal(len(tt)), 300, 9000) * np.exp(-((tt - 0.12) / 0.09) ** 2) * 0.55   # static burst
    y += st
    hum = np.sin(2 * np.pi * 50 * tt) + 0.5 * np.sin(2 * np.pi * 100 * tt) + 0.3 * np.sin(2 * np.pi * 150 * tt)
    wob = 1 + 0.5 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt / 0.25)                                          # degauss wobble
    y += np.tanh(2 * hum * wob) * np.exp(-((tt - 0.28) / 0.22) ** 2) * 0.55
    whine = np.sin(2 * np.pi * 11500 * tt) * np.minimum(1, tt / 0.15) * np.exp(-tt / 0.7) * 0.025
    y += whine
    return y * gain

# ---------- music that scores the EMOTION but stays out of the voice's way (owner rule, 2026-12-03) ----------
def speech_mask(voice, n, thr_db=-42, hold=0.12):
    """voice: mono float array at SR. Returns a 0..1 envelope (length n): 1 while the owner is talking."""
    fr = int(0.02 * SR); m = np.zeros(n, np.float32); v = voice[: len(voice) // fr * fr].reshape(-1, fr)
    on = 20 * np.log10(np.sqrt((v ** 2).mean(1)) + 1e-9) > thr_db
    h = int(hold / 0.02); on = np.convolve(on.astype(float), np.ones(2 * h + 1), "same") > 0          # bridge tiny gaps
    env = np.repeat(on.astype(np.float32), fr)[:n]; m[:len(env)] = env
    k = int(0.06 * SR); return np.convolve(m, np.ones(k) / k, "same").astype(np.float32)             # smooth edges

def speech_gaps(mask, min_gap=0.3):
    """(start, end) seconds where the voice is silent for at least min_gap: melody lives here."""
    q = mask < 0.05; out = []; s = None
    for i in range(0, len(q), int(0.01 * SR)):
        if q[i] and s is None: s = i
        if not q[i] and s is not None:
            if (i - s) / SR >= min_gap: out.append((s / SR, i / SR))
            s = None
    if s is not None and (len(q) - s) / SR >= min_gap: out.append((s / SR, len(q) / SR))
    return out

def in_gap(t, d, gaps, lead=0.05):
    """True if a note at t lasting ~d (its attack + body) sits inside a voice gap."""
    return any(a - lead <= t and t + min(d, 0.6) <= b for a, b in gaps)

def carve(bus, mask, lo=300, hi=3000, depth_db=7):
    """dip the speech band of the music while the voice talks (dynamic EQ-ish). bus (N,2), mask (N,)"""
    g = 1 - (1 - 10 ** (-depth_db / 20)) * mask[:len(bus)]
    out = bus.copy()
    for c in range(bus.shape[1]):
        mid = fft_filter(bus[:, c], lo, hi); out[:, c] = bus[:, c] - mid + mid * g
    return out

def bell(gain=0.3, f=1568):
    """small racecourse / shop bell: inharmonic partials, fast decay"""
    tt = t_(1.6); y = sum(a * np.sin(2 * np.pi * f * r * tt) * np.exp(-tt / (0.9 / r)) for r, a in ((1, 1), (2.76, 0.5), (5.4, 0.25), (8.9, 0.12)))
    return y * np.minimum(1, tt / 0.002) * gain * 0.4

def poof(gain=0.4):
    """dust puff: soft low noise burst"""
    tt = t_(0.5); return fft_filter(rng.standard_normal(len(tt)), 120, 1400) * np.exp(-tt / 0.12) * np.minimum(1, tt / 0.01) * gain

# ---------- FUNK kit (owner 2026-12-03: "make it a little bit funky ... it should have a groove") ----------
def slap(note, d=0.22, gain=0.5, pop=False):
    """slap bass: saw+sine body with a thumb transient; pop=True = the octave 'pop' (brighter, shorter)"""
    f = hz(note) * (2 if pop else 1); tt = t_(d)
    ph = np.cumsum(f * (1 + 0.04 * np.exp(-tt / 0.01))) / SR
    x = 0.6 * np.sin(2 * np.pi * ph) + 0.4 * (2 * (ph % 1) - 1)
    x = fft_filter(x, 40, 2600 if pop else 1400) * np.minimum(1, tt / 0.002) * env_exp(d, d * (0.35 if pop else 0.5))
    thumb = fft_filter(rng.standard_normal(len(tt)), 700, 4000) * env_exp(d, 0.004) * (0.5 if pop else 0.3)
    return np.tanh(1.8 * (x + thumb)) * gain
def ghost_bass(note, gain=0.25):                       # muted 'dead' note: rhythm, almost no pitch
    tt = t_(0.06); return fft_filter(np.sin(2 * np.pi * hz(note) * tt) + 0.6 * rng.standard_normal(len(tt)), 60, 900) * env_exp(0.06, 0.012) * gain
def clav(notes, d=0.16, gain=0.35):
    """clavinet-like staccato chord chop: pulse waves, bright, very short (sits on the off-beats)"""
    tt = t_(d); x = np.zeros(len(tt))
    for n in notes:
        ph = (hz(n) * tt) % 1; x += np.where(ph < 0.3, 1.0, -0.43)
    x = fft_filter(x / len(notes), 250, 5000) * np.minimum(1, tt / 0.002) * env_exp(d, 0.045)
    return np.tanh(2.0 * x) * gain
def wah_chop(note, d=0.18, gain=0.3, up=True):
    """muted wah guitar 'wakka': a saw through a sweeping band-pass"""
    tt = t_(d); ph = (hz(note) * tt) % 1; x = 2 * ph - 1 + 0.5 * rng.standard_normal(len(tt)) * env_exp(d, 0.01)
    x = sweep_bp(x, 500 if up else 2200, 2200 if up else 500, 2.2, 256) * env_exp(d, 0.06)
    return norm(x, 1) * gain
def snare(gain=0.45, ghost=False):
    """tight funk snare (tone + noise); ghost=True = the quiet in-between hits that make the groove"""
    d = 0.18; tt = t_(d); tone = np.sin(2 * np.pi * 190 * tt) * env_exp(d, 0.03)
    nz = fft_filter(rng.standard_normal(len(tt)), 1800, 9000) * env_exp(d, 0.05 if not ghost else 0.02)
    return np.tanh(1.5 * (0.6 * tone + nz)) * gain * (0.22 if ghost else 1)

def funk(t0, t1, add, bpm=100, swing=0.12, bass=True, clav_on=True, wah=True, drums=True, hats=True,
         chords=(("D4", "F#4", "C5"), ("G4", "B4", "F5")), root=("D2", "G2"), kick_g=0.5, energy=1.0):
    """A 2-bar funk loop (16ths, light swing), D7 -> G7 ('Dorian' desi-friendly): syncopated slap bass with ghost
    notes and octave pops, clav chops on the off-beats, wah 'wakka' on the e-and-a, tight backbeat + ghost snares,
    16th hats with an open hat. `add(sound, t, pan)` places a sound. energy 0..1 thins it (fewer layers/hits)."""
    st_ = 60 / bpm / 4
    def T(b, s): return t0 + (b * 16 + s) * st_ + (swing * st_ if s % 2 else 0)
    BASS = [(0, 0, 0), (3, 0, 2), (6, 0, 1), (7, 0, 0), (10, 0, 3), (11, 0, 2), (14, 0, 1)]   # step, root-idx, kind
    b = 0
    while T(b, 0) < t1:
        ci = b % 2; r = root[ci]
        for s in range(16):
            t = T(b, s)
            if t >= t1: break
            if drums:
                if s in (0, 10) or (s == 7 and energy > 0.6): add(kick(kick_g), t, 0)
                if s in (4, 12): add(snare(0.42), t, 0.05)
                elif s in (7, 9, 15) and energy > 0.4: add(snare(0.42, True), t, 0.1)
            if hats and (energy > 0.5 or s % 2 == 0):
                add(hat(0.07 if s % 4 else 0.1, open_=(s == 14 and energy > 0.7)), t, 0.35)
            if clav_on and s in (2, 6, 11, 14) and (energy > 0.3 or s in (6, 14)):
                add(clav(chords[ci], 0.14, 0.3), t, -0.35)
            if wah and energy > 0.55 and s in (1, 9, 13): add(wah_chop(chords[ci][0][:-1] + "3", 0.16, 0.22, s != 13), t, 0.45)
        if bass:
            for s, _, kind in BASS:
                t = T(b, s)
                if t >= t1: break
                if kind == 0: add(slap(r, 0.24, 0.5), t, 0)
                elif kind == 1: add(slap(r, 0.12, 0.42, pop=True), t, 0.1)
                elif kind == 2: add(ghost_bass(r, 0.3), t, 0)
                elif kind == 3 and energy > 0.5: add(slap(r[:-1] + str(int(r[-1]) + 1), 0.1, 0.35, pop=True), t, 0.1)
        b += 1

# ---------- MELLOW / MODERN kit (owner 2026-12-03, from Part 2: "mellow the groove ... scratch disc ... modern") ----------
def rhodes(notes, d=1.6, gain=0.25, trem=4.5):
    """electric-piano chord: sine + bell partial, soft attack, gentle tremolo (warm, sits under speech)"""
    tt = t_(d); x = np.zeros(len(tt))
    for n in notes:
        f = hz(n); x += np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt / 0.25) \
             + 0.12 * np.sin(2 * np.pi * 7.02 * f * tt) * np.exp(-tt / 0.03)
    x = x / len(notes) * np.minimum(1, tt / 0.008) * np.exp(-tt / (d * 0.55)) * (1 + 0.18 * np.sin(2 * np.pi * trem * tt))
    return np.tanh(1.3 * fft_filter(x, 90, 3200)) * gain
def rim(gain=0.3):
    d = 0.08; tt = t_(d); return (np.sin(2 * np.pi * 1700 * tt) * 0.6 + fft_filter(rng.standard_normal(len(tt)), 1500, 6000)) * env_exp(d, 0.008) * gain
def soft_kick(gain=0.6):
    d = 0.4; tt = t_(d); f = 46 + 60 * np.exp(-tt / 0.035)
    return np.tanh(1.2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.14)) * gain
def round_bass(note, d=0.5, gain=0.4):
    f = hz(note); tt = t_(d); x = np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt)
    return np.tanh(1.5 * x * np.minimum(1, tt / 0.01) * np.minimum(1, (d - tt) / 0.04)) * gain

LOFI_CHORDS = [("D3", "F#3", "A3", "C#4", "E4"), ("B2", "D3", "F#3", "A3", "C#4"),
               ("G2", "B2", "D3", "F#3", "A3"), ("A2", "C#3", "E3", "G3", "B3")]      # Dmaj9 Bm9 Gmaj9 A13
LOFI_MINOR = [("B2", "D3", "F#3", "A3", "C#4"), ("G2", "B2", "D3", "F#3", "A3"),
              ("E3", "G3", "B3", "D4"), ("F#2", "A#2", "C#3", "E3")]                  # Bm9 Gmaj9 Em7 F#7
def lofi_beat(t0, t1, add, bpm=86, swing=0.22, energy=0.6, chords=LOFI_CHORDS, keys=True, bass=True, drums=True,
              hats=True):
    """MELLOW modern hip-hop pocket: lazy swung 16ths, soft kick (1, 2-and-a), rim on 2 & 4, soft hats with
    velocity, round bass on the roots, Rhodes chords (one per bar). energy 0..1 adds/thins parts."""
    st_ = 60 / bpm / 4
    def T(b, s): return t0 + (b * 16 + s) * st_ + (swing * st_ if s % 2 else 0)
    b = 0
    while T(b, 0) < t1:
        ch = chords[b % len(chords)]
        if keys and energy > 0.15: add(rhodes(ch, min(16 * st_ * 1.05, t1 - T(b, 0) + 0.3), 0.22), T(b, 0), -0.2)
        for s in range(16):
            t = T(b, s)
            if t >= t1: break
            if drums and energy > 0.3:
                if s in (0, 10) or (s == 7 and energy > 0.7): add(soft_kick(0.55), t, 0)
                if s in (4, 12): add(rim(0.3), t, 0.15)
            if hats and energy > 0.45 and (s % 2 == 0 or energy > 0.8):
                add(hat(0.05 if s % 4 else 0.075), t, 0.35)
        if bass:
            r = ch[0][:-1] + "1" if ch[0][-1] == "2" else ch[0][:-1] + "2"
            for s, dd in ((0, 0.55), (10, 0.3), (14, 0.2)):
                if T(b, s) < t1 and (s == 0 or energy > 0.4): add(round_bass(r, dd, 0.42), T(b, s), 0)
        b += 1

# ---------- MODERN HIP-HOP kit (owner 2026-12-03, Part 2a: "the music is not engaging ... my voice is a bit dull,
# the music should be covering for it") : bouncier, switch-ups every few bars, ear candy, still under the voice ----
def glide808(n0, n1, d=0.6, gain=0.5, glide=0.12):
    f0, f1 = hz(n0), hz(n1); tt = t_(d); f = f1 + (f0 - f1) * np.exp(-tt / glide)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt / 0.004) * env_exp(d, d * 0.7)
    return np.tanh(2.4 * x) * gain
def snare_roll(d=0.5, gain=0.35, n=8):                    # a drum fill into the next section (crescendo)
    out = np.zeros(int(d * SR) + int(0.2 * SR))
    for k in range(n):
        s = snare(gain * (0.35 + 0.65 * k / max(1, n - 1))); i = int(k * d / n * SR); out[i:i + len(s)] += s[:len(out) - i]
    return out
def hat_roll(d=0.25, gain=0.07, n=6):
    out = np.zeros(int(d * SR) + int(0.1 * SR))
    for k in range(n):
        h = hat(gain * (0.6 + 0.4 * k / n)); i = int(k * d / n * SR); out[i:i + len(h)] += h[:len(out) - i]
    return out
def bell_hook(note, d=0.5, gain=0.3):                     # a glassy mallet for the hook riff (cuts through softly)
    f = hz(note); tt = t_(d)
    x = np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt / 0.08) + 0.2 * np.sin(2 * np.pi * 4.2 * f * tt) * np.exp(-tt / 0.03)
    return x * np.minimum(1, tt / 0.003) * env_exp(d, d * 0.4) * gain

def hiphop_beat(t0, t1, add, bpm=90, swing=0.14, energy=0.7, chords=None, keys=True, bass=True, drums=True,
                hats=True, switch=True):
    """MODERN, bouncy hip-hop pocket (lo-fi warmth + trap hats): kick bounce, clap+rim backbeat, 8th hats with
    trap ROLLS at the end of every 2nd bar, 808 on the roots with GLIDES, Rhodes chords. switch=True: every 4th bar
    is a switch-up (drums drop to kick-only + filter-ish thin keys, or a snare fill), so it never loops flat."""
    chords = chords or LOFI_CHORDS; st_ = 60 / bpm / 4
    def T(b, s): return t0 + (b * 16 + s) * st_ + (swing * st_ if s % 2 else 0)
    b = 0
    while T(b, 0) < t1:
        ch = chords[b % len(chords)]; nxt = chords[(b + 1) % len(chords)]
        sw = switch and b % 4 == 3                        # the switch-up bar
        if keys and energy > 0.15:
            add(rhodes(ch, min(16 * st_ * 1.05, max(0.2, t1 - T(b, 0) + 0.3)), 0.2 if not sw else 0.12), T(b, 0), -0.2)
        for s in range(16):
            t = T(b, s)
            if t >= t1: break
            if drums and energy > 0.3:
                if s in (0, 6, 10) or (s == 3 and energy > 0.75): add(kick(0.55 if s == 0 else 0.45), t, 0)
                if not sw and s in (4, 12): add(clap(0.32), t, 0.05); add(rim(0.16), t, -0.1)
                if sw and energy > 0.6 and s == 12: add(snare_roll(4 * st_ * 0.95, 0.3, 8), t, 0.05)
            if hats and energy > 0.45 and s % 2 == 0 and not (s == 14 and b % 2 == 1):
                add(hat(0.06 if s % 4 else 0.08, open_=(s == 6 and energy > 0.8)), t, 0.35)
        if hats and energy > 0.55 and b % 2 == 1 and T(b, 14) < t1: add(hat_roll(2 * st_, 0.06, 6 if energy < 0.85 else 9), T(b, 14), 0.4)
        if bass and energy > 0.25:
            r = ch[0][:-1] + "1"; rn = nxt[0][:-1] + "1"
            for s, dd in ((0, 0.55), (7, 0.25), (10, 0.35)):
                if T(b, s) < t1: add(sub808(r, dd, 0.42), T(b, s), 0)
            if energy > 0.6 and T(b, 14) < t1: add(glide808(r, rn, 0.35, 0.4), T(b, 14), 0)   # slide into the next chord
        b += 1

# ---------- CINEMATIC TENSION kit (owner, Part 2a: "suspenseful, serious ... some tension ... cinematic") ----------
TENSE = [("D2", "A2", "D3", "F3"), ("Bb1", "F2", "Bb2", "D3"), ("G1", "D2", "G2", "Bb2"), ("A1", "E2", "A2", "C#3")]   # i VI iv V
DARK = [("D2", "A2", "D3", "F3"), ("Eb2", "Bb2", "Eb3", "G3"), ("D2", "A2", "D3", "F3"), ("Bb1", "F2", "Bb2", "D3")]   # Phrygian bII: unfair
def _saws(f, tt, n=5, spread=0.16):
    x = np.zeros(len(tt))
    for k in range(n):
        det = spread * (k - (n - 1) / 2) / max(1, (n - 1) / 2); ph = f * 2 ** (det / 12) * tt + rng.random()
        x += 2 * (ph % 1) - 1
    return x / n
def strings(notes, d=4.0, gain=0.2, att=1.0, rel=1.2, bright=1800, trem=0.0):
    """a slow-bowed string section (detuned saws, soft attack, gentle vibrato); trem>0 = tremolo bowing (Hz)"""
    tt = t_(d); x = np.zeros(len(tt)); vib = 0.0025 * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(1, tt / 1.0)
    for n in notes: x += _saws(hz(n) * (1 + vib), tt)
    x = fft_filter(x / len(notes), 60, bright)
    a = np.minimum(1, tt / att) ** 1.5 * np.minimum(1, np.maximum(0, d - tt) / rel)
    if trem: a *= 0.65 + 0.35 * np.sin(2 * np.pi * trem * tt)
    return (x * a * gain).astype(np.float32)
def spiccato(note, d=0.14, gain=0.35, bright=2200):         # a short, bouncing bow note: the ticking pulse of suspense
    tt = t_(d); x = _saws(hz(note), tt, 3, 0.1) + 0.5 * _saws(hz(note) * 2, tt, 2, 0.1)
    return (fft_filter(x, 70, bright) * np.minimum(1, tt / 0.006) * env_exp(d, 0.05) * gain).astype(np.float32)
def taiko(gain=0.7, low=True):                              # deep cinematic drum
    d = 1.1; tt = t_(d); f0 = 95 if low else 160; f = f0 * 0.55 + f0 * 0.45 * np.exp(-tt / 0.05)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.32)
    skin = fft_filter(rng.standard_normal(len(tt)), 80, 900) * env_exp(d, 0.06) * 0.7
    return reverb(np.tanh(1.8 * (body + skin)), 0.9, 0.3)[:int(1.6 * SR)] * gain
def heartbeat(gain=0.5):                                    # lub-dub, felt more than heard
    def th(g): d = 0.3; tt = t_(d); return np.sin(2 * np.pi * (45 + 25 * np.exp(-tt / 0.03)) * tt) * env_exp(d, 0.07) * g
    x = np.zeros(int(0.6 * SR)); a = th(1.0); b = th(0.7); x[:len(a)] += a; s = int(0.26 * SR); x[s:s + len(b)] += b
    return (np.tanh(2 * x) * gain).astype(np.float32)
def braam(notes=("D1", "D2", "A2", "D3"), d=2.8, gain=0.6):  # the big low brass swell (stamps, the punchline)
    tt = t_(d); x = np.zeros(len(tt))
    for n in notes: x += _saws(hz(n), tt, 4, 0.12)
    dark, bright = fft_filter(x, 30, 260), fft_filter(x, 30, 2200)      # the "filter opens then closes" growl, click-free
    op = np.minimum(1, tt / 0.25) * np.exp(-np.maximum(0, tt - 0.25) / 0.9); y = dark + (bright - dark) * op
    a = np.minimum(1, tt / 0.12) * np.minimum(1, (d - tt) / 1.2)
    y = np.tanh(2.2 * y / len(notes)) * a
    return reverb(y, 1.2, 0.3)[:int((d + 0.8) * SR)] * gain
def cluster(d=4.0, gain=0.06):                              # high strings rubbing a semitone: unease
    return strings(("A5", "Bb5", "D6"), d, gain, att=1.5, rel=1.5, bright=6000, trem=7.0)
def piano(note, d=2.6, gain=0.35):                          # a dark, plain piano note (the theme in minor)
    tt = t_(d); f = hz(note); x = sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt / (0.9 / k)) / k ** 1.3 for k in range(1, 7))
    return reverb(x * np.minimum(1, tt / 0.004) * gain, 1.0, 0.35)[:int((d + 0.6) * SR)]
def tension(t0, t1, add, bpm=100, energy=0.6, chords=TENSE, pulse=True, perc=True, drone=True, clock=False,
            heart=False, high=None):
    """cinematic suspense bed: a spiccato pulse (3-3-2 accents) on the chord root, a bowed drone, taikos by energy,
    optional clock tick, heartbeat and a high string cluster. 2 bars per chord."""
    step = 60 / bpm / 4; bar = 16 * step; nb = int(np.ceil((t1 - t0) / bar)); high = energy > 0.65 if high is None else high
    for b in range(nb):
        tb = t0 + b * bar; ch = chords[(b // 2) % len(chords)]; root = ch[0]; up = root[:-1] + str(int(root[-1]) + 1)
        if drone and b % 2 == 0: add(strings(ch, min(2 * bar, t1 - tb) + 0.6, 0.16 + 0.1 * energy, att=0.6, rel=0.8), tb, 0.0)
        if high and b % 2 == 0: add(cluster(min(2 * bar, t1 - tb) + 0.4, 0.03 + 0.03 * energy), tb, 0.3)
        for st in range(16):
            t = tb + st * step
            if t >= t1: break
            acc = st in (0, 3, 6, 10, 13)
            if pulse and (acc or (energy > 0.55 and st % 2 == 0) or energy > 0.8):
                n = up if (st in (6, 13) and energy > 0.5) else root
                add(spiccato(n, 0.13, (0.3 if acc else 0.17) * (0.6 + 0.5 * energy)), t, -0.25 if st % 2 else 0.25)
            if clock and st % 4 == 0: add(tick(0.12, st % 8 == 0), t, 0.4)
            if heart and st == 0: add(heartbeat(0.45), t, 0.0)
            if heart and st == 8 and energy > 0.4: add(heartbeat(0.35), t, 0.0)
            if perc and energy > 0.45 and st == 0: add(taiko(0.42 * energy), t, 0.0)
            if perc and energy > 0.7 and st == 10: add(taiko(0.3 * energy, False), t, -0.2)
            if perc and energy > 0.85 and b % 2 == 1 and st >= 12: add(taiko(0.18 * energy, False), t, 0.2 * (st % 2 * 2 - 1))

# ---------- EPIC / EMOTIONAL kit (owner, Part 2b: "engaging cinematic, like Hans Zimmer or A R Rahman ...
# emotionally connecting ... modern"). The STYLE, not anyone's melodies: our own theme + chords throughout.
# Everything here is DRY: put a hall on the whole bus with hall() (FFT convolution, fast). ----------
EPIC = [("B1", "F#2", "B2", "D3", "F#3"), ("G1", "D2", "G2", "B2", "D3"), ("D2", "A2", "D3", "F#3", "A3"),
        ("A1", "E2", "A2", "C#3", "E3")]                    # vi IV I V in D: the "emotional epic" turn
def hall(bus, size=2.6, wet=0.28, seed=3):
    """fast stereo hall reverb for a whole (N,2) bus"""
    import scipy.signal as _ss
    r = np.random.default_rng(seed); n = int(size * SR); tt = np.arange(n) / SR
    out = bus * (1 - wet * 0.5)
    for ch in range(2):
        ir = r.standard_normal(n) * np.exp(-tt / (size / 6.5)); ir = fft_filter(ir, 180, 6500); ir /= np.sqrt((ir ** 2).sum())
        out[:, ch] += _ss.fftconvolve(bus[:, ch], ir)[:len(bus)] * wet * 3.0
    return out.astype(np.float32)
VOWEL = {"a": ((800, 1.0), (1150, 0.5), (2900, 0.25)), "o": ((450, 1.0), (800, 0.45), (2830, 0.12)),
         "u": ((325, 1.0), (700, 0.3), (2530, 0.08))}
def choir(notes, d=3.0, gain=0.2, vowel="a", att=0.6, rel=1.0):
    """a soft choir 'aah/ooh' (detuned saws through vowel formants, slow vibrato)"""
    tt = t_(d); x = np.zeros(len(tt)); vib = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * tt + 1.3) * np.minimum(1, tt / 0.8)
    for n in notes: x += _saws(hz(n) * vib, tt, 6, 0.22)
    y = sum(fft_filter(x, f / 1.18, f * 1.18) * g for f, g in VOWEL[vowel])
    a = np.minimum(1, tt / att) ** 1.5 * np.minimum(1, np.maximum(0, d - tt) / rel)
    return (y / len(notes) * a * gain * 8.0).astype(np.float32)
def bansuri(note, d=0.6, gain=0.3, slide_from=None, slide=0.12, vib=0.006):
    """bamboo flute: pure tone + breath, a meend (slide) into the note, delayed vibrato"""
    tt = t_(d); f = np.full(len(tt), hz(note))
    if slide_from: k = np.minimum(1, tt / slide); f = hz(slide_from) * (hz(note) / hz(slide_from)) ** (k * k * (3 - 2 * k))
    f = f * (1 + vib * np.sin(2 * np.pi * 5.6 * tt) * np.clip((tt - 0.18) / 0.3, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.07 * np.sin(3 * ph)
    breath = fft_filter(rng.standard_normal(len(tt)), hz(note) * 0.8, hz(note) * 3.5) * 0.12
    a = np.minimum(1, tt / 0.07) * np.minimum(1, np.maximum(0, d - tt) / 0.14) * (1 + 0.15 * np.sin(np.pi * np.minimum(1, tt / d)))
    return ((tone + breath) * a * gain).astype(np.float32)
def piano_dry(note, d=1.4, gain=0.3):                         # felt piano for the ostinato (no reverb: bus hall)
    tt = t_(d); f = hz(note)
    x = sum(np.sin(2 * np.pi * f * k * 1.0005 ** k * tt) * np.exp(-tt / (0.7 / k)) / k ** 1.5 for k in range(1, 6))
    return (fft_filter(x, 40, 3500) * np.minimum(1, tt / 0.003) * np.minimum(1, (d - tt) / 0.1) * gain).astype(np.float32)
def dhol(gain=0.5, low=True):                               # dagga (low, bends down) / tilli (high crack)
    if low:
        d = 0.5; tt = t_(d); f = 70 + 70 * np.exp(-tt / 0.04)
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(d, 0.18) + fft_filter(rng.standard_normal(len(tt)), 100, 900) * env_exp(d, 0.02) * 0.5
    else:
        d = 0.18; tt = t_(d); x = fft_filter(rng.standard_normal(len(tt)), 900, 6000) * env_exp(d, 0.03) + np.sin(2 * np.pi * 420 * tt) * env_exp(d, 0.04) * 0.5
    return (np.tanh(1.5 * x) * gain).astype(np.float32)
def big_snare(gain=0.5):                                    # modern trailer snare/clap (dry; the bus hall makes it big)
    d = 0.5; tt = t_(d); n = fft_filter(rng.standard_normal(len(tt)), 300, 7000) * env_exp(d, 0.09)
    body = np.sin(2 * np.pi * 190 * tt) * env_exp(d, 0.05)
    return (np.tanh(1.8 * (n + 0.6 * body)) * gain).astype(np.float32)
def hybrid_kick(gain=0.7): return (np.tanh(1.3 * (kick(0.8) + np.pad(taiko(0.5)[:int(0.45 * SR)], (0, 0)))) * gain).astype(np.float32)
def epic(t0, t1, add, bpm=104, energy=0.6, chords=EPIC, ost=True, strings_on=True, choir_on=None, sub=True,
         drums=True, dhol_on=False, pulse=True, bars_per_chord=1):
    """Zimmer-style layered build: piano/spiccato 8th ostinato on the chord, a sub pulse that pumps, strings,
    a choir when energy > 0.7, hybrid drums by energy (kick -> + trailer snare -> + toms), optional dhol groove."""
    step = 60 / bpm / 4; bar = 16 * step; nb = int(np.ceil((t1 - t0) / bar)); choir_on = energy > 0.7 if choir_on is None else choir_on
    for b in range(nb):
        tb = t0 + b * bar; ch = chords[(b // bars_per_chord) % len(chords)]; L = min(bar * bars_per_chord, t1 - tb) + 0.4
        if b % bars_per_chord == 0:
            if strings_on: add(strings(ch[1:], L, 0.12 + 0.1 * energy, att=0.35, rel=0.5, bright=5200), tb, 0.0)
            if strings_on and energy > 0.55: add(strings(ch[3:], L, 0.11 * energy, att=0.5, rel=0.5, bright=9000, trem=0.0), tb, 0.35)   # violins up high: air
            if choir_on: add(choir(ch[2:], L, 0.08 + 0.08 * energy, "a" if energy > 0.85 else "o"), tb, 0.0)
        arp = [ch[-3], ch[-2], ch[-1], ch[-2]]
        for st in range(0, 16, 2):
            t = tb + st * step
            if t >= t1: break
            if ost: add(piano_dry(arp[(st // 2) % 4][:-1] + str(int(arp[(st // 2) % 4][-1]) + 1), 0.7, 0.16 + 0.1 * energy), t, 0.3 if st % 4 else -0.3)
            if pulse and energy > 0.5: add(spiccato(ch[1], 0.12, 0.14 + 0.12 * energy), t, -0.2)
            if sub and st % 4 == 0: add(sub808(ch[0][:-1] + str(int(ch[0][-1]) + 0), 60 / bpm * 0.9, 0.15 + 0.1 * energy), t, 0.0)
        for st in range(16):
            t = tb + st * step
            if t >= t1: break
            if drums and energy > 0.4 and st in (0, 10): add(hybrid_kick(0.35 + 0.35 * energy), t)
            if drums and energy > 0.65 and st in (4, 12): add(big_snare(0.2 + 0.3 * energy), t, 0.05)
            if drums and energy > 0.85 and st in (13, 14, 15) and b % 2 == 1: add(taiko(0.2, False), t, 0.3 * (st - 14))
            if energy > 0.5: add(hat(0.07 + 0.1 * energy * (1.0 if st % 4 == 2 else 0.6)), t, 0.35 if st % 2 else -0.35)   # modern 16th shaker
            if dhol_on and st % 2 == 0: add(dhol(0.22 + 0.15 * energy, st in (0, 6, 10)), t + (0.02 if st % 4 == 2 else 0), 0.15)

# ---------- NEWSREEL + NOIR-JAZZ kit (owner, Part 3: "music also can be in a different mood now, but the quality same") ----------
# 1940s newsreel brass + timpani, a noir/swing jazz trio (walking upright bass, brushes, ride, piano comping),
# a harmon-muted trumpet for the theme licks, vibraphone, boxing bell, an 'old radio' bus. All synthesized: ours.
JAZZ_NOIR = [("D2", "F3", "A3", "B3", "E4"), ("Bb1", "Ab3", "D4", "F4", "G4"), ("E2", "D3", "G3", "Bb3", "C4"), ("A1", "G3", "C#4", "F4", "Bb4")]   # Dm6/9  Bb13  Em7b5  A7b9
JAZZ_BRIGHT = [("D2", "F#3", "A3", "C#4", "E4"), ("B1", "A3", "D#4", "F#4", "G#4"), ("E2", "D3", "G3", "B3", "D4"), ("A1", "G3", "C#4", "E4", "B4")]   # Dmaj9  B13  Em9  A13
def upright(note, d=0.5, gain=0.5):
    """upright bass: low pluck + a round sine fundamental, finger thump, quick-ish decay"""
    tt = t_(d); f = hz(note); ph = 2 * np.pi * f * tt
    body = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.exp(-tt / 0.45)
    thump = fft_filter(rng.standard_normal(len(tt)), 60, 600) * env_exp(d, 0.012) * 0.6
    return (np.tanh(1.2 * (body + thump)) * np.minimum(1, tt / 0.004) * np.minimum(1, (d - tt) / 0.04) * gain).astype(np.float32)
def brush(gain=0.2, sweep=False):
    """brush on a snare: a short slap (sweep=False) or a long swish (sweep=True)"""
    d = 0.32 if sweep else 0.14; tt = t_(d); n = fft_filter(rng.standard_normal(len(tt)), 1200, 7000)
    e = np.sin(np.pi * tt / d) ** 1.5 if sweep else np.minimum(1, tt / 0.004) * np.exp(-tt / 0.05)
    return (n * e * gain).astype(np.float32)
def ride(gain=0.12, bell_=False):
    """jazz ride cymbal: inharmonic metal + airy wash"""
    d = 1.1; tt = t_(d); f0 = 520 if not bell_ else 760
    m = sum(np.sin(2 * np.pi * f0 * r * tt + r) * a for r, a in ((1, 0.5), (1.48, 0.4), (2.31, 0.35), (3.73, 0.3), (5.1, 0.25), (7.9, 0.2)))
    w = fft_filter(rng.standard_normal(len(tt)), 5000, 14000)
    return ((m * 0.3 * np.exp(-tt / 0.5) + w * np.exp(-tt / 0.35)) * np.minimum(1, tt / 0.001) * gain).astype(np.float32)
def jpiano(notes, d=0.3, gain=0.18):
    """jazz piano comp: a short chord stab (left-hand voicing), slightly rolled"""
    out = np.zeros(int((d + 0.5) * SR), np.float32)
    for i, n in enumerate(notes):
        x = piano_dry(n, d + 0.45, gain / len(notes) ** 0.5); s = int(i * 0.006 * SR); out[s:s + len(x)] += x[:len(out) - s]
    return out
def muted_trumpet(note, d=0.4, gain=0.25, fall=False, bend_in=True):
    """harmon-muted trumpet (the noir 'wah' colour): buzzy saw through a nasal formant, scoop in, vibrato, optional fall-off"""
    tt = t_(d); f = np.full(len(tt), hz(note))
    if bend_in: f *= 2 ** (-0.6 / 12 * np.exp(-tt / 0.05))
    if fall: f *= 2 ** (-5 / 12 * np.clip((tt - d * 0.6) / (d * 0.4), 0, 1) ** 2)
    f *= 1 + 0.005 * np.sin(2 * np.pi * 5.5 * tt) * np.clip((tt - 0.15) / 0.2, 0, 1)
    ph = np.cumsum(f) / SR; saw = 2 * (ph % 1) - 1
    y = fft_filter(saw, 900, 2600) * 1.4 + fft_filter(saw, 2600, 5200) * 0.4
    a = np.minimum(1, tt / 0.03) * np.minimum(1, np.maximum(0, d - tt) / 0.06)
    return (np.tanh(1.5 * y) * a * gain).astype(np.float32)
def brass(notes, d=0.6, gain=0.35, swell=False):
    """newsreel brass section stab / fanfare chord: bright saws with a fast brightness envelope"""
    tt = t_(d); x = np.zeros(len(tt))
    for n in notes: x += _saws(hz(n), tt, 3, 0.08)
    a = (np.minimum(1, tt / 0.5) ** 2 if swell else np.minimum(1, tt / 0.015)) * np.minimum(1, np.maximum(0, d - tt) / 0.08)
    br = fft_filter(x, 150, 2400) + fft_filter(x, 2400, 7000) * (0.6 * np.exp(-tt / 0.15) + 0.15)
    return (np.tanh(1.3 * br / len(notes) ** 0.5) * a * gain).astype(np.float32)
def timpani(note="D2", gain=0.6, roll=0.0):
    """orchestral timpani hit (or a roll of `roll` seconds ending in a hit)"""
    def hit(g):
        d = 1.6; tt = t_(d); f = hz(note) * (1 + 0.04 * np.exp(-tt / 0.08))
        x = sum(np.sin(2 * np.pi * f * r * tt) * a for r, a in ((1, 1), (1.5, 0.5), (1.98, 0.3), (2.44, 0.15))) * np.exp(-tt / 0.6)
        return (x + fft_filter(rng.standard_normal(len(tt)), 80, 1500) * env_exp(d, 0.01) * 0.5) * g
    if roll <= 0: return (np.tanh(hit(1.0)) * gain).astype(np.float32)
    out = np.zeros(int((roll + 1.6) * SR)); k = 0
    for t in np.arange(0, roll, 0.055):
        g = 0.15 + 0.6 * (t / roll) ** 1.5; s = int(t * SR); h = hit(g * (0.85 + 0.3 * rng.random())); out[s:s + len(h)] += h[:len(out) - s]
    h = hit(1.0); s = int(roll * SR); out[s:s + len(h)] += h[:len(out) - s]
    return (np.tanh(out) * gain).astype(np.float32)
def vibes(note, d=1.2, gain=0.22, trem=5.5):
    """vibraphone: sine + 4th partial, motor tremolo (the lounge colour)"""
    tt = t_(d); f = hz(note)
    x = (np.sin(2 * np.pi * f * tt) * np.exp(-tt / 1.0) + 0.3 * np.sin(2 * np.pi * f * 3.98 * tt) * np.exp(-tt / 0.2))
    return (x * (1 - 0.35 * (0.5 + 0.5 * np.sin(2 * np.pi * trem * tt))) * np.minimum(1, tt / 0.002) * gain).astype(np.float32)
def ring_bell(gain=0.5, n=2):
    """boxing ring bell: ding-ding"""
    out = np.zeros(int((0.25 * n + 1.6) * SR), np.float32)
    for k in range(n):
        x = bell(gain, 1046) + bell(gain * 0.6, 1568); s = int(k * 0.22 * SR); out[s:s + len(x)] += x[:len(out) - s]
    return out
def old_radio(bus, amount=1.0, crackle_gain=0.02):
    """1940s speaker: band-limit 220-4200 Hz, light saturation, record crackle (operates on an (N,2) bus)"""
    y = np.stack([fft_filter(bus[:, c], 220, 4200) for c in range(2)], 1)
    y = np.tanh(1.6 * y) / 1.2; y = y.mean(1, keepdims=True) * np.ones((1, 2))       # mono, like the era
    cr = crackle(len(bus) / SR, crackle_gain)[:len(bus)]
    out = bus * (1 - amount) + (y + cr[:, None]) * amount
    return out.astype(np.float32)
def swing(t0, t1, add, bpm=132, energy=0.6, chords=JAZZ_NOIR, bass=True, drums=True, comp=True, bars_per_chord=1, ride_on=True):
    """noir/swing jazz trio: walking upright bass (4 to the bar, chromatic approach to the next root), ride in the
    swing pattern, brushes on 2 and 4 (+ sweeps), piano comping on the 'Charleston' (1, and-of-2) by energy."""
    beat = 60 / bpm; bar = 4 * beat; sw = beat * 2 / 3      # swung 8th: 2/3 of the beat
    nb = int(np.ceil((t1 - t0) / bar))
    for b in range(nb):
        tb = t0 + b * bar; ch = chords[(b // bars_per_chord) % len(chords)]; nx = chords[((b + 1) // bars_per_chord) % len(chords)]
        r = ch[0]; rr = r[:-1] + "2" if r[-1] == "1" else r
        if bass and energy > 0.15:
            line = [rr, ch[1][:-1] + "2" if ch[1][-1] == "3" else ch[1], ch[2][:-1] + "2" if ch[2][-1] == "3" else ch[2], None]
            nr = nx[0][:-1] + "2" if nx[0][-1] == "1" else nx[0]; f_ap = hz(nr) * 2 ** (1 / 12)           # approach: a half step above
            for k, n in enumerate(line):
                t = tb + k * beat
                if t >= t1: break
                add(upright(n if n else f_ap_note(f_ap), beat * 0.95, 0.42 + 0.12 * energy), t, -0.1)
        for k in range(4):
            t = tb + k * beat
            if t >= t1: break
            if drums and ride_on and energy > 0.25:
                add(ride(0.07 + 0.06 * energy), t, 0.35)
                if k in (1, 3) and t + sw < t1: add(ride(0.05 + 0.04 * energy), t + sw, 0.35)   # ding, ding-ga, ding...
            if drums and k in (1, 3): add(brush(0.10 + 0.12 * energy), t, -0.15)
            if drums and k == 0 and energy > 0.3: add(brush(0.05 + 0.06 * energy, True), t, -0.25)
            if drums and k == 0 and energy > 0.6: add(soft_kick(0.25), t, 0)
        if comp and energy > 0.3:
            for t in (tb, tb + beat + sw):
                if t < t1: add(jpiano(ch[1:], 0.28, 0.12 + 0.12 * energy), t, 0.2)
def f_ap_note(f):
    """nearest note name for a frequency (for the walking bass's approach note)"""
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]; m = int(round(69 + 12 * np.log2(f / 440)))
    return names[m % 12] + str(m // 12 - 1)

# ---------- RETRO SYNTH-POP + ARCADE kit (owner, Part 4: "different mood in the music, but quality high. Quirk high") ----------
# 80s synth-pop (gated-reverb snare, octave synth bass, DX-style FM bells, poly-synth brass, arps), an 8-bit CHIPTUNE
# band (pulse waves + noise drums + game blips), an OOM-PAH brass band (tuba + march snare) for British gags,
# a stadium organ, a sports buzzer, madal (Nepali drum). All synthesized here: copyright-free.
POP = [("D2", "D3", "F#3", "A3", "E4"), ("B1", "D3", "F#3", "B3", "C#4"), ("G1", "D3", "G3", "B3", "F#4"), ("A1", "C#3", "E3", "A3", "E4")]   # Dadd9 Bm(add9) Gmaj7 A
POP_DARK = [("B1", "D3", "F#3", "B3"), ("G1", "D3", "G3", "B3"), ("D2", "D3", "F#3", "A3"), ("A1", "C#3", "E3", "A3")]                 # Bm G D A
def _pulse(f, tt, duty=0.5):
    ph = np.cumsum(np.broadcast_to(f, tt.shape)) / SR % 1.0; return np.where(ph < duty, 1.0, -1.0)
def synth_bass(note, d=0.22, gain=0.4, cutoff=900):
    """80s octave synth bass: two detuned saws, a plucky filter envelope"""
    tt = t_(d); f = hz(note); x = _saws(f, tt, 2, 0.05) + 0.5 * np.sin(2 * np.pi * f / 2 * tt)
    lo = fft_filter(x, None, cutoff * 2.2); hi_ = fft_filter(x, cutoff * 2.2, None)
    y = lo + hi_ * np.exp(-tt / 0.04)
    return (np.tanh(1.4 * y) * np.minimum(1, tt / 0.003) * np.minimum(1, (d - tt) / 0.02) * gain).astype(np.float32)
def gated_snare(gain=0.4):
    """the 80s gated-reverb snare: crack + a big noise tail that is CUT off"""
    d = 0.32; tt = t_(d); n = fft_filter(rng.standard_normal(len(tt)), 400, 9000)
    gate = np.where(tt < 0.22, 1.0, np.maximum(0, 1 - (tt - 0.22) / 0.03))
    body = np.sin(2 * np.pi * 200 * tt) * np.exp(-tt / 0.04)
    return (np.tanh(1.6 * (n * (0.35 + 0.65 * np.exp(-tt / 0.05)) * gate + 0.7 * body)) * gain).astype(np.float32)
def fm_bell(note, d=1.2, gain=0.25, ratio=3.5, index=2.5):
    """DX-style FM bell / e-piano"""
    tt = t_(d); f = hz(note); I = index * np.exp(-tt / 0.25)
    y = np.sin(2 * np.pi * f * tt + I * np.sin(2 * np.pi * f * ratio * tt)) * np.exp(-tt / 0.6)
    return (y * np.minimum(1, tt / 0.002) * gain).astype(np.float32)
def poly_brass(notes, d=0.5, gain=0.3, swell=0.03):
    """80s poly-synth brass stab (saws, filter opens then closes)"""
    tt = t_(d); x = sum(_saws(hz(n), tt, 3, 0.12) for n in notes) / len(notes) ** 0.5
    y = fft_filter(x, 120, 1800) + fft_filter(x, 1800, 6000) * np.exp(-tt / 0.12)
    a = np.minimum(1, tt / swell) * np.minimum(1, np.maximum(0, d - tt) / 0.06)
    return (np.tanh(1.2 * y) * a * gain).astype(np.float32)
def synth_pad(notes, d=3.0, gain=0.15, att=0.4, rel=0.8):
    tt = t_(d); x = sum(_saws(hz(n), tt, 4, 0.2) for n in notes) / len(notes) ** 0.5
    a = np.minimum(1, tt / att) * np.minimum(1, np.maximum(0, d - tt) / rel)
    return (fft_filter(x, 150, 2600) * a * gain).astype(np.float32)
def chip(note, d=0.12, gain=0.18, duty=0.25, slide=0.0):
    """8-bit pulse-wave note (optional pitch slide in semitones)"""
    tt = t_(d); f = hz(note) * 2 ** (slide * tt / d / 12)
    return (_pulse(f, tt, duty) * np.minimum(1, (d - tt) / 0.01) * gain).astype(np.float32)
def chip_noise(gain=0.15, d=0.06, hi=True):
    """8-bit noise drum (LFSR-ish: sample-and-hold noise)"""
    n = int(d * SR); step = 3 if hi else 24; x = np.repeat(rng.uniform(-1, 1, n // step + 1), step)[:n]
    return (x * np.exp(-t_(d) / (d / 3)) * gain).astype(np.float32)
def coin(gain=0.2): return np.concatenate([chip("B5", 0.06, gain), chip("E6", 0.22, gain)])
def blip(note="A5", gain=0.15): return chip(note, 0.07, gain, 0.5)
def level_up(gain=0.2):
    return np.concatenate([chip(n, 0.08, gain, 0.5) for n in ("D5", "F#5", "A5", "D6", "F#6", "A6")] + [chip("D7", 0.4, gain * 0.8, 0.25)])
def chiptune(t0, t1, add, bpm=140, energy=0.6, chords=POP, lead=None):
    """8-bit band: pulse bass on 8ths, a fast arpeggio (the classic chip chord), noise hats + 'kick' on beats"""
    st = 60 / bpm / 4; b = 0
    while t0 + b * 16 * st < t1:
        ch = chords[b % len(chords)]; tb = t0 + b * 16 * st
        for s in range(16):
            t = tb + s * st
            if t >= t1: break
            if s % 2 == 0: add(chip(ch[0][:-1] + str(int(ch[0][-1]) + 1), st * 1.8, 0.16, 0.5), t, -0.2)
            if energy > 0.35: n = ch[1 + s % (len(ch) - 1)]; add(chip(n[:-1] + str(int(n[-1]) + 2), st * 0.9, 0.07 + 0.05 * energy, 0.125), t, 0.25)
            if s % 4 == 0: add(chip_noise(0.22, 0.09, False), t, 0)
            if s % 8 == 4 and energy > 0.4: add(chip_noise(0.2, 0.12, True), t, 0.1)
            if energy > 0.55 and s % 2 == 1: add(chip_noise(0.06, 0.03, True), t, 0.3)
        b += 1
def synthpop(t0, t1, add, bpm=112, energy=0.6, chords=POP, arp=True, drums=True, bass=True, pad=True):
    """80s synth-pop band: octave 8th synth bass, gated snare on 2+4, LinnDrum-ish kick + 16th hats, FM bell arp, pad"""
    st = 60 / bpm / 4; b = 0
    while t0 + b * 16 * st < t1:
        ch = chords[b % len(chords)]; tb = t0 + b * 16 * st; L = min(16 * st, t1 - tb) + 0.2
        if pad and energy > 0.2: add(synth_pad(ch[1:], L, 0.08 + 0.06 * energy, 0.2, 0.3), tb, 0)
        for s in range(16):
            t = tb + s * st
            if t >= t1: break
            r = ch[0]
            if bass and s % 2 == 0: add(synth_bass(r if s % 4 == 0 else r[:-1] + str(int(r[-1]) + 1), st * 1.7, 0.3 + 0.12 * energy), t, 0)
            if drums and energy > 0.3:
                if s in (0, 8) or (s == 10 and energy > 0.7): add(kick(0.5), t, 0)
                if s in (4, 12): add(gated_snare(0.25 + 0.15 * energy), t, 0.05)
                if energy > 0.45: add(hat(0.05 + 0.04 * energy * (1 if s % 2 == 0 else 0.6)), t, 0.35)
            if arp and energy > 0.4 and s % 2 == 0:
                n = ch[1 + (s // 2) % (len(ch) - 1)]; add(fm_bell(n[:-1] + str(int(n[-1]) + 1), 0.4, 0.06 + 0.06 * energy), t, -0.3)
        b += 1
def tuba(note, d=0.3, gain=0.4):
    tt = t_(d); f = hz(note); ph = 2 * np.pi * f * tt
    x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph) + 0.1 * np.sin(4 * ph)
    a = np.minimum(1, tt / 0.03) * np.minimum(1, np.maximum(0, d - tt) / 0.05)
    return (np.tanh(1.3 * x) * a * gain).astype(np.float32)
def oompah(t0, t1, add, bpm=112, chords=(("D2", "F#3", "A3", "D4"), ("A1", "E3", "A3", "C#4")), energy=0.6):
    """a cheeky brass-band march: tuba on 1 and 3 (root, fifth), brass 'pah' chords on 2 and 4, march snare + cymbal"""
    beat = 60 / bpm; b = 0
    while t0 + b * 4 * beat < t1:
        ch = chords[b % len(chords)]; tb = t0 + b * 4 * beat
        for k in range(4):
            t = tb + k * beat
            if t >= t1: break
            if k % 2 == 0:
                r = ch[0] if k == 0 else (hz(ch[0]) * 1.5); add(tuba(r if isinstance(r, str) else f_ap_note(r), beat * 0.8, 0.45), t, -0.1)
                add(kick(0.25), t, 0)
            else:
                add(brass(ch[1:], beat * 0.45, 0.22 + 0.1 * energy), t, 0.15); add(snare(0.2 + 0.1 * energy), t, 0.1)
            if energy > 0.5: add(snare(0.08, ghost=True), t + beat / 2, 0.1)
        b += 1
def organ(notes, d=1.0, gain=0.2):
    """stadium/church-ish organ: drawbar sines + leslie wobble"""
    tt = t_(d); x = np.zeros(len(tt))
    for n in notes:
        f = hz(n); w = 1 + 0.003 * np.sin(2 * np.pi * 6.5 * tt)
        for h, a in ((0.5, 0.6), (1, 1), (2, 0.6), (3, 0.3), (4, 0.25)): x += a * np.sin(2 * np.pi * f * h * np.cumsum(w) / SR)
    a = np.minimum(1, tt / 0.01) * np.minimum(1, np.maximum(0, d - tt) / 0.04)
    return (x / len(notes) * a * gain * 0.4).astype(np.float32)
def buzzer(d=0.7, gain=0.35):
    """sports buzzer / quiz 'wrong' horn"""
    tt = t_(d); x = np.sign(np.sin(2 * np.pi * 110 * tt)) + 0.6 * np.sign(np.sin(2 * np.pi * 116 * tt))
    return (fft_filter(x, 100, 3000) * np.minimum(1, np.maximum(0, d - tt) / 0.03) * gain * 0.5).astype(np.float32)
def applause(d=1.5, gain=0.25):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 60)):
        c = clap(rng.uniform(0.1, 0.3)); s = int(rng.uniform(0, d - 0.3) * SR); out[s:s + len(c)] += c[:len(out) - s]
    return (out * np.minimum(1, t_(d) / 0.15) * np.minimum(1, (d - t_(d)) / 0.5) * gain).astype(np.float32)
def madal(gain=0.4, low=True):
    """Nepali madal: deep 'dhin' (low head) / bright 'ta' (high head)"""
    if low:
        d = 0.4; tt = t_(d); f = 90 + 40 * np.exp(-tt / 0.03); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.15)
    else:
        d = 0.15; tt = t_(d); x = np.sin(2 * np.pi * 380 * tt) * np.exp(-tt / 0.05) + fft_filter(rng.standard_normal(len(tt)), 1500, 6000) * np.exp(-tt / 0.01) * 0.5
    return (np.tanh(1.4 * x) * gain).astype(np.float32)
def creak(d=0.7, gain=0.25):
    """door creak: a slow, scratchy pitch wobble"""
    tt = t_(d); f = 180 + 120 * np.sin(2 * np.pi * 1.3 * tt) ** 2
    x = _pulse(f, tt, 0.1) * (0.6 + 0.4 * rng.random(len(tt)))
    return (fft_filter(x, 300, 2500) * np.sin(np.pi * tt / d) * gain * 0.5).astype(np.float32)

# ---------- weather-report / courtroom / silence kit (video 002 Part 5) ----------
SMOOTH = [("D2", "F#3", "A3", "C#4", "E4"), ("G2", "F#3", "B3", "D4", "E4"), ("E2", "D3", "G3", "B3", "F#4"), ("A1", "G3", "C#4", "E4", "B4")]   # Dmaj9 Gmaj9 Em9 A13
SMOOTH_DARK = [("B1", "A3", "D4", "F#4"), ("G1", "F#3", "B3", "D4"), ("E2", "D3", "G3", "B3"), ("F#2", "E3", "A#3", "C#4")]  # Bm7 Gmaj7 Em7 F#7
def smooth_jazz(t0, t1, add, bpm=92, energy=0.5, chords=SMOOTH, vib=True):
    """WEATHER-CHANNEL smooth jazz: Rhodes on 1 and the 'and' of 2, fretless-ish round bass walking roots/fifths,
    soft kick + rim + shaker, a vibes answer every other bar. Polite, glossy, slightly cheesy (that is the joke)."""
    st = 60 / bpm / 4; b = 0
    while t0 + b * 16 * st < t1:
        ch = chords[b % len(chords)]; tb = t0 + b * 16 * st
        for s in range(16):
            t = tb + s * st
            if t >= t1: break
            if s in (0, 6): add(rhodes(ch[1:], st * (6 if s == 0 else 10), 0.16 + 0.06 * energy), t, -0.15)
            if s in (0, 6, 8, 14):
                r = ch[0]; n = r if s in (0, 8) else (r[:-1] + str(int(r[-1]) + 1))
                add(round_bass(n, st * 1.8, 0.26 + 0.1 * energy), t, 0)
            if energy > 0.3:
                if s in (0, 10): add(soft_kick(0.38), t, 0)
                if s in (4, 12): add(rim(0.14 + 0.06 * energy), t, 0.15)
                add(fft_filter(rng.standard_normal(int(0.05 * SR)), 5000, 11000) * env_exp(0.05, 0.012) * (0.05 if s % 2 else 0.03), t, 0.4)
        if vib and b % 2 == 1:
            for k, n in enumerate(ch[2:5]): add(vibes(n[:-1] + str(int(n[-1]) + 1), 0.8, 0.07), tb + (10 + 2 * k) * st, 0.3)
        b += 1
def crickets(d=1.5, gain=0.12, seed=3):
    """night crickets: 4.5 kHz chirps in groups of 3, two insects (the 'nothing happened' silence)"""
    r = np.random.default_rng(seed); x = np.zeros(int(d * SR)); tt = t_(0.018)
    chirp = np.sin(2 * np.pi * 4500 * tt) * np.sin(np.pi * tt / 0.018)
    for f0, off, per in ((4500, 0.05, 0.42), (4900, 0.27, 0.55)):
        t = off
        while t < d - 0.12:
            for k in range(3):
                s = int((t + k * 0.03) * SR); c = np.sin(2 * np.pi * f0 * tt) * np.sin(np.pi * tt / 0.018)
                x[s:s + len(c)] += c[:len(x) - s] * (0.7 + 0.3 * r.random())
            t += per * (0.9 + 0.2 * r.random())
    return (x * gain).astype(np.float32)
def gavel(gain=0.7):
    """a wooden gavel on its block: a dry knock + a short low body + a little room"""
    d = 0.35; tt = t_(d)
    knock = fft_filter(rng.standard_normal(len(tt)), 600, 4000) * env_exp(d, 0.012)
    body = np.sin(2 * np.pi * (180 + 80 * np.exp(-tt / 0.02)) * tt) * env_exp(d, 0.06)
    return reverb(np.tanh(2 * (knock + 0.8 * body)) * gain, 0.3, 0.2)
def tape_rewind(d=1.2, gain=0.3):
    """VHS rewind: a fast squeal rising + a motor hum + flutter"""
    tt = t_(d); f = 600 + 2400 * (tt / d) ** 0.7
    squeal = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * tt))
    hum = fft_filter(rng.standard_normal(len(tt)), 200, 1200) * 0.6
    return (fft_filter(squeal * 0.5 + hum, 150, 6000) * np.minimum(1, tt / 0.05) * np.minimum(1, (d - tt) / 0.08) * gain).astype(np.float32)
def static_burst(d=0.25, gain=0.3):
    tt = t_(d); return (fft_filter(rng.standard_normal(len(tt)), 800, 9000) * np.minimum(1, (d - tt) / 0.05) * gain).astype(np.float32)
def thunder(d=2.2, gain=0.5, crack=False):
    tt = t_(d); x = fft_filter(rng.standard_normal(len(tt)), 30, 260 if not crack else 1800) * np.exp(-tt / (d * 0.35))
    x *= 1 + 0.6 * np.sin(2 * np.pi * 3.1 * tt) * np.exp(-tt / 0.6)
    return (np.tanh(2 * x) * np.minimum(1, tt / (0.01 if crack else 0.15)) * gain).astype(np.float32)

# ---------- dream / alpine storybook kit (video 002 Part 6a) ----------
def music_box(note, d=1.2, gain=0.2):
    """a tiny steel comb: bright, inharmonic shimmer, fast decay"""
    f = hz(note); tt = t_(d)
    x = np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * 3.01 * f * tt) * np.exp(-tt / 0.15) + 0.25 * np.sin(2 * np.pi * 5.4 * f * tt) * np.exp(-tt / 0.05)
    return (x * np.exp(-tt / (d * 0.4)) * np.minimum(1, tt / 0.002) * gain / 1.6).astype(np.float32)
def harp(note, d=1.4, gain=0.22):
    f = hz(note); tt = t_(d); x = sum(np.sin(2 * np.pi * k * f * tt) * np.exp(-tt * (1.5 + k)) / k for k in range(1, 6))
    return (x * np.minimum(1, tt / 0.003) * gain).astype(np.float32)
def harp_gliss(notes, d=0.9, gain=0.2, note_d=1.6):
    """an upward harp glissando over the given scale notes (the dream / thought dissolve)"""
    n = len(notes); out = np.zeros(int((d + note_d) * SR), np.float32)
    for i, nt in enumerate(notes):
        s = int(i * d / n * SR); h = harp(nt, note_d, gain); out[s:s + len(h)] += h
    return out
def alphorn(note, d=1.6, gain=0.3):
    """a soft, breathy alphorn: low harmonics, slow attack, a little pitch scoop"""
    f = hz(note); tt = t_(d); fi = f * (1 - 0.03 * np.exp(-tt / 0.12))
    ph = 2 * np.pi * np.cumsum(fi) / SR; x = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.12 * np.sin(4 * ph)
    x += 0.05 * fft_filter(rng.standard_normal(len(tt)), 300, 2500)
    return (np.tanh(x) * np.minimum(1, tt / 0.12) * np.minimum(1, (d - tt) / 0.3) * gain).astype(np.float32)
def cuckoo(gain=0.3):
    """cuck-oo: two soft whistled notes a major third apart"""
    def w(f, d):
        tt = t_(d); return np.sin(2 * np.pi * f * tt) * np.sin(np.pi * tt / d) ** 0.6
    return (np.concatenate([w(hz("E6"), 0.14), np.zeros(int(0.05 * SR)), w(hz("C6"), 0.22)]) * gain).astype(np.float32)
ALPINE = [("D2", "F#3", "A3", "D4"), ("A1", "E3", "G3", "C#4"), ("G1", "D3", "G3", "B3"), ("A1", "E3", "A3", "C#4")]   # D A7 G A
def waltz(t0, t1, add, bpm=150, energy=0.5, chords=ALPINE, box=True):
    """a light storybook waltz in 3/4: bass on 1, pizzicato-ish harp chords on 2 and 3, music-box tune on top"""
    beat = 60 / bpm; b = 0
    while t0 + b * 3 * beat < t1:
        ch = chords[(b // 2) % len(chords)]; tb = t0 + b * 3 * beat
        add(round_bass(ch[0], beat * 0.9, 0.3 + 0.1 * energy), tb, 0)
        for k in (1, 2):
            if tb + k * beat < t1:
                for n in ch[1:]: add(harp(n, beat * 1.2, 0.06 + 0.04 * energy), tb + k * beat, 0.1)
        if box and energy > 0.3:
            n = ch[1 + b % (len(ch) - 1)]; add(music_box(n[:-1] + str(int(n[-1]) + 2), 1.0, 0.07 + 0.05 * energy), tb, -0.3)
            if b % 2: add(music_box(ch[-1][:-1] + str(int(ch[-1][-1]) + 2), 0.8, 0.05), tb + 2 * beat, 0.3)
        b += 1

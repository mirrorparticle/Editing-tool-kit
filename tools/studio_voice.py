#!/usr/bin/env python3
"""studio_voice.py - polish the owner's voiceover WITHOUT changing how it sounds. Run ONLY when the owner asks.

  python3 -I tools/studio_voice.py in.wav out.wav [--target -14]                 # NATURAL (default, 2026-12-08)
  python3 -I tools/studio_voice.py in.wav out.wav --clean 8                     # natural + LIGHT DeepFilterNet (8 dB max)
  python3 -I tools/studio_voice.py in.wav out.wav --heavy [--atten 28] [--no-ai] # the OLD chain (rejected by the owner)

NATURAL (owner 2026-12-08: "the recording is much clearer; after your editing it is not satisfactory"): the owner's
recording is already clean (room noise ~54 dB below speech), so: high-pass 70 Hz, -1.5 dB @250 Hz, ONE gentle
compressor (2:1, soft knee, ~2-4 dB reduction), a light de-esser, then exact loudness + true-peak limit. No AI
denoise, no gate/expander, no presence/air boosts, no second compressor.
OLD (--heavy), kept for noisy recordings only:

Chain (timing is never changed, so cuts/captions stay in sync):
  1. DeepFilterNet3 neural speech enhancement (removes room noise, hum, fan, most room echo tail).
     --atten caps how much noise is removed (dB); 24-32 keeps the voice natural (default 28).
  2. Mastering (ffmpeg): high-pass 75 Hz + low-pass 18 kHz -> de-mud -2.5 dB @300 Hz -> presence +2 dB @3.2 kHz ->
     air +2.5 dB shelf @10 kHz -> de-esser -> gentle downward expander (cleans breaths/room between
     phrases) -> 2-stage compression (glue + peak control) -> limiter.
  3. Two-pass loudnorm to --target LUFS (YouTube/Shorts/IG: -14) with -1 dBTP; 48 kHz 24-bit stereo.
Prints before/after loudness and the noise floor in pauses.

Setup (cloud box, once): pip install deepfilternet soundfile; torch/torchaudio CPU wheels;
weights: raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3.zip unzipped into
~/.cache/DeepFilterNet/DeepFilterNet3 (github.com/.../raw/... returns 403 behind the proxy).
"""
import json, os, re, subprocess, sys, tempfile, types
import numpy as np

def arg(name, default=None):
    return sys.argv[sys.argv.index("--" + name) + 1] if "--" + name in sys.argv else default

src, dst = sys.argv[1], sys.argv[2]
target = float(arg("target", -14))
heavy = "--heavy" in sys.argv
atten = float(arg("atten", 28)) if heavy else float(arg("clean", 0))
use_ai = ("--no-ai" not in sys.argv) and atten > 0
tmp = tempfile.mkdtemp()
a48 = os.path.join(tmp, "in48.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "48000", "-c:a", "pcm_f32le", a48], check=True)

def stats(path):
    """integrated loudness + noise floor (median RMS of the quietest 10% of 50 ms windows)"""
    log = subprocess.run(["ffmpeg", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    import soundfile as sf
    x, sr = sf.read(path, always_2d=True); x = x.mean(1)
    w = int(sr * 0.05); n = len(x) // w
    rms = np.sqrt((x[: n * w].reshape(n, w) ** 2).mean(1) + 1e-12)
    rms = rms[rms > 1e-5]                      # ignore digital silence between cuts
    floor = 20 * np.log10(np.percentile(rms, 10)) if len(rms) else -120.0
    return (float(I[-1]) if I else None), round(float(floor), 1)

before = stats(a48)
stage1 = a48
if use_ai:
    try:
        # torchaudio >= 2.1 removed torchaudio.backend; DeepFilterNet only needs the name
        m = types.ModuleType("torchaudio.backend"); c = types.ModuleType("torchaudio.backend.common")
        c.AudioMetaData = object; m.common = c
        sys.modules.setdefault("torchaudio.backend", m); sys.modules.setdefault("torchaudio.backend.common", c)
        import torch, soundfile as sf
        from df.enhance import init_df, enhance
        model, df_state, _ = init_df(log_level="ERROR")
        x, sr = sf.read(a48, dtype="float32")
        y = enhance(model, df_state, torch.from_numpy(x)[None], atten_lim_db=atten).squeeze(0).numpy()
        stage1 = os.path.join(tmp, "dfn.wav")
        sf.write(stage1, y, sr, subtype="FLOAT")
        print(f"AI denoise: DeepFilterNet3 (atten limit {atten:g} dB)")
    except Exception as e:  # keep going with the classic chain
        print("AI denoise unavailable -> classic denoise only:", e)
        use_ai = False

NATURAL = ("highpass=f=70:poles=2,equalizer=f=250:t=q:w=1.0:g=-1.5,"
           "acompressor=threshold=-22dB:ratio=2:attack=20:release=250:knee=6:makeup=1,deesser=i=0.15:m=0.5:f=0.5")
chain = ("highpass=f=75:poles=2,lowpass=f=18000,"
         + ("" if use_ai else "afftdn=nr=14:nf=-45:tn=1,")
         + "equalizer=f=300:t=q:w=1.0:g=-2.5,"
         "equalizer=f=3200:t=q:w=1.2:g=2,"
         "treble=g=2.5:f=10000:t=s:w=0.7,"
         "deesser=i=0.35:m=0.5:f=0.5,"
         "agate=threshold=0.012:ratio=1.8:range=0.25:attack=8:release=180,"
         "acompressor=threshold=-26dB:ratio=2.5:attack=15:release=180:makeup=2,"
         "acompressor=threshold=-14dB:ratio=5:attack=3:release=60:makeup=1,"
         "alimiter=limit=0.89:attack=4:release=40:level=false")
chain = chain if heavy else NATURAL
pre = os.path.join(tmp, "pre.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", stage1, "-af", chain, "-c:a", "pcm_f32le", pre], check=True)
# loudness: measure -> exact gain -> true-peak limiter at -1 dBTP (hits the target; loudnorm's
# linear mode silently falls short when peaks are high). Up to 5 rounds to absorb limiter loss.
cur = pre
for rnd in range(5):
    I_now = stats(cur)[0]
    gain = target - I_now
    nxt = os.path.join(tmp, f"lev{rnd}.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cur, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.891:attack=2:release=50:level=false",
                    "-c:a", "pcm_f32le", nxt], check=True)
    cur = nxt
    if abs(stats(cur)[0] - target) < 0.3: break
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cur, "-ar", "48000", "-ac", "2", "-c:a", "pcm_s24le", dst], check=True)
after = stats(dst)
print(f"loudness  {before[0]} LUFS -> {after[0]} LUFS (target {target:g})")
print(f"noise floor in pauses  {before[1]} dBFS -> {after[1]} dBFS")
print("saved", dst)

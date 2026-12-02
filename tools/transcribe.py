#!/usr/bin/env python3
"""Word-level transcription with faster-whisper.

  python3 -I tools/transcribe.py voice.wav words.json [--model medium.en] [--lang en]

Writes [{"w": word, "s": start, "e": end}, ...] and prints the segments.
NOTE: Whisper word *starts* after a long pause are often early/late by up to ~1 s.
Never cut audio on Whisper timings - use tools/cut_on_silence.py (real silences) instead.
"""
import json, sys, wave, subprocess, tempfile, os
import numpy as np
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "medium.en"
lang = sys.argv[sys.argv.index("--lang") + 1] if "--lang" in sys.argv else None
tmp = os.path.join(tempfile.mkdtemp(), "a.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", tmp], check=True)
wf = wave.open(tmp)
audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768  # avoids PyAV version issues
m = WhisperModel(model, device="cpu", compute_type="int8")
segs, _ = m.transcribe(audio, word_timestamps=True, beam_size=5, language=lang)
words = []
for s in segs:
    print(f"[{s.start:7.2f}-{s.end:7.2f}] {s.text}")
    words += [{"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)} for w in s.words]
json.dump(words, open(out, "w"), indent=0)

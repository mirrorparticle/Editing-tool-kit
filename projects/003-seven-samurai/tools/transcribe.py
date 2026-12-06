"""Word-timed transcript (faster-whisper). Usage: python transcribe.py <audio> <out.txt> [model] [lang]"""
import subprocess, sys
import numpy as np
import imageio_ffmpeg
from faster_whisper import WhisperModel

src, out = sys.argv[1], sys.argv[2]
# decode with ffmpeg to 16 kHz mono float (the bundled PyAV rejects faster-whisper's open() args)
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", src, "-ac", "1", "-ar", "16000",
                      "-f", "f32le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
model = sys.argv[3] if len(sys.argv) > 3 else "small"
lang = sys.argv[4] if len(sys.argv) > 4 else None
m = WhisperModel(model, device="cpu", compute_type="int8")
segs, info = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=False)
with open(out, "w", encoding="utf-8") as f:
    f.write(f"# language {info.language} p={info.language_probability:.2f}\n")
    for s in segs:
        f.write(f"[{s.start:7.2f} - {s.end:7.2f}] {s.text.strip()}\n")
print(open(out, encoding="utf-8").read())

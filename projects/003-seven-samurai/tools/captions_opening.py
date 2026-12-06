"""Word-timed captions for the opening (0 - END s) of "Samurai 1st reel Copy 01".
Transcribes each VOICE SOURCE once (word timestamps), keeps only the words inside each timeline clip's
source in/out, shifts them to timeline time -> words_opening.json. Phrases are built by make_srt().
Usage: python captions_opening.py
"""
import json, subprocess
import numpy as np, imageio_ffmpeg
from faster_whisper import WhisperModel
from opening_mix import SRC, CLIPS

FF = imageio_ffmpeg.get_ffmpeg_exe()
VOICE = {"rgv", "script", "intro", "rec1912"}
END = 75.0


def load(path, a=None, b=None):
    cmd = [FF, "-v", "error"] + (["-ss", str(a), "-t", str(b - a)] if a is not None else []) + \
          ["-i", path, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)


def main():
    m = WhisperModel("small", device="cpu", compute_type="int8")
    clips = [c for c in CLIPS if c[0] in VOICE and c[1] < END]
    words = []
    cache = {}
    for src, start, a, b, _ in clips:
        # transcribe a window around the used part of the source (context helps accuracy)
        lo, hi = max(0, a - 3), b + 3
        key = (src, lo, hi)
        if key not in cache:
            segs, _ = m.transcribe(load(SRC[src], lo, hi), language="en", word_timestamps=True)
            cache[key] = [(w.start + lo, w.end + lo, w.word.strip()) for s in segs for w in s.words]
        for ws, we, w in cache[key]:
            mid = (ws + we) / 2
            if a <= mid <= b:
                words.append({"t0": round(start + ws - a, 3), "t1": round(start + we - a, 3), "w": w, "src": src})
    words.sort(key=lambda x: x["t0"])
    json.dump(words, open("words_opening.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for w in words:
        print(f'{w["t0"]:7.2f} {w["t1"]:7.2f} {w["src"]:8s} {w["w"]}')


if __name__ == "__main__":
    main()

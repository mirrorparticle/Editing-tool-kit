"""Voice track (A1 RGV + A2 owner) of "Samurai 1st reel Copy 01" as read 2026-12-07 (owner's rough VO):
1) vo_timeline.wav  = the voice exactly as placed on the timeline (0 - 872.1 s), mono 48 kHz
2) vo_words.json    = every word with timeline times (transcribed per source, mapped through clip in/out)
Usage: python vo_words.py
"""
import json, subprocess
import numpy as np, imageio_ffmpeg
from faster_whisper import WhisperModel

FF = imageio_ffmpeg.get_ffmpeg_exe()
CAP = r"F:\Projects\New beginning\The Story teller\Adobe Premiere Pro Captured Audio\First Project"
SRC = {
    "rgv": r"C:\Users\user\Downloads\Did a bound script lead to RGVs downfall_ @Gamechangersofindia.mp4",
    "script": r"F:\Projects\New beginning\The Story teller\Story 1\script.wav",
    "intro": r"F:\Projects\New beginning\The Story teller\Story 1\script seven samurai intro.wav",
    "rec1912": r"C:\Users\user\Videos\2026-09-14 19-12-35.mp4",
    "a237": CAP + r"\Audio 2_37.wav",
    "a238": CAP + r"\Audio 2_38.wav",
}
# (source, timeline start, source in, source out)  -- A1 + A2 exactly as in Premiere
CLIPS = [
    ("rgv", 0, 19.467, 25),
    ("script", 5.2, 0, 2.1), ("script", 7.3, 2.633, 5), ("script", 15.667, 9.533, 12.767),
    ("script", 30.433, 17.6, 19.067), ("script", 33.333, 19.967, 21), ("script", 35.233, 22.9, 23.967),
    ("intro", 47.167, 6.533, 13.533), ("intro", 65.1, 55.933, 57.5), ("intro", 66.667, 58.733, 63.5),
    ("rec1912", 74.033, 84.9, 90.267), ("rec1912", 79.4, 94.3, 97.933), ("rec1912", 83.033, 99.5, 115.133),
    ("rec1912", 197.133, 169.833, 204.9), ("rec1912", 233.8, 206.5, 208.667), ("rec1912", 240.667, 213.367, 235.433),
    ("rec1912", 262.733, 275.867, 296.667), ("rec1912", 284.433, 297.567, 310.733),
    ("rec1912", 299.4, 312.533, 413.233), ("rec1912", 402.733, 415.867, 508.233),
    ("rec1912", 524.567, 508.233, 519.033),
    ("a237", 537.5, 0.433, 117.8), ("a238", 730.433, 0.433, 142.033),
]
SR = 48000
END = 872.1


def load(path, a, b, sr):
    raw = subprocess.run([FF, "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", path, "-ac", "1", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def main():
    out = np.zeros(int(END * SR) + SR, np.float32)
    for src, start, a, b in CLIPS:
        x = load(SRC[src], a, b, SR)
        i = int(round(start * SR)); out[i:i + len(x)] += x
    import wave
    with wave.open("vo_timeline.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    m = WhisperModel("small", device="cpu", compute_type="int8")
    words = []
    for k, (src, start, a, b) in enumerate(CLIPS):
        segs, _ = m.transcribe(load(SRC[src], a, b, 16000), language="en", word_timestamps=True,
                               condition_on_previous_text=False)
        for s in segs:
            for w in s.words:
                words.append({"t0": round(start + w.start, 3), "t1": round(start + w.end, 3),
                              "w": w.word.strip(), "clip": k})
        print("clip", k, src, "done", flush=True)
    json.dump(words, open("vo_words.json", "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    # readable transcript: one line per pause-separated phrase
    lines, cur = [], []
    for w in words:
        if cur and w["t0"] - cur[-1]["t1"] > 0.6:
            lines.append(cur); cur = []
        cur.append(w)
    lines.append(cur)
    with open("vo_transcript.txt", "w", encoding="utf-8") as f:
        for ln in lines:
            f.write(f'[{ln[0]["t0"]:7.2f}-{ln[-1]["t1"]:7.2f}] ' + " ".join(x["w"] for x in ln) + "\n")


if __name__ == "__main__":
    main()

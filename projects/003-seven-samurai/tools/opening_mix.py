"""Rebuild the audible mix of "Samurai 1st reel Copy 01" from 0 to END seconds
(unmuted tracks only: A1 RGV, A2 voice, A4 music, A7/A8 clip sound) so we can
transcribe it and time the opening. Clip data = Filmit pr_getSequenceState, 2026-12-07.
Usage: python -I opening_mix.py <out.wav> [END]
"""
import subprocess, sys, imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
DL = r"C:\Users\user\Downloads"
TG = DL + r"\Telegram Desktop"
VID = r"C:\Users\user\Videos"
STORY = r"F:\Projects\New beginning\The Story teller\Story 1"
SRC = {
    "rgv": DL + r"\Did a bound script lead to RGVs downfall_ @Gamechangersofindia.mp4",
    "script": STORY + r"\script.wav",
    "intro": STORY + r"\script seven samurai intro.wav",
    "rec1912": VID + r"\2026-09-14 19-12-35.mp4",
    "music": DL + r"\High Noon - The Grey Room _ Density & Time.mp3",
    "v13": TG + r"\video_2026-09-03_18-25-13.mp4",
    "v17": TG + r"\video_2026-09-03_18-25-17.mp4",
    "v22": TG + r"\video_2026-09-03_18-25-22.mp4",
    "v11": TG + r"\video_2026-09-03_18-27-11.mp4",
    "v12": TG + r"\video_2026-09-03_18-27-12.mp4",
    "r1931": VID + r"\2026-09-04 19-31-59.mp4",
}
# (source, timeline start, source in, source out, gain)
CLIPS = [
    ("rgv", 0, 19.467, 25, 1),
    ("script", 5.2, 0, 2.1, 1), ("script", 7.3, 2.633, 5, 1), ("script", 15.667, 9.533, 12.767, 1),
    ("script", 30.433, 17.6, 19.067, 1), ("script", 33.333, 19.967, 21, 1), ("script", 35.233, 22.9, 23.967, 1),
    ("intro", 47.167, 6.533, 13.533, 1), ("intro", 65.1, 55.933, 57.5, 1), ("intro", 66.667, 58.733, 63.5, 1),
    ("rec1912", 74.033, 84.9, 90.267, 1), ("rec1912", 79.4, 94.3, 97.933, 1), ("rec1912", 83.033, 99.5, 115.133, 1),
    ("rec1912", 197.133, 169.833, 208.667, 1), ("rec1912", 235.967, 208.667, 235.433, 1),
    ("rec1912", 262.733, 275.867, 508.233, 1),
    ("v13", 9.9, 21.667, 26.567, 1), ("v17", 14.8, 2.867, 3.333, 1), ("v17", 15.267, 8.267, 9.133, 1),
    ("v17", 16.133, 27.333, 36.567, 1), ("v22", 25.367, 12.333, 16.333, 1), ("v11", 29.367, 2.5, 6.233, 1),
    ("v12", 33.1, 2.533, 3.667, 1), ("v12", 34.333, 5.5, 7.2, 1), ("r1931", 38.033, 379.167, 381.3, 1),
    ("v13", 19.2, 28.533, 37.4, 1),
]
MUSIC = [(5.533, 42.967, 57.2), (19.767, 57.2, 59.6), (22.167, 59.6, 64.467), (27.033, 64.467, 71.567)]
MUSIC += [(34.133 + 28.6 * i, 42.967, 71.567) for i in range(30)]


def main(out, end):
    items = [c for c in CLIPS if c[1] < end] + [("music", s, a, b, 0.35) for s, a, b in MUSIC if s < end]
    args, parts = [FF, "-y", "-v", "error"], []
    for i, (src, start, a, b, g) in enumerate(items):
        args += ["-i", SRC[src]]
        parts.append(f"[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,"
                     f"aformat=channel_layouts=stereo,volume={g},adelay={int(start*1000)}:all=1[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(items)))
    fc = ";".join(parts) + f";{mix}amix=inputs={len(items)}:normalize=0,atrim=0:{end}[out]"
    subprocess.run(args + ["-filter_complex", fc, "-map", "[out]", out], check=True)


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 140)

#!/usr/bin/env python3
"""Cut a voiceover on REAL silences (never on transcript timings) and clean it.

  python3 tools/cut_on_silence.py raw.wav takes.json out_dir [--max-pause 0.75] [--keep 0.3]

takes.json = list of [start, end] source ranges to keep, in order (pick the LAST take of any
repeated line). Inside each take, pauses longer than --max-pause are shortened, keeping --keep s
of air on each side, so no word is ever clipped.
Outputs: out_dir/voice_clean.wav (-14 LUFS), out_dir/keep.json (source ranges actually used).
"""
import json, re, subprocess, sys, os

raw, takes_f, out = sys.argv[1], sys.argv[2], sys.argv[3]
maxp = float(sys.argv[sys.argv.index("--max-pause") + 1]) if "--max-pause" in sys.argv else 0.75
keepm = float(sys.argv[sys.argv.index("--keep") + 1]) if "--keep" in sys.argv else 0.3
os.makedirs(out, exist_ok=True)
log = subprocess.run(["ffmpeg", "-i", raw, "-af", "silencedetect=noise=-38dB:d=0.3", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
S, st = [], None
for line in log.splitlines():
    m = re.search(r"silence_start: ([\d.]+)", line)
    if m: st = float(m.group(1))
    m = re.search(r"silence_end: ([\d.]+)", line)
    if m and st is not None: S.append((st, float(m.group(1))))
keep = []
for a, b in json.load(open(takes_f)):
    cur = a
    for s, e in S:
        s2, e2 = max(s, a), min(e, b)
        if e2 - s2 > maxp and s2 > a + 0.05 and e2 < b - 0.05:
            keep.append((cur, s2 + keepm)); cur = e2 - keepm
    keep.append((cur, b))
lst = os.path.join(out, "list.txt")
with open(lst, "w") as L:
    for i, (s, e) in enumerate(keep):
        d = e - s
        p = os.path.join(out, f"seg{i:03d}.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(s), "-i", raw, "-t", f"{d:.3f}", "-vn", "-ac", "1", "-ar", "48000",
                        "-af", f"afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04", p], check=True)
        L.write(f"file '{os.path.basename(p)}'\n")
cat = os.path.join(out, "cut.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", cat], check=True)
chain = ("highpass=f=80,afftdn=nr=10:nf=-42,equalizer=f=200:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.5:g=3,"
         "acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=7")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cat, "-af", chain, "-ar", "48000", "-ac", "2",
                os.path.join(out, "voice_clean.wav")], check=True)
json.dump([[round(s, 3), round(e, 3)] for s, e in keep], open(os.path.join(out, "keep.json"), "w"))
print(f"{len(keep)} segments, {sum(e - s for s, e in keep):.2f} s -> {out}/voice_clean.wav")

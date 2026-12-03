#!/usr/bin/env python3
"""breathe.py - give a statement room to land: lengthen chosen pauses of a voiceover WITHOUT cutting it.

  python3 tools/breathe.py vo.wav out.wav --breaths "7.09:8.03:0.8,15.23:15.84:0.7" [--sfx sfx.json --sfx-out sfx2.json]

Each breath = silence start : silence end : extra seconds (take the silences from tools/transcribe.py).
Pure digital silence is inserted in the MIDDLE of an existing pause; every voice sample is kept, in order,
untouched (no trim, no denoise, no gain). Optional: shift a sound-effect cue list [[t, file, dB], ...] to match.
Only on the owner's request (rule: voice is hands-off unless asked). In Premiere the same thing is simply a
gap between two voice clips, so the owner can still retime it.
"""
import json, subprocess, sys

def arg(n, d=None):
    return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
src, dst = sys.argv[1], sys.argv[2]
B = [tuple(float(v) for v in b.split(":")) for b in arg("breaths", "").split(",") if b]
cuts = [((a + b) / 2, x) for a, b, x in B]            # insert at the middle of each pause
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate,channels", "-of", "json", src],
                                 capture_output=True, text=True).stdout)["streams"][0]
sr, ch = int(info["sample_rate"]), int(info["channels"])
parts, prev, fc = [], 0.0, []
for k, (m, x) in enumerate(cuts):
    fc.append(f"[0:a]atrim={prev}:{m},asetpts=PTS-STARTPTS[v{k}]")
    fc.append(f"anullsrc=r={sr}:cl={'stereo' if ch == 2 else 'mono'},atrim=0:{x}[s{k}]")
    parts += [f"[v{k}]", f"[s{k}]"]; prev = m
fc.append(f"[0:a]atrim=start={prev},asetpts=PTS-STARTPTS[vend]"); parts.append("[vend]")
fc.append("".join(parts) + f"concat=n={len(parts)}:v=0:a=1[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex", ";".join(fc), "-map", "[a]", "-c:a", "pcm_s24le", dst], check=True)
print("voice with breathing space ->", dst, "(+%.2f s)" % sum(x for _, x in cuts))
if arg("sfx"):
    def unwarp(t):
        off = 0.0
        for a, b, x in B:
            if t < a: return t + off
            if t < b: return a + off + (t - a) * (b - a + x) / (b - a)
            off += x
        return t + off
    fx = [[round(unwarp(t), 3), f, g] for t, f, g in json.load(open(arg("sfx")))]
    json.dump(fx, open(arg("sfx-out"), "w")); print("sfx cues ->", arg("sfx-out"))

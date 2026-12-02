#!/usr/bin/env python3
"""Words JSON (from transcribe.py) -> phrase captions (.srt) for Premiere / Filmit cap_build.

  python3 tools/make_srt.py words.json captions.srt [--max-words 3]
Breaks on punctuation, pauses > 0.35 s, or max words. Fix spellings in the JSON first.
"""
import json, re, sys
words = json.load(open(sys.argv[1])); out = sys.argv[2]
mx = int(sys.argv[sys.argv.index("--max-words") + 1]) if "--max-words" in sys.argv else 3
chunks, cur = [], []
for w in words:
    if cur and (len(cur) >= mx or (w["s"] - cur[-1]["e"] > 0.35 and len(cur) >= 2) or re.search(r"[.,?!]$", cur[-1]["w"])):
        chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)
def ts(t):
    ms = int(round(t * 1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"
with open(out, "w") as f:
    for i, c in enumerate(chunks):
        end = min(chunks[i + 1][0]["s"], c[-1]["e"] + 0.5) if i + 1 < len(chunks) else c[-1]["e"] + 0.6
        f.write(f"{i+1}\n{ts(c[0]['s'])} --> {ts(end)}\n{' '.join(x['w'] for x in c).upper()}\n\n")
print(len(chunks), "captions ->", out)

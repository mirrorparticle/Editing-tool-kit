#!/usr/bin/env python3
"""new_video.py - start a new video folder with every file the pipeline needs (docs/HOW_WE_MAKE_A_VIDEO.md).

  python3 tools/new_video.py 003 my-topic "Working title" [--shorts]   (--shorts = a Short, not long-form)

Creates projects/<NNN>-<slug>[-longform]/ with: brief.md, parts.md, CREDITS.md, publish.md, shorts.json,
full_premiere.json, part1_kit.json and an empty animatic/. Nothing is overwritten if it already exists.
"""
import json, os, sys

if len(sys.argv) < 4: sys.exit(__doc__)
num, slug, title = sys.argv[1], sys.argv[2], sys.argv[3]; short = "--shorts" in sys.argv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
name = f"{num}-{slug}" + ("" if short else "-longform"); D = os.path.join(ROOT, "projects", name)
win = f"G:/Claude Projects/{num} {title}"
os.makedirs(os.path.join(D, "animatic"), exist_ok=True)

FILES = {
"brief.md": f"""# {num} · {title}
Format: {"Short (9:16)" if short else "long-form (16:9), built part by part"} · started: (date)

## The story in one line
(what the viewer learns / feels; the question the video answers)

## Hook (first 5 s) + the TV OPEN pitch
- cold open line:
- what plays on the TV (docs/SIGNATURE_TV_OPEN.md):

## Neutrality + sources
- every key claim -> a real source page (research beat); list in CREDITS.md
- if the story touches India's map: official boundary only (docs/MAPS.md)

## Owner's direction for THIS video (anything that overrides the defaults)
-
""",
"parts.md": f"""# {num} · parts tracker
| Part | VO file | Pitch | Directed | Built | Approved | Notes (continuity: last frame / music key) |
|---|---|---|---|---|---|---|
| 1 | | | | | | starts with THE TV OPEN |
""",
"CREDITS.md": f"# {num} · credits + sources (fill as you go: every photo, page, clip, map, with licence)\n\n| Where in video | What | Source URL | Licence / rights |\n|---|---|---|---|\n",
"publish.md": f"""# {num} · publish plan
## Title (pick 1, <= 60 chars, adds to the thumbnail, never repeats it)
## Thumbnail (thumbnails/; <= 4 words, one focal point, true, readable at 246x138)
## Description + chapters (from the FINAL cut)
## When (default: Sunday 6:30 PM IST; Shorts 7 PM IST weekdays)
## After upload: analytics/{num}.md at 48 h and 7 days (docs/ANALYTICS.md)
""",
"shorts.json": {"channel": "UNKEMPT", "fix": {}, "shorts": [
    {"id": 1, "slug": "teaser", "a": 0.0, "b": 30.0, "hook": ["LINE ONE", "LINE TWO"], "hl": [], "cta": "QUESTION?"}]},
"full_premiere.json": {"name": f"{num} FULL", "win_root": win, "crf": 21,
    "parts": [{"name": "Part 1", "mp4": "path/to/Part 1.mp4", "stems": "path/to/part1 stems dir"}]},
"part1_kit.json": {"_doc": "tools/make_part_kit.py config: see docs/WORKFLOW.md (copy the shape from projects/002-*/part1a_kit.json)",
    "project": f"{num} {title}", "win_root": win, "part": "Part 1"},
}
for fn, body in FILES.items():
    p = os.path.join(D, fn)
    if os.path.exists(p): print("keep ", p); continue
    open(p, "w").write(body if isinstance(body, str) else json.dumps(body, indent=2) + "\n"); print("wrote", p)
print(f"\nnext: owner uploads the Part 1 voiceover -> python3 tools/transcribe.py <vo> -> pitch (docs/HOW_WE_MAKE_A_VIDEO.md step 2)")

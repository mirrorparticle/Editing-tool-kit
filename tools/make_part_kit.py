#!/usr/bin/env python3
"""make_part_kit.py - package one long-form PART for the owner's PC: Premiere sequence (FCP XML) + AE builder.

  python3 tools/make_part_kit.py --cfg part.json --out kit_dir

part.json:
  {"name": "Part 1a", "win_root": "G:/Claude Projects/002 Proportional Representation",
   "video": "preview_silent.mp4", "voice": "vo.wav", "music": "music.wav", "sfx": "sfx.wav",
   "beats": [[start_s, "marker name"], ...], "voice_splits": [7.56, 11.55], "end": 20.62, "photos": [...]}
Output folder <kit_dir>/<name>/ (zip it, owner extracts into win_root):
  Audio/ Voice (original, untouched), Music, Effects   -> 3 layers, A1 / A2 / A3
  Beats/ one video clip per beat (frame-accurate cuts of the approved animatic)
  <name>.xml     Premiere: File > Import -> sequence with V1 beats, A1 voice (one clip per sentence, same file,
                 nothing cut), A2 music, A3 effects, a marker per beat. Then File > Save As .prproj.
  Build <name>.jsx  After Effects: File > Scripts > Run Script File -> one comp per beat + "<name> MASTER" comp
                 with all beats + the 3 audio layers + markers; saves "<name>.aep" next to it.
Rule: the NEXT part starts on this part's last frame (docs/WORKFLOW.md "Continuity between parts").
"""
import json, os, shutil, subprocess, sys
from urllib.parse import quote

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
C = json.load(open(arg("cfg"))); OUT = os.path.join(arg("out"), C["name"]); FPS = 30
for d in ("Audio", "Beats", "Photos"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
name, root = C["name"], C["win_root"].rstrip("/") + "/" + C["name"]
def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
def sr(p): return int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=sample_rate", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.split()[0])

# ---- audio: 3 layers (voice copied byte-for-byte) ----
aud = {"voice": ("Audio/Voice - " + os.path.basename(C["voice"]), C["voice"]),
       "music": ("Audio/Music.wav", C["music"]), "sfx": ("Audio/Effects.wav", C["sfx"])}
for k, (rel, src) in aud.items(): shutil.copyfile(src, os.path.join(OUT, rel))
for p in C.get("photos", []): shutil.copyfile(p, os.path.join(OUT, "Photos", os.path.basename(p)))

# ---- beats: frame-accurate clips ----
END = C["end"]; bounds = [round(b[0] * FPS) for b in C["beats"]] + [round(END * FPS)]
beats = []
for i, (t, label) in enumerate(C["beats"]):
    f0, f1 = bounds[i], bounds[i + 1]; rel = f"Beats/{name} {i + 1:02d} - {label}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", C["video"], "-vf", f"trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS",
                    "-an", "-r", str(FPS), "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", os.path.join(OUT, rel)], check=True)
    beats.append((rel, f0, f1, label))

# ---- Premiere: FCP 7 XML ----
def url(rel): return "file://localhost/" + quote(root + "/" + rel)
def rate(): return "<rate><timebase>30</timebase><ntsc>FALSE</ntsc></rate>"
fid = [0]
def fileblock(rel, frames, video, rate_hz=48000, ch=2):
    fid[0] += 1; i = f"file-{fid[0]}"
    media = ("<media><video><samplecharacteristics><width>1920</width><height>1080</height></samplecharacteristics></video></media>" if video
             else f"<media><audio><samplecharacteristics><depth>24</depth><samplerate>{rate_hz}</samplerate></samplecharacteristics><channelcount>{ch}</channelcount></audio></media>")
    return i, f'<file id="{i}"><name>{os.path.basename(rel)}</name><pathurl>{url(rel)}</pathurl>{rate()}<duration>{frames}</duration>{media}</file>'
seen = {}
def clip(rel, start, end, inp, total, video, track_idx=1, hz=48000):
    if rel in seen: fref = f'<file id="{seen[rel]}"/>'
    else: i, fref = fileblock(rel, total, video, hz); seen[rel] = i
    kind = "" if video else f"<sourcetrack><mediatype>audio</mediatype><trackindex>{track_idx}</trackindex></sourcetrack>"
    return (f"<clipitem><name>{os.path.basename(rel)}</name>{rate()}<duration>{total}</duration><start>{start}</start><end>{end}</end>"
            f"<in>{inp}</in><out>{inp + end - start}</out>{fref}{kind}</clipitem>")
v = "".join(clip(r, f0, f1, 0, f1 - f0, True) for r, f0, f1, _ in beats)
tot = round(END * FPS)
vrel, vhz = aud["voice"][0], sr(C["voice"]); vtot = round(dur(C["voice"]) * FPS)
cuts = [0] + [round(s * FPS) for s in C.get("voice_splits", [])] + [vtot]
a1 = "".join(clip(vrel, cuts[k], cuts[k + 1], cuts[k], vtot, False, 1, vhz) for k in range(len(cuts) - 1))
def whole(rel, src):
    n = round(dur(src) * FPS); return clip(rel, 0, n, 0, n, False, 1, sr(src))
a2, a3 = whole(*aud["music"]), whole(*aud["sfx"])
marks = "".join(f"<marker><name>{l}</name><comment></comment><in>{f0}</in><out>-1</out></marker>" for _, f0, _, l in beats)
xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="5"><sequence><name>{name}</name><duration>{tot}</duration>{rate()}{marks}
<media><video><format><samplecharacteristics>{rate()}<width>1920</width><height>1080</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>
<track>{v}</track><track></track></video>
<audio><track>{a1}</track><track>{a2}</track><track>{a3}</track></audio></media></sequence></xmeml>"""
open(os.path.join(OUT, f"{name}.xml"), "w").write(xml)

# ---- After Effects: ONE master project for the whole video (every part appends itself) ----
def js(s): return s.replace("\\", "/").replace('"', '\\"')
PROJ = os.path.basename(C["win_root"].rstrip("/"))
beat_js = ",\n    ".join(f'["{js(r)}", {f0 / FPS:.4f}, {(f1 - f0) / FPS:.4f}, "{js(l)}"]' for r, f0, f1, l in beats)
aud_js = ", ".join(f'["{js(aud[k][0])}", "{lab}"]' for k, lab in (("voice", "A1 Voice (original)"), ("music", "A2 Music"), ("sfx", "A3 Effects")))
order = C.get("order", 0)
open(os.path.join(OUT, "part_manifest.jsx"), "w").write(f"""// {name}: read by the After Effects master builder (do not edit by hand)
({{ name: "{js(name)}", order: {order}, end: {END:.4f}, fps: {FPS},
  beats: [
    {beat_js}
  ],
  audio: [{aud_js}] }})
""")
ENGINE = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ae_master_builder.jsx")).read().replace("%PROJ%", js(PROJ))
open(os.path.join(OUT, f"Build {name}.jsx"), "w").write(ENGINE)
open(os.path.join(arg("out"), "Build Full Video.jsx"), "w").write(ENGINE)          # same engine, at the project root
open(os.path.join(OUT, "README.txt"), "w").write(f"""{name}
1. Extract this folder into: {C['win_root'].replace('/', chr(92))}
   (so you have ...\\{name}\\{name}.xml). Another place works too: Premiere/AE will ask you to relink.
2. Premiere Pro: File > Import > {name}.xml  -> sequence "{name}": V1 beats, A1 voice (one clip per sentence,
   your original file, nothing cut), A2 music, A3 effects, markers per beat. Then File > Save As your .prproj.
3. After Effects: File > Scripts > Run Script File > Build {name}.jsx (or "Build Full Video.jsx" in the main folder).
   It opens/creates ONE project "{PROJ}.aep" in the main folder, adds only the parts that are not in it yet
   (an existing "Part X.aep" you edited is imported as-is, never rebuilt), lines every part up back to back in
   the comp "{PROJ} FULL VIDEO", and saves. Run it again after every new part: the video keeps growing.
4. Premiere: keep ONE project. Import {name}.xml into it, then drag the sequence "{name}" to the END of the
   sequence "{PROJ} FULL VIDEO" (it nests: edits inside the part sequence show up in the full video).
   With Premiere connected to Filmit, Claude does this step for you.
5. To swap a beat for its AE comp in Premiere: right-click the clip > Replace With After Effects Composition.
""")
print("kit ->", OUT)

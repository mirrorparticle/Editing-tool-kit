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

# ---- After Effects builder (ES3) ----
def js(s): return s.replace("\\", "/").replace('"', '\\"')
beat_js = ",\n        ".join(f'["{js(r)}", {f0 / FPS:.4f}, {(f1 - f0) / FPS:.4f}, "{js(l)}"]' for r, f0, f1, l in beats)
aud_js = ",\n        ".join(f'["{js(aud[k][0])}", "{lab}"]' for k, lab in (("voice", "A1 Voice (original)"), ("music", "A2 Music"), ("sfx", "A3 Effects")))
jsx = f"""/*  {name}: After Effects builder (generated by tools/make_part_kit.py)
    File > Scripts > Run Script File... > this file (keep it inside the "{name}" folder).
    Builds: folder "{name}", one comp per beat (stretch / retime freely), "{name} MASTER" with every beat on
    its own layer at its time + Voice / Music / Effects as 3 audio layers + a marker per beat, then saves
    "{name}.aep" in this folder. Each beat comp holds the approved animatic plate: add or replace layers on top.
*/
(function () {{
    var DIR = File($.fileName).parent.fsName + "/";
    var FPS = 30, W = 1920, H = 1080, END = {END:.4f};
    var beats = [
        {beat_js}
    ];
    var audio = [
        {aud_js}
    ];
    if (!app.project) app.newProject();
    app.beginUndoGroup("{name}");
    var fRoot = app.project.items.addFolder("{name}");
    var fFoot = app.project.items.addFolder("{name} footage"); fFoot.parentFolder = fRoot;
    function imp(rel) {{
        var f = new File(DIR + rel);
        if (!f.exists) {{ alert("Missing file: " + rel); return null; }}
        var it = app.project.importFile(new ImportOptions(f)); it.parentFolder = fFoot; return it;
    }}
    var master = app.project.items.addComp("{name} MASTER", W, H, 1, END, FPS);
    master.parentFolder = fRoot;
    for (var i = 0; i < beats.length; i++) {{
        var B = beats[i], it = imp(B[0]);
        if (!it) continue;
        var c = app.project.items.addComp(B[3], W, H, 1, B[2], FPS);
        c.parentFolder = fRoot; c.comment = "Beat " + (i + 1) + ": starts at " + B[1] + " s";
        c.layers.add(it).name = "Animatic plate";
        var L = master.layers.add(c); L.startTime = B[1]; L.name = B[3];
        var mv = new MarkerValue(B[3]); master.markerProperty.setValueAtTime(B[1], mv);
    }}
    for (var k = 0; k < audio.length; k++) {{
        var a = imp(audio[k][0]);
        if (a) {{ var al = master.layers.add(a); al.name = audio[k][1]; al.startTime = 0; al.moveToEnd(); }}
    }}
    app.endUndoGroup();
    app.project.save(new File(DIR + "{name}.aep"));
    master.openInViewer();
    alert("{name}: " + beats.length + " beat comps + MASTER built and saved as {name}.aep");
}})();
"""
open(os.path.join(OUT, f"Build {name}.jsx"), "w").write(jsx)
open(os.path.join(OUT, "README.txt"), "w").write(f"""{name}
1. Extract this folder into: {C['win_root'].replace('/', chr(92))}
   (so you have ...\\{name}\\{name}.xml). Another place works too: Premiere/AE will ask you to relink.
2. Premiere Pro: File > Import > {name}.xml  -> sequence "{name}": V1 beats, A1 voice (one clip per sentence,
   your original file, nothing cut), A2 music, A3 effects, markers per beat. Then File > Save As your .prproj.
3. After Effects: File > Scripts > Run Script File > Build {name}.jsx -> saves {name}.aep here.
4. To swap a beat for its AE comp in Premiere: right-click the clip > Replace With After Effects Composition.
""")
print("kit ->", OUT)

#!/usr/bin/env python3
"""make_full_premiere.py - the WHOLE video as one Premiere sequence: V1 the approved video (silent), and the sound
on 3 separate tracks: A1 VOICE (the owner's voiceover, untouched), A2 MUSIC, A3 EFFECTS. A marker at every part.

  python3 tools/make_full_premiere.py --cfg full.json --out kit_dir

full.json:
  {"name": "002 FULL", "win_root": "G:/Claude Projects/002 Proportional Representation",
   "crf": 21,                                       # the part videos are joined frame for frame (no audio)
   "parts": [{"name": "Part 1a", "mp4": "Part 1a v2.mp4", "stems": "dir with voice/music/sfx/mix_preview .wav"}, ...]}
Each part's sound starts exactly on its first frame (offset += the part's VIDEO duration), so lip-sync per part is
the same as in the approved part preview; a tail longer than the picture overlaps the next part (summed, not cut).
MUSIC is written as it was heard in the sketch (mix - voice - effects = the music WITH its ducking under the voice), so
muting nothing gives exactly the approved balance. Voice: mono if the file is mono-in-stereo, 24-bit.
Output <kit_dir>/<name>/: Video/, Audio/ (Voice, Music, Effects .wav), <name>.xml (File > Import in Premiere,
then File > Save As .prproj). Extract the folder into win_root so the paths match (or relink once).
"""
import glob, json, os, subprocess, sys
from urllib.parse import quote
import numpy as np, soundfile as sf

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
C = json.load(open(arg("cfg"))); name = C["name"]; OUT = os.path.join(arg("out"), name); FPS, SR = 30, 48000
os.makedirs(os.path.join(OUT, "Audio"), exist_ok=True); os.makedirs(os.path.join(OUT, "Video"), exist_ok=True)
root = C["win_root"].rstrip("/") + "/" + name
def probe(p, sel): return float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", "stream=duration",
                                                "-of", "csv=p=0", p], capture_output=True, text=True).stdout.split()[0])
def rd(p):
    x, sr = sf.read(p, dtype="float32", always_2d=True); assert sr == SR, (p, sr)
    return np.repeat(x, 2, 1) if x.shape[1] == 1 else x

# ---- stems, part by part, at the joined video's offsets ----
offs, total = [], 0.0
for P in C["parts"]: vd, ad = probe(P["mp4"], "v"), probe(P["mp4"], "a"); offs.append((total, ad)); total += vd
N = int(round((total + max(0, offs[-1][1] - vd)) * SR)); voice, music, sfx = (np.zeros((N, 2), np.float32) for _ in range(3))
for P, (o, ad) in zip(C["parts"], offs):
    d = P["stems"]; vo = [f for f in glob.glob(d + "/*.wav") if "oice" in os.path.basename(f)][0]
    v, mu, fx, mx = rd(vo), rd(d + "/music.wav"), rd(d + "/sfx.wav"), rd(d + "/mix_preview.wav")
    n = min(len(v), len(fx), len(mx), int(round(ad * SR))); a = int(round(o * SR)); n = min(n, N - a)
    voice[a:a + n] += v[:n]; sfx[a:a + n] += fx[:n]; music[a:a + n] += mx[:n] - v[:n] - fx[:n]   # music as heard (ducked)
    print(f"{P['name']:10s} at {o:7.2f}s  {n / SR:6.2f}s  voice {os.path.basename(vo)}")
mono = np.abs(voice[:, 0] - voice[:, 1]).max() < 1e-4
w = {"Voice": (voice[:, :1] if mono else voice, "PCM_24"), "Music": (music, "PCM_24"), "Effects": (sfx, "PCM_24")}
files = {}
for k, (x, sub) in w.items():
    rel = f"Audio/{name} - {k}.wav"; sf.write(os.path.join(OUT, rel), np.clip(x, -1, 1), SR, subtype=sub); files[k] = (rel, x.shape[1])
vrel = f"Video/{name} - video.mp4"
ins = sum((["-i", P["mp4"]] for P in C["parts"]), []); k = len(C["parts"])   # video-only concat FILTER: frame-exact joins
fc = "".join(f"[{j}:v]setpts=PTS-STARTPTS[v{j}];" for j in range(k)) + "".join(f"[v{j}]" for j in range(k)) + f"concat=n={k}:v=1:a=0[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264", "-crf", str(C.get("crf", 21)),
                "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart", os.path.join(OUT, vrel)], check=True)
vfr = round(probe(os.path.join(OUT, vrel), "v") * FPS)

# ---- Premiere: FCP 7 XML ----
def url(rel): return "file://localhost/" + quote(root + "/" + rel, safe="/:")
def rate(): return "<rate><timebase>30</timebase><ntsc>FALSE</ntsc></rate>"
def clip(i, rel, frames, video, ch=2):
    media = ("<media><video><samplecharacteristics><width>1920</width><height>1080</height></samplecharacteristics></video></media>" if video
             else f"<media><audio><samplecharacteristics><depth>24</depth><samplerate>{SR}</samplerate></samplecharacteristics><channelcount>{ch}</channelcount></audio></media>")
    f = f'<file id="file-{i}"><name>{os.path.basename(rel)}</name><pathurl>{url(rel)}</pathurl>{rate()}<duration>{frames}</duration>{media}</file>'
    kind = "" if video else "<sourcetrack><mediatype>audio</mediatype><trackindex>1</trackindex></sourcetrack>"
    return (f"<clipitem><name>{os.path.basename(rel)}</name>{rate()}<duration>{frames}</duration><start>0</start><end>{frames}</end>"
            f"<in>0</in><out>{frames}</out>{f}{kind}</clipitem>")
afr = round(N / SR * FPS)
tr = "".join(f"<track>{clip(j + 2, files[k][0], afr, False, files[k][1])}</track>" for j, k in enumerate(("Voice", "Music", "Effects")))
marks = "".join(f"<marker><name>{P['name']}</name><comment></comment><in>{round(o * FPS)}</in><out>-1</out></marker>" for P, (o, _) in zip(C["parts"], offs))
xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="5"><sequence><name>{name}</name><duration>{max(vfr, afr)}</duration>{rate()}{marks}
<media><video><format><samplecharacteristics>{rate()}<width>1920</width><height>1080</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>
<track>{clip(1, vrel, vfr, True)}</track></video>
<audio>{tr}</audio></media></sequence></xmeml>"""
open(os.path.join(OUT, f"{name}.xml"), "w").write(xml)
print("video", vfr / FPS, "s  audio", N / SR, "s  voice mono" if mono else "  voice stereo", "->", OUT)

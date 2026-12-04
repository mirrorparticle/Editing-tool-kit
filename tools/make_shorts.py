#!/usr/bin/env python3
"""make_shorts.py - cut promo SHORTS (9:16, 1080x1920, 30 fps) from the finished long video.

  python3 tools/make_shorts.py --cfg shorts.json --video full.mp4 --stems DIR(Voice (studio).wav, Music.wav, Effects.wav) --words words.json \
      --fonts <dir with anton-latin-400-normal.ttf, inter-latin-900-normal.ttf> --out-dir out/ [--only 3] [--still 5.0]

shorts.json: {"channel": "UNKEMPT", "fix": {"wrong words": "right words"},
              "shorts": [{"id": 1, "slug": "...", "a": 0.0, "b": 29.8, "hook": ["2.3 CRORE VOTES.", "0 SEATS."],
                          "hl": ["0", "31%"], "cta": "WHO DESIGNED THIS?"}]}
Layout (safe zones for YouTube Shorts + Instagram Reels: nothing important in the bottom 22 % or the right 120 px):
  top    : HOOK title (Anton, 2 lines, yellow/white) on the blurred background
  middle : the 16:9 video, slightly zoomed (crop 6 % each side), 1080 wide, a thin frame
  below  : burned-in captions from the word timings (2-4 words, numbers in yellow), Inter Black
  end    : after the last word the frame FREEZES for 2.2 s (darkened) with the Short's cta question +
           "FULL STORY ON THE CHANNEL"; the music + effects ring out under it (fade), the voice stops at "b".
Each Short is ONE continuous stretch of the video (the owner's voice is never cut inside); audio from the final stems
(studio voice + music + effects at master gains), 0.12 s fade in, limiter at -1 dB. Words come from tools/transcribe.py on the final voice; "fix" corrects Whisper's spellings.
"""
import json, os, re, subprocess, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
C = json.load(open(arg("cfg"))); VID, STEMS, OUTD = arg("video"), arg("stems"), arg("out-dir"); os.makedirs(OUTD, exist_ok=True)
WORDS = json.load(open(arg("words"))); FD = arg("fonts"); FPS, W, H = 30, 1080, 1920
F = lambda name, s: ImageFont.truetype(os.path.join(FD, name), s)
ANTON, INTER = "anton-latin-400-normal.ttf", "inter-latin-900-normal.ttf"
YEL, WHITE, INK = (255, 205, 60), (255, 255, 255), (16, 16, 18)
VY0 = 560                                     # top of the video window
VH = int(W / (1 - 0.12) * 9 / 16)             # zoomed 16:9 height (crop 6 % each side) -> 690
CAP_Y = VY0 + VH + 70

def fix(t):
    for a, b in C.get("fix", {}).items(): t = re.sub(a, b, t, flags=re.I)
    return t

def chunks(a, b):
    ws = []
    for w in (dict(x) for x in WORDS if x["s"] >= a - 0.05 and x["e"] <= b + 0.3):   # glue "%" / ".R." onto the word before
        if ws and re.match(r"^\s*(%|\.[A-Z]\.)", w["w"]): ws[-1]["w"] = ws[-1]["w"].rstrip() + w["w"].strip(); ws[-1]["e"] = w["e"]
        else: ws.append(w)
    out, cur = [], []
    for w in ws:
        cur.append(w)
        txt = " ".join(x["w"] for x in cur).strip()
        if len(txt) >= 14 or len(cur) >= 4 or re.search(r"[.,?!]$", w["w"]): out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        s = c[0]["s"]; e = out[i + 1][0]["s"] if i + 1 < len(out) else c[-1]["e"] + 0.4
        e = min(e, c[-1]["e"] + 0.6)
        res.append((s - a, e - a, fix(" ".join(x["w"] for x in c).strip()).strip(" ,")))
    return res

def text_img(txt, font, size, fill, stroke=0, sc=INK):
    f = F(font, size); bb = f.getbbox(txt, stroke_width=stroke)
    im = Image.new("RGBA", (bb[2] - bb[0] + 8, bb[3] - bb[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - bb[0], 4 - bb[1]), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc); return im

def fit(txt, font, size, maxw, **k):
    while True:
        im = text_img(txt, font, size, **k)
        if im.width <= maxw or size < 30: return im
        size -= 4

def caption(txt, hl):
    """one caption line set: words in white, numbers / highlight words in yellow, black outline; wraps to 2 lines"""
    words = txt.upper().split(); f = F(INTER, 76); sp = 22
    lines, cur = [], []
    for w in words:
        if cur and sum(f.getlength(x) for x in cur + [w]) + sp * len(cur) > 900: lines.append(cur); cur = []
        cur.append(w)
    if cur: lines.append(cur)
    im = Image.new("RGBA", (W, 110 * len(lines) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        tw = sum(f.getlength(x) for x in ln) + sp * (len(ln) - 1); x = (W - tw) / 2
        for w in ln:
            col = YEL if (re.search(r"\d", w) or w.strip(".,?!") in [h.upper() for h in hl]) else WHITE
            d.text((x, 10 + li * 110), w, font=f, fill=col, stroke_width=9, stroke_fill=INK); x += f.getlength(w) + sp
    return im

def ease(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3

TAIL = 2.2
def render(S):
    a, b = S["a"], S["b"]; dur = b - a; n = int(round(dur * FPS)); NT = n + int(TAIL * FPS)
    cap = cv2.VideoCapture(VID); cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(a * FPS)))
    caps = chunks(a, b); hook = [fit(h, ANTON, 128, 980, fill=(YEL if i else WHITE), stroke=0) for i, h in enumerate(S["hook"])]
    cta1 = fit("FULL STORY ON THE CHANNEL", ANTON, 74, 960, fill=INK); cta0 = fit(S.get("cta", ""), ANTON, 92, 980, fill=YEL) if S.get("cta") else None
    brand = text_img(C.get("channel", "UNKEMPT"), INTER, 34, (230, 230, 230))
    out = os.path.join(OUTD, f"Short {S['id']} - {S['slug']}.mp4"); tmpv = out + ".v.mp4"
    still = arg("still")
    p = None if still else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", tmpv], stdin=subprocess.PIPE)
    rng = range(NT) if not still else [int(float(still) * FPS)]
    if still: cap.set(cv2.CAP_PROP_POS_FRAMES, int(round(a * FPS)) + rng[0])
    for k in rng:
        if k < n or still:
            ok, fr0 = cap.read()
            if not ok: break
            fr = cv2.cvtColor(fr0, cv2.COLOR_BGR2RGB)
        t = k / FPS
        # background: the same frame, zoomed + blurred + darkened
        bg = cv2.resize(fr, (int(1920 * H / 1080 / 1.0), H))[:, :]; x0 = (bg.shape[1] - W) // 2; bg = bg[:, x0:x0 + W]
        bg = cv2.GaussianBlur(cv2.resize(bg, (W // 8, H // 8)), (0, 0), 3); bg = cv2.resize(bg, (W, H)).astype(np.float32) * 0.38
        img = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
        cw = int(1920 * 0.88); cx = (1920 - cw) // 2; v = cv2.resize(fr[:, cx:cx + cw], (W, VH), interpolation=cv2.INTER_AREA)
        if t >= dur: v = (v.astype(np.float32) * (1 - 0.45 * ease((t - dur) / 0.4))).astype(np.uint8)   # the freeze darkens
        d = ImageDraw.Draw(img); d.rectangle((0, VY0 - 6, W, VY0 + VH + 5), fill=(240, 236, 226))
        img.paste(Image.fromarray(v), (0, VY0))
        # hook title (pops in, stays)
        y = 150
        for i, h in enumerate(hook):
            e = ease((t - 0.08 * i) / 0.35);
            if e > 0:
                hh = h.resize((max(1, int(h.width * (0.85 + 0.15 * e))), max(1, int(h.height * (0.85 + 0.15 * e)))))
                lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); lay.alpha_composite(hh, ((W - hh.width) // 2, y + (h.height - hh.height) // 2))
                img = Image.alpha_composite(img, Image.blend(Image.new("RGBA", img.size, (0, 0, 0, 0)), lay, e))
            y += h.height + 18
        img.alpha_composite(brand, ((W - brand.width) // 2, VY0 - brand.height - 22))
        # captions
        end_at = dur
        if t < end_at:
            for s, e_, txt in caps:
                if s <= t < e_:
                    ci = caption(txt, S.get("hl", [])); img.alpha_composite(ci, (0, CAP_Y)); break
        # end card
        if t >= end_at:
            q = ease((t - end_at) / 0.3)
            band = Image.new("RGBA", (W, 330), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
            bd.rounded_rectangle((60, 170, W - 60, 300), 26, fill=YEL)
            band.alpha_composite(cta1, ((W - cta1.width) // 2, 235 - cta1.height // 2))
            if cta0: band.alpha_composite(cta0, ((W - cta0.width) // 2, 40))
            band = band.resize((W, 330)); a8 = band.split()[3].point(lambda z: int(z * q)); band.putalpha(a8)
            img.alpha_composite(band, (0, CAP_Y - 20))
        rgb = np.asarray(img.convert("RGB"))
        if still: Image.fromarray(rgb).save(out.replace(".mp4", f"_{still}.png")); return
        p.stdin.write(rgb.tobytes())
    p.stdin.close(); p.wait()
    T = dur + TAIL; st = lambda f: os.path.join(STEMS, f)
    fc = (f"[1:a]atrim=0:{dur + 0.25:.3f},afade=t=out:st={dur:.3f}:d=0.25,apad[v];"
          f"[2:a][3:a]amix=inputs=2:normalize=0,afade=t=out:st={dur + 0.3:.3f}:d={TAIL - 0.3:.3f}[m];"
          f"[v][m]amix=inputs=2:normalize=0:duration=longest,atrim=0:{T:.3f},afade=t=in:d=0.12,"
          "aresample=192000,alimiter=limit=0.89:attack=3:release=60:level=disabled,aresample=48000[a]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmpv,
                    "-ss", f"{a:.3f}", "-t", f"{T:.3f}", "-i", st("Voice (studio).wav"), "-ss", f"{a:.3f}", "-t", f"{T:.3f}", "-i", st("Music.wav"),
                    "-ss", f"{a:.3f}", "-t", f"{T:.3f}", "-i", st("Effects.wav"), "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    os.remove(tmpv); print("done", out, f"{dur:.1f}s")

for S in C["shorts"]:
    if arg("only") and str(S["id"]) not in arg("only").split(","): continue
    render(S)

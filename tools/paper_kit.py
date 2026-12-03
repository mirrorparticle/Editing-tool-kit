#!/usr/bin/env python3
"""paper_kit.py - procedural paper-cut assets (Vox-style collage) as light PNGs for After Effects.

  python3 tools/paper_kit.py out_dir [--w 1920 --h 1080] [--seed 7]

Writes:
  paper_cream.png, paper_kraft.png, paper_newsprint.png, paper_dark.png   full-frame backgrounds
  grain_overlay.png      transparent grain/fibre overlay (blend: Overlay/Multiply, 20-40%)
  torn_matte_{wide,square,tall}.png   white-on-transparent torn-edge mattes (use as Alpha Matte)
  torn_rim_{wide,square,tall}.png     the white paper rim that shows round a ripped photo
  tape_1.png tape_2.png tape_3.png    masking-tape pieces (semi-transparent, jagged ends)
  strip_white.png strip_newsprint.png torn label strips for numbers / words
Why PNGs: a still texture costs After Effects almost nothing; Fractal Noise + Turbulent Displace on
every layer is what makes paper-cut projects heavy. Motion comes from stop-motion wiggle instead.
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def arg(n, d):
    return type(d)(sys.argv[sys.argv.index("--" + n) + 1]) if "--" + n in sys.argv else d

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H, SEED = arg("w", 1920), arg("h", 1080), arg("seed", 7)
rng = np.random.default_rng(SEED)

def blur_noise(h, w, sigma):
    im = Image.fromarray((rng.random((h, w)) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(sigma))
    a = np.asarray(im).astype(np.float32) / 255.0
    return (a - a.mean()) / (a.std() + 1e-6)

def paper(base, w=W, h=H, blotch=0.035, grain=0.03, fibres=900, vignette=0.18):
    base = np.array(base, np.float32) / 255.0
    img = np.ones((h, w, 3), np.float32) * base
    n = 0.6 * blur_noise(h, w, 60) + 0.3 * blur_noise(h, w, 14) + 0.1 * blur_noise(h, w, 3)
    img += blotch * n[..., None]
    img += grain * (rng.random((h, w)) - 0.5)[..., None]
    pil = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(pil, "RGBA")
    for _ in range(fibres):                      # paper fibres
        x, y = rng.random() * w, rng.random() * h
        a, L = rng.random() * math.pi, 6 + rng.random() * 26
        tone = int(rng.random() * 60)
        col = (tone, tone, tone, int(18 + rng.random() * 22)) if rng.random() < 0.6 else (255, 255, 255, 40)
        d.line([(x, y), (x + L * math.cos(a), y + L * math.sin(a))], fill=col, width=1)
    arr = np.asarray(pil).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    arr *= (1 - vignette * np.clip(r - 0.35, 0, 1))[..., None]
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))

def edge_profile(n, rough, scale):
    """1-D torn edge offsets: big wobble + fine jaggies"""
    t = np.zeros(n)
    for k, amp in ((n / 7, 1.0), (n / 23, 0.5), (n / 71, 0.25)):
        pts = rng.random(int(n / k) + 3)
        t += amp * np.interp(np.arange(n) / k, np.arange(len(pts)), pts)
    t += 0.35 * rng.random(n)
    return (t / t.max()) * rough * scale

def torn_mask(w, h, rough=14, inset=0):
    """white = keep. Each side torn independently."""
    m = np.zeros((h, w), np.float32)
    top = edge_profile(w, rough, 1) + inset; bot = edge_profile(w, rough, 1) + inset
    lef = edge_profile(h, rough, 1) + inset; rig = edge_profile(h, rough, 1) + inset
    yy, xx = np.mgrid[0:h, 0:w]
    keep = (yy >= top[xx]) & (yy <= h - 1 - bot[xx]) & (xx >= lef[yy]) & (xx <= w - 1 - rig[yy])
    m[keep] = 1
    im = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
    return im

def rgba_from_mask(mask, color, alpha_scale=1.0, texture=None):
    w, h = mask.size
    base = texture.resize((w, h)) if texture is not None else Image.new("RGB", (w, h), color)
    a = (np.asarray(mask).astype(np.float32) * alpha_scale).astype(np.uint8)
    out = base.convert("RGBA"); out.putalpha(Image.fromarray(a))
    return out

# ---- backgrounds ----
paper((240, 232, 214)).save(f"{OUT}/paper_cream.png")
paper((196, 160, 116), blotch=0.05, fibres=1400).save(f"{OUT}/paper_kraft.png")
paper((226, 224, 216), blotch=0.025, grain=0.04).save(f"{OUT}/paper_newsprint.png")
paper((26, 28, 34), blotch=0.06, grain=0.05, fibres=500, vignette=0.3).save(f"{OUT}/paper_dark.png")

# ---- grain overlay (transparent) ----
g = (rng.random((H, W)) * 255).astype(np.uint8)
gi = Image.fromarray(g).filter(ImageFilter.GaussianBlur(0.7))
ov = Image.new("RGBA", (W, H), (128, 128, 128, 0)); ov.putalpha(Image.fromarray((np.asarray(gi) * 0.35).astype(np.uint8)))
ov.save(f"{OUT}/grain_overlay.png")

# ---- torn mattes + rims ----
for name, (w, h) in {"wide": (1600, 1000), "square": (1100, 1100), "tall": (900, 1300)}.items():
    rim = torn_mask(w, h, rough=16)
    inner = torn_mask(w, h, rough=10, inset=10)
    inner_arr = np.minimum(np.asarray(inner), np.asarray(rim))
    Image.fromarray(inner_arr).save(f"{OUT}/torn_matte_{name}.png")
    paper_white = paper((250, 248, 242), w=w, h=h, blotch=0.02, fibres=300, vignette=0)
    rgba_from_mask(rim, None, texture=paper_white).save(f"{OUT}/torn_rim_{name}.png")

# ---- tape ----
for i in range(1, 4):
    w, h = 300, 78
    m = torn_mask(w, h, rough=3)
    arr = np.asarray(m).copy()
    # jagged short ends
    for x0, sgn in ((0, 1), (w - 1, -1)):
        prof = (rng.random(h) * 10).astype(int)
        for y in range(h):
            for d in range(prof[y]):
                x = x0 + sgn * d
                if 0 <= x < w: arr[y, x] = 0
    tape = paper((232, 222, 190), w=w, h=h, blotch=0.03, fibres=40, vignette=0)
    out = tape.convert("RGBA"); out.putalpha(Image.fromarray((arr * 0.78).astype(np.uint8)))
    out.save(f"{OUT}/tape_{i}.png")

# ---- label strips ----
for name, col in (("white", (250, 249, 244)), ("newsprint", (228, 225, 214))):
    w, h = 1400, 260
    m = torn_mask(w, h, rough=12)
    rgba_from_mask(m, None, texture=paper(col, w=w, h=h, blotch=0.02, fibres=250, vignette=0)).save(f"{OUT}/strip_{name}.png")
print("paper kit ->", OUT)

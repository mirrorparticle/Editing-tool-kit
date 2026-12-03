#!/usr/bin/env python3
"""halftone.py - archive photo -> grayscale 45-degree halftone print with a white border (Vox-collage photos).

  python3 tools/halftone.py in.jpg out.png [--width 1400] [--cell 9] [--border 26] [--ink 23,22,20] [--paper 236,234,228]
Output is an RGBA PNG: paper-white border + dot screen; drop it in AE and add 2 tape pieces (paper_kit).
"""
import sys, math
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFilter

def arg(n, d):
    return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
src, dst = sys.argv[1], sys.argv[2]
W = int(arg("width", 1400)); cell = float(arg("cell", 9)); border = int(arg("border", 26))
ink = tuple(int(x) for x in arg("ink", "23,22,20").split(",")); paper = tuple(int(x) for x in arg("paper", "236,234,228").split(","))
im = ImageOps.exif_transpose(Image.open(src)).convert("L")
im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
im = ImageOps.autocontrast(im, cutoff=1)
w, h = im.size
g = np.asarray(im.filter(ImageFilter.GaussianBlur(cell * 0.35))).astype(np.float32) / 255.0
SS = 3                                   # supersample for smooth dots
out = Image.new("L", (w * SS, h * SS), 255); d = ImageDraw.Draw(out)
a = math.radians(45); ca, sa = math.cos(a), math.sin(a)
R = int(math.hypot(w, h) / cell) + 2
for i in range(-R, R):
    for j in range(-R, R):
        x = (i * ca - j * sa) * cell + w / 2; y = (i * sa + j * ca) * cell + h / 2
        if 0 <= x < w and 0 <= y < h:
            dark = 1 - g[int(y), int(x)]
            r = cell * 0.5 * math.sqrt(dark) * 1.25
            if r > 0.25:
                d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=0)
out = out.resize((w, h), Image.LANCZOS)
m = np.asarray(out).astype(np.float32) / 255.0
rgb = np.zeros((h, w, 3), np.float32)
for k in range(3): rgb[..., k] = ink[k] * (1 - m) + paper[k] * m
rng = np.random.default_rng(3)
rgb += (rng.random((h, w)) - 0.5)[..., None] * 6        # faint print grain (static)
photo = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
canvas = Image.new("RGBA", (w + 2 * border, h + 2 * border), paper + (255,))
canvas.paste(photo, (border, border))
canvas.save(dst)
print("halftone ->", dst, canvas.size)

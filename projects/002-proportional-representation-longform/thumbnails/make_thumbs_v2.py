#!/usr/bin/env python3
"""Thumbnails v2 for video 002 (1280x720). Rules used (research 2026-12-04, see publish.md "Thumbnails v2"):
ONE focal point, a face or a hand where possible, <= 4 words, huge contrast, readable at phone size (246x138),
the title ADDS to the thumbnail (never repeats it), everything TRUE (the video pays it off).

  python3 make_thumbs_v2.py --photos <dir with in_queue.jpg, a60f3e1e.jpg, parl_deepak.jpg> --ambedkar ambedkar.jpg \
      --fonts <dir with anton/inter ttf> --out <dir>
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps

def arg(n): return sys.argv[sys.argv.index("--" + n) + 1]
P, FD, OUT = arg("photos"), arg("fonts"), arg("out"); os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720
YEL, RED, WHITE, INK = (255, 204, 41), (226, 35, 35), (255, 255, 255), (14, 14, 16)
def F(s, w="anton"): return ImageFont.truetype(os.path.join(FD, "anton-latin-400-normal.ttf" if w == "anton" else "inter-latin-900-normal.ttf"), s)

def cover(im, w, h, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x = int((im.width - w) * cx); y = int((im.height - h) * cy); return im.crop((x, y, x + w, y + h))

def grade(im, sat=1.15, con=1.25, bri=1.0, sharp=True):
    im = ImageEnhance.Color(im).enhance(sat); im = ImageEnhance.Contrast(im).enhance(con); im = ImageEnhance.Brightness(im).enhance(bri)
    return im.filter(ImageFilter.UnsharpMask(2, 120, 2)) if sharp else im

def vignette(im, k=0.55):
    y, x = np.mgrid[0:im.height, 0:im.width]; r = ((x / im.width - 0.5) ** 2 + (y / im.height - 0.5) ** 2) / 0.5
    a = np.asarray(im).astype(np.float32) * (1 - k * np.clip(r, 0, 1) ** 1.5)[..., None]; return Image.fromarray(a.clip(0, 255).astype(np.uint8))

def hgrad(im, x0, x1, col=INK, a0=0, a1=255):
    """left-to-right dark gradient between x0 and x1 (solid after x1)"""
    g = np.zeros((im.height, im.width), np.float32); xs = np.arange(im.width)
    g[:] = np.clip((xs - x0) / max(1, x1 - x0), 0, 1) * (a1 - a0) + a0
    lay = Image.new("RGBA", im.size, col + (0,)); lay.putalpha(Image.fromarray(g.astype(np.uint8)))
    return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")

def text(d, xy, s, font, fill, stroke=0, sf=INK, anchor="la"):
    d.text(xy, s, font=font, fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)

def shadow_text(img, xy, s, font, fill, anchor="la", blur=10, off=(0, 6), stroke=0):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + off[0], xy[1] + off[1]), s, font=font, fill=(0, 0, 0, 200), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(img).text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=INK)

def stamp(txt, size, col=RED, angle=-12, pad=(36, 14), border=10):
    """a rubber stamp: bold text in a thick frame, slightly distressed"""
    f = F(size); bb = f.getbbox(txt); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    s = Image.new("RGBA", (tw + 2 * pad[0] + 2 * border, th + 2 * pad[1] + 2 * border + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((border // 2, border // 2, s.width - border // 2, s.height - border // 2), 18, outline=col + (255,), width=border)
    d.text((s.width // 2, s.height // 2 + 4), txt, font=f, fill=col + (255,), anchor="mm")
    rng = np.random.default_rng(7); a = np.asarray(s.split()[3]).astype(np.float32)
    holes = rng.random(a.shape) < 0.05; a[holes] *= 0.25; a = cv_blur(a)
    s.putalpha(Image.fromarray(a.clip(0, 255).astype(np.uint8))); return s.rotate(angle, expand=True, resample=Image.BICUBIC)

def cv_blur(a):
    return np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32)

# ---------- A2 · the queue + a giant "0 SEATS" stamp ----------
def thumb_A2():
    bg = grade(cover(Image.open(os.path.join(P, "in_queue.jpg")).convert("RGB"), W, H, 0.3, 0.6), 1.05, 1.2, 0.8)
    bg = hgrad(vignette(bg, 0.6), 380, 900, INK, 0, 215); img = bg.convert("RGBA")
    shadow_text(img, (60, 54), "2.3 CRORE", F(150), WHITE); shadow_text(img, (60, 222), "VOTES", F(150), YEL)
    st = stamp("0 SEATS", 210, RED, -10, (40, 0), 14); img.alpha_composite(st, (W - st.width - 30, H - st.height - 40))
    return img.convert("RGB")

# ---------- D · the inked finger: YOUR VOTE = 0 ----------
def thumb_D():
    ph = Image.open(os.path.join(P, "a60f3e1e.jpg")).convert("RGB")
    left = grade(cover(ph, 760, H, 0.35, 0.25), 1.25, 1.3, 1.0); left = vignette(left, 0.5)
    img = Image.new("RGB", (W, H), INK); img.paste(left, (0, 0)); img = hgrad(img, 470, 780, INK, 0, 255).convert("RGBA")
    d = ImageDraw.Draw(img)
    shadow_text(img, (1010, 120), "YOUR", F(150), WHITE, "ma"); shadow_text(img, (1010, 270), "VOTE", F(150), WHITE, "ma")
    shadow_text(img, (1010, 420), "= 0?", F(250), RED, "ma", stroke=0)
    # a hand-drawn circle around the ink mark (our research-documentary signature)
    c = Image.new("RGBA", img.size, (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
    for k in range(3): cd.arc((300 - k * 3, 360 - k * 2, 470 + k * 2, 530 + k * 3), 200 + 8 * k, 560 - 6 * k, fill=YEL + (255,), width=9)
    img.alpha_composite(c)
    return img.convert("RGB")

# ---------- E · Ambedkar: ONE VOTE. ONE VALUE? ----------
def thumb_E():
    img = Image.new("RGB", (W, H)); g = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - 330) / 700) ** 2 + ((yy - 330) / 600) ** 2)
    g[:] = np.array([20, 28, 52]) * (1 - np.clip(r, 0, 1))[..., None] * 1.6 + np.array([8, 9, 14])
    img = Image.fromarray(g.clip(0, 255).astype(np.uint8))
    a = Image.open(arg("ambedkar")).convert("L"); a = ImageOps.autocontrast(a, 1)
    a = cover(a, 620, 790, 0.5, 0.18).resize((560, 714), Image.LANCZOS)
    a = ImageEnhance.Contrast(a).enhance(1.25).filter(ImageFilter.UnsharpMask(2, 140, 2))
    # fade the portrait's edges into the dark
    xs = np.arange(a.width, dtype=np.float32); m = np.clip((a.width - 20 - xs) / 200, 0, 1)[None, :] * np.ones((a.height, 1), np.float32)
    m = Image.fromarray((m * 255).astype(np.uint8))                         # soft fade on the right edge into the dark
    tint = Image.merge("RGB", [a.point(lambda v: v * 0.98), a.point(lambda v: v * 0.96), a.point(lambda v: v * 0.92)])
    img.paste(tint, (10, 10), m); img = img.convert("RGBA")
    shadow_text(img, (900, 110), "ONE VOTE.", F(140), WHITE, "ma"); shadow_text(img, (900, 270), "ONE VALUE?", F(140), YEL, "ma")
    st = stamp("STILL WAITING", 70, RED, -6, (26, 2), 8); img.alpha_composite(st, (900 - st.width // 2, 470))
    d = ImageDraw.Draw(img); text(d, (1240, 680), "Dr B.R. Ambedkar, 25 Nov 1949", F(24, "inter"), (190, 190, 200), anchor="rb")
    return img.convert("RGB")

# ---------- F · the data: 31% votes -> 52% seats ----------
def thumb_F():
    bg = grade(cover(Image.open(os.path.join(P, "parl_deepak.jpg")).convert("RGB"), W, H, 0.5, 0.4), 0.7, 1.0, 0.45, False).filter(ImageFilter.GaussianBlur(3))
    img = vignette(bg, 0.6).convert("RGBA"); d = ImageDraw.Draw(img)
    base = 640; bw = 270
    for x, pct, lab, col in ((170, 31, "VOTES", (150, 150, 160)), (700, 52, "SEATS", YEL)):
        h = int(pct / 52 * 430); d.rounded_rectangle((x, base - h, x + bw, base), 14, fill=col)
        shadow_text(img, (x + bw // 2, base - h - 170), f"{pct}%", F(160), WHITE if pct == 31 else YEL, "ma")
        text(d, (x + bw // 2, base - 70), lab, F(64), INK, anchor="ma")
    # arrow
    d.polygon([(495, 410), (610, 410), (610, 370), (680, 440), (610, 510), (610, 470), (495, 470)], fill=RED)
    pass
    return img.convert("RGB")

for name, fn in (("thumb_A2_votes_zero_stamp", thumb_A2), ("thumb_D_your_vote_zero", thumb_D), ("thumb_E_ambedkar", thumb_E), ("thumb_F_31_52", thumb_F)):
    im = fn(); im.save(os.path.join(OUT, name + ".jpg"), quality=92); print("saved", name)

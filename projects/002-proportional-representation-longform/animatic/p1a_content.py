#!/usr/bin/env python3
"""Part 1a CONTENT animatic (what plays inside the TV and then full screen), timed to the untouched VO.

  python3 p1a_content.py --assets <dir> --out content.mp4 [--from 0 --to 20.62] [--still 9.5 --still-out f.png]

<dir> holds: kit/ (tools/paper_kit.py output), fonts (anton/inter/marker/typewriter .ttf), ht/ (halftone photos),
real/ (photos), ele_cut.png, south_asia_ind.geojson (repo assets/maps: India official boundary), south_asia_ind.geojson (repo assets/maps), R1_bsp_2014_row.mp4.  Elements move on twos (12 fps), camera smooth.
This is a preview for the director. The final is built in After Effects as stretchable comps (one per beat).
Beats (VO word times):
  0.00 TV   "In 2014, 2 crore 29 lakh Indians"   2014 campaign photo + 2014 stamp + counter
  3.55 Q    "walked into polling booths"          real voters' queue, camera glides along it
  5.04 EVM  "pressed the button next to the elephant"  inked finger (2014) + paper EVM, press, BEEP
  6.95 BSP  (pause)                                 newspapers: Mayawati, BSP = the elephant party
  8.05 POUR "more people than ... Sri Lanka"        voter dots pour out of UP and overflow Sri Lanka
 10.90      (pause)                                  "(yes, really.)"
 12.25 LS   "And in parliament"                     543 paper seats fill
 13.85 R1   "they got 0 MPs"                        research window: Wikipedia BSP 2014 row, circled
 15.84 MC   "Not 2. Not 1. 0."                      musical chairs: the elephant with no seat
"""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def arg(n, d=None):
    return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
A = arg("assets"); OUT = arg("out", "content.mp4")
T0, T1 = float(arg("from", 0)), float(arg("to", 20.62))
W, H, FPS = 1920, 1080, 30
INK, CREAM, RED, BLUE = (23, 22, 20), (240, 232, 214), (214, 48, 39), (36, 84, 190)

# ---------- assets ----------
def L(p): return Image.open(f"{A}/{p}").convert("RGBA")
BG_CREAM = L("kit/paper_cream.png"); BG_NEWS = L("kit/paper_newsprint.png"); BG_DARK = L("kit/paper_dark.png")
GRAIN = L("kit/grain_overlay.png"); TAPE = [L(f"kit/tape_{i}.png") for i in (1, 2, 3)]
STRIP = L("kit/strip_white.png"); KRAFT = L("kit/paper_kraft.png")
RALLY = L("ht/rally.png"); QUEUE = L("ht/queue.png"); MAYA = L("ht/maya.png")
INKF = L("real/ink2014.jpg"); ELE = L("ele_cut.png")
F = {k: f"{A}/{v}" for k, v in dict(anton="anton-latin-400-normal.ttf", i9="inter-latin-900-normal.ttf",
                                     i7="inter-latin-700-normal.ttf", marker="marker.ttf", type="typewriter.ttf").items()}
_fc, _tc = {}, {}
def font(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(F[k], s)
    return _fc[(k, s)]

def text(s, k, size, fill=INK, pad=10):
    key = (s, k, size, fill)
    if key not in _tc:
        f = font(k, size); b = f.getbbox(s)
        im = Image.new("RGBA", (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill)
        _tc[key] = im
    return _tc[key]

def bordered(img, b=16, col=(246, 244, 238, 255)):
    out = Image.new("RGBA", (img.width + 2 * b, img.height + 2 * b), col); out.alpha_composite(img, (b, b)); return out
INKF = bordered(INKF.resize((420, 420)), 14)

def label(s, size=34, bg=INK, fg=(255, 255, 255)):
    t = text(s, "i9", size, fg, pad=0)
    im = Image.new("RGBA", (t.width + 36, t.height + 26), bg + (255,)); im.alpha_composite(t, (18, 13)); return im

def credit(s): return text(s, "i7", 17, (90, 86, 80), pad=4)

# ---------- motion helpers ----------
def q12(t): return math.floor(t * 12) / 12          # elements on twos
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a))
def e_out(x): return 1 - (1 - x) ** 3
def e_io(x): return 3 * x * x - 2 * x * x * x
def e_back(x, s=1.9): x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def wob(t, seed, amp=0.7):                            # stop-motion jitter, new pose every 1/12 s
    r = np.random.default_rng(int(q12(t) * 12) * 97 + seed); return (r.random() - 0.5) * 2 * amp

def put(cv, img, cx, cy, scale=1.0, rot=0.0, alpha=1.0, shadow=True):
    if scale <= 0.01 or alpha <= 0.01: return
    im = img if abs(scale - 1) < 1e-3 else img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.01: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    if shadow:                                        # weak, close paper shadow
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.28)))
        sh = sh.filter(ImageFilter.GaussianBlur(5)); _paste(cv, sh, x + 6, y + 8)
    _paste(cv, im, x, y)

def _paste(cv, im, x, y):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(cv.width, x + im.width), min(cv.height, y + im.height)
    if x1 <= x0 or y1 <= y0: return
    cv.alpha_composite(im.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

def pop(t, at, dur=0.25):                             # scale-in with overshoot, on twos
    x = prog(q12(t), at, at + dur); return 0 if x <= 0 else e_back(x)

def taped(cv, img, cx, cy, s, rot, t, seed):
    put(cv, img, cx, cy, s, rot + wob(t, seed, 0.35))
    w, h = img.width * s, img.height * s
    put(cv, TAPE[seed % 3], cx - w * 0.36, cy - h / 2 + 4, 0.55 * max(0.6, s), 28 + rot, 1, False)
    put(cv, TAPE[(seed + 1) % 3], cx + w * 0.36, cy - h / 2 + 4, 0.55 * max(0.6, s), -24 + rot, 1, False)

def cam(cv, z, cx=W / 2, cy=H / 2):                  # smooth camera push on the composed frame
    if abs(z - 1) < 1e-3: return cv
    m = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    return Image.fromarray(cv2.warpAffine(np.asarray(cv), m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))

# ---------- scenes ----------
def indian(n):  # 22946182 -> 2,29,46,182
    s = str(int(n)); head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2: parts.insert(0, head[-2:]); head = head[:-2]
    if head: parts.insert(0, head)
    return ",".join(parts + [tail]) if parts else tail

def s_tv(t):                                          # 0 - 3.6 : cold open on the TV
    cv = BG_CREAM.copy()
    taped(cv, RALLY, 960, 470, 1.18, -2.0, t, 1)
    put(cv, label("LOK SABHA CAMPAIGN  ·  JAN 2014", 30), 560, 930, 1, -2)
    put(cv, credit("Photo: joegoauk73 / Flickr, CC BY-SA 2.0"), 1500, 1040, 1, 0, 1, False)
    s = pop(t, 0.40, 0.22)
    if s: put(cv, text("2014", "anton", 300, RED), 1490, 250, s, 6 + wob(t, 3, 0.8))
    if t >= 1.42:                                     # counter rolls 2 crore -> 2,29,46,182 (on twos)
        x = e_out(prog(q12(t), 1.42, 2.70)); n = 20000000 + x * 2946182
        strip = STRIP.resize((1250, 232)); s2 = pop(t, 1.42, 0.2)
        put(cv, strip, 960, 690, s2, -1.2)
        if s2 > 0.3: put(cv, text(indian(n), "anton", 168, INK), 960, 688, s2, -1.2, 1, False)
    s3 = pop(t, 3.00, 0.2)
    if s3: put(cv, label("INDIANS", 64, RED), 1330, 830, s3, 3)
    return cam(cv, 1 + 0.04 * prog(t, 0, 3.6))

def s_queue(t):                                       # 3.55 - 5.04 : walked into polling booths
    cv = BG_DARK.copy()
    x = e_io(prog(t, 3.5, 5.1))
    put(cv, QUEUE, 960 + 210 - 420 * x, 545, 1.2, 1.0 + wob(t, 5, 0.25))
    put(cv, label("WALKED INTO POLLING BOOTHS", 40), 700, 960, pop(t, 4.40, 0.2), -1.5)
    put(cv, credit("Voters queue, India (2009). Photo: Al Jazeera English, CC BY-SA 2.0"), 1480, 1050, 1, 0, 1, False)
    return cv

ROWS = ["circle", "tri", "elephant", "star", "square"]
def evm_unit(press, lit):
    w, h = 520, 760; im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(206, 210, 214, 255), outline=INK + (255,), width=5)
    d.rectangle((30, 30, w - 30, 80), fill=(60, 64, 70, 255))
    d.text((48, 40), "BALLOT UNIT", font=font("i9", 30), fill=(235, 235, 230))
    for i, r in enumerate(ROWS):
        y = 110 + i * 126
        d.rectangle((30, y, w - 30, y + 108), fill=(246, 244, 238, 255), outline=INK + (255,), width=3)
        cx, cy = 100, y + 54
        if r == "circle": d.ellipse((cx - 32, cy - 32, cx + 32, cy + 32), outline=INK, width=7)
        if r == "tri": d.polygon([(cx, cy - 36), (cx + 36, cy + 30), (cx - 36, cy + 30)], outline=INK, width=7)
        if r == "star": d.regular_polygon((cx, cy, 36), 5, fill=INK)
        if r == "square": d.rectangle((cx - 30, cy - 30, cx + 30, cy + 30), outline=INK, width=7)
        if r == "elephant":
            e = ELE.resize((110, 72)); sil = Image.new("RGBA", e.size, INK + (255,)); sil.putalpha(e.getchannel("A")); im.alpha_composite(sil, (cx - 55, cy - 36))
        d.line((170, cy - 14, 330, cy - 14), fill=(150, 150, 150), width=10); d.line((170, cy + 14, 290, cy + 14), fill=(170, 170, 170), width=10)
        lc = (255, 40, 30) if (r == "elephant" and lit) else (90, 30, 30)
        d.ellipse((350, cy - 14, 378, cy + 14), fill=lc)
        dep = 6 if (r == "elephant" and press) else 0
        d.rounded_rectangle((400 + dep, cy - 30 + dep, 470 - dep, cy + 30 - dep), 12, fill=BLUE, outline=INK, width=4)
    return im

def finger():
    im = Image.new("RGBA", (560, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 10, 560, 140), 64, fill=(205, 150, 108, 255), outline=INK + (255,), width=4)
    d.rounded_rectangle((18, 38, 92, 112), 26, fill=(236, 206, 190, 255), outline=INK + (255,), width=3)
    d.line((40, 40, 40, 110), fill=(60, 50, 110), width=10)                  # the ink mark
    d.line((160, 50, 160, 100), fill=(150, 100, 70), width=3); d.line((300, 45, 300, 105), fill=(150, 100, 70), width=3)
    return im
FINGER = finger()

def s_evm(t):                                         # 5.04 - 6.95 : pressed the button next to the elephant
    cv = BG_NEWS.copy()
    s = pop(t, 5.04, 0.22)
    if s:
        taped(cv, INKF, 470, 520, 1.05 * s, -5, t, 2)
        put(cv, label("ELECTION DAY 2014", 30), 470, 830, s, -3)
        put(cv, credit("Photo: Soumyadeep Paul / Flickr, CC BY 2.0"), 470, 880, 1, 0, 1, False)
    press = t >= 6.70; lit = t >= 6.72
    put(cv, evm_unit(press, lit), 1240, 560, 1.0, 1.0 + wob(t, 7, 0.25))
    by = 110 + 2 * 126 + 54 - 380 + 560                     # elephant row button centre on screen
    bx = 1240 - 260 + 435
    x = e_io(prog(q12(t), 5.70, 6.62)); push = 14 if press else 0
    fx = bx + 30 + 260 + (1 - x) * 520 - push
    put(cv, FINGER, fx, by + 10, 1.0, 0)
    if lit:
        b = pop(t, 6.72, 0.16); put(cv, text("BEEP!", "marker", 120, RED), 1660, 300, b, -12)
    return cv

def s_bsp(t):                                         # 6.95 - 8.05 : who is the elephant?
    cv = BG_CREAM.copy()
    s = pop(t, 6.92, 0.22)
    taped(cv, MAYA, 900, 500, 1.35 * s, 2.0, t, 4)
    put(cv, label("THE ELEPHANT = BSP", 52, RED), 1430, 170, pop(t, 7.15, 0.2), -3)
    put(cv, label("party chief: MAYAWATI", 34), 470, 930, pop(t, 7.35, 0.2), 2)
    put(cv, credit("Photo: counterclockwise / Flickr, CC BY 2.0"), 1500, 1050, 1, 0, 1, False)
    return cam(cv, 1 + 0.06 * e_io(prog(t, 6.95, 8.1)), 640, 430)

# ---- map pour ----
GJ = json.load(open(f"{A}/south_asia_ind.geojson"))   # India's OFFICIAL boundary incl. PoK + Aksai Chin (NE India point of view)
K, LON0, LAT0 = 30.0, 80.0, 20.0
def wpt(lon, lat): return ((lon - LON0) * K * math.cos(math.radians(LAT0)), -(lat - LAT0) * K)
def polys(feat):
    g = feat["geometry"]; cs = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [np.array([wpt(*p) for p in poly[0]], np.float32) for poly in cs]
COUNTRIES = {}
for f in GJ["features"]:
    nm = f["properties"].get("ADMIN") or f["properties"].get("NAME")
    ps = polys(f); allp = np.concatenate(ps)
    if allp[:, 0].min() < 1400 and allp[:, 0].max() > -1400 and allp[:, 1].min() < 900 and allp[:, 1].max() > -900:
        COUNTRIES[nm] = ps
IND, SL = COUNTRIES["India"], COUNTRIES["Sri Lanka"]
SRC = np.array(wpt(80.9, 26.8))                        # Lucknow, Uttar Pradesh: BSP heartland
slp = SL[0]; slc = slp.mean(0)
def inside(p): return cv2.pointPolygonTest(slp, (float(p[0]), float(p[1])), False) > 0
def grid(s):
    xs = np.arange(slp[:, 0].min(), slp[:, 0].max(), s); ys = np.arange(slp[:, 1].min(), slp[:, 1].max(), s * 0.87)
    return [np.array((x + (s / 2 if j % 2 else 0), y)) for j, y in enumerate(ys) for x in xs if inside((x + (s / 2 if j % 2 else 0), y))]
lo, hi = 0.5, 12.0
for _ in range(40):                                    # 1 dot = 1 lakh: Sri Lanka (2014) ~ 2.07 crore = 207 dots
    mid = (lo + hi) / 2; n = len(grid(mid)); lo, hi = (mid, hi) if n > 207 else (lo, mid)
SPACING = hi; FILL = sorted(grid(SPACING), key=lambda p: -p[1])[:207]
NDOT = 229                                             # BSP 2014: 2,29,46,182 votes -> 229 dots
rng = np.random.default_rng(4)
SPILL = []
for i in range(NDOT - len(FILL)):                      # the extra 22 spill over into the sea
    a = rng.uniform(0, 2 * math.pi); r = rng.uniform(1.05, 1.9)
    SPILL.append(slc + np.array([math.cos(a) * 34 * r, math.sin(a) * 62 * r]))
TARGETS = FILL + SPILL
EMIT0, EMIT1, FLY = 8.55, 10.30, 0.55
CTRL = np.array(wpt(74.0, 14.0))                       # arc out over the Arabian Sea

def dot_pos(i, t):
    t0 = EMIT0 + (EMIT1 - EMIT0) * i / (NDOT - 1); x = (t - t0) / FLY
    if x < 0: return None
    tg = TARGETS[i]
    if x >= 1:
        if i >= len(FILL):                             # spill: keep sliding outward a little
            d = tg - slc; return tg + d / np.linalg.norm(d) * 10 * e_out(clamp((t - t0 - FLY) / 1.2))
        return tg
    x = e_io(x); p = (1 - x) ** 2 * SRC + 2 * (1 - x) * x * CTRL + x * x * tg
    return p

def mcam(t):                                           # map camera: wide India -> push into Sri Lanka
    wide_c, wide_z = np.array(wpt(80.5, 22.0)), 1.0
    sl_c, sl_z = slc + np.array([0, -12]), 4.0
    x = e_io(prog(t, 9.0, 10.45)); c = wide_c * (1 - x) + sl_c * x; z = wide_z * (1 - x) + sl_z * x
    return c, z

def s_pour(t):                                         # 8.05 - 12.25
    c, z = mcam(t)
    tr = lambda p: ((p - c) * z + np.array([W / 2, H / 2]))
    sea = np.asarray(BG_NEWS.convert("RGB")).astype(np.float32) * np.array([0.86, 0.93, 1.0])
    land = np.zeros((H, W), np.uint8); ind = np.zeros((H, W), np.uint8); slm = np.zeros((H, W), np.uint8)
    for nm, ps in COUNTRIES.items():
        for p in ps: cv2.fillPoly(land, [np.round(tr(p) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    for p in IND: cv2.fillPoly(ind, [np.round(tr(p) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    for p in SL: cv2.fillPoly(slm, [np.round(tr(p) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    cream = np.asarray(BG_CREAM.convert("RGB")).astype(np.float32); kraft = np.asarray(KRAFT.convert("RGB")).astype(np.float32)
    img = sea.copy()
    for m, tex, k in ((land, cream * 0.93, 0.0), (ind, kraft, 0.0), (slm, cream, 0.0)):
        sh = cv2.GaussianBlur(np.roll(np.roll(m, 7, 0), 5, 1), (0, 0), 4).astype(np.float32)[..., None] / 255
        img = img * (1 - 0.25 * sh)
        a = m.astype(np.float32)[..., None] / 255; img = img * (1 - a) + tex * a
    for m in (ind, slm):                               # cut-paper outline
        e = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255
        img = img * (1 - 0.8 * e) + np.array(INK, np.float32) * 0.8 * e
    img = np.clip(img, 0, 255).astype(np.uint8).copy()
    r = max(2.0, 0.42 * SPACING * z); te = q12(t)
    for i in range(NDOT):
        p = dot_pos(i, te)
        if p is None: continue
        sp = tr(p); cv2.circle(img, (int(sp[0] * 4), int(sp[1] * 4)), int(r * 4), BLUE[::-1][::-1], -1, cv2.LINE_AA, shift=2)
    cv = Image.fromarray(img).convert("RGBA")
    sp = tr(SRC)
    if t < 10.2:
        put(cv, label("UTTAR PRADESH", 26), sp[0] + 150, sp[1] - 50, pop(t, 8.15, 0.2), -2)
        put(cv, label("2.29 crore elephant votes", 30, BLUE), sp[0] + 150, sp[1] + 8, pop(t, 8.45, 0.2), -2)
        put(cv, label("1 dot = 1 lakh people", 24, (250, 248, 240), INK), 1640, 1010, pop(t, 8.7, 0.2), 0)
    if t >= 10.3:
        put(cv, label("SRI LANKA", 44), 1450, 260, pop(t, 10.36, 0.2), -3)
        put(cv, label("whole country: about 2.07 crore", 32, RED), 1450, 335, pop(t, 10.55, 0.2), -3)
        n = min(len(FILL), sum(1 for i in range(NDOT) if dot_pos(i, te) is not None and i < len(FILL) and te - (EMIT0 + (EMIT1 - EMIT0) * i / (NDOT - 1)) >= FLY))
        put(cv, label("FULL." if n >= len(FILL) else f"{n}%", 40, INK), 1450, 420, pop(t, 10.9, 0.18), 4)
        if t >= 11.0:
            put(cv, text("(yes, really.)", "type", 64, INK), 520, 860, pop(t, 11.05, 0.2), -2 + wob(t, 9, 0.5))
    put(cv, credit("Map: India official boundary (Natural Earth, India view). Sri Lanka pop. 2014: World Bank. BSP votes 2014: ECI"), 1500, 1062, 1, 0, 1, False)
    return cv

# ---- Lok Sabha ----
SEATS = []
for row in range(11):
    rad = 250 + row * 34; n = int(round(math.pi * rad / 40.5))
    for k in range(n): SEATS.append((rad, math.pi * (k + 0.5) / n))
SEATS = sorted(SEATS, key=lambda s: s[1])[:543] if len(SEATS) >= 543 else SEATS
ORDER = np.random.default_rng(11).permutation(len(SEATS))
PAL = [(70, 70, 70), (120, 115, 105), (160, 150, 135), (95, 90, 80), (190, 180, 160)]
def hemicycle(t, filled_upto):
    im = Image.new("RGBA", (1300, 720), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = 650, 680
    for j, idx in enumerate(ORDER):
        rad, a = SEATS[idx]; x, y = cx - rad * math.cos(a), cy - rad * math.sin(a)
        on = j < filled_upto
        col = PAL[idx % len(PAL)] + (255,) if on else (0, 0, 0, 0)
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=col, outline=INK + (110,), width=2)
    return im

def s_ls(t, dim=False):                               # 12.25 - 13.85 (and behind the research window)
    cv = BG_CREAM.copy()
    n = int(543 * e_out(prog(q12(t), 12.30, 13.55)))
    put(cv, hemicycle(t, n), 960, 600, 1.0, wob(t, 13, 0.15))
    put(cv, label("LOK SABHA  ·  543 SEATS", 44), 960, 980, pop(t, 12.40, 0.2), -1)
    put(cv, text(str(n), "anton", 150, INK), 960, 860, 1, 0, 1, False)
    if dim:
        d = Image.new("RGBA", (W, H), (20, 19, 18, 150)); cv.alpha_composite(d)
    return cv

R1 = cv2.VideoCapture(f"{A}/R1_bsp_2014_row.mp4"); R1N = int(R1.get(cv2.CAP_PROP_FRAME_COUNT)); _r1 = {}
def r1_frame(ts):
    i = int(clamp(ts * 30, 0, R1N - 1))
    if i not in _r1:
        R1.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = R1.read(); _r1.clear(); _r1[i] = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA")
    return _r1[i]
URL = "en.wikipedia.org/wiki/Bahujan_Samaj_Party"
def browser(t, page, typed):
    s = 0.8; pw, ph = int(page.width * s), int(page.height * s)
    im = Image.new("RGBA", (pw + 16, ph + 76), (250, 250, 248, 255)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, 60), fill=(222, 224, 228))
    for k, col in enumerate(((236, 95, 85), (240, 190, 70), (98, 190, 90))): d.ellipse((16 + k * 26, 22, 32 + k * 26, 38), fill=col)
    d.rounded_rectangle((100, 13, im.width - 16, 47), 16, fill=(255, 255, 255))
    d.text((118, 19), URL[:typed] + ("|" if typed < len(URL) else ""), font=font("i7", 20), fill=(60, 60, 60))
    im.alpha_composite(page.resize((pw, ph)), (8, 68)); return im

def hand_ellipse(cv, cx, cy, rx, ry, x, col=RED, w=7):
    d = ImageDraw.Draw(cv); n = int(80 * x); pts = []
    for k in range(n + 1):
        a = -2.2 + 2 * math.pi * 1.08 * k / 80; j = 1 + 0.02 * math.sin(k * 0.37)
        c, s_ = math.cos(a), math.sin(a)                 # superellipse: a hand-drawn box that hugs the row
        pts.append((cx + rx * j * math.copysign(abs(c) ** 0.25, c), cy + ry * j * math.copysign(abs(s_) ** 0.25, s_)))
    if len(pts) > 1: d.line(pts, fill=col, width=w, joint="curve")

def s_r1(t):                                          # 13.85 - 15.84 : they got 0 MPs
    cv = s_ls(t, dim=True)
    ts = t - 11.08                                   # highlight in the capture (3.17 s) lands on "0" (14.20)
    typed = int(len(URL) * prog(t, 13.85, 14.15))
    win = browser(t, r1_frame(ts), typed)
    s = pop(t, 13.85, 0.2); wx, wy = 760, 560
    put(cv, win, wx, wy, s, 0)
    if t >= 14.25:                                   # circle round the 2014 row (highlight box from the capture json)
        ox, oy = wx - win.width / 2 + 8, wy - win.height / 2 + 68
        hx, hy, hw, hh = 30 * 0.8, 362 * 0.8, 929 * 0.8, 99 * 0.8   # yellow highlight measured in the capture frames
        hand_ellipse(cv, ox + hx + hw / 2, oy + hy + hh / 2, hw / 2 + 10, hh / 2 + 4, e_out(prog(q12(t), 14.25, 14.6)))
    sz = pop(t, 14.20, 0.2)
    if sz: put(cv, text("0", "anton", 420, RED), 1500, 470, sz, 5 + wob(t, 17, 1))
    put(cv, label("MPs", 70), 1500, 760, pop(t, 14.74, 0.18), -4)
    return cv

def chair():                                          # front-facing paper chair
    m = Image.new("L", (240, 360), 0); d = ImageDraw.Draw(m)
    d.rectangle((40, 0, 200, 150), fill=255)                                  # back
    d.rectangle((14, 150, 226, 196), fill=255)                                # seat
    for x0 in (24, 182): d.rectangle((x0, 196, x0 + 34, 360), fill=255)        # front legs
    for x0 in (52, 156): d.rectangle((x0, 196, x0 + 26, 330), fill=255)       # back legs
    tex = KRAFT.crop((300, 300, 540, 660)).convert("RGBA"); tex.putalpha(m)
    o = ImageDraw.Draw(tex)
    o.rectangle((40, 0, 200, 150), outline=INK, width=4); o.rectangle((14, 150, 226, 196), outline=INK, width=4)
    o.rectangle((64, 24, 176, 60), outline=INK, width=3)
    for x0 in (24, 182): o.rectangle((x0, 196, x0 + 34, 360), outline=INK, width=3)
    return tex
CHAIR = chair()

def s_chairs(t):                                      # 15.84 - end : not 2, not 1, 0.
    cv = BG_CREAM.copy(); d = ImageDraw.Draw(cv); d.line((0, 880, W, 880), fill=INK, width=4)
    yank = lambda at: e_io(prog(t, at, at + 0.3))
    put(cv, CHAIR, 1060 + 1400 * yank(16.45), 720, 1.0, -30 * yank(16.45))
    put(cv, CHAIR, 1360 + 1400 * yank(17.45), 720, 1.0, -30 * yank(17.45))
    fall = e_back(prog(t, 18.40, 18.7)) if t >= 18.40 else 0
    put(cv, ELE, 560, 640 + 26 * fall, 1.0, -7 * fall + wob(t, 21, 0.8))
    if 16.12 <= t < 17.04: put(cv, text("NOT 2.", "anton", 190, INK), 960, 230, pop(t, 16.12, 0.18), -3)
    if 17.04 <= t < 18.40: put(cv, text("NOT 1.", "anton", 190, INK), 960, 230, pop(t, 17.04, 0.18), 3)
    if t >= 18.40:
        put(cv, text("0.", "anton", 300, RED), 1300, 420, pop(t, 18.40, 0.18), -6 + wob(t, 23, 1))
        put(cv, label("0 SEATS", 60), 560, 330, pop(t, 18.55, 0.18), 4)
    if t >= 19.25:
        s = "(the elephant would like a word.)"; n = int(len(s) * prog(t, 19.25, 20.2))
        if n: put(cv, text(s[:n], "type", 52, INK), 960, 990, 1, 0, 1, False)
    return cv

SCENES = [(0, s_tv), (3.55, s_queue), (5.04, s_evm), (6.95, s_bsp), (8.05, s_pour), (12.25, s_ls), (13.85, s_r1), (15.84, s_chairs)]
def frame(t):
    fn = [f for s, f in SCENES if t >= s][-1]
    cv = fn(t).copy(); cv.alpha_composite(GRAIN)
    return cv.convert("RGB")

if __name__ == "__main__":
    if arg("still"):
        frame(float(arg("still"))).save(arg("still-out", "still.png")); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for n in range(int(T0 * FPS), int(T1 * FPS)):
        ff.stdin.write(frame(n / FPS).tobytes())
        if n % 60 == 0: print("t", n / FPS, flush=True)
    ff.stdin.close(); ff.wait(); print("content ->", OUT)

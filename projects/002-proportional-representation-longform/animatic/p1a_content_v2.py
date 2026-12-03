#!/usr/bin/env python3
"""Part 1a CONTENT animatic v2: the owner's direction of 2026-12-03 ("visuals boring, make it quirky").

  python3 p1a_content_v2.py --assets <dir> --out content.mp4 [--from 0 --to 20.62] [--still 9.5 --still-out f.png]

LAYOUT "EVIDENCE + GAG" (new house layout): after the queue shot the frame splits on a kraft desk:
  LEFT  = a growing pile of REAL pictures (photos drop onto the pile, label bar + credit under the top one)
  RIGHT = a framed GAG BOX with paper-cut motion graphics and quirk (googly eyes, speech bubbles, confetti,
          marching paper voters, a sweating Sri Lanka), with a sticky-note tab naming the gag.
  Transitions are continuous: the panels stay, only their contents drop / slide in. Full-screen only for
  the TV open, the queue, and the punchline "0." (screen shake + thud).
Beats (VO word times, voice untouched):
  0.00 TV    "In 2014,"            just 2014 ...  1.42 "2 crore 29 lakh" the colour 2014 rally photo fills the TV
  3.55 Q     "walked into polling booths"   real queue full screen, glides, then shrinks onto the desk (left)
  5.04 EVM   "pressed the button next to the elephant"  L: inked finger 2014 | R: googly-eyed EVM, paper voters, BEEP
  6.92 BSP   pause                 L: newspapers with Mayawati (stays to 10.3) | R: the elephant, briefly happy
  8.05 POUR  "more people than ... Sri Lanka"  R: dots pour from UP into Sri Lanka (official India map), SL sweats
 10.36       "Sri Lanka"           L: real Colombo crowd
 12.26 LS    "And in parliament"   L: Parliament House photo | R: 543 tiny paper MPs fill the hemicycle
 13.85 R1    "they got 0 MPs"      L: research window (Wikipedia BSP 2014 row) | R: the elephant looks for a seat
 15.84 MC    "Not 2. Not 1."       R: musical chairs under a spotlight, a paper hand yanks the chairs
 18.40 ZERO  "0."                  FULL SCREEN: the elephant drops on the floor, thud, dizzy stars, 0 SEATS
"""
import math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
import p1a_content as V1
from p1a_content import (arg, A, W, H, FPS, INK, CREAM, RED, BLUE, L, font, text, bordered, label, credit,
                         q12, clamp, prog, e_out, e_io, e_back, wob, put, _paste, pop, indian)

OUT = arg("out", "content_v2.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 20.62))
YEL = (246, 205, 70)
BG_CREAM, BG_KRAFT, GRAIN, TAPE = V1.BG_CREAM, V1.KRAFT, V1.GRAIN, V1.TAPE
ELE = V1.ELE.crop(V1.ELE.getchannel("A").getbbox())          # 510x366, eye at (454, 92)
EYE = (454, 92)

def fit(img, mw, mh):
    s = min(mw / img.width, mh / img.height); return img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
def card(path, mw=800, mh=540, b=16): return bordered(fit(L(path), mw - 2 * b, mh - 2 * b), b)

# ---------- quirk kit ----------
def googly(d, cx, cy, r, look=(0.3, 0.2), wide=False):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255), outline=INK, width=max(2, int(r * 0.14)))
    pr = r * (0.38 if wide else 0.55); lx, ly = look
    px, py = cx + lx * (r - pr) * 0.9, cy + ly * (r - pr) * 0.9
    d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=INK)
    d.ellipse((px - pr * 0.35, py - pr * 0.6, px - pr * 0.05, py - pr * 0.3), fill=(255, 255, 255))

def bubble(s, size=34, tail="left", k="marker"):
    t = text(s, k, size, INK, pad=0); w, h = t.width + 56, t.height + 44
    im = Image.new("RGBA", (w + 10, h + 46), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    tx = 40 if tail == "left" else w - 60
    d.polygon([(tx, h - 6), (tx + 34, h - 6), (tx + (-14 if tail == "left" else 48), h + 40)], fill=(255, 255, 255), outline=INK)
    d.rounded_rectangle((3, 3, w, h), 26, fill=(255, 255, 255), outline=INK, width=4)
    d.polygon([(tx + 3, h - 9), (tx + 31, h - 9), (tx + (-10 if tail == "left" else 44), h + 32)], fill=(255, 255, 255))
    im.alpha_composite(t, (30, 22)); return im

def sweat(d, x, y, s=1.0):
    d.polygon([(x, y - 22 * s), (x - 11 * s, y), (x + 11 * s, y)], fill=(140, 200, 240), outline=INK)
    d.ellipse((x - 11 * s, y - 10 * s, x + 11 * s, y + 12 * s), fill=(140, 200, 240), outline=INK, width=2)

def star(d, x, y, r, col=YEL):
    pts = [(x + (r if k % 2 == 0 else r * 0.45) * math.cos(-math.pi / 2 + k * math.pi / 5),
            y + (r if k % 2 == 0 else r * 0.45) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(10)]
    d.polygon(pts, fill=col, outline=INK)

def elephant(scale, look=(0.4, 0.1), wide=False, hat=False, flip=False):
    im = ELE.resize((int(ELE.width * scale), int(ELE.height * scale)), Image.LANCZOS).copy(); d = ImageDraw.Draw(im)
    ex, ey = EYE[0] * scale, EYE[1] * scale; r = max(8, 26 * scale)
    googly(d, ex - r * 0.2, ey, r, look, wide)
    if hat:
        hx, hy = ex - 70 * scale, ey - 60 * scale
        d.polygon([(hx - 46 * scale, hy + 10 * scale), (hx + 46 * scale, hy + 10 * scale), (hx, hy - 110 * scale)], fill=RED, outline=INK)
        for k in range(3): d.line((hx - 30 * scale + k * 22 * scale, hy - 10 * scale - k * 26 * scale, hx + 30 * scale - k * 14 * scale, hy - 2 * scale - k * 26 * scale), fill=YEL, width=max(2, int(7 * scale)))
        d.ellipse((hx - 12 * scale, hy - 124 * scale, hx + 12 * scale, hy - 100 * scale), fill=YEL, outline=INK)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def voter(col, h=110):
    im = Image.new("RGBA", (60, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 34, 52, h), 16, fill=col, outline=INK, width=3)
    d.ellipse((14, 2, 46, 34), fill=(176, 122, 84), outline=INK, width=3)
    d.ellipse((30, 14, 35, 19), fill=INK)
    return im
VCOLS = [(230, 120, 60), (70, 140, 120), (240, 200, 90), (180, 70, 90), (90, 110, 190), (200, 200, 190)]
VOTERS = [voter(c, 100 + (i * 13) % 30) for i, c in enumerate(VCOLS)]

def paper_hand():
    im = Image.new("RGBA", (420, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((150, 30, 420, 120), fill=(40, 60, 110), outline=INK, width=4)                     # sleeve
    d.rounded_rectangle((20, 20, 175, 130), 40, fill=(205, 150, 108), outline=INK, width=4)        # fist
    for k in range(3): d.line((45 + k * 32, 30, 45 + k * 32, 70), fill=INK, width=3)
    return im
HAND = paper_hand()

# ---------- the gag box ----------
BW, BH = 780, 640
BOX_C = (1420, 505)
def box_frame(content, tab):
    b = 10; im = Image.new("RGBA", (BW + 2 * b, BH + 2 * b), INK + (255,)); im.alpha_composite(content, (b, b))
    return im, tab

def blank(): return BG_CREAM.crop((300, 200, 300 + BW, 200 + BH)).copy()

def g_evm(t):
    c = blank(); d = ImageDraw.Draw(c)
    ev = V1.evm_unit(t >= 6.70, t >= 6.72); s = 0.62
    evs = ev.resize((int(ev.width * s), int(ev.height * s)), Image.LANCZOS); ed = ImageDraw.Draw(evs)
    wide = t >= 6.72
    look = (0.9, 0.5) if 5.7 <= t < 6.72 else ((0, -0.2) if wide else (-0.6, 0.3))
    googly(ed, 120, 24, 30, look, wide); googly(ed, 200, 24, 30, look, wide)
    ex, ey = 470, 300; c.alpha_composite(evs, (ex - evs.width // 2, ey - evs.height // 2))
    # paper voters march in and queue (on twos)
    for i, v in enumerate(VOTERS):
        x = -80 + 70 * (5 - i) + 240 * e_out(prog(q12(t), 5.04 + 0.08 * i, 5.9 + 0.08 * i)) - 100
        jump = 26 if (t >= 6.72 and (int(q12(t) * 12) + i) % 2 == 0) else 0
        bob = 4 * ((int(q12(t) * 12) + i) % 2)
        _paste(c, v, int(x), BH - 30 - v.height - bob - jump)
    # the finger (from the right) presses the elephant button
    by = ey - evs.height // 2 + int((110 + 2 * 126 + 54) * s); bx = ex - evs.width // 2 + int(435 * s)
    x = e_io(prog(q12(t), 5.75, 6.62)); push = 10 if t >= 6.70 else 0
    f = V1.FINGER.resize((int(560 * 0.6), int(150 * 0.6)))
    _paste(c, f, int(bx + 14 + (1 - x) * 320 - push), by - f.height // 2 + 6)
    if t >= 6.72:
        put(c, bubble("BEEEEP!", 44, "left"), 230, 110, pop(t, 6.72, 0.15), -6, 1, False)
        for k in range(4): star(d, 600 + 40 * math.cos(k * 1.6 + q12(t) * 9), 120 + 30 * math.sin(k * 1.6 + q12(t) * 9), 14)
    return c, "THE BALLOT UNIT"

CONF = [(np.random.default_rng(k).random(5)) for k in range(70)]
def g_party(t):
    c = blank(); d = ImageDraw.Draw(c)
    bounce = 18 * abs(math.sin(q12(t) * 9))
    el = elephant(0.95, look=(0.5, -0.3), hat=True)
    put(c, el, BW // 2 + 40, BH - 60 - el.height // 2 - bounce, pop(t, 6.95, 0.22), wob(t, 31, 2.0), 1, False)
    put(c, bubble("2.29 CRORE VOTES!!", 40, "right"), 300, 120, pop(t, 7.25, 0.2), -4, 1, False)
    for k, r in enumerate(CONF):                       # paper confetti falls (on twos)
        y = (r[1] * BH + (q12(t) - 6.95) * (220 + 160 * r[2])) % (BH + 40) - 20
        x = r[0] * BW + 20 * math.sin(q12(t) * 4 + k)
        col = [RED, YEL, BLUE, (70, 160, 110)][k % 4]; a = r[3] * math.pi
        pts = [(x + 9 * math.cos(a + j * math.pi / 2) * (1.6 if j % 2 else 1), y + 9 * math.sin(a + j * math.pi / 2) * (1.6 if j % 2 else 1)) for j in range(4)]
        d.polygon(pts, fill=col)
    return c, "THE ELEPHANT, BRIEFLY HAPPY"

def g_pour(t):
    c0, z0 = np.array(V1.wpt(80.5, 21.5)), 0.66
    c1, z1 = V1.slc + np.array([0, -10]), 2.45
    x = e_io(prog(t, 8.9, 10.4)); cc = c0 * (1 - x) + c1 * x; z = z0 * (1 - x) + z1 * x
    tr = lambda p: ((p - cc) * z + np.array([BW / 2, BH / 2]))
    sea = np.asarray(V1.BG_NEWS.crop((0, 0, BW, BH)).convert("RGB")).astype(np.float32) * np.array([0.86, 0.93, 1.0])
    land = np.zeros((BH, BW), np.uint8); ind = land.copy(); slm = land.copy()
    for nm, ps in V1.COUNTRIES.items():
        for p in ps: cv2.fillPoly(land, [np.round(tr(p) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    for p in V1.IND: cv2.fillPoly(ind, [np.round(tr(p) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    for p in V1.SL: cv2.fillPoly(slm, [np.round(tr(p) * 4).astype(np.int32)], 255, cv2.LINE_AA, shift=2)
    cream = np.asarray(BG_CREAM.crop((0, 0, BW, BH)).convert("RGB")).astype(np.float32)
    kraft = np.asarray(BG_KRAFT.crop((0, 0, BW, BH)).convert("RGB")).astype(np.float32)
    img = sea
    for m, tex in ((land, cream * 0.93), (ind, kraft), (slm, cream)):
        sh = cv2.GaussianBlur(np.roll(np.roll(m, 5, 0), 4, 1), (0, 0), 3).astype(np.float32)[..., None] / 255
        img = img * (1 - 0.25 * sh); a = m.astype(np.float32)[..., None] / 255; img = img * (1 - a) + tex * a
    for m in (ind, slm):
        e = cv2.morphologyEx(m, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)[..., None] / 255
        img = img * (1 - 0.8 * e) + np.array(INK, np.float32) * 0.8 * e
    img = np.clip(img, 0, 255).astype(np.uint8).copy()
    r = max(2.0, 0.42 * V1.SPACING * z); te = q12(t)
    for i in range(V1.NDOT):
        p = V1.dot_pos(i, te)
        if p is None: continue
        sp = tr(p); cv2.circle(img, (int(sp[0] * 4), int(sp[1] * 4)), int(r * 4), BLUE, -1, cv2.LINE_AA, shift=2)
    c = Image.fromarray(img).convert("RGBA"); d = ImageDraw.Draw(c)
    if t >= 9.9:                                      # Sri Lanka gets a face and starts sweating
        sc = tr(V1.slc); er = 9 * z
        look = (0, -0.9) if t < 10.9 else (0.7 * math.sin(q12(t) * 6), -0.3)
        googly(d, sc[0] - er * 1.1, sc[1] - 30 * z, er, look, t >= 10.4); googly(d, sc[0] + er * 1.1, sc[1] - 30 * z, er, look, t >= 10.4)
        if t >= 10.5: sweat(d, sc[0] + 48 * z * 0.5, sc[1] - 52 * z * 0.4 + 6 * (int(q12(t) * 12) % 3), 1.0)
        if t >= 11.2: sweat(d, sc[0] - 30 * z * 0.6, sc[1] - 44 * z * 0.4 + 6 * (int(q12(t) * 12 + 1) % 3), 0.8)
    sp = tr(V1.SRC)
    if t < 9.6:
        put(c, label("UTTAR PRADESH", 22), sp[0] + 100, sp[1] - 40, pop(t, 8.15, 0.2), -2)
        put(c, label("2.29 crore elephant votes", 24, BLUE), sp[0] + 100, sp[1] + 8, pop(t, 8.4, 0.2), -2)
    if t >= 10.3:
        put(c, label("SRI LANKA", 36), 610, 80, pop(t, 10.36, 0.2), -3)
        put(c, label("whole country: 2.07 crore", 24, RED), 590, 140, pop(t, 10.55, 0.2), -3)
    if t >= 10.9: put(c, label("FULL.", 40, INK), 140, 120, pop(t, 10.9, 0.18), -8 + wob(t, 41, 2))
    if t >= 11.0: put(c, text("(yes, really.)", "type", 44, INK), 200, 590, pop(t, 11.05, 0.2), -2, 1, False)
    return c, "1 DOT = 1 LAKH PEOPLE"

def g_seats(t, ele_in=None):
    c = blank(); d = ImageDraw.Draw(c); cx, cy, sc = BW / 2, BH - 150, 0.6
    n = int(543 * e_out(prog(q12(t), 12.30, 13.5)))
    for j, idx in enumerate(V1.ORDER[:n]):
        rad, a = V1.SEATS[idx]; x, y = cx - rad * sc * math.cos(a), cy - rad * sc * math.sin(a)
        col = VCOLS[idx % len(VCOLS)]
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=col, outline=INK, width=1)
        d.point([(x - 2, y - 1), (x + 3, y - 1)], fill=INK)                  # 543 tiny MPs, each with eyes
    put(c, text(str(n), "anton", 110, INK), cx, cy + 70, 1, 0, 1, False)
    if t >= 13.1:                                      # the elephant walks in, looking for a seat
        x = e_out(prog(q12(t), 13.1, 14.0)); ex = BW + 120 - 420 * x
        look_left = int(q12(t) * 2) % 2 == 0 if t > 14.3 else True
        el = elephant(0.36, look=(-0.8 if look_left else 0.8, 0), flip=not look_left)
        _paste(c, el, int(ex - el.width / 2), int(BH - 20 - el.height - 6 * (int(q12(t) * 12) % 2)))
        if t >= 14.9: put(c, bubble("excuse me... seat?", 28, "right"), ex - 120, BH - 250, pop(t, 14.9, 0.18), 3, 1, False)
    return c, "LOK SABHA · 543 SEATS"

def g_chairs(t):
    c = blank(); ov = Image.new("RGBA", c.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    o.polygon([(BW * 0.42, -10), (BW * 0.58, -10), (BW * 0.95, BH - 60), (BW * 0.05, BH - 60)], fill=(255, 236, 150, 110))  # spotlight
    o.ellipse((BW * 0.05, BH - 90, BW * 0.95, BH - 30), fill=(255, 236, 150, 140))
    c.alpha_composite(ov); d = ImageDraw.Draw(c)
    d.line((0, BH - 60, BW, BH - 60), fill=INK, width=4)
    yank = lambda at: e_io(prog(t, at, at + 0.28))
    ch = V1.CHAIR.resize((int(240 * 0.62), int(360 * 0.62)))
    for k, (x0, at) in enumerate(((470, 16.45), (620, 17.45))):
        y = yank(at); put(c, ch, x0 + 700 * y, BH - 60 - ch.height / 2, 1, -35 * y, 1, False)
        if 0 < y < 1:
            for j in range(4): d.line((x0 + 700 * y - 140 - j * 30, BH - 200 + j * 28, x0 + 700 * y - 90 - j * 30, BH - 200 + j * 28), fill=INK, width=4)
        hx = (x0 + 60 + 700 * y) if t >= at - 0.25 else BW + 300
        if at - 0.25 <= t < at + 0.35: _paste(c, HAND, int(hx), int(BH - 60 - ch.height * 0.62))
    target = 620 if t >= 16.7 else 470
    el = elephant(0.55, look=(0.9, 0.4), wide=(16.45 <= t < 16.8) or (17.45 <= t < 17.8))
    _paste(c, el, 30, int(BH - 60 - el.height + 4 * (int(q12(t) * 12) % 2)))
    if t >= 16.9: sweat(d, 30 + EYE[0] * 0.55 + 40, BH - 60 - el.height + 30 + 5 * (int(q12(t) * 12) % 3))
    if 16.12 <= t < 17.04: put(c, text("NOT 2.", "anton", 120, INK), BW / 2, 90, pop(t, 16.12, 0.16), -3)
    if 17.04 <= t: put(c, text("NOT 1.", "anton", 120, INK), BW / 2, 90, pop(t, 17.04, 0.16), 3)
    return c, "MUSICAL CHAIRS: LOK SABHA EDITION"

GAGS = [(5.04, g_evm), (6.92, g_party), (8.05, g_pour), (12.25, g_seats), (15.84, g_chairs)]

# ---------- left: the pile of real pictures ----------
QCARD = V1.QUEUE                                      # halftone queue (the owner liked it)
PILE = [  # entry time, card, label, credit, final rotation
    (3.55, QCARD, "VOTERS' QUEUE, INDIA (2009)", "Photo: Al Jazeera English, CC BY-SA 2.0", -2.0),
    (5.30, card("real/ink2014.jpg", 560, 560), "ELECTION DAY, APRIL 2014", "Photo: Soumyadeep Paul, CC BY 2.0", 3.0),
    (6.92, card("real/maya_newsstand.jpg"), "THE ELEPHANT = BSP  ·  chief: MAYAWATI", "Photo: counterclockwise, CC BY 2.0", -2.5),
    (10.36, card("real/colombo_crowd.jpg"), "SRI LANKA: 2.07 CRORE PEOPLE", "Colombo. Photo: -Jérôme-, CC BY 2.0", 2.0),
    (12.26, card("real/parl_deepak.jpg"), "PARLIAMENT HOUSE, NEW DELHI", "Photo: Deepak Gupta, CC BY-SA 2.0", -1.5),
    (13.85, None, "SOURCE: WIKIPEDIA, BAHUJAN SAMAJ PARTY", "Lok Sabha results table, 2014 row", 1.0),
]
LEFT_C, LMAX = (555, 470), (820, 600)
def scale_for(cd): return min(LMAX[0] / cd.width, LMAX[1] / cd.height)

def r1_card(t):
    win = V1.browser(t, V1.r1_frame(t - 11.08), int(len(V1.URL) * prog(t, 13.85, 14.15)))
    if t >= 14.25:
        d = ImageDraw.Draw(win); ox, oy = 8, 68; hx, hy, hw, hh = 30 * 0.8, 362 * 0.8, 929 * 0.8, 99 * 0.8
        V1.hand_ellipse(win, ox + hx + hw / 2, oy + hy + hh / 2, hw / 2 + 10, hh / 2 + 4, e_out(prog(q12(t), 14.25, 14.6)))
    return win

def draw_pile(cv, t, lab=True):
    live = [i for i, p in enumerate(PILE) if t >= p[0]]
    if not live: return
    for i in live[-3:]:
        at, cd, lb, cr, rot = PILE[i]
        if cd is None: cd = r1_card(t)
        s = scale_for(cd)
        x = prog(q12(t), at, at + 0.32); k = e_back(x) if x < 1 else 1
        depth = live[-1] - i                           # older photos sit lower in the pile, nudged aside
        cx = LEFT_C[0] - 60 * (1 - k) - depth * 18; cy = LEFT_C[1] - 240 * (1 - k) + depth * 10
        r = rot + 9 * (1 - k) + depth * 2.5 * (1 if i % 2 else -1)
        put(cv, cd, cx, cy, s * (1 + 0.12 * (1 - k)), r + wob(t, 50 + i, 0.25))
        if depth == 0 and k >= 1 and i != 5:
            put(cv, TAPE[i % 3], cx - cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, 25, 1, False)
            put(cv, TAPE[(i + 1) % 3], cx + cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, -22, 1, False)
    at, cd, lb, cr, rot = PILE[live[-1]]
    if lab:
        put(cv, label(lb, 30), LEFT_C[0] - 20, 860, pop(t, at + 0.2, 0.18), -1.5)
        put(cv, credit(cr), LEFT_C[0], 912, 1, 0, 1, False)

def draw_box(cv, t):
    gi = [g for s, g in GAGS if t >= s]
    if not gi: return
    content, tab = gi[-1](t)
    fr, _ = box_frame(content, tab)
    x = e_back(prog(t, 4.85, 5.35)) if t < 5.4 else 1
    cx = BOX_C[0] + (1 - x) * 1100
    put(cv, fr, cx, BOX_C[1], 1, 1.2 + wob(t, 60, 0.2))
    tb = label(tab, 26, YEL, INK)                      # sticky-note tab names the gag
    put(cv, tb, cx - BW / 2 + tb.width / 2 + 10, BOX_C[1] - BH / 2 - 34, 1, 1.2, 1, True)

# ---------- full-screen scenes ----------
RALLY_C = card("real/modi_goa2014.jpg", 1500, 1000, 18)
def tv_power_on(t, cv):
    """CRT switch-on (0-0.30 s): black -> bright dot -> horizontal line -> line opens vertically into the picture"""
    if t >= 0.30: return cv
    out = Image.new("RGBA", (W, H), (8, 8, 10, 255)); d = ImageDraw.Draw(out)
    if t < 0.05:
        r = 6 + 300 * t; d.ellipse((W / 2 - r, H / 2 - 3, W / 2 + r, H / 2 + 3), fill=(255, 255, 255))
    elif t < 0.12:
        w = W * e_out((t - 0.05) / 0.07); d.rectangle((W / 2 - w / 2, H / 2 - 4, W / 2 + w / 2, H / 2 + 4), fill=(255, 255, 255))
    else:
        h = H * e_out((t - 0.12) / 0.18); band = cv.crop((0, int(H / 2 - h / 2), W, int(H / 2 + h / 2)))
        out.alpha_composite(band, (0, int(H / 2 - h / 2)))
        fl = Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - (t - 0.12) / 0.18)))); out.alpha_composite(fl)
    return out

def s_tv(t):
    return tv_power_on(t, _s_tv(t))

def _s_tv(t):
    cv = BG_CREAM.copy()
    if t >= 1.42:                                      # the colour 2014 photo drops into the TV
        k = e_back(prog(q12(t), 1.42, 1.72))
        put(cv, RALLY_C, 960, 540 - 300 * (1 - k), 1.22 * (1 + 0.15 * (1 - k)), -1.5 + 8 * (1 - k) + wob(t, 2, 0.3))
        put(cv, credit("Lok Sabha campaign rally, Goa, Jan 2014. Photo: joegoauk73, CC BY-SA 2.0"), 1450, 1050, 1, 0, 1, False)
    if t >= 0.40:                                      # "2014" alone, then it becomes a sticker in the corner
        k = e_io(prog(t, 1.42, 1.75)); s0 = pop(t, 0.40, 0.22)
        put(cv, text("2014", "anton", 420, RED), 960 + 470 * k, 520 - 330 * k, s0 * (1 - 0.55 * k), 4 * k + wob(t, 3, 0.8))
    if t >= 1.6:
        x = e_out(prog(q12(t), 1.6, 2.75)); n = 20000000 + x * 2946182
        put(cv, label(indian(n), 96, INK), 760, 900, pop(t, 1.6, 0.2), -2)
    if t >= 3.0: put(cv, label("INDIANS", 64, RED), 1240, 905, pop(t, 3.0, 0.18), 3)
    return cv

def s_queue_to_desk(t):
    x = e_io(prog(t, 4.80, 5.30)); cv = BG_KRAFT.copy()
    if x > 0: draw_box(cv, t)
    pan = e_io(prog(t, 3.5, 4.9))
    full_c, full_s, full_r = (960 + 210 - 420 * pan, 545), 1.2, 1.0
    s1 = scale_for(QCARD)
    c = (full_c[0] * (1 - x) + LEFT_C[0] * x, full_c[1] * (1 - x) + LEFT_C[1] * x)
    put(cv, QCARD, c[0], c[1], full_s * (1 - x) + s1 * x, full_r * (1 - x) + PILE[0][4] * x, 1, x > 0)
    put(cv, label("WALKED INTO POLLING BOOTHS", 40), 700 * (1 - x) + LEFT_C[0] * x, 960 * (1 - x) + 860 * x, pop(t, 4.40, 0.2), -1.5)
    if x < 0.5: put(cv, credit("Voters queue, India (2009). Photo: Al Jazeera English, CC BY-SA 2.0"), 1480, 1050, 1, 0, 1, False)
    return cv

def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t)
    if 14.20 <= t < 15.84:                             # the "0" stamp slaps across the desk
        put(cv, text("0", "anton", 380, RED), 1060, 470, pop(t, 14.20, 0.16), -8 + wob(t, 17, 1))
        put(cv, label("MPs", 64), 1150, 690, pop(t, 14.74, 0.16), -6)
    return cv

DUST = [np.random.default_rng(90 + k).random(3) for k in range(14)]
def s_zero(t):
    cv = BG_CREAM.copy(); ov = Image.new("RGBA", cv.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    o.polygon([(760, -10), (1160, -10), (1700, 900), (220, 900)], fill=(255, 236, 150, 110))
    o.ellipse((220, 850, 1700, 950), fill=(255, 236, 150, 140)); cv.alpha_composite(ov)
    d = ImageDraw.Draw(cv); d.line((0, 900, W, 900), fill=INK, width=5)
    fall = e_back(prog(t, 18.40, 18.62), 2.6)
    el = elephant(1.15, look=(0.1, -0.9) if t < 18.9 else (math.cos(q12(t) * 7) * 0.8, math.sin(q12(t) * 7) * 0.8), wide=True)
    ex, ey = 760, 900 - el.height / 2 + 30 - 260 * (1 - fall)
    put(cv, el, ex, ey, 1, -7 * fall + wob(t, 21, 0.6), 1, False)
    if t >= 18.45:                                     # thud: dust puffs
        k = prog(q12(t), 18.45, 19.1); ov = Image.new("RGBA", cv.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        for j, r in enumerate(DUST):
            px = ex + (r[0] - 0.5) * 760 * (0.5 + k); py = 890 - r[1] * 80 * k; rr = 18 + 50 * k * r[2]
            o.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(214, 204, 184, int(220 * (1 - k))), outline=INK + (int(150 * (1 - k)),), width=3)
        cv.alpha_composite(ov); d = ImageDraw.Draw(cv)
    if t >= 18.8:                                      # dizzy stars
        hx, hy = ex + 120, ey - el.height / 2 - 10
        for j in range(4):
            a = q12(t) * 5 + j * math.pi / 2; star(d, hx + 150 * math.cos(a), hy + 36 * math.sin(a), 22)
    put(cv, text("0.", "anton", 330, RED), 1500, 420, pop(t, 18.40, 0.16), -6 + wob(t, 23, 1))
    if t >= 18.55:
        put(cv, label("0 SEATS", 54, INK), ex - 60, ey + 30, pop(t, 18.55, 0.14), 10)
    if t >= 19.25:
        s = "(the elephant would like a word.)"; n = int(len(s) * prog(t, 19.25, 20.2))
        if n: put(cv, text(s[:n], "type", 52, INK), 960, 1000, 1, 0, 1, False)
    sh = (1 - prog(t, 18.40, 18.75)) * 18                 # screen shake on the thud
    if sh > 0.5:
        m = np.float32([[1.02, 0, -19 + wob(t, 70, sh)], [0, 1.02, -11 + wob(t, 71, sh)]])
        cv = Image.fromarray(cv2.warpAffine(np.asarray(cv), m, (W, H), borderMode=cv2.BORDER_REFLECT))
    return cv

SCENES = [(0, s_tv), (3.55, s_queue_to_desk), (5.30, s_desk), (18.40, s_zero)]
def frame(t):
    cv = [f for s, f in SCENES if t >= s][-1](t).copy(); cv.alpha_composite(GRAIN); return cv.convert("RGB")

# ---------- BREATHING SPACE (owner rule): stretch chosen VO silences so a statement can land ----------
# --breaths "7.09:8.03:0.8,10.86:12.25:0.3,15.23:15.84:0.7"  = silence start : silence end : extra seconds.
# Output time inside a stretched silence maps linearly back onto the original silence (visuals ease along
# in slow motion, never freeze); stop-motion jitter keeps running on real output time.
BREATHS = [tuple(float(v) for v in b.split(":")) for b in arg("breaths", "").split(",") if b]
def warp(t_out):                                      # output time -> original (voice) time
    off = 0.0
    for a, b, x in BREATHS:
        if t_out < a + off: return t_out - off
        if t_out < b + off + x: return a + (t_out - a - off) * (b - a) / (b - a + x)
        off += x
    return t_out - off
def unwarp(t_in):                                     # original time -> output time (for SFX cues)
    off = 0.0
    for a, b, x in BREATHS:
        if t_in < a: return t_in + off
        if t_in < b: return a + off + (t_in - a) * (b - a + x) / (b - a)
        off += x
    return t_in + off
T_REAL = [0.0]
_wob = wob
def wob(t, seed, amp=0.7): return _wob(T_REAL[0], seed, amp)
def frame_out(t_out):
    T_REAL[0] = t_out; return frame(warp(t_out))

if __name__ == "__main__":
    if arg("still"):
        frame_out(float(arg("still"))).save(arg("still-out", "still.png")); sys.exit()
    if arg("to") is None: T1 = T1 + sum(x for _, _, x in BREATHS)   # --to is an OUTPUT time
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for n in range(int(T0 * FPS), int(T1 * FPS)):
        ff.stdin.write(frame_out(n / FPS).tobytes())
        if n % 60 == 0: print("t", n / FPS, flush=True)
    ff.stdin.close(); ff.wait(); print("content ->", OUT)

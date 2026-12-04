#!/usr/bin/env python3
"""Part 6a CONTENT animatic: CHAPTER 7 · THE THOUGHT (VO "Voice_over_part_6a", 32.61 s, voice 0.00-31.60: no trim).
Script: PART 6 · THE THOUGHT (EXECUTIVE). Owner: "do the same for this segment ... break the patterns ... the title".
  0     starts on Part 5's last frame (desk, the 850 hemicycle). An IDEA (a light bulb) pops out of parliament,
        a STOP sign appears on "stop", the bulb hops over it.
  3.34  BREAK  THOUGHT BUBBLE: a cloud bubble swells from the bulb to full screen: CHAPTER 7 · THE THOUGHT,
               "It's just a thought."
  6.40  BREAK  POP-UP STORYBOOK (cardboard Switzerland): mountains, the real Federal Palace photo, 7 cardboard chairs,
               a CUCKOO CLOCK 1959 -> today, chairs shared 2 / 2 / 2 / 1, 2023 vote bars, a crown that nobody gets,
               a spirit level: STABLE. The book claps shut.
  23.5  BASE   the desk: Baig's 3 Jan 1949 speech (Switzerland "a conspicuous example": real capture), then his
               amendment (30 Dec 1948: fifteen ministers elected by PR, single transferable vote: real capture);
               a cabinet table of 15 seats filled by PR. Last frame = that table.
  python3 p6a_content.py --assets <dir> --clip <p5 clip jpgs> --out content_6a.mp4 [--from 0 --to 32.61] [--still a,b]
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import p5_content as P5
from p5_content import (P4, P3, P2A, P2B, arg, W, H, FPS, INK, RED, text, label, credit, bordered, q12, clamp, prog, e_out,
                        e_io, e_back, wob, put, pop, YEL, fit, BW, BH, BOX_C, blank, BG_KRAFT, GRAIN, LEFT_C, GREY, GOLD,
                        WHITE, PARTY, star)
A = arg("assets"); OUT = arg("out", "content_6a.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 32.61))
P5_END = 93.0
Photo = P2A.Photo

# ---------- 0 - 3.34 : the IDEA leaves parliament ----------
def bulb(s=1.0, glow=1.0, legs=0.0):
    im = Image.new("RGBA", (220, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if glow > 0:
        for r in (100, 84, 70): d.ellipse((110 - r, 100 - r, 110 + r, 100 + r), fill=(255, 236, 140, int(50 * glow)))
    d.ellipse((50, 40, 170, 160), fill=(255, 226, 90), outline=INK, width=6)
    d.rectangle((82, 150, 138, 200), fill=(180, 180, 186), outline=INK, width=5)
    for y in (166, 182): d.line((82, y, 138, y), fill=INK, width=3)
    d.line((96, 120, 104, 90, 116, 120, 124, 90), fill=(200, 140, 20), width=4)
    if legs:                                               # little running legs
        a = math.sin(legs * 9) * 18
        d.line((98, 200, 98 - a, 250), fill=INK, width=7); d.line((122, 200, 122 + a, 250), fill=INK, width=7)
    for x in (88, 132): d.ellipse((x - 8, 84, x + 8, 100), fill=WHITE, outline=INK, width=2); d.ellipse((x - 3, 89, x + 3, 95), fill=INK)
    return im if s == 1 else im.resize((int(220 * s), int(300 * s)), Image.LANCZOS)
def g_idea(t):
    c = P5.g_850(P5_END).copy(); d = ImageDraw.Draw(c)
    if t < 0.56: return c
    put(c, label("PARLIAMENT", 26, INK, WHITE), 120, 610, pop(t, 0.56, 0.2), -3)
    if t >= 2.86:                                          # the STOP sign, on "stop"
        sg = Image.new("RGBA", (150, 260), (0, 0, 0, 0)); g = ImageDraw.Draw(sg); g.rectangle((70, 120, 80, 260), fill=(120, 120, 120))
        pts = [(75 + 70 * math.cos(math.radians(22.5 + k * 45)), 70 + 70 * math.sin(math.radians(22.5 + k * 45))) for k in range(8)]
        g.polygon(pts, fill=RED, outline=WHITE); sg.alpha_composite(text("STOP", "anton", 40, WHITE, 0), (36, 46))
        put(c, sg, 600, 470, pop(t, 2.86, 0.2), 0, 1, True)
    # the bulb: rises out of the seats (1.66 "idea"), runs right, hops the sign
    k = e_back(prog(q12(t), 1.66, 1.95)); x = 390; y = 420 - 200 * k
    if t >= 2.0:
        u = prog(t, 2.0, 3.34); x = 390 + 310 * u; y = 220 - (160 * math.sin(math.pi * prog(t, 2.95, 3.3)) if t >= 2.95 else 0)
    if t >= 1.66: put(c, bulb(0.8, 1.0, t if t >= 2.0 else 0), x, y, k if t < 2.0 else 1, wob(t, 2, 2), 1, False)
    return c

# ---------- 3.34 - 6.4 : BREAK, the THOUGHT BUBBLE (title) ----------
DREAM = Image.new("RGBA", (W, H)); _a = np.zeros((H, W, 4), np.uint8); _yy, _xx = np.mgrid[0:H, 0:W]
_a[..., 0] = (236 + 14 * np.sin(_xx / 300)).astype(np.uint8); _a[..., 1] = (222 + 18 * np.sin(_yy / 260)).astype(np.uint8)
_a[..., 2] = 250; _a[..., 3] = 255; DREAM = Image.fromarray(_a, "RGBA")
def cloud_mask(cx, cy, r):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.ellipse((cx - r, cy - r * 0.8, cx + r, cy + r * 0.8), fill=255)
    for k in range(12):
        a = k * math.pi / 6; px, py = cx + r * math.cos(a), cy + r * 0.8 * math.sin(a); rr = r * 0.32
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=255)
    return m
def dream(t):
    cv = DREAM.copy(); d = ImageDraw.Draw(cv)
    for i in range(14):                                    # floating sparkles
        x = (i * 263 + 80) % W; y = (i * 157 + 60 - (t - 3.3) * 40 * (1 + i % 3)) % H
        star(d, x, y, 10 + (i % 3) * 5, (255, 240, 170))
    put(cv, label("CHAPTER 7", 54, (120, 90, 200), WHITE), W / 2, 300, pop(t, 3.50, 0.22), -2)
    put(cv, text("THE THOUGHT", "marker", 210, INK), W / 2, 540, 0.3 + 0.7 * e_back(prog(q12(t), 3.62, 3.95), 1.5), wob(t, 4, 0.8), 1, False)
    if t >= 4.68: put(cv, text("... it's just a thought.", "type", 52, (90, 70, 140)), W / 2, 760, pop(t, 4.68, 0.25), 0, 1, False)
    put(cv, bulb(1.0, 1.0), W / 2 + 560, 300 + 14 * math.sin(t * 3), 1, wob(t, 9, 1.5), 1, False)
    return cv
def s_open(t):
    cv = s_desk(t)
    if t < 3.34: return cv
    k = e_io(prog(t, 3.34, 3.90)); x0, y0 = BOX_C[0] - 390 + 700, BOX_C[1] - 320 + 220   # from the bulb
    cx, cy = x0 + (W / 2 - x0) * k, y0 + (H / 2 - y0) * k; r = 40 + 1500 * k
    for i, (px, py, pr) in enumerate(((x0 - 60, y0 + 90, 14), (x0 - 110, y0 + 150, 9))):   # the little trail bubbles
        if k < 0.6: ImageDraw.Draw(cv).ellipse((px - pr, py - pr, px + pr, py + pr), fill=WHITE, outline=INK, width=3)
    cv.paste(dream(t), (0, 0), cloud_mask(cx, cy, r))
    return cv

# ---------- 6.4 - 23.5 : BREAK, the POP-UP STORYBOOK (cardboard Switzerland) ----------
TABLE = Image.new("RGBA", (W, H), (70, 44, 30, 255))
_d = ImageDraw.Draw(TABLE)
for _k in range(0, H, 60): _d.line((0, _k, W, _k + 20), fill=(80, 52, 34), width=3)
BOOK = TABLE.copy(); _d = ImageDraw.Draw(BOOK)
_d.rounded_rectangle((60, 60, W - 60, H - 40), 30, fill=(120, 30, 40))                       # cover edge
_d.rectangle((90, 80, W / 2 - 4, H - 70), fill=(250, 244, 228)); _d.rectangle((W / 2 + 4, 80, W - 90, H - 70), fill=(250, 244, 228))
for _x in range(int(W / 2) - 60, int(W / 2) + 60, 6):
    _s = 1 - abs(_x - W / 2) / 60; _d.line((_x, 80, _x, H - 70), fill=(int(250 - 70 * _s), int(244 - 70 * _s), int(228 - 70 * _s)))
_d.line((W / 2, 80, W / 2, H - 70), fill=(150, 130, 110), width=4)
def popup(cv, im, cx, base_y, at, t, seed=0):             # a cardboard flat stands up from the page (pivot at its base)
    k = e_back(prog(q12(t), at, at + 0.3), 1.6) if t >= at else 0
    if k <= 0.02: return
    h = max(2, int(im.height * min(k, 1.15))); f = im.resize((im.width, h), Image.BICUBIC)
    sh = Image.new("RGBA", (im.width, 26), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((10, 0, im.width - 10, 26), fill=(0, 0, 0, 60))
    cv.alpha_composite(sh, (int(cx - im.width / 2), int(base_y - 12)))
    put(cv, f, cx, base_y - h / 2, 1, wob(t, seed, 0.3), 1, False)
def cardboard(w, h, col, outline=INK):
    im = Image.new("RGBA", (w, h), col + (255,)); ImageDraw.Draw(im).rectangle((0, 0, w - 1, h - 1), outline=outline, width=5); return im
MOUNT = None
def mountains():
    im = Image.new("RGBA", (1700, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for x, h, c in ((150, 300, (150, 160, 180)), (520, 350, (130, 142, 166)), (900, 280, (150, 160, 180)), (1250, 340, (126, 138, 160)), (1580, 290, (150, 160, 180))):
        d.polygon([(x - 260, 360), (x, 360 - h), (x + 260, 360)], fill=c, outline=INK)
        d.polygon([(x - 70, 360 - h + 80), (x, 360 - h), (x + 70, 360 - h + 80), (x + 30, 360 - h + 60), (x, 360 - h + 90), (x - 30, 360 - h + 62)], fill=WHITE, outline=INK)
    return im
FLAG = Image.new("RGBA", (120, 120), (214, 40, 40, 255)); _g = ImageDraw.Draw(FLAG)
_g.rectangle((48, 22, 72, 98), fill=WHITE); _g.rectangle((22, 48, 98, 72), fill=WHITE); _g.rectangle((0, 0, 119, 119), outline=INK, width=4)
SWISS = [("SVP", 2, 27.9), ("SP", 2, 18.3), ("FDP", 2, 14.3), ("CENTRE", 1, 14.1)]
SEATCOL = [PARTY[0], PARTY[0], PARTY[1], PARTY[1], PARTY[2], PARTY[2], PARTY[3]]
def chair(col):
    im = Image.new("RGBA", (90, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((14, 0, 76, 70), fill=col, outline=INK, width=4); d.rectangle((6, 64, 84, 84), fill=col, outline=INK, width=4)
    d.line((14, 84, 14, 128), fill=INK, width=6); d.line((76, 84, 76, 128), fill=INK, width=6); return im
CHAIR_X = [W / 2 - 330 + i * 110 for i in range(7)]
def cuckoo(cv, t, cx, by):
    k = e_back(prog(q12(t), 10.16, 10.46), 1.6)
    if k <= 0: return
    im = Image.new("RGBA", (300, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(10, 120), (150, 10), (290, 120)], fill=(110, 66, 34), outline=INK); d.rectangle((40, 110, 260, 330), fill=(150, 96, 52), outline=INK, width=5)
    d.ellipse((80, 170, 220, 310), fill=(250, 244, 228), outline=INK, width=5)
    yr = 1959 + int((2025 - 1959) * e_io(prog(q12(t), 10.4, 11.4)))
    im.alpha_composite(text(str(yr) if yr < 2025 else "TODAY", "anton", 40, INK, 0), (150 - (46 if yr < 2025 else 54), 214))
    door = t >= 10.5 and int((t - 10.5) * 4) % 2 == 0 and t < 11.8
    d.rectangle((120, 120, 180, 168), fill=(60, 36, 20) if not door else (250, 230, 140), outline=INK, width=3)
    if door:
        d.ellipse((126, 96, 176, 140), fill=(240, 200, 60), outline=INK, width=3); d.polygon([(176, 114), (200, 120), (176, 126)], fill=(230, 120, 30), outline=INK)
    for x in (120, 180): d.line((x, 330, x, 400), fill=INK, width=4); d.polygon([(x - 18, 400), (x, 370), (x + 18, 400)], fill=(200, 160, 40), outline=INK)
    popup(cv, im, cx, by, 10.16, t, 7)
def s_book(t):
    global MOUNT
    if MOUNT is None: MOUNT = mountains()
    cv = BOOK.copy()
    popup(cv, MOUNT, W / 2, 560, 6.76, t, 1)
    popup(cv, FLAG, 230, 300, 6.96, t, 2)
    if t >= 6.76: put(cv, label("SWITZERLAND", 40, WHITE, INK), 290, 150, pop(t, 6.76, 0.2), -3)
    ph = Photo("ch_bundeshaus", 0.10, (0.0, -0.02), 620, 400).window(t, 7.06)
    popup(cv, ph, W / 2 + 40, 640, 7.06, t, 3)
    if t >= 7.36: put(cv, credit("Photo: Flooffy, CC BY 2.0 (Flickr) · the Federal Palace, Bern"), W / 2 + 40, 655, 1, 0, 1, False)
    for i, x in enumerate(CHAIR_X):                        # the seven chairs (7.9 "seven")
        col = SEATCOL[i] if t >= 12.86 + i * 0.12 else (196, 186, 160)
        popup(cv, chair(col), x, 880, 7.9 + i * 0.08, t, 10 + i)
    if t >= 8.44: put(cv, label("THE FEDERAL COUNCIL · 7 MEMBERS", 34, YEL, INK), W / 2, 950, pop(t, 8.44, 0.2), 0)
    cuckoo(cv, t, 300, 900)
    if t >= 10.76: put(cv, label("THE 'MAGIC FORMULA' · SINCE 1959", 26, INK, WHITE), 300, 960, pop(t, 10.76, 0.2), -2)
    if t >= 13.86:                                         # party tags under the chairs
        xs = [(CHAIR_X[0] + CHAIR_X[1]) / 2, (CHAIR_X[2] + CHAIR_X[3]) / 2, (CHAIR_X[4] + CHAIR_X[5]) / 2, CHAIR_X[6]]
        for j, (nm, n, v) in enumerate(SWISS): put(cv, label(nm, 22, PARTY[j], WHITE), xs[j], 735 + (j % 2) * 0, pop(t, 13.86 + j * 0.1, 0.18), 0)
    if t >= 14.6:                                          # vote bars (right page)
        d = ImageDraw.Draw(cv); put(cv, text("2023 VOTE (National Council)", "i9", 26, INK), 1560, 720, 1, 0, 1, False)
        for j, (nm, n, v) in enumerate(SWISS):
            L = 300 * v / 30 * e_out(prog(q12(t), 14.6 + j * 0.1, 15.3 + j * 0.1)); y = 760 + j * 52
            d.rectangle((1420, y, 1420 + L, y + 38), fill=PARTY[j], outline=INK, width=3)
            if L > 20: cv.alpha_composite(text(f"{v:g}%", "i9", 24, INK, 0), (int(1430 + L), y + 6))
        if t >= 15.44: put(cv, label("SEATS ~ VOTES, ROUGHLY", 30, INK, YEL), 1560, 990, pop(t, 15.44, 0.2), 3)
    if t >= 17.3:                                          # a crown that nobody gets
        k = e_out(prog(q12(t), 17.3, 17.7)); x = W / 2 + 220 * math.sin((t - 17.3) * 3) * (1 - prog(t, 18.4, 18.6))
        cr = Image.new("RGBA", (170, 120), (0, 0, 0, 0)); g = ImageDraw.Draw(cr)
        g.polygon([(10, 110), (10, 30), (50, 70), (85, 10), (120, 70), (160, 30), (160, 110)], fill=GOLD, outline=INK)
        put(cv, cr, x, -100 + 860 * k, 1, wob(t, 5, 3), 1, True)
        if t >= 18.42:
            s = Image.new("RGBA", (680, 120), (0, 0, 0, 0)); g = ImageDraw.Draw(s); g.rounded_rectangle((5, 5, 675, 115), 16, outline=RED, width=9)
            s.alpha_composite(text("NO PARTY RULES ALONE", "anton", 66, RED, 0), (40, 14))
            put(cv, s, W / 2, 470, 1.5 - 0.5 * e_out(prog(q12(t), 18.42, 18.58)), -6, 0.95, False)
    if t >= 20.02:                                         # the spirit level: STABLE
        lv = Image.new("RGBA", (520, 110), (0, 0, 0, 0)); g = ImageDraw.Draw(lv)
        g.rounded_rectangle((0, 20, 519, 100), 18, fill=(240, 196, 40), outline=INK, width=5); g.rounded_rectangle((180, 36, 340, 84), 20, fill=(190, 240, 150), outline=INK, width=4)
        bx = 260 + 90 * math.cos((t - 20.02) * 6) * math.exp(-(t - 20.02) * 1.6)
        g.ellipse((bx - 20, 44, bx + 20, 76), fill=WHITE, outline=INK, width=2); g.line((240, 36, 240, 84), fill=INK, width=3); g.line((280, 36, 280, 84), fill=INK, width=3)
        put(cv, lv, 1560, 250, pop(t, 20.02, 0.2), 0, 1, True)
        if t >= 21.26: put(cv, label("ONE OF THE MOST STABLE COUNTRIES ON EARTH", 26, (60, 150, 80), WHITE), 1500, 360, pop(t, 21.26, 0.2), -1)
    return cv
def s_book_in(t):                                          # 6.4 - 6.76 : the bubble pops, the book flips open
    k = e_io(prog(t, 6.40, 6.76)); bk = s_book(t)
    if k >= 1: return bk
    w = max(2, int(W * k)); half = bk.resize((w, H), Image.BICUBIC); cv = TABLE.copy(); cv.alpha_composite(half, ((W - w) // 2, 0))
    if t < 6.58: cv = Image.blend(dream(t), cv, prog(t, 6.40, 6.58))
    return cv
def s_book_out(t):                                         # 23.2 - 23.6 : the book claps shut, back to the desk
    k = e_io(prog(t, 23.20, 23.60)); cv = s_desk(t)
    if k < 1:
        w = max(2, int(W * (1 - k))); bk = s_book(23.2).resize((w, H), Image.BICUBIC); top = TABLE.copy(); top.alpha_composite(bk, ((W - w) // 2, 0))
        cv = Image.blend(top, cv, k ** 2)
    return cv

# ---------- 23.5 - end : BASE, the desk: Baig ----------
def g_baig(t):
    c = Image.new("RGBA", (BW, BH), (24, 22, 20, 255))
    ph = P3.CA.copy(); ph = ph.resize((740, int(740 * ph.height / ph.width)), Image.LANCZOS).convert("L").convert("RGBA")
    c.alpha_composite(ph, (20, 70))
    put(c, label("THE CONSTITUENT ASSEMBLY", 26, INK, WHITE), 390, 40, 1, -1)
    if t >= 25.18: put(c, label("MAHBOOB ALI BAIG", 40, YEL, INK), 390, 470, pop(t, 25.18, 0.2), -2)
    if t >= 26.0:  put(c, text("member from Madras · proposed:", "type", 28, (236, 228, 210)), 390, 535, 1, 0, 1, False)
    if t >= 26.58: put(c, text("LIKE SWITZERLAND", "anton", 52, WHITE), 390, 590, pop(t, 26.58, 0.2), 0, 1, False)
    put(c, credit("Photo: Wikimedia Commons, public domain (India)"), 600, 630, 1, 0, 1, False)
    return c
TABLE15 = [(390 + 260 * math.cos(math.radians(-90 + i * 24)), 330 + 170 * math.sin(math.radians(-90 + i * 24))) for i in range(15)]
CAB = [0] * 6 + [1] * 4 + [2] * 3 + [3] * 2                # an example split by PR (generic parties A-D)
def g_cabinet(t):
    c = blank(); d = ImageDraw.Draw(c)
    put(c, label("BAIG'S AMENDMENT: A CABINET BY PR", 28, INK, WHITE), 390, 46, 1, -1)
    d.ellipse((190, 230, 590, 430), fill=(150, 100, 60), outline=INK, width=6)
    order = sorted(range(15), key=lambda i: TABLE15[i][0])
    for k, i in enumerate(order):
        x, y = TABLE15[i]; on = t >= 30.38 + k * 0.06; col = PARTY[CAB[k]] if on else (210, 206, 198)
        put(c, P3.person(col, 90, "down", i, t), x, y, pop(t, 28.7 + k * 0.03, 0.2) * 1.25, 0, 1, False)
    if t >= 29.16: put(c, text("15 ministers, elected by both Houses", "type", 26, INK), 390, 500, 1, 0, 1, False)
    if t >= 30.38: put(c, label("BY PROPORTIONAL REPRESENTATION", 28, GOLD, INK), 390, 550, pop(t, 30.38, 0.2), -1)
    if t >= 31.0:  put(c, text("(single transferable vote) · 30 DEC 1948", "i7", 20, (90, 86, 80)), 390, 600, 1, 0, 1, False)
    return c
GAGS = [(-1.0, g_idea, "THE NEW BILL"), (23.40, g_baig, "1948-49"), (28.62, g_cabinet, "A CABINET BY PR")]
def draw_box(cv, t):
    P2A.GAGS, saved = GAGS, P2A.GAGS
    try: P2A.draw_box(cv, t)
    finally: P2A.GAGS = saved
P6S = P2B.warped("P6S", "constitutionofindia.net", [(23.86, 0), (27.06, 3.10), (28.4, 4.87)])
P6B = P2B.warped("P6B", "constitutionofindia.net", [(28.62, 0), (30.38, 3.17), (32.0, 4.93)])
FROZEN = []
P5.draw_pile(Image.new("RGBA", (W, H)), P5_END)            # builds P5's clip card
for _at, _cd, _lb, _cr, _rot in P5.PILE[-3:]:
    FROZEN.append(_cd[0].window(P5_END, _cd[1]) if isinstance(_cd, tuple) else _cd)
PILE = [(-3.0, FROZEN[0], "", "", P5.PILE[-3][4]), (-2.0, FROZEN[1], "", "", P5.PILE[-2][4]),
        (-1.0, FROZEN[2], P5.PILE[-1][2], P5.PILE[-1][3], P5.PILE[-1][4]),
        (23.50, (Photo("ch_bundeshaus3", 0.12, (0.0, 0.02)), 23.50), "THE FEDERAL PALACE, BERN: SEAT OF THE FEDERAL COUNCIL", "Photo: jan.remund, CC BY 2.0 (Flickr)", 1.6),
        (23.86, (P6S, 23.86), "BAIG, 3 JAN 1949: \"SWITZERLAND A CONSPICUOUS EXAMPLE\"", "Constituent Assembly Debates (he quotes: \"its first duty is to elect an Executive\")", -1.4),
        (28.62, (P6B, 28.62), "BAIG'S AMENDMENT TO ARTICLE 61, 30 DEC 1948", "\"fifteen ministers elected ... by proportional representation\"", 1.5)]
def draw_pile(cv, t):
    P2A.PILE, saved = PILE, P2A.PILE
    try: P2A.draw_pile(cv, t)
    finally: P2A.PILE = saved
def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t); return cv

SCENES = [(0, s_open), (6.40, s_book_in), (6.76, s_book), (23.20, s_book_out), (23.60, s_desk)]
def frame(t):
    sc = [f for s, f in SCENES if t >= s][-1]
    cv = sc(t).copy(); cv.alpha_composite(GRAIN); return cv.convert("RGB")

if __name__ == "__main__":
    if arg("still"):
        for s in arg("still").split(","):
            frame(float(s)).save(arg("still-out", "still_{}.png").format(s))
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    for n in range(int(round(T0 * FPS)), int(round(T1 * FPS))):
        ff.stdin.write(frame(n / FPS).tobytes())
        if n % 150 == 0: print("t", n / FPS, flush=True)
    ff.stdin.close(); ff.wait(); print("content ->", OUT)

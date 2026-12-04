#!/usr/bin/env python3
"""Part 5 CONTENT animatic: CHAPTER 6 · WOULD IT WORK HERE? (VO "Voice_over_part_5", 68.93 s, voice 0.00-68.02: no trim)
+ the REAL Lok Sabha division clip (Sansad TV, 1 Dec 2026, cropped: no channel logo / LIVE bug / tickers) + a closing graphic.
Owner (2026-12-04): "follow the same rules, break them and get back; music is good, can break that pattern as well;
use more real pictures; hint at the bill that has increased the seats but kept first past the post; cut the clip I send,
remove the logos; the title as in the script."
  0     starts on Part 4's last frame (desk + Nepal hemicycle) -> a CASE FILE slams in: CHAPTER 6 · WOULD IT WORK HERE?
  2.22  BREAK  COURTROOM: "be fair to the people who said no" -> EXHIBIT A, the real Constituent Assembly photo, gavel on "no"
  5.60  BREAK  WEATHER REPORT on a real map: storms over Israel + Italy, sun over Germany, the Netherlands, the Nordics,
               real parliament photos as "parliament cams"
  22.38 BASE   the desk: Germany's 5% line, literacy 1951 -> 2011, 3 in 4, the EVM, Nepal's two ballots,
  40.18        a VHS REWIND to "the fix", the Law Commission 1999 (real PDF capture): 543 + ~136 PR seats, the calendar
               1999 -> 2026 with cobwebs, "Nothing happened." (colour drains, a tumbleweed, silence), BREAKING teaser
  68.60 BREAK  REAL FOOTAGE: the Speaker announces the division (Ayes 363 / Noes 166 / majority in favour), our subtitles,
               a division board, credit "Video: Sansad TV"
  84.20 BASE   back to the desk: 543 -> up to 850 seats, SAME SYSTEM: FIRST PAST THE POST. Last frame = that hemicycle.
  python3 p5_content.py --assets <dir> --clip <dir of clip jpgs> --out content_5.mp4 [--from 0 --to 93] [--still a,b]
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import p4_content as P4
from p4_content import (P3, P2A, P2B, arg, W, H, FPS, INK, RED, text, label, credit, bordered, q12, clamp, prog, e_out, e_io,
                        e_back, wob, put, pop, YEL, fit, BW, BH, BOX_C, blank, BG_KRAFT, GRAIN, LEFT_C, GREY, GOLD, WHITE,
                        person, GREEN, PARTY, BLUE, world_img, star)
A = arg("assets"); CLIP = arg("clip"); OUT = arg("out", "content_5.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 93.0))
P4_END = 2563 / 30                                         # Part 4's last frame
END = 93.0
CL0, CL1 = 68.60, 84.20                                    # the real clip (15.6 s, 3 jump-cut pieces)
CREAM = (250, 246, 236)
Photo = P2A.Photo

# ---------- 0 - 2.22 : the CASE FILE title ----------
DESK0 = None
def folder(t):
    f = Image.new("RGBA", (W, H + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(f)
    d.rounded_rectangle((40, 0, 560, 120), 22, fill=(206, 170, 108), outline=INK, width=5)
    d.rectangle((0, 70, W, H + 60), fill=(214, 180, 120), outline=INK, width=6)
    for k in range(9): d.line((0, 140 + k * 110, W, 150 + k * 110), fill=(204, 168, 108), width=3)   # paper fibres
    f.alpha_composite(label("CHAPTER 6", 50, INK, (240, 220, 160)), (80, 22))
    put(f, text("CASE FILE No. 6", "type", 44, INK), 1560, 150, 1, 0, 1, False)
    put(f, text("re: proportional representation, India", "type", 34, (80, 60, 40)), 1460, 205, 1, 0, 1, False)
    put(f, text("WOULD IT", "anton", 230, INK), W / 2, 450, pop(t, 0.74, 0.22), -2, 1, False)
    put(f, text("WORK HERE?", "anton", 230, RED), W / 2, 700, pop(t, 1.10, 0.22), 2, 1, False)
    if t >= 1.34:                                          # the stamp on "here?"
        s = Image.new("RGBA", (520, 150), (0, 0, 0, 0)); g = ImageDraw.Draw(s)
        g.rounded_rectangle((6, 6, 514, 144), 18, outline=RED, width=10)
        s.alpha_composite(text("UNDER REVIEW", "i9", 66, RED, 0), (40, 34))
        put(f, s, 1520, 930, 1.6 - 0.6 * e_out(prog(q12(t), 1.34, 1.5)), -9, 0.85, False)
    return f
def s_title(t):
    global DESK0
    if DESK0 is None: DESK0 = P4.s_desk(P4_END)
    cv = DESK0.copy(); k = e_back(prog(q12(t), 0.10, 0.42), 1.2)
    cv.alpha_composite(folder(t), (0, int((H + 60) * (1 - k)))) if k > 0 else None
    return cv

# ---------- 2.22 - 5.6 : BREAK, the COURTROOM ----------
WOOD = Image.new("RGBA", (W, H), (96, 58, 32, 255))
_d = ImageDraw.Draw(WOOD)
for _k in range(0, W, 120):
    _d.rectangle((_k, 0, _k + 118, H), fill=(104 + (_k // 120 % 3) * 8, 64 + (_k // 120 % 3) * 5, 36))
    _d.line((_k, 0, _k, H), fill=(60, 34, 18), width=4)
_d.rectangle((0, 820, W, H), fill=(70, 40, 22)); _d.line((0, 820, W, 820), fill=(200, 160, 80), width=6)
CA = P3.CA
def gavel(ang):
    g = Image.new("RGBA", (700, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(g)   # pivot (hand) at the centre
    d.rounded_rectangle((350, 336, 640, 364), 12, fill=(150, 96, 50), outline=INK, width=4)
    d.rounded_rectangle((580, 250, 660, 450), 18, fill=(120, 70, 36), outline=INK, width=5)
    d.rectangle((580, 300, 660, 320), fill=(200, 160, 80)); d.rectangle((580, 380, 660, 400), fill=(200, 160, 80))
    return g.rotate(ang, Image.BICUBIC)
def s_court(t):
    cv = WOOD.copy(); d = ImageDraw.Draw(cv)
    k = e_io(prog(t, 2.22, 2.50))                          # the case file slides up and away
    ph = P3.kenburns(CA, t, 2.3, 4.0, 1.0, 1.1, (0.03, 0.0)).resize((960, 540), Image.LANCZOS)
    ph = bordered(ph.convert("L").convert("RGBA"), 14)
    put(cv, ph, 640, 450, pop(t, 2.40, 0.25), -1.5 + wob(t, 3, 0.2), 1, True)
    put(cv, label("EXHIBIT A", 40, YEL, INK), 300, 170, pop(t, 2.58, 0.2), -6)
    if t >= 3.10:
        put(cv, label("THE PEOPLE WHO SAID NO", 44, INK, WHITE), 640, 880, pop(t, 3.10, 0.2), -1)
        put(cv, text("the Constituent Assembly of India, 1949", "type", 34, (240, 220, 180)), 640, 950, 1, 0, 1, False)
    put(cv, credit("Photo: Wikimedia Commons, public domain (India)"), 640, 1040, 1, 0, 1, False)
    d.rounded_rectangle((1350, 700, 1750, 780), 14, fill=(80, 46, 24), outline=INK, width=5)   # sounding block
    hit = prog(q12(t), 3.94, 4.18); ang = 35 - 40 * e_io(hit) if t < 4.18 else -5 + 5 * e_out(prog(t, 4.18, 4.5))
    put(cv, gavel(ang), 1300, 520, 1, 0, 1, True)
    if 4.18 <= t < 4.9:                                    # impact lines
        r = 60 + 300 * prog(t, 4.18, 4.6)
        for a in range(200, 341, 35):
            x, y = 1550 + r * math.cos(math.radians(a)), 690 + r * math.sin(math.radians(a))
            d.line((1550 + (r - 50) * math.cos(math.radians(a)), 690 + (r - 50) * math.sin(math.radians(a)), x, y), fill=YEL, width=8)
    if t >= 4.18: put(cv, label("A FAIR HEARING", 54, RED, WHITE), 1550, 300, pop(t, 4.18, 0.2), 4)
    if k < 1: cv.alpha_composite(folder(1.9), (0, int(-(H + 60) * k)))
    return cv

# ---------- 5.6 - 22.38 : BREAK, the WEATHER REPORT (real map, real parliament photos) ----------
MX, MY, MW, MH = 1060, 100, 820, 900
LON0, LON1, LAT0, LAT1 = -12, 44, 26, 71
SEA, LAND = (34, 84, 150), (112, 150, 104)
WXMAP = None; WXPOLY = {}
STORM = {"ISR": 8.58, "ITA": 9.58}
SUN = {"DEU": 13.96, "NLD": 15.24, "NOR": 16.58, "SWE": 16.68, "DNK": 16.78, "FIN": 16.88}
def wx_init():
    global WXMAP
    im, pr = world_img(MW, MH, LON0, LON1, LAT0, LAT1, SEA, LAND, None, (70, 100, 70))
    WXMAP = im
    for code, ps in P4.WORLD:
        if code in STORM or code in SUN:
            qs = [[(x + MX, y + MY) for x, y in pr(p)] for p in ps]; qs = [q for q in qs if len(q) > 2]
            big = max(qs, key=len); WXPOLY[code] = (qs, (float(np.mean([p[0] for p in big])), float(np.mean([p[1] for p in big]))))
SKY = Image.new("RGBA", (W, H)); _a = np.zeros((H, W, 4), np.uint8)
_g = np.linspace(0, 1, H)[:, None]; _a[..., 0] = (14 + 20 * _g); _a[..., 1] = (34 + 40 * _g); _a[..., 2] = (80 + 60 * _g); _a[..., 3] = 255
SKY = Image.fromarray(_a, "RGBA")
TICK = ("DEMOCRACY WEATHER  ·  ISRAEL: 5 GENERAL ELECTIONS FROM APRIL 2019 TO NOVEMBER 2022  ·  ITALY: 68 GOVERNMENTS "
        "FROM 1946 TO 2022  ·  GERMANY, THE NETHERLANDS, THE NORDICS: STEADY  ·  ")
def cloud(d, x, y, s, t, flash=False, seed=0):
    for dx, dy, r in ((-40, 6, 36), (0, -14, 46), (44, 4, 38), (10, 20, 34)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=(70, 72, 86), outline=INK, width=3)
    ph = int(q12(t) * 12)
    for k in range(5):                                     # rain
        rx = x + (-50 + k * 24) * s; ry = y + (40 + ((ph * 9 + k * 13) % 40)) * s
        d.line((rx, ry, rx - 8 * s, ry + 22 * s), fill=(150, 190, 240), width=4)
    if flash and (ph + seed) % 3 == 0:
        d.polygon([(x + 4 * s, y + 10 * s), (x - 16 * s, y + 60 * s), (x + 2 * s, y + 56 * s), (x - 12 * s, y + 100 * s),
                   (x + 26 * s, y + 44 * s), (x + 8 * s, y + 48 * s), (x + 22 * s, y + 10 * s)], fill=(255, 230, 90), outline=INK)
def sun(d, x, y, s, t):
    a0 = q12(t) * 30
    for k in range(10):
        a = math.radians(a0 + k * 36)
        d.line((x + 46 * s * math.cos(a), y + 46 * s * math.sin(a), x + 72 * s * math.cos(a), y + 72 * s * math.sin(a)), fill=(255, 210, 60), width=int(9 * s))
    d.ellipse((x - 36 * s, y - 36 * s, x + 36 * s, y + 36 * s), fill=(255, 214, 70), outline=INK, width=4)
CAMS = [("it_montecitorio", 10.40, (1250, 885), "ROME · CAMERA DEI DEPUTATI", "Photo: Simone Ramella, CC BY 2.0"),
        ("de_reichstag", 14.20, (1700, 600), "BERLIN · BUNDESTAG", "Photo: Francisco Antunes, CC BY 2.0"),
        ("nl_binnenhof", 15.40, (1200, 470), "THE HAGUE · BINNENHOF", "Photo: Christopher A. Dominic, CC BY-SA 2.0"),
        ("no_storting", 16.70, (1220, 215), "OSLO · STORTING", "Photo: laszlo-photo, CC BY 2.0")]
CAMIM = {}
def cam_card(pid, cap, cr):
    if pid not in CAMIM:
        im = Image.open(f"{A}/photos/{pid}.jpg").convert("RGB"); im = P2A.fit(im, 330, 220) if hasattr(P2A, "fit") else fit(im, 330, 220)
        c = Image.new("RGBA", (im.width + 16, im.height + 70), (20, 24, 34, 255)); c.paste(im, (8, 8))
        g = ImageDraw.Draw(c); g.ellipse((16, 16, 34, 34), fill=RED)
        c.alpha_composite(text("PARLIAMENT CAM", "i9", 16, WHITE, 0), (40, 16))
        c.alpha_composite(text(cap, "i9", 18, WHITE, 0), (10, im.height + 14))
        c.alpha_composite(text(cr, "i7", 14, (190, 196, 210), 0), (10, im.height + 42))
        CAMIM[pid] = c
    return CAMIM[pid]
ENTRIES = [(8.58, "storm", "ISRAEL", "5 elections in under 4 years (2019-22)"),
           (9.58, "storm", "ITALY", "68 governments from 1946 to 2022"),
           (13.96, "sun", "GERMANY", "steady"), (15.24, "sun", "THE NETHERLANDS", "steady"),
           (16.58, "sun", "THE NORDICS", "Norway · Sweden · Denmark · Finland")]
def s_wx(t):
    if WXMAP is None: wx_init()
    cv = SKY.copy(); cv.alpha_composite(WXMAP, (MX, MY)); d = ImageDraw.Draw(cv)
    for code, (qs, c) in WXPOLY.items():
        at = STORM.get(code, SUN.get(code)); k = prog(q12(t), at, at + 0.3)
        if k <= 0: continue
        base = (92, 84, 120) if code in STORM else (246, 204, 84)
        col = tuple(int(LAND[i] + (base[i] - LAND[i]) * k) for i in range(3))
        for q in qs: d.polygon(q, fill=col, outline=INK)
    for code, (qs, (x, y)) in WXPOLY.items():
        if code in STORM and t >= STORM[code]:
            s = 0.9 * pop(t, STORM[code], 0.25); cloud(d, x + (40 if code == "ISR" else 0), y - 60, s, t, t >= 11.02, len(code))
        if code in SUN and code in ("DEU", "NLD", "NOR", "FIN") and t >= SUN[code]:
            sun(d, x + (30 if code == "NOR" else 0), y - (10 if code != "NLD" else 50), 0.7 * pop(t, SUN[code], 0.25), t)
    for pid, at, (x, y), cp, cr in CAMS:
        if t >= at: put(cv, cam_card(pid, cp, cr), x, y, pop(t, at, 0.22), wob(t, len(pid), 0.3), 1, True)
    # the presenter's board (left)
    d.rectangle((0, 0, W, 86), fill=(200, 30, 40)); d.rectangle((0, 86, W, 94), fill=(255, 210, 60))
    cv.alpha_composite(text("DEMOCRACY WEATHER", "anton", 56, WHITE, 0), (40, 12))
    cv.alpha_composite(text("THE STABILITY FORECAST", "i9", 30, (255, 230, 200), 0), (560, 30))
    if t >= 6.84: put(cv, label("TODAY'S RISK: INSTABILITY", 40, YEL, INK), 520, 170, pop(t, 6.84, 0.2), -1.5)
    for i, (at, kind, nm, sub) in enumerate(ENTRIES):
        if t < at: continue
        y = 280 + i * 120; x = 120 + 60 * (1 - e_out(prog(q12(t), at, at + 0.3)))
        g = ImageDraw.Draw(cv)
        (cloud(g, x, y - 6, 0.55, t, t >= 11.02, i) if kind == "storm" else sun(g, x, y, 0.55, t))
        cv.alpha_composite(text(nm, "anton", 54, WHITE, 0), (int(x + 70), y - 40))
        cv.alpha_composite(text(sub, "i7", 26, (210, 224, 255), 0), (int(x + 72), y + 22))
    if t >= 11.02:                                        # "collapse ... again and again": the warning strip
        put(cv, label("GOVERNMENT COLLAPSE WARNING", 30, RED, WHITE), 520, 860 if t < 18.38 else 2000, pop(t, 11.02, 0.2), 2 + wob(t, 9, 0.6))
    if t >= 18.38:
        put(cv, label("THE SUNNY ONES: ALL PROPORTIONAL", 34, WHITE, INK), 520, 880, pop(t, 18.38, 0.2), -1)
    if t >= 20.46:
        put(cv, label("OUTLOOK: AMONG THE MOST STABLE DEMOCRACIES IN THE WORLD", 32, (255, 214, 70), INK), 1460, 1040 - 70, pop(t, 20.46, 0.2), 0)
    d = ImageDraw.Draw(cv); d.rectangle((0, 1010, W, H), fill=(14, 20, 40))   # the ticker
    tk = text(TICK * 3, "i9", 28, WHITE, 0); off = int((q12(t) - 5.6) * 220) % (tk.width // 3)
    cv.alpha_composite(tk.crop((off, 0, off + W, tk.height)), (0, 1024))
    if t < 5.84:                                           # channel-flip static
        n = np.random.default_rng(int(t * 30)).integers(0, 255, (H // 4, W // 4), np.uint8)
        st = Image.fromarray(n, "L").resize((W, H), Image.NEAREST).convert("RGBA")
        cv = Image.blend(cv, st, 1 - prog(t, 5.6, 5.84))
    return cv
WX_END = None
def g_wxbox(t):
    global WX_END
    if WX_END is None:
        im = s_wx(22.38).resize((BW, int(BW * H / W)), Image.LANCZOS); WX_END = Image.new("RGBA", (BW, BH), (14, 34, 80, 255))
        WX_END.alpha_composite(im, (0, (BH - im.height) // 2))
    return WX_END
def s_wxout(t):
    cv = s_desk(t); k = e_io(prog(t, 22.38, 22.90))
    if k < 1:
        s = 1 - (1 - BW / W) * k; im = s_wx(22.38); put(cv, im, W / 2 + (BOX_C[0] - W / 2) * k, H / 2 + (BOX_C[1] - H / 2) * k, s, 1.2 * k, 1, True)
    return cv

# ---------- BASE: the desk ----------
def g_threshold(t):
    c = blank(); d = ImageDraw.Draw(c)
    put(c, label("GERMANY · THE 5% RULE", 34, INK, WHITE), 390, 54, pop(t, 23.14, 0.2), -1)
    vals = [29, 24, 13, 11, 9, 7, 3, 2, 1.2]; base = 560; sc = 12; bw = 62
    for i, v in enumerate(vals):
        x = 60 + i * 76; k = e_out(prog(q12(t), 23.3 + i * 0.06, 23.8 + i * 0.06)); tiny = v < 5
        drop = 0 if t < 26.08 or not tiny else 700 * e_io(prog(t, 26.08 + (i - 6) * 0.08, 26.5 + (i - 6) * 0.08))
        col = PARTY[i % 4] if not tiny else (180, 176, 168)
        if tiny and 25.36 <= t < 26.08 and int(q12(t) * 6) % 2: col = YEL
        h = v * sc * k; d.rectangle((x, base - h + drop, x + bw, base + drop), fill=col, outline=INK, width=3)
        if k > 0.9 and drop == 0: c.alpha_composite(text(f"{v:g}%", "i9", 20, INK, 0), (x + 8, int(base - h - 28)))
    if t >= 24.12:                                         # the 5% line
        y = base - 5 * sc; L = int(700 * e_out(prog(q12(t), 24.12, 24.5)))
        for x in range(40, 40 + L, 30): d.line((x, y, x + 18, y), fill=RED, width=6)
        put(c, label("5% LINE", 26, RED, WHITE), 660, y - 34, pop(t, 24.44, 0.2), 3)
    d.line((40, base, 740, base), fill=INK, width=4)
    if t >= 26.08: put(c, label("BELOW 5%: NO SEATS", 30, INK, YEL), 560, 360, pop(t, 26.08, 0.2), -3)
    if t >= 27.10: put(c, label("= NO SPLINTERED PARLIAMENT", 26, WHITE, INK), 560, 420, pop(t, 27.10, 0.2), 2)
    return c

def g_lit(t):
    c = Image.new("RGBA", (BW, BH), (38, 72, 56, 255)); d = ImageDraw.Draw(c)
    d.rectangle((0, 0, BW - 1, BH - 1), outline=(150, 100, 50), width=22)
    chalk = (236, 236, 226)
    if t >= 28.80: put(c, text("LITERACY", "marker", 70, chalk), 390, 90, pop(t, 28.80, 0.2), -2, 1, False)
    if t >= 29.22: put(c, text("the 1949 worry: most voters could not read", "type", 26, (200, 220, 200)), 390, 160, 1, 0, 1, False)
    for i, (yr, v, at) in enumerate((("1951", 18.3, 29.4), ("2011", 74.0, 30.18))):
        y = 260 + i * 140; L = 520 * v / 100 * e_out(prog(q12(t), at, at + 0.6))
        if t < at: continue
        c.alpha_composite(text(yr, "marker", 50, chalk), (40, y - 10))
        d.rectangle((170, y, 170 + L, y + 70), fill=(250, 214, 90) if i else (200, 200, 190), outline=chalk, width=3)
        if L > 30: c.alpha_composite(text(f"{v:g}%", "marker", 46, chalk), (int(180 + L), y))
    if t >= 30.18: put(c, credit("Census of India 1951 and 2011 (literacy rate)"), 390, 590, 1, 0, 1, False)
    if t >= 30.18: put(c, text("CHANGED", "marker", 52, YEL), 600, 545, pop(t, 30.18, 0.2), -6, 1, False)
    return c
def g_34(t):
    c = blank(); d = ImageDraw.Draw(c)
    put(c, label("AROUND 3 IN 4 INDIANS CAN READ", 34, INK, WHITE), 390, 60, pop(t, 32.12, 0.2), -1)
    for i in range(4):
        on = i < 3 and t >= 32.28 + i * 0.17; col = PARTY[i] if i < 3 else GREY
        p = person(col if (on or i == 3) else (210, 206, 198), 200, "down", i, t)
        put(c, p, 120 + i * 180, 330, 1.6, wob(t, i, 0.4), 1, False)
        if on:                                             # the book
            d.rectangle((80 + i * 180, 340, 160 + i * 180, 400), fill=WHITE, outline=INK, width=4); d.line((120 + i * 180, 340, 120 + i * 180, 400), fill=INK, width=4)
    if t >= 32.80: put(c, text("3", "anton", 120, RED), 280, 560, pop(t, 32.28, 0.2), -4, 1, False)
    if t >= 32.80: put(c, text("in 4", "anton", 80, INK), 430, 570, pop(t, 32.80, 0.2), 3, 1, False)
    return c
SYM = ["circle", "square", "triangle", "star", "diamond", "ring"]
def symbol(d, kind, x, y, r, col=INK):
    if kind == "circle": d.ellipse((x - r, y - r, x + r, y + r), fill=col)
    elif kind == "square": d.rectangle((x - r, y - r, x + r, y + r), fill=col)
    elif kind == "triangle": d.polygon([(x, y - r), (x - r, y + r), (x + r, y + r)], fill=col)
    elif kind == "star": star(d, x, y, r * 1.2, col)
    elif kind == "diamond": d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=col)
    else: d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=6)
def g_evm(t):
    c = blank(); d = ImageDraw.Draw(c)
    d.rounded_rectangle((250, 70, 530, 600), 20, fill=(196, 200, 206), outline=INK, width=6)
    for i in range(6):
        y = 130 + i * 76; d.rectangle((272, y - 30, 508, y + 30), fill=WHITE, outline=INK, width=2)
        symbol(d, SYM[i], 310, y, 20)
        lit = i == 2 and t >= 35.60; d.ellipse((392, y - 12, 416, y + 12), fill=RED if lit else (90, 40, 40), outline=INK, width=2)
        pr = 4 if lit and t < 35.9 else 0
        d.rounded_rectangle((440 + pr, y - 18 + pr, 494 + pr, y + 18 + pr), 14, fill=(40, 90, 200), outline=INK, width=3)
    put(c, label("WE VOTE ON EVMs", 32, INK, WHITE), 390, 40, 1, -1)
    if t >= 35.60:
        put(c, text("BEEP!", "anton", 80, RED), 640, 240, pop(t, 35.60, 0.2), 8, 1, False)
        put(c, label("SYMBOL + BUTTON", 24, YEL, INK), 648, 450, pop(t, 35.80, 0.2), -4)
    return c
def ballot(c, x0, title, sub, mark_at, t, seed):
    d = ImageDraw.Draw(c); d.rectangle((x0, 120, x0 + 330, 590), fill=WHITE, outline=INK, width=5)
    c.alpha_composite(text(title, "anton", 40, INK, 0), (x0 + 20, 132)); c.alpha_composite(text(sub, "i7", 20, (90, 86, 80), 0), (x0 + 20, 186))
    for i in range(5):
        y = 250 + i * 66; d.line((x0, y - 32, x0 + 330, y - 32), fill=(200, 196, 188), width=2)
        symbol(d, SYM[(i + seed) % 6], x0 + 50, y, 20, PARTY[i % 4] if seed else INK)
        d.rectangle((x0 + 90, y - 10, x0 + 240, y + 6), fill=(220, 216, 208))
    if t >= mark_at:
        y = 250 + (1 + seed) * 66; put(c, text("X", "anton", 70, RED), x0 + 280, y, pop(t, mark_at, 0.18), 6, 1, False)
def g_ballot(t):
    c = blank()
    put(c, label("NEPAL · TWO BALLOTS, ONE VISIT", 32, INK, WHITE), 390, 54, pop(t, 37.02, 0.2), -1)
    ballot(c, 30, "1 · CANDIDATE", "first past the post (165 seats)", 38.66, t, 0)
    ballot(c, 420, "2 · PARTY", "proportional (110 seats)", 38.88, t, 2)
    return c

def s_rewind(t):                                           # 40.18 - 41.5 : VHS rewind "to the start"
    cv = s_desk(41.5 - (t - 40.18) * 6).convert("RGB"); a = np.asarray(cv).copy()
    r = np.random.default_rng(int(t * 30))
    for _ in range(14):
        y = int(r.integers(0, H - 40)); h = int(r.integers(6, 40)); a[y:y + h] = np.roll(a[y:y + h], int(r.integers(-80, 80)), 1)
    y = int((t * 900) % H); a[y:y + 50] = (a[y:y + 50] * 0.4 + 140).astype(np.uint8)
    a[..., 0] = np.roll(a[..., 0], 6, 1); a[..., 2] = np.roll(a[..., 2], -6, 1)
    cv = Image.fromarray(a).convert("RGBA"); d = ImageDraw.Draw(cv)
    for k in range(2): d.polygon([(130 + k * 50, 90), (170 + k * 50, 60), (170 + k * 50, 120)], fill=WHITE)
    cv.alpha_composite(text("REW", "i9", 60, WHITE, 0), (250, 56))
    cv.alpha_composite(text("BACK TO PART 1: \"THE FIX\"", "i9", 44, WHITE, 0), (130, 960))
    return cv

H679 = P2A.hemicycle(679, 390, 450, 150, 330, 14); R679 = np.hypot(H679[:, 0] - 390, H679[:, 1] - 450)
GOLDSET = set(np.argsort(-R679)[:136].tolist())
def g_lc(t):
    c = blank(); d = ImageDraw.Draw(c)
    put(c, label("1999 · LAW COMMISSION OF INDIA", 32, INK, WHITE), 390, 50, pop(t, 42.92, 0.2), -1)
    if t >= 46.24: put(c, text("170th REPORT", "type", 30, INK), 390, 104, pop(t, 46.24, 0.2), 0, 1, False)
    ng = int(543 * e_out(prog(q12(t), 44.4, 45.6))); n_gold = int(136 * e_out(prog(q12(t), 50.28, 51.3)))
    gi = 0; ki = 0
    for i, (x, y) in enumerate(H679):
        if i in GOLDSET:
            on = gi < n_gold; gi += 1; col = GOLD if on else None
        else:
            on = ki < ng; ki += 1; col = (150, 150, 150) if on else None
        if col: d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=col, outline=INK, width=1)
    if t >= 49.46: put(c, text("+25%", "anton", 110, GOLD), 640, 210, pop(t, 49.46, 0.22), 8, 1, True)
    if t >= 45.0: put(c, label("543 SEATS (FIRST PAST THE POST)", 22, (150, 150, 150), WHITE), 230, 490, pop(t, 45.0, 0.2), -2)
    if t >= 51.44: put(c, label("+ ~136 MORE (25%)", 22, GOLD, INK), 560, 490, pop(t, 51.44, 0.2), 2)
    if t >= 52.64: put(c, text("... and in the state assemblies too", "type", 24, INK), 390, 540, 1, 0, 1, False)
    if t >= 54.32: put(c, label("FILLED BY PR, FROM PARTY LISTS", 24, INK, GOLD), 390, 590, pop(t, 54.32, 0.2), -1)
    if t >= 57.50:
        s = Image.new("RGBA", (560, 150), (0, 0, 0, 0)); g = ImageDraw.Draw(s); g.rounded_rectangle((5, 5, 555, 145), 16, outline=RED, width=9)
        s.alpha_composite(text("A MIXED SYSTEM", "anton", 52, RED, 0), (40, 10))
        if t >= 58.36: s.alpha_composite(text("DESIGNED FOR INDIA", "i9", 38, RED, 0), (60, 86))
        put(c, s, 390, 300, 1.5 - 0.5 * e_out(prog(q12(t), 57.5, 57.66)), -8, 0.92, False)
    return c
def cobweb(d, x, y, sx, sy, k):
    if k <= 0: return
    for a in range(0, 91, 18):
        r = math.radians(a); d.line((x, y, x + sx * 170 * k * math.cos(r), y + sy * 170 * k * math.sin(r)), fill=(120, 116, 110), width=2)
    for rr in (40, 80, 120, 160):
        if rr > 170 * k: break
        pts = [(x + sx * rr * math.cos(math.radians(a)), y + sy * rr * math.sin(math.radians(a))) for a in range(0, 91, 18)]
        d.line(pts, fill=(120, 116, 110), width=2)
def g_calendar(t):
    c = blank(); d = ImageDraw.Draw(c)
    yr = 1999 + int(27 * e_io(prog(q12(t), 60.30, 61.42))); yr = min(yr, 2026)
    d.rectangle((210, 110, 570, 520), fill=WHITE, outline=INK, width=6); d.rectangle((210, 110, 570, 200), fill=RED, outline=INK, width=6)
    for k in range(6): d.ellipse((240 + k * 56, 96, 262 + k * 56, 124), fill=(200, 200, 200), outline=INK, width=3)
    put(c, text("YEAR", "i9", 40, WHITE), 390, 156, 1, 0, 1, False)
    put(c, text(str(yr), "anton", 170, INK), 390, 360, 1, wob(t, 4, 0.3) if 60.3 <= t < 61.42 else 0, 1, False)
    k = prog(t, 60.6, 62.6); cobweb(d, 8, 8, 1, 1, k); cobweb(d, BW - 8, 8, -1, 1, k * 0.8)
    if t >= 60.74: put(c, label("MORE THAN 25 YEARS", 30, INK, YEL), 390, 580, pop(t, 60.74, 0.2), -2)
    return c
def g_nothing(t):
    c = blank(); d = ImageDraw.Draw(c)
    x = -120 + (BW + 240) * prog(t, 63.0, 64.3); y = 470 - 50 * abs(math.sin((t - 63.0) * 7)); a = (t - 63.0) * 400
    tw = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); g = ImageDraw.Draw(tw)
    for k in range(14):
        r0 = 30 + (k * 17) % 60; g.arc((100 - r0, 100 - r0 * 0.8, 100 + r0, 100 + r0 * 0.8), k * 40, k * 40 + 220, fill=(150, 110, 60), width=4)
    put(c, tw, x, y, 1, -a, 1, False)
    d.line((0, 540, BW, 540), fill=(170, 160, 140), width=3)
    put(c, text("...", "anton", 120, (170, 160, 140)), 390, 230, 1, 0, 1, False)
    return c
CLIPF = {}
def clip_frame(n):
    n = int(clamp(n, 1, 468))
    if n not in CLIPF:
        if len(CLIPF) > 40: CLIPF.clear()
        CLIPF[n] = Image.open(f"{CLIP}/{n:04d}.jpg").convert("RGBA")
    return CLIPF[n]
def g_breaking(t):
    c = Image.new("RGBA", (BW, BH), (40, 36, 34, 255)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((40, 60, 740, 520), 30, fill=(90, 70, 52), outline=INK, width=8)
    scr = clip_frame(1).resize((560, 316), Image.LANCZOS)
    if t < 64.46: scr = Image.blend(scr, Image.new("RGBA", scr.size, (20, 20, 20, 255)), 0.85)
    c.alpha_composite(scr, (110, 110)); d.rectangle((110, 110, 670, 426), outline=INK, width=6)
    for k in range(3): d.ellipse((690, 150 + k * 80, 726, 186 + k * 80), fill=(60, 50, 40), outline=INK, width=3)
    if t >= 64.46:
        d.rectangle((110, 370, 670, 426), fill=RED); c.alpha_composite(text("BREAKING", "anton", 44, WHITE, 0), (124, 372))
        c.alpha_composite(text("LOK SABHA · 1 DEC 2026", "i9", 22, WHITE, 0), (360, 386))
    if t >= 64.82: put(c, label("SOMETHING HAS HAPPENED", 30, YEL, INK), 390, 570, pop(t, 64.82, 0.2), -2)
    if t >= 65.56: put(c, label("NOT P.R.", 40, RED, WHITE), 620, 120, pop(t, 65.56, 0.2), 10)
    return c

H850 = P2A.hemicycle(850, 390, 470, 120, 330, 17); O850 = np.argsort(np.arctan2(470 - H850[:, 1], H850[:, 0] - 390))[::-1]
H543B = P2A.hemicycle(543, 390, 470, 160, 320, 12); O543 = np.argsort(np.arctan2(470 - H543B[:, 1], H543B[:, 0] - 390))[::-1]
MAP543 = [O850[int(round(i * 849 / 542))] for i in range(543)]
def g_850(t):
    c = blank(); d = ImageDraw.Draw(c)
    put(c, label("THE NEW BILL · 2026", 32, INK, WHITE), 390, 50, pop(t, 84.30, 0.2), -1)
    m = e_io(prog(q12(t), 85.20, 86.40)); n_new = int(307 * e_out(prog(q12(t), 85.6, 86.6)))
    used = set()
    for k, i in enumerate(O543):                           # the 543 slide to their new places
        j = MAP543[k]; used.add(j); x = H543B[i, 0] + (H850[j, 0] - H543B[i, 0]) * m; y = H543B[i, 1] + (H850[j, 1] - H543B[i, 1]) * m
        r = 7 - 1.5 * m; d.ellipse((x - r, y - r, x + r, y + r), fill=(150, 150, 150), outline=INK, width=1)
    rest = [j for j in O850 if j not in used]
    flash = 87.6 <= t < 88.2 and int(q12(t) * 6) % 2
    for j in rest[:n_new]:
        x, y = H850[j]; d.ellipse((x - 5.5, y - 5.5, x + 5.5, y + 5.5), fill=(205, 205, 205) if not flash else RED, outline=INK, width=1)
    n = 543 + int(307 * e_out(prog(q12(t), 85.6, 86.6)))
    put(c, text(str(n), "anton", 84, INK), 390, 420, 1, 0, 1, False)
    put(c, text("LOK SABHA SEATS" if n < 850 else "UP TO 850 SEATS", "i9", 24, INK), 390, 480, 1, 0, 1, False)
    if t >= 88.0:
        s = Image.new("RGBA", (660, 150), (0, 0, 0, 0)); g = ImageDraw.Draw(s); g.rounded_rectangle((5, 5, 655, 145), 16, outline=RED, width=9)
        s.alpha_composite(text("SAME SYSTEM:", "i9", 40, RED, 0), (40, 14)); s.alpha_composite(text("FIRST PAST THE POST", "anton", 58, RED, 0), (40, 64))
        put(c, s, 390, 578, 1.5 - 0.5 * e_out(prog(q12(t), 88.0, 88.16)), -4, 0.92, False)
    if t >= 89.6:
        put(c, label("PROPORTIONAL SEATS: 0", 26, WHITE, GOLD), 600, 150, pop(t, 89.6, 0.2), 6)
    return c

GAGS = [(-1.0, lambda t: P4.g_nepal(P4_END), "NEPAL"), (22.38, g_wxbox, "THE FORECAST"), (23.14, g_threshold, "GERMANY"),
        (27.80, g_lit, "THE LITERACY ARGUMENT"), (32.12, g_34, "TODAY"), (35.60, g_evm, "HOW WE VOTE"),
        (37.02, g_ballot, "NEPAL"), (42.84, g_lc, "THE FIX"), (59.28, g_calendar, "AND THEN?"),
        (62.98, g_nothing, "NOTHING HAPPENED"), (64.32, g_breaking, "WELL..."), (84.20, g_850, "THE NEW BILL")]
def draw_box(cv, t):
    P2A.GAGS, saved = GAGS, P2A.GAGS
    try: P2A.draw_box(cv, t)
    finally: P2A.GAGS = saved

LC = P2B.warped("LC", "", [(46.24, 0), (49.46, 3.17), (51.5, 4.63)])
LL = P2B.warped("P5LL", "livelaw.in", [(85.90, 0), (88.80, 3.17), (90.6, 4.93)], 520)
FROZEN = []
for _at, _cd, _lb, _cr, _rot in P4.PILE[-3:]:
    FROZEN.append(_cd[0].window(P4_END, _cd[1]) if isinstance(_cd, tuple) else _cd)
CLIPCARD = None
class Still:                                               # a fixed image on the pile (the clip's freeze frame)
    tape = True
    def __init__(s, im): s.im = im
    def window(s, t, land): return s.im
PR = P2A.PR
PILE = [(-3.0, FROZEN[0], "", "", P4.PILE[-3][4]), (-2.0, FROZEN[1], "", "", P4.PILE[-2][4]),
        (-1.0, FROZEN[2], P4.PILE[-1][2], P4.PILE[-1][3], P4.PILE[-1][4]),
        (23.14, (Photo("de_reichstag", 0.12, (0.02, 0.0)), 23.14), "THE BUNDESTAG, BERLIN: 5% TO GET IN", "Photo: Francisco Antunes, CC BY 2.0 (Flickr)", -1.6),
        (32.12, (Photo("in_queue", 0.12, (0.03, 0.0)), 32.12), "VOTERS IN LINE, INDIA", "Photo: Al Jazeera English, CC BY-SA 2.0 (Flickr)", 1.5),
        (35.60, (Photo("500f5978", 0.12, (-0.03, 0.02)), 35.60), "EVMs: NO READING NEEDED TO VOTE", PR, -1.4),
        (42.84, (Photo("parl_deepak", 0.12, (0.0, 0.02)), 42.84), "PARLIAMENT HOUSE, NEW DELHI", "Photo: Deepak Gupta, CC BY-SA 2.0 (Flickr)", 1.8),
        (46.24, (LC, 46.24), "SOURCE: LAW COMMISSION OF INDIA, 170th REPORT (1999)", "\"... increased by 25% ...\" filled by proportional representation (party lists)", -1.5),
        (84.30, None, "THE VOTE · LOK SABHA, 1 DECEMBER 2026", "Video: Sansad TV", 1.4),
        (85.90, (LL, 85.90), "SOURCE: LIVELAW, 1 DECEMBER 2026", "132nd Amendment Bill: Lok Sabha up to 850 seats · passed 363-166", -1.6)]
def draw_pile(cv, t):
    global CLIPCARD
    if CLIPCARD is None:
        CLIPCARD = bordered(fit(clip_frame(185).convert("RGB"), 728, 410).convert("RGBA"), 16)
        PILE[8] = (84.30, (Still(CLIPCARD), 84.30)) + PILE[8][2:]
    P2A.PILE, saved = PILE, P2A.PILE
    try: P2A.draw_pile(cv, t)
    finally: P2A.PILE = saved
def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t); return cv
def s_nothing(t):                                          # "Nothing happened.": the colour drains out
    cv = s_desk(t); k = e_io(prog(t, 62.98, 63.3)) * (1 - e_io(prog(t, 64.1, 64.32)))
    return Image.blend(cv, cv.convert("L").convert("RGBA"), 0.85 * k)

# ---------- 68.6 - 84.2 : BREAK, the REAL FOOTAGE ----------
VX, VY = 60, 150                                           # video 1296x730
SUBS = [(0.0, 2.34, "\"The result of the division is as follows.\""), (2.34, 5.30, "\"Ayes: 363.\""),
        (5.30, 10.40, "\"Noes: 166.\""), (10.54, 15.60, "\"The majority is in favour of the motion.\"")]
DARK = Image.new("RGBA", (W, H), (18, 18, 22, 255))
def s_clip(t):
    ct = t - CL0; cv = DARK.copy(); d = ImageDraw.Draw(cv)
    fr = clip_frame(int(ct * 30) + 1); cv.alpha_composite(fr, (VX, VY)); d.rectangle((VX - 4, VY - 4, VX + 1300, VY + 734), outline=(236, 236, 230), width=4)
    d.rectangle((0, 30, 1860, 118), fill=RED); cv.alpha_composite(text("LOK SABHA · 1 DECEMBER 2026", "anton", 50, WHITE, 0), (VX, 40))
    cv.alpha_composite(text("THE CONSTITUTION (132nd AMENDMENT) BILL, 2026", "i9", 24, (255, 225, 220), 0), (800, 60))
    cv.alpha_composite(credit("Video: Sansad TV (Lok Sabha), cropped"), (VX + 1060, VY + 742))
    for a, b, s in SUBS:
        if a <= ct < b:
            st = text(s, "i9", 40, WHITE, 0); bx = Image.new("RGBA", (st.width + 40, st.height + 24), (0, 0, 0, 200)); bx.alpha_composite(st, (20, 12))
            put(cv, bx, VX + 648, VY + 660, 1, 0, 1, False)
    # the division board (right)
    d.rectangle((1400, 150, 1860, 880), fill=(30, 34, 44), outline=(236, 236, 230), width=4)
    cv.alpha_composite(text("THE DIVISION", "anton", 50, WHITE, 0), (1450, 170))
    for i, (nm, v, at, col) in enumerate((("AYES", 363, 3.64, GREEN), ("NOES", 166, 7.34, RED))):
        if ct < at: continue
        n = int(v * e_out(prog(q12(ct), at, at + 0.6))); y = 280 + i * 190
        cv.alpha_composite(text(nm, "i9", 40, col, 0), (1450, y)); cv.alpha_composite(text(str(n), "anton", 110, WHITE, 0), (1610, y - 30))
    if ct >= 10.54:
        put(cv, label("PASSED", 60, GREEN, WHITE), 1630, 680, pop(ct, 10.54, 0.22), -5)
        cv.alpha_composite(text("363 of 529 voting = 68.6%", "i7", 26, WHITE, 0), (1430, 760))
        cv.alpha_composite(text("(an amendment needs two-thirds)", "i7", 22, (190, 196, 210), 0), (1430, 800))
    if ct < 0.12: cv = Image.blend(cv, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 1 - ct / 0.12)
    return cv
def s_whip(t):                                             # 68.02 - 68.6 : zoom into the BREAKING TV
    k = e_io(prog(t, 68.02, 68.60)); base = s_desk(t); s = 1 + 5 * k
    cw, ch = W / s, H / s; cx = clamp(W / 2 + (BOX_C[0] - W / 2) * k, cw / 2, W - cw / 2); cy = clamp(H / 2 + (BOX_C[1] - 60 - H / 2) * k, ch / 2, H - ch / 2)
    im = base.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")
    if k > 0.55: im = Image.blend(im, s_clip(CL0), (k - 0.55) / 0.45)
    return im
def s_back(t):                                             # 84.2 - 84.5 : the footage drops back onto the desk
    k = e_io(prog(t, CL1, CL1 + 0.3)); cv = s_desk(t)
    if k < 1: cv = Image.blend(s_clip(CL1 - 0.01), cv, k)
    return cv

SCENES = [(0, s_title), (2.22, s_court), (5.60, s_wx), (22.38, s_wxout), (22.90, s_desk), (40.18, s_rewind), (41.50, s_desk),
          (62.98, s_nothing), (64.32, s_desk), (68.02, s_whip), (CL0, s_clip), (CL1, s_back), (CL1 + 0.3, s_desk)]
def frame(t):
    sc = [f for s, f in SCENES if t >= s][-1]
    cv = sc(t).copy()
    if sc is not s_clip: cv.alpha_composite(GRAIN)
    return cv.convert("RGB")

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

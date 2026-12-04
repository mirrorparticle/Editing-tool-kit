#!/usr/bin/env python3
"""Part 4 CONTENT animatic: CHAPTER 5 · THE ALTERNATIVE (VO "Voice_over_part_4", 85.45 s, voice 0.70-83.68: no trim).
Owner (2026-12-04): "different mood in the music, but quality high. Quirk high. New title as in script." + the standing
rule "break the patterns often, in different ways, and get back" (docs/PATTERN_BREAKS.md: no newsreel, no boxing again).
  BREAK 1  GAME SHOW: "So, what is the alternative?" -> a curtain drops over the desk, a bulb marquee, the title.
  BASE     the desk: votes jar POURS into the seats jar (30% -> 30%); the wasted-votes bin closes.
  BREAK 2  8-BIT VIDEO GAME: pixel world map pins Germany + New Zealand; PLAYER 1 gets 2 votes; the party vote TOPS UP
           the seats with falling blocks until every column matches its vote line: LEVEL COMPLETE. The game shrinks
           into the gag box (back to the base).
  BASE     a shipping crate "FIRST PAST THE POST · MADE IN BRITAIN" (to NZ, to India); a sports SCOREBOARD for NZ 1978
           and 1981 (more votes, still lost); angry placards; 1993 referendum; "RETURN TO SENDER": even Britain...
  BREAK 3  SCALE JUMP (full screen, night-blue board): the UK 2024 House of Commons, 650 seats: 34% of votes -> 411 seats
           light up; Reform 14% of votes -> a magnifier hunts for 5 tiny seats.
  BASE     "right next door": a door in the gag box opens on the official map with Nepal; Nepal's 275 seats:
           165 FPTP + 110 PR. Last frame = the Nepal hemicycle (Part 5 "would it work here" starts on it).
  python3 p4_content.py --assets <dir> --out content_4.mp4 [--from 0 --to 85.45] [--still a,b --still-out f_{}.png]
"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import p3_content as P3
from p3_content import (P2A, P2B, V1, P1B, arg, W, H, FPS, INK, RED, text, label, credit, bordered, q12, clamp, prog,
                        e_out, e_io, e_back, wob, put, pop, YEL, bubble, sweat, star, elephant, fit, BW, BH, BOX_C, blank,
                        BG_CREAM, BG_KRAFT, GRAIN, LEFT_C, GREY, GOLD, WHITE, person, ground, GREEN, tick)
A = arg("assets"); OUT = arg("out", "content_4.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 85.45))
TC4 = 3739 / 30                                           # Part 3's last frame
BLUE = (70, 110, 190); TEAL = (60, 150, 150); PURP = (140, 90, 160); ORNG = (230, 140, 50)
PARTY = [ORNG, BLUE, TEAL, PURP]                          # generic parties A-D (no real party colours)

# ---------- the official world map (India incl. PoK + Aksai Chin; Natural Earth 10m, India point of view) ----------
WJ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/") + "maps/world_ind.geojson"))
WORLD = [(f["properties"]["ADM0_A3"], [np.array(p[0]) for p in f["geometry"]["coordinates"]]) for f in WJ["features"]]
def world_img(w, h, lon0, lon1, lat0, lat1, sea, land, hi=None, edge=None):
    im = Image.new("RGBA", (w, h), sea + (255,)); d = ImageDraw.Draw(im)
    def pr(p): return [((x - lon0) / (lon1 - lon0) * w, (lat1 - y) / (lat1 - lat0) * h) for x, y in p]
    for code, ps in WORLD:
        col = (hi or {}).get(code, land)
        for p in ps:
            q = pr(p)
            if len(q) > 2: d.polygon(q, fill=col, outline=edge)
    return im, pr

# ---------- 0 - 4.46 : BREAK 1, the GAME SHOW ----------
def bulbs(cv, box, t, n=40, r=9):
    x0, y0, x1, y1 = box; d = ImageDraw.Draw(cv); per = 2 * ((x1 - x0) + (y1 - y0)); ph = int(q12(t) * 12)
    for k in range(n):
        s = per * k / n
        if s < x1 - x0: x, y = x0 + s, y0
        elif s < (x1 - x0) + (y1 - y0): x, y = x1, y0 + s - (x1 - x0)
        elif s < 2 * (x1 - x0) + (y1 - y0): x, y = x1 - (s - (x1 - x0) - (y1 - y0)), y1
        else: x, y = x0, y1 - (s - 2 * (x1 - x0) - (y1 - y0))
        on = (k + ph) % 3 != 0
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 236, 150) if on else (120, 90, 40), outline=INK, width=2)
def curtain(t, drop):                                      # red velvet curtain, drop 0 = up, 1 = down
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(cv); y = int(-H + (H + 40) * drop)
    for k in range(24):
        x = k * 82; sh = 150 + 50 * math.sin(k * 1.7)
        d.rectangle((x, y, x + 82, y + H), fill=(int(sh), 22, 34)); d.line((x, y, x, y + H), fill=(90, 10, 20), width=6)
    d.rectangle((0, y + H - 50, W, y + H), fill=(200, 160, 60)); d.line((0, y + H - 50, W, y + H - 50), fill=INK, width=4)
    return cv
def s_show(t):
    if t < 4.30:
        under = P3.s_desk(TC4) if t < 1.4 else stage(t)
        cv = under.copy(); dr = e_out(prog(q12(t), 0.72, 1.22)) if t < 1.4 else 0
        if t < 1.4: cv.alpha_composite(curtain(t, dr))
        return cv
    k = e_io(prog(t, 4.30, 4.80)); cv = s_desk(t).copy()
    if k < 1: cv.alpha_composite(stage(t).crop((0, int(H * k), W, H)), (0, 0))
    return cv
def stage(t):
    cv = Image.new("RGBA", (W, H), (34, 16, 40, 255)); d = ImageDraw.Draw(cv)
    for k in range(18):                                    # spotlight rays
        a = math.radians(-90 + (k - 9) * 9 + 6 * math.sin(q12(t) * 2 + k)); x1, y1 = W / 2 + 1600 * math.cos(a + 0.03), 1200 + 1600 * math.sin(a + 0.03)
        d.polygon([(W / 2, 1200), (W / 2 + 1600 * math.cos(a), 1200 + 1600 * math.sin(a)), (x1, y1)], fill=(60, 30, 70))
    d.rectangle((0, 900, W, H), fill=(120, 30, 40)); d.line((0, 900, W, 900), fill=(200, 160, 60), width=8)
    if t < 3.28:                                           # the big door with a "?"
        k = pop(t, 1.25, 0.3); dw = 380
        dd = Image.new("RGBA", (dw + 40, 640), (0, 0, 0, 0)); g = ImageDraw.Draw(dd)
        g.rectangle((0, 0, dw + 40, 640), fill=(200, 160, 60), outline=INK, width=6); g.rectangle((20, 20, dw + 20, 640), fill=(60, 120, 170), outline=INK, width=5)
        dd.alpha_composite(text("?", "anton", 300, (255, 236, 150), 0), (dw // 2 - 50, 140)); bulbs(dd, (8, 8, dw + 32, 632), t, 26, 8)
        put(cv, dd, W / 2, 580, k, wob(t, 1, 0.6), 1, True)
        if t >= 2.70: put(cv, label("DOOR No. 2", 40, INK, YEL), W / 2, 220, pop(t, 2.70, 0.2), -3)
    else:                                                  # title marquee in the owner's gap (3.28 - 4.46)
        mq = Image.new("RGBA", (1400, 560), (40, 20, 30, 255)); bulbs(mq, (14, 14, 1386, 546), t, 56, 11)
        mq.alpha_composite(label("CHAPTER 5", 54, INK, YEL), (520, 70))
        tt = text("THE ALTERNATIVE", "anton", 190, (255, 236, 150), 0); mq.alpha_composite(tt, (700 - tt.width // 2, 190))
        put(cv, mq, W / 2, 500, 0.3 + 0.7 * e_back(prog(q12(t), 3.28, 3.6), 1.5), -1.5, 1, True)
        rng = np.random.default_rng(int(q12(t) * 12)); d = ImageDraw.Draw(cv)
        for i in range(70):                                # confetti
            x = (i * 137 + 40) % W; y = ((i * 89) % 600) + (t - 3.28) * 700 * (0.6 + (i % 5) * 0.15)
            d.rectangle((x, y % H, x + 14, y % H + 8), fill=[YEL, RED, BLUE, GREEN, WHITE][i % 5])
    return cv

# ---------- BASE: the desk (gags + pile) ----------
def jar(c, x, y, w, h, fill_k, lab, hi=None, layers=(0.4, 0.3, 0.2, 0.1)):
    d = ImageDraw.Draw(c); top = y + h
    acc = 0
    for i, s in enumerate(layers):
        hh = h * s * fill_k; col = PARTY[i]
        if hi is not None and i != hi: col = tuple(int(v * 0.55 + 110) for v in col)
        d.rectangle((x + 8, top - acc - hh, x + w - 8, top - acc), fill=col); acc += hh
    d.rounded_rectangle((x, y - 20, x + w, y + h + 6), 24, outline=INK, width=7); d.rectangle((x - 10, y - 34, x + w + 10, y - 12), fill=(200, 200, 200), outline=INK, width=4)
    put(c, label(lab, 26, WHITE, INK), x + w / 2, y + h + 46, 1, 0, 1, False)
def g_jars(t):
    c = blank(); d = ImageDraw.Draw(c)
    fv = e_io(prog(q12(t), 6.6, 8.0)); fs = e_io(prog(q12(t), 8.9, 10.7))
    hi = 1 if t >= 11.42 and t < 15.6 else None
    jar(c, 70, 160, 240, 360, fv, "VOTES", hi, (0.3, 0.3, 0.25, 0.15)); jar(c, 470, 160, 240, 360, fs, "SEATS", hi, (0.3, 0.3, 0.25, 0.15))
    if 8.74 <= t < 10.9:                                   # the pour
        k = prog(t, 8.74, 9.0); d = ImageDraw.Draw(c); d.line((310, 150, 390, 90, 470, 150), fill=INK, width=8, joint="curve")
        d.line((390, 96, 590, 110 + 300 * k), fill=PARTY[int(q12(t) * 6) % 4], width=18)
        put(c, text("becomes", "marker", 46, RED), 390, 60, pop(t, 8.74, 0.2), -4, 1, False)
    if t >= 11.42:
        y = 520 - 360 * (0.3 + 0.3 / 2)
        put(c, label("30%", 40, WHITE, BLUE), 190, 330, pop(t, 11.56, 0.2), -3)
        if t >= 13.74: put(c, label("≈30%", 40, WHITE, BLUE), 590, 330, pop(t, 13.74, 0.2), 3)
    if t >= 15.72:                                         # the WASTED VOTES bin: lid shut, zero
        dim = Image.new("RGBA", (BW, BH), (250, 246, 236, 210)); c.alpha_composite(dim); d = ImageDraw.Draw(c)
        d.polygon([(270, 250), (510, 250), (490, 560), (290, 560)], fill=(140, 140, 140), outline=INK)
        lid = e_back(prog(q12(t), 16.2, 16.6)); d.rectangle((250, 250 - 160 * (1 - lid), 530, 280 - 160 * (1 - lid)), fill=(110, 110, 110), outline=INK, width=5)
        put(c, label("WASTED VOTES", 32, WHITE, INK), 390, 420, 1, -2)
        if t >= 16.54: put(c, text("0", "anton", 160, RED), 600, 300, pop(t, 16.54, 0.2), 8, 1, False)
    return c
CRATE_T = {"NZ": 39.26, "IN": 40.42}
def crate(c, t, stamp_at=None):
    d = ImageDraw.Draw(c); x0, y0, x1, y1 = 150, 170, 630, 520
    d.rectangle((x0, y0, x1, y1), fill=(196, 150, 90), outline=INK, width=7)
    for k in range(1, 4): d.line((x0, y0 + k * (y1 - y0) / 4, x1, y0 + k * (y1 - y0) / 4), fill=(150, 108, 60), width=6)
    d.line((x0, y0, x1, y1), fill=(150, 108, 60), width=10); d.line((x0, y1, x1, y0), fill=(150, 108, 60), width=10)
    put(c, label("FIRST PAST THE POST", 36, (40, 30, 20), (230, 210, 170)), 390, 290, 1, -2, 1, False)
    put(c, text("MADE IN BRITAIN · EST. 1800s", "type", 26, INK), 390, 350, 1, 0, 1, False)
    for i, (k, nm, rot) in enumerate((("NZ", "SHIPPED TO: NEW ZEALAND", -6), ("IN", "SHIPPED TO: INDIA", 5))):
        if t >= CRATE_T[k]: put(c, label(nm, 24, INK, (250, 246, 236)), 300 + 200 * i, 440 + 30 * i, pop(t, CRATE_T[k], 0.2), rot)
    if stamp_at and t >= stamp_at:
        put(c, text("RETURN TO SENDER", "anton", 70, RED), 390, 230, 0.5 + 0.5 * e_back(prog(q12(t), stamp_at, stamp_at + 0.25), 1.6), -10, 0.9, False)
def g_crate(t):
    c = blank(); gy = ground(c); crate(c, t); return c
SCORE = [("1978", 41.92, "40.4%", "39.8%", "40", "51"), ("1981", 43.74, "39.0%", "38.8%", "43", "47")]
def g_score(t):                                            # sports scoreboard (a mini break inside the box)
    c = Image.new("RGBA", (BW, BH), (24, 28, 34, 255)); d = ImageDraw.Draw(c)
    yr = [s for s in SCORE if t >= s[1]][-1]; y_, at, lv, nv, ls, ns = yr
    d.rectangle((30, 30, BW - 30, BH - 30), outline=(230, 200, 80), width=6)
    put(c, text("NEW ZEALAND  " + y_, "anton", 58, (255, 220, 100)), BW / 2, 90, pop(t, at, 0.2), 0, 1, False)
    for i, nm in enumerate(("LABOUR", "NATIONAL")): put(c, text(nm, "i9", 40, WHITE), 270 + 300 * i, 180, 1, 0, 1, False)
    put(c, text("VOTES", "type", 30, (180, 180, 180)), 90, 280, 1, 0, 1, False); put(c, text("SEATS", "type", 30, (180, 180, 180)), 90, 420, 1, 0, 1, False)
    def led(s, x, y, on, col):
        put(c, text(s, "anton", 92, col if on else (70, 70, 70)), x, y, 1, 0, 1, False)
    led(lv, 270, 280, t >= at + 0.5 and t >= 46.2, (120, 230, 120)); led(nv, 570, 280, t >= at + 0.5 and t >= 46.2, (200, 200, 200))
    if t >= 46.5: d = ImageDraw.Draw(c); d.rectangle((150, 230, 390, 330), outline=(120, 230, 120), width=5); put(c, label("MORE VOTES", 22, INK, (120, 230, 120)), 270, 352, 1, 0, 1, False)
    led(ls, 270, 420, t >= 47.6, (200, 200, 200)); led(ns, 570, 420, t >= 47.6, (120, 230, 120))
    if t >= 48.94: put(c, text("STILL LOST", "anton", 110, RED), BW / 2, 560, 0.4 + 0.6 * e_back(prog(q12(t), 48.94, 49.2), 1.6), -6, 1, False)
    if t >= 43.74 and t < 44.2: put(c, text("AGAIN!", "marker", 80, YEL), BW / 2, 300, pop(t, 43.74, 0.15), 8, 1, False)
    return c
def g_angry(t):
    c = blank(); gy = ground(c)
    signs = ["FAIR VOTES!", "CHANGE IT", "MY VOTE COUNTS?", "ENOUGH!"]
    for k in range(6):
        x = 90 + k * 120; p = person([(150, 150, 150), (200, 120, 60), (80, 140, 200)][k % 3], 120, "up", k, t, (0.0, -0.4))
        put(c, p, x, gy - 70, pop(t, 50.3 + 0.06 * k, 0.15), wob(t, 900 + k, 3), 1, False)
        if k % 2 == 0: put(c, label(signs[k // 2], 22, INK, (250, 246, 236)), x + 40, gy - 210 - 10 * ((int(q12(t) * 12) + k) % 2), pop(t, 50.86 + 0.1 * k, 0.2), -6 + 4 * k)
    if t >= 51.14: put(c, text("ANGRY", "anton", 120, RED), 390, 120, pop(t, 51.14, 0.2), -4, 1, False)
    if t >= 52.6:                                          # 1993: the referendum
        dim = Image.new("RGBA", (BW, BH), (250, 246, 236, 225)); c.alpha_composite(dim); d = ImageDraw.Draw(c)
        put(c, label("1993 REFERENDUM", 40, YEL, INK), 390, 90, pop(t, 52.78, 0.2), -2)
        d.rectangle((210, 160, 570, 540), fill=WHITE, outline=INK, width=5)
        for i, (s, at) in enumerate((("KEEP FIRST PAST THE POST", 54.16), ("CHANGE THE SYSTEM", 56.02))):
            y = 240 + i * 150; d.rectangle((240, y, 290, y + 50), outline=INK, width=4); put(c, text(s, "i9", 26, INK), 420, y + 25, 1, 0, 1, False)
        if t >= 56.02: tick(ImageDraw.Draw(c), 265, 415, 1.5, RED); put(c, label("THEY VOTED TO CHANGE", 28, WHITE, RED), 390, 590, pop(t, 56.34, 0.2), 2)
    return c
def g_return(t):
    c = blank(); gy = ground(c); crate(c, t, stamp_at=58.12)
    if t >= 57.36: put(c, label("EVEN BRITAIN", 40, YEL, INK), 390, 80, pop(t, 57.36, 0.2), -3)
    return c
def g_tvgame(t):                                           # the game, shrunk into the box (return to base)
    g = game(min(t, 35.9)); return g.resize((BW, BH), Image.NEAREST)
SOUTH = None
def south_map():
    im, pr = world_img(BW, BH, 68.0, 96.0, 18.0, 38.0, (190, 215, 235), (238, 232, 214), {"NPL": (230, 180, 70), "IND": (214, 176, 120)}, (110, 100, 90))
    d = ImageDraw.Draw(im)
    for code, ps in WORLD:
        if code == "IND":
            for p in ps:
                q = pr(p)
                if len(q) > 2: d.line(q + [q[0]], fill=INK, width=3)
    put(im, label("NEPAL", 34, INK, (255, 236, 150)), *pr([(84.1, 28.3)])[0], 1, 0, 1, False)
    put(im, text("INDIA", "i9", 34, INK), *pr([(78.0, 22.5)])[0], 1, 0, 1, False)
    put(im, credit("Map: India official boundary (Natural Earth, India view)"), BW - 250, BH - 16, 1, 0, 1, False)
    return im
def g_door(t):
    global SOUTH
    if SOUTH is None: SOUTH = south_map()
    c = SOUTH.copy(); d = ImageDraw.Draw(c)
    op = e_io(prog(q12(t), 73.36, 74.1))                   # the door swings open on "door"
    if op < 1:
        dw = int(BW * (1 - op)); dd = Image.new("RGBA", (max(2, dw), BH), (120, 70, 40, 255)); g = ImageDraw.Draw(dd)
        g.rectangle((0, 0, dw - 1, BH - 1), outline=INK, width=8); g.ellipse((dw - 70, BH / 2 - 20, dw - 30, BH / 2 + 20), fill=GOLD, outline=INK, width=3)
        if dw > 300: dd.alpha_composite(label("NEXT DOOR", 40, INK, (250, 246, 236)), (dw // 2 - 130, 120))
        c.alpha_composite(dd, (0, 0))
    mat = Image.new("RGBA", (420, 90), (150, 110, 60, 255)); ImageDraw.Draw(mat).rectangle((0, 0, 419, 89), outline=INK, width=4)
    mat.alpha_composite(text("NAMASTE · NEPAL", "i9", 34, (250, 240, 210), 0), (40, 16)); put(c, mat, 390, BH - 55, 1, 0, 1, True)
    return c
NEPAL = P2A.hemicycle(275, 390, 470, 150, 330, 9); NP_ORDER = np.argsort(NEPAL[:, 0])
def g_nepal(t):
    c = blank(); d = ImageDraw.Draw(c)
    put(c, label("NEPAL · HOUSE OF REPRESENTATIVES · 275", 26, YEL, INK), 390, 60, pop(t, 75.4, 0.2), -1)
    n_f = int(165 * e_out(prog(q12(t), 76.4, 77.8))); n_p = int(110 * e_out(prog(q12(t), 80.6, 82.2)))
    for k, i in enumerate(NP_ORDER):
        x, y = NEPAL[i]; on = k < n_f or (k >= 165 and k - 165 < n_p)
        col = (150, 150, 150) if k < 165 else GOLD
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col if on else (235, 230, 218), outline=INK, width=2)
    if t >= 77.26: put(c, label("165 FIRST PAST THE POST", 28, WHITE, (110, 110, 110)), 230, 540, pop(t, 77.26, 0.2), -2)
    if t >= 80.78: put(c, label("110 PROPORTIONAL", 28, INK, GOLD), 560, 590, pop(t, 80.78, 0.2), 2)
    return c

GAGS = [(-1.0, lambda t: P3.g_value(TC4), "BACK TO THE ELEPHANT"), (4.30, g_jars, "THE ALTERNATIVE"),
        (35.9, g_tvgame, "PLAYER 1"), (36.08, g_crate, "THE SAME SYSTEM"), (41.92, g_score, "NEW ZEALAND"),
        (50.20, g_angry, "PEOPLE WERE ANGRY"), (57.36, g_return, "EVEN BRITAIN"), (72.34, g_door, "RIGHT NEXT DOOR"),
        (75.40, g_nepal, "NEPAL")]
def draw_box(cv, t):
    P2A.GAGS, saved = GAGS, P2A.GAGS
    try: P2A.draw_box(cv, t)
    finally: P2A.GAGS = saved

def warped(name, url, keys, crop=None): return P2B.warped(name, url, keys, crop)
NZ78 = warped("P4NZ78", "en.m.wikipedia.org/wiki/1978_New_Zealand_general_election", [(41.92, 0), (46.40, 2.57), (47.6, 4.33)])
NZ81 = warped("P4NZ81", "en.m.wikipedia.org/wiki/1981_New_Zealand_general_election", [(43.74, 0), (46.60, 2.57), (48.0, 4.33)])
UK = warped("P4UK", "en.m.wikipedia.org/wiki/2024_United_Kingdom_general_election", [(60.06, 0), (65.40, 2.6), (70.98, 4.37), (72.3, 6.13)])
try: NP = warped("P4NP", "en.m.wikipedia.org/wiki/House_of_Representatives_(Nepal)", [(75.40, 0), (80.78, 3.13), (83.0, 4.9)])
except Exception: NP = None
R6_END = P3.R6.window(TC4, 102.58); R1_END = P3.R1_LAST
Photo = P2A.Photo
PILE = [(-2.0, R6_END, "", "", -1.2), (-1.0, R1_END, "", "", 1.8),
        (36.08, (Photo("nz_beehive", 0.12, (0.0, -0.02)), 36.08), "NEW ZEALAND'S PARLIAMENT, WELLINGTON ('THE BEEHIVE')", "Photo: Andrew Currie, CC BY 2.0 (Flickr)", -1.6),
        (41.92, (NZ78, 41.92), "SOURCE: WIKIPEDIA, 1978 NEW ZEALAND GENERAL ELECTION", "Labour 40.4% of the votes -> 40 seats; National 39.8% -> 51 seats", 1.4),
        (43.74, (NZ81, 43.74), "SOURCE: WIKIPEDIA, 1981 NEW ZEALAND GENERAL ELECTION", "Labour 39.0% -> 43 seats; National 38.8% -> 47 seats", -1.5),
        (57.36, (Photo("uk_westminster", 0.12, (0.03, 0.0)), 57.36), "THE PALACE OF WESTMINSTER, LONDON: WHERE FPTP CAME FROM", "Photo: Gary Lee Todd, CC0 (Flickr)", 1.5),
        (72.30, (UK, 60.06), "SOURCE: WIKIPEDIA, 2024 UNITED KINGDOM GENERAL ELECTION", "Labour 33.7% of the votes -> 411 of 650 seats; Reform UK 14.3% -> 5", 1.6)]
if NP: PILE.append((75.40, (NP, 75.40), "SOURCE: WIKIPEDIA, HOUSE OF REPRESENTATIVES (NEPAL)", "275 members: 165 first past the post + 110 proportional", -1.4))
def draw_pile(cv, t):
    P2A.PILE, saved = PILE, P2A.PILE
    try: P2A.draw_pile(cv, t)
    finally: P2A.PILE = saved
def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t); return cv

# ---------- 18.16 - 35.9 : BREAK 2, the 8-BIT GAME (drawn at 1/4 resolution, scaled up NEAREST) ----------
GW, GH = W // 4, H // 4
SCAN = Image.new("RGBA", (GW, GH), (0, 0, 0, 0))
for _y in range(0, GH, 2): ImageDraw.Draw(SCAN).line((0, _y, GW, _y), fill=(0, 0, 0, 50))
PIX_MAP = None
PIXP = {}
def ptext(s, size, col):                                   # pixel text: tiny render, no smoothing
    im = text(s, "i9", size, col, 2); return im
def game(t):
    global PIX_MAP
    cv = Image.new("RGBA", (GW, GH), (16, 18, 40, 255)); d = ImageDraw.Draw(cv)
    if t < 21.76:                                          # world map with blinking pins
        if PIX_MAP is None:
            PIX_MAP, pr = world_img(GW, GH - 20, -25.0, 185.0, -50.0, 68.0, (16, 18, 40), (60, 150, 90), {"IND": (220, 180, 90)}, None)
            PIX_MAP.pr = pr
        cv.alpha_composite(PIX_MAP, (0, 20)); pr = PIX_MAP.pr
        cv.alpha_composite(ptext("SELECT COUNTRY", 12, (255, 255, 255)), (6, 2))
        for nm, lon, lat, at in (("GERMANY", 10.4, 51.1, 18.16), ("NEW ZEALAND", 172.0, -41.5, 18.84)):
            if t < at: continue
            x, y = pr([(lon, lat)])[0]; y += 20; on = int(q12(t) * 6) % 2 == 0
            d.polygon([(x, y), (x - 4, y - 8), (x + 4, y - 8)], fill=(255, 80, 80) if on else (255, 200, 80)); d.rectangle((x - 3, y - 12, x + 3, y - 7), fill=(255, 80, 80))
            tx = ptext(nm, 10, (255, 236, 120)); cv.alpha_composite(tx, (int(min(GW - tx.width, x + 4)), int(y - 22)))
        for pid, at, (px, py), cap_ in (("de_reichstag", 18.30, (6, 70), "BUNDESTAG"), ("nz_beehive", 18.98, (GW - 76, 64), "BEEHIVE")):
            if t >= at:                                    # REAL photos, pixelated into the game world
                ph = PIXP.get(pid)
                if ph is None:
                    ph = Image.open(f"{A}/photos/{pid}.jpg").convert("RGB"); ph.thumbnail((70, 48)); ph = ph.quantize(24).convert("RGBA"); PIXP[pid] = ph
                k = min(1, (t - at) / 0.25); hh = max(1, int(ph.height * k))
                d.rectangle((px - 2, py - 2, px + ph.width + 1, py + hh + 11), fill=(255, 255, 255)); cv.alpha_composite(ph.crop((0, 0, ph.width, hh)), (px, py))
                if k >= 1: cv.alpha_composite(ptext(cap_, 7, INK), (px, py + ph.height))
        if t >= 20.02: cv.alpha_composite(ptext("1UP: TWO VOTES", 12, (120, 255, 160)), (GW - 110, 2))
    elif t < 25.96:                                        # PLAYER 1: two votes on one ballot
        cv.alpha_composite(ptext("PLAYER 1  ·  YOU GET 2 VOTES", 12, (255, 255, 255)), (40, 6))
        d.rectangle((40, 30, GW - 40, GH - 12), fill=(240, 236, 220)); d.line((GW / 2, 30, GW / 2, GH - 12), fill=INK, width=2)
        cv.alpha_composite(ptext("VOTE 1: LOCAL MP", 10, INK), (52, 34)); cv.alpha_composite(ptext("VOTE 2: PARTY", 10, INK), (GW // 2 + 12, 34))
        for col_, x0 in ((0, 52), (1, GW // 2 + 12)):
            for r in range(4):
                y = 56 + r * 14; d.rectangle((x0, y, x0 + 8, y + 8), outline=INK); d.rectangle((x0 + 14, y + 2, x0 + 70, y + 6), fill=(150, 150, 150) if col_ == 0 else PARTY[r])
        if t >= 23.14: d.line((52, 70, 60, 78), fill=RED, width=2); d.line((60, 70, 52, 78), fill=RED, width=2)
        if t >= 24.82: x0 = GW // 2 + 12; d.line((x0, 84, x0 + 8, 92), fill=RED, width=2); d.line((x0 + 8, 84, x0, 92), fill=RED, width=2)
        if t >= 24.08 and t < 24.82: cv.alpha_composite(ptext("like today!", 10, (200, 40, 40)), (52, GH - 30))
    else:                                                  # TOP-UP: falling blocks fill each party to its vote line
        cv.alpha_composite(ptext("PARTY VOTE TOPS UP THE SEATS", 12, (255, 255, 255)), (20, 4))
        target = [8, 6, 4, 2]; local = [7, 2, 1, 0]; base_y = GH - 14; bw_, bh_ = 26, 9
        drops = [(1, 0), (2, 0), (3, 0), (1, 1), (2, 1), (0, 0), (3, 1), (1, 2), (2, 2), (1, 3)]   # (party, n) in order
        for i, col in enumerate(PARTY):
            x = 40 + i * 64; d.line((x - 4, base_y - target[i] * bh_ - 1, x + bw_ + 4, base_y - target[i] * bh_ - 1), fill=(255, 255, 255), width=1)
            cv.alpha_composite(ptext(f"{[40, 30, 20, 10][i]}% VOTES", 8, (200, 200, 200)), (x - 6, base_y - target[i] * bh_ - 14))
            for k in range(local[i]): d.rectangle((x, base_y - (k + 1) * bh_, x + bw_, base_y - k * bh_ - 1), fill=(150, 150, 150), outline=(30, 30, 30))
        cnt = [0, 0, 0, 0]
        for j, (p, _) in enumerate(drops):
            at = 26.6 + j * 0.30
            if t < at: break
            k = prog(t, at, at + 0.28); x = 40 + p * 64; stack = local[p] + cnt[p]; y_end = base_y - (stack + 1) * bh_
            y = 20 + (y_end - 20) * k
            d.rectangle((x, y, x + bw_, y + bh_ - 1), fill=PARTY[p], outline=(30, 30, 30)); cnt[p] += 1
        cv.alpha_composite(ptext("LOCAL MPs", 8, (150, 150, 150)), (4, GH - 12)); d.rectangle((50, GH - 10, 58, GH - 4), fill=(150, 150, 150))
        cv.alpha_composite(ptext("PARTY TOP-UP", 8, (255, 236, 120)), (70, GH - 12)); d.rectangle((140, GH - 10, 148, GH - 4), fill=ORNG)
        if t >= 29.6 and t < 32.18 and int(q12(t) * 6) % 2 == 0: cv.alpha_composite(ptext("MATCH!", 20, (120, 255, 160)), (GW - 90, 30))
        if t >= 32.18:
            cv.alpha_composite(ptext("LOCAL MP: OK", 12, (255, 255, 255)), (GW - 120, 30))
            if t >= 34.26: cv.alpha_composite(ptext("FAIR PARLIAMENT: OK", 12, (120, 255, 160)), (GW - 150, 48))
            if t >= 34.74: cv.alpha_composite(ptext("LEVEL COMPLETE", 16, (255, 236, 120)), (GW - 160, 66))
    cv.alpha_composite(SCAN); return cv
def s_game(t):
    g = game(t).resize((W, H), Image.NEAREST)
    if t < 18.4:                                           # power-on: a CRT line opens up
        k = e_out(prog(t, 18.0, 18.4)); out = Image.new("RGBA", (W, H), (0, 0, 0, 255)); hh = max(4, int(H * k))
        out.alpha_composite(g.resize((W, hh)), (0, (H - hh) // 2)); return out
    if t >= 35.3:                                          # the game shrinks into the gag box: back to the desk
        k = e_io(prog(t, 35.3, 35.9)); bg = s_desk(36.0 if t >= 35.9 else 35.95)
        sw, sh = int(W + (BW - W) * k), int(H + (BH - H) * k); cx = W / 2 + (BOX_C[0] - W / 2) * k; cy = H / 2 + (BOX_C[1] - H / 2) * k
        bg.alpha_composite(g.resize((sw, sh), Image.NEAREST), (int(cx - sw / 2), int(cy - sh / 2))); return bg
    return g

# ---------- 60.06 - 72.34 : BREAK 3, the SCALE JUMP (UK 2024, full screen) ----------
UKH = P2A.hemicycle(650, 1200, 760, 260, 560, 14); UK_ORDER = np.argsort(UKH[:, 0])
NIGHT = (22, 30, 56)
COMMONS = None
def s_uk(t):
    global COMMONS
    if COMMONS is None:                                    # the REAL chamber, dimmed into the night board
        im = Image.open(f"{A}/photos/uk_commons.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
        COMMONS = Image.blend(im, Image.new("RGB", (W, H), NIGHT), 0.78).convert("RGBA")
    z = 1 + 0.06 * e_io(prog(t, 60.06, 72.3)); cw, ch = W / z, H / z
    cv = COMMONS.resize((W, H), Image.LANCZOS, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)); d = ImageDraw.Draw(cv)
    put(cv, credit("Photo: House of Commons chamber, UK Parliament, CC BY 3.0"), 1600, 1060, 1, 0, 1, False)
    put(cv, label("UNITED KINGDOM · 2024 · 650 SEATS", 34, NIGHT, (240, 236, 220)), 1200, 90, pop(t, 60.1, 0.2), -1)
    lab_on = 65.02; ref = 67.32
    n_lab = int(411 * e_out(prog(q12(t), 65.02, 66.2)))
    zoom = e_io(prog(t, 69.6, 70.6)) * (1 - e_io(prog(t, 71.9, 72.3)))
    for k, i in enumerate(UK_ORDER):
        x, y = UKH[i]; col = (60, 70, 100)
        if k < n_lab and t < ref: col = YEL
        if t >= ref and k < 411: col = (120, 110, 70)
        if t >= 70.98 and k in (520, 521, 522, 523, 524): col = (120, 220, 255)
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=col)
    # vote vs seat bars (left)
    def bars(x, vp, sp, nm, at, sat, col):
        put(cv, text(nm, "anton", 54, (240, 236, 220)), x + 90, 220, pop(t, at, 0.2), 0, 1, False)
        hv = 5.2 * vp * e_out(prog(q12(t), at + 0.3, at + 1.0)); hs = 5.2 * sp * e_out(prog(q12(t), sat, sat + 0.6))
        d.rectangle((x, 900 - hv, x + 80, 900), fill=(150, 150, 170)); d.rectangle((x + 100, 900 - hs, x + 180, 900), fill=col)
        if hv > 1: put(cv, text(f"{vp:g}%", "anton", 50, (240, 236, 220)), x + 40, 860 - hv, 1, 0, 1, False)
        if hs > 1 or t >= sat: put(cv, text(f"{sp:g}%" if sp >= 1 else "0.8%", "anton", 50, col), x + 140, 860 - max(hs, 4), 1, 0, 1, False)
        put(cv, text("votes", "type", 26, (180, 180, 200)), x + 40, 930, 1, 0, 1, False); put(cv, text("seats", "type", 26, (180, 180, 200)), x + 140, 930, 1, 0, 1, False)
    bars(120, 34, 63, "LABOUR", 61.94, 65.02, YEL)
    if t >= ref: bars(420, 14, 0.8, "REFORM UK", 67.32, 70.98, (120, 220, 255))
    if t >= 65.62 and t < ref: put(cv, text("411 SEATS", "anton", 90, YEL), 1200, 620, pop(t, 65.62, 0.2), -3, 1, False)
    if zoom > 0:                                           # the magnifier hunts for 5 seats
        mx = 1200 + 170 * math.sin(q12(t) * 3) * (1 - prog(t, 70.6, 70.98)); my = 520
        tx, ty = UKH[UK_ORDER[522]] if prog(t, 70.6, 70.98) >= 1 else (mx, my)
        inner = text("5" if t >= 70.98 else "?", "anton", 140, (120, 220, 255))
        P1B.magnifier(cv, tx, ty - 10, 120 * zoom, inner)
    if t >= 71.22: put(cv, label("5 SEATS", 44, NIGHT, (120, 220, 255)), 1500, 300, pop(t, 71.22, 0.2), 3)
    if t < 62.0: P3.cap_overlay(cv, UK, 60.06, t, 1240, 560, 0.85, 2.5, out_at=61.65)   # the source, then the picture
    if t >= 72.0:                                          # whip back to the desk
        k = e_io(prog(t, 72.0, 72.34)); bg = s_desk(t); bg.alpha_composite(cv.crop((int(W * k), 0, W, H)), (0, 0)); return bg
    return cv

def s_whip(t):                                             # 59.6 - 60.06 : desk -> scale jump (quick zoom through the crate)
    k = e_io(prog(t, 59.66, 60.06)); base = s_desk(t); s = 1 + 6 * k
    cw, ch = W / s, H / s; cx = clamp(W / 2 + (BOX_C[0] - W / 2) * k, cw / 2, W - cw / 2); cy = clamp(H / 2 + (BOX_C[1] - H / 2) * k, ch / 2, H - ch / 2)
    im = base.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if k > 0.6: im = Image.blend(im.convert("RGBA"), s_uk(60.06), (k - 0.6) / 0.4)
    return im.convert("RGBA")

SCENES = [(0, s_show), (4.80, s_desk), (18.0, s_game), (35.9, s_desk), (59.66, s_whip), (60.06, s_uk), (72.34, s_desk)]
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

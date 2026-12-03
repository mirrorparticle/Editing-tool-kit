#!/usr/bin/env python3
"""Part 1c CONTENT animatic (VO "Voice_over_part_1bb", owner: "GO ahead" with the star picks), timed to the untouched VO.

  python3 p1c_content.py --assets <dir> --out content_1c.mp4 [--from 0 --to 74.88] [--still 9.5 --still-out f.png]

CONTINUITY: frame 0 = Part 1b's last frame (CHAPTER 1 racecourse card, t=46.5 of 1b). On "Let's start" the
title flies off, the racecourse shrinks INTO the gag box (the mirror of 1b's move) and becomes beat 1's gag;
desk + pile slide back in (the pile is the one 1b left: Assembly photo, Law Commission, govt files).
<dir> = Part 1b assets + real1c/ (finish photo) + cap/ (adds PCS) + pcs.geojson (DataMeet 2019 PCs).
Beats (VO word times):
  1.23 START  "Let's start with how this even happens"        card -> gag box, pile returns
  4.28 FPTP   "It's called first past the post"                L: real photo finish  R: 5 paper runners, A wins by a nose
  8.22 543    "India is cut into 543 constituencies"           L: Wikipedia list, "543"  R: official map, pizza cutter
 12.54 EACH   "In each one, whoever gets the most votes wins"  R: zoom into one seat, 5 bars, crown on "wins"
 17.62 NOT50  "Not a majority, just more than anyone else"     R: a 50% ribbon; A walks under it; NOT NEEDED
 23.18 RACE   "Imagine one constituency ... A 35, B 25 ..."    R: 5 googly runners, each lands on its number
 38.14 AWINS  "A wins. A goes to the parliament"               R: garland + chair, walks off  L: Parliament photo
 41.14 65%    "the other 65% ... elect nobody"                 R: 65 of 100 voters go grey, ballots -> NOBODY chair
 47.88 GONE   "don't carry forward, don't add up, disappear"   R: NO CARRY FORWARD sign, calculator ERROR, hat: poof
 55.16 x543   "Now do that 543 times"                          R: photocopier, the map fills
 58.72 2ND    "comes second almost everywhere can win nothing" R: silver 2s everywhere, SEATS 0; the elephant: hello again
 65.20 CLOSE  "wins a lot of close races ... someone else"     R: seats flip, balloon 282, pie 31%, the lifter returns
                                                                L: Wikipedia 2014 (31% -> 282) back on top
"""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import p1a_content as V1
import p1b_content as P1B
from p1a_content import (arg, W, H, FPS, INK, CREAM, RED, BLUE, L, text, label, credit,
                         q12, clamp, prog, e_out, e_io, e_back, wob, put, _paste, pop)
from p1a_content_v2 import (YEL, googly, bubble, sweat, star, elephant, card, BW, BH, BOX_C, blank,
                            TAPE, BG_CREAM, BG_KRAFT, GRAIN, LEFT_C, LMAX)
A = arg("assets"); OUT = arg("out", "content_1c.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 74.88))
GREEN, PURPLE, SILVER = P1B.GREEN, (120, 80, 170), (196, 200, 206)
WHITE = (250, 250, 250)
CARD_LAST = P1B.s_card(46.5)                             # Part 1b's last frame (without grain) = our frame 0
# the 5 candidates (same colours everywhere in this part)
CAND = [("A", (230, 120, 60), 35), ("B", (70, 140, 120), 25), ("C", (232, 190, 70), 20), ("D", (180, 70, 90), 12), ("E", (90, 110, 190), 8)]
HITS = [28.22, 30.06, 31.84, 33.60, 35.38]               # "35%", "25", "20", "12", "8"

# ---------- the pile (continues Part 1b's) ----------
PCS = P1B.Cap("PCS", "en.wikipedia.org/wiki/List_of_constituencies_of_the_Lok_Sabha", 9.52 - 2.43)
FINISH = card("real1c/finish_boswell.jpg", 800, 560)
PARL = card("real/parl_deepak.jpg", 800, 520)
PILE = [  # entry time, card or capture, label, credit, rotation
    (-3.0, P1B.ASSEMBLY, "", "", 2.2),
    (-2.0, P1B.LC.window(46.5, 37.30), "", "", -1.6),
    (-1.0, P1B.FILES, "", "", 2.4),
    (4.40, FINISH, "FIRST PAST THE POST: A REAL PHOTO FINISH", "Photo: MJ Boswell, CC BY 2.0 (Flickr / Wikimedia Commons)", -2.0),
    (8.16, (PCS, 8.16), "SOURCE: WIKIPEDIA, CONSTITUENCIES OF THE LOK SABHA", "543 constituencies · one MP each", 1.5),
    (39.10, PARL, "PARLIAMENT HOUSE, NEW DELHI", "Photo: Deepak Gupta, CC BY-SA 2.0", -1.8),
    (71.16, P1B.R2.window(46.5, 2.20), "SOURCE: WIKIPEDIA, 2014 INDIAN GENERAL ELECTION", "BJP: 31% of the votes -> 282 of 543 seats", 1.2),
]
def scale_for(cd): return min(LMAX[0] / cd.width, LMAX[1] / cd.height)
def draw_pile(cv, t, slide=1.0):
    live = [i for i, p in enumerate(PILE) if t >= p[0]]; dx = -1000 * (1 - slide)
    for i in live[-3:]:
        at, cd, lb, cr, rot = PILE[i]; cd = cd[0].window(t, cd[1]) if isinstance(cd, tuple) else cd; s = scale_for(cd)
        x = prog(q12(t), at, at + 0.32); k = e_back(x) if x < 1 else 1; depth = live[-1] - i
        cx = LEFT_C[0] - 60 * (1 - k) - depth * 18 + dx; cy = LEFT_C[1] - 240 * (1 - k) + depth * 10
        r = rot + 9 * (1 - k) + depth * 2.5 * (1 if i % 2 else -1)
        put(cv, cd, cx, cy, s * (1 + 0.12 * (1 - k)), r + wob(t, 50 + i, 0.25))
        if depth == 0 and k >= 1 and not isinstance(PILE[i][1], tuple) and i not in (1, 6):
            put(cv, TAPE[i % 3], cx - cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, 25, 1, False)
            put(cv, TAPE[(i + 1) % 3], cx + cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, -22, 1, False)
    at, cd, lb, cr, rot = PILE[live[-1]]
    if lb:
        put(cv, label(lb, 28), LEFT_C[0] - 20 + dx, 860, pop(t, at + 0.2, 0.18), -1.5)
        put(cv, credit(cr), LEFT_C[0] + dx, 912, 1, 0, 1, False)

# ---------- paper runner (a candidate with googly eyes) ----------
def runner(name, col, t, run=0.0, look=(0.6, 0.0), h=150, seed=0):
    im = Image.new("RGBA", (120, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ph = (int(q12(t) * 12) + seed) % 2 if run > 0.05 else 0
    for sx in (-1, 1):                                   # legs: scissor when running
        a = (0.55 if (ph == 0) == (sx > 0) else -0.45) * run
        d.line((60 + 10 * sx, h - 8, 60 + 10 * sx + 40 * math.sin(a), h + 40), fill=INK, width=7)
    d.rounded_rectangle((22, 50, 98, h), 22, fill=col, outline=INK, width=4)
    d.ellipse((30, 4, 90, 64), fill=(250, 246, 236), outline=INK, width=4)
    googly(d, 50, 30, 12, look); googly(d, 72, 30, 12, look)
    lt = text(name, "anton", 46, WHITE, 0); im.alpha_composite(lt, (60 - lt.width // 2, 70))
    return im

# ---------- beat 1-2: the racecourse (the 1b card, now a world we can animate) ----------
CROP_C = (330, 0, 1646, 1080)                            # what the gag box shows of the racecourse (780:640)
def race_bg():
    cd = BG_CREAM.copy(); d = ImageDraw.Draw(cd)          # same drawing as P1B.s_card
    d.rectangle((0, 820, W, H), fill=GREEN); d.line((0, 820, W, 820), fill=INK, width=5)
    for x in range(-40, W, 160): d.rectangle((x, 700, x + 18, 830), fill=WHITE, outline=INK, width=3)
    d.rectangle((0, 712, W, 736), fill=WHITE, outline=INK, width=3)
    px = 1500; d.rectangle((px - 14, 330, px + 14, 830), fill=WHITE, outline=INK, width=4)
    d.ellipse((px - 120, 180, px + 120, 420), fill=WHITE, outline=INK, width=6)
    for j in range(6): d.pieslice((px - 120, 180, px + 120, 420), j * 60, j * 60 + 30, fill=RED)
    d.ellipse((px - 70, 230, px + 70, 370), fill=WHITE, outline=INK, width=4)
    cd.alpha_composite(text("WINNING", "i9", 26, INK, 0), (px - 58, 270)); cd.alpha_composite(text("POST", "i9", 26, INK, 0), (px - 34, 302))
    return cd
RACE_BG = race_bg()
LANES = [1060, 1015, 970, 925, 880]                      # feet y of the 5 runners (A in front)                      # feet y of the 5 runners (back to front)
def race_x(i, t):
    """x of runner i: they start on "It's called", A crosses the post (1500) exactly on "post" (6.26), B a nose behind."""
    fin = [1430, 1405, 1310, 1220, 1130][i]          # A's nose touches the post (1500) on "post"
    x = prog(t, 4.28, 6.26); x0 = -120 - 40 * i
    if t <= 6.26: return x0 + (fin - x0) * (x ** 1.15)
    return fin + 50 * e_out(prog(t, 6.26, 7.0)) * (1 - 0.15 * i)
def race_world(t):
    cv = RACE_BG.copy(); lift = e_io(prog(t, 1.23, 1.75)) * 1100   # the title flies off on "Let's start"
    if lift < 1050:
        put(cv, label("CHAPTER 1", 40, YEL, INK), 330, 170 - lift, 1, -3, 1, True)
        put(cv, text("FIRST PAST", "anton", 190, INK), 560, 330 - lift, 1, -2, 1, False)
        put(cv, text("THE POST", "anton", 190, RED), 520, 515 - lift, 1, -2, 1, False)
        put(cv, text("(how 31% of the votes wins a majority)", "type", 46, INK), 560, 650 - lift, 1, 0, 1, False)
    # the elephant with bib "0" joins the race too (slowly)
    ex = 160 + 260 * e_io(prog(t, 4.6, 7.6))
    el = elephant(0.5, look=(0.95, -0.2) if t < 6.3 else (0.95, 0.3)); put(cv, el, ex, 820 - el.height / 2 + 10, 1, wob(t, 107, 0.8), 1, False)
    put(cv, label("0", 40, WHITE, INK), ex + 10, 820 - el.height / 2 + 40, 1, 6, 1, True)
    if t >= 4.0:
        order = [4, 3, 2, 1, 0]                       # back to front
        for i in order:
            nm, col, _ = CAND[i]; x = race_x(i, t); run = 1.0 if 4.28 < t < 6.6 else 0.0
            r = runner(nm, col, t, run, (0.9, 0.0), 150, i); put(cv, r, x, LANES[i] - r.height * 0.85 + 30, 1.7, -8 * run + wob(t, 200 + i, 1), 1, False)
    if 6.26 <= t < 6.6:                                   # photo-finish flash
        a = int(255 * (1 - prog(t, 6.26, 6.6))); cv.alpha_composite(Image.new("RGBA", cv.size, (255, 255, 255, a)))
    if t >= 6.40:
        d = ImageDraw.Draw(cv)
        for y in range(330, 1080, 30): d.line((1500, y, 1500, y + 16), fill=RED, width=5)
        put(cv, label("PHOTO FINISH: A BY A NOSE", 40, YEL, INK), 1020, 470, pop(t, 6.40, 0.2), -2)
        put(cv, label("WINNER", 34, RED), race_x(0, t) - 40, 600, pop(t, 6.5, 0.2), 4)
    return cv
def g_race(t): return race_world(t).crop(CROP_C).resize((BW, BH), Image.LANCZOS)

# ---------- the official India map + the 543 real constituency outlines ----------
LON0, LAT0, MS = 82.75, 21.9, 19.2
COS = math.cos(math.radians(22))
def mpt(lon, lat): return (390 + (lon - LON0) * MS * COS, 322 - (lat - LAT0) * MS)
def rings(g):
    cs = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [np.array([mpt(*p[:2]) for p in poly[0]], np.float32) for poly in cs]
IND = [r for f in json.load(open(f"{A}/south_asia_ind.geojson"))["features"]
       if (f["properties"].get("ADMIN") or f["properties"].get("NAME")) == "India" for r in rings(f["geometry"])]
PCF = json.load(open(f"{A}/pcs.geojson"))["features"]
PCR = [rings(f["geometry"]) for f in PCF]
NPC = len(PCR)
IDX = np.zeros((BH, BW), np.uint16)                      # which constituency is under each pixel
for i, rs in enumerate(PCR):
    cv2.fillPoly(IDX, [np.round(r).astype(np.int32) for r in rs], int(i + 1))
CENT = []
for rs in PCR:
    big = max(rs, key=lambda r: cv2.contourArea(r)); m = cv2.moments(big)
    CENT.append((m["m10"] / m["m00"], m["m01"] / m["m00"]) if m["m00"] else tuple(big.mean(0)))
CENT = np.array(CENT)
def _layer(draw):
    a = np.zeros((BH, BW, 4), np.uint8); draw(a); return Image.fromarray(a, "RGBA")
IND_FILL = _layer(lambda a: cv2.fillPoly(a, [np.round(r).astype(np.int32) for r in IND], (252, 248, 238, 255)))
IND_LINE = _layer(lambda a: cv2.polylines(a, [np.round(r).astype(np.int32) for r in IND], True, INK + (255,), 4, cv2.LINE_AA))
PC_LINE = _layer(lambda a: [cv2.polylines(a, [np.round(r).astype(np.int32) for r in rs], True, INK + (150,), 1, cv2.LINE_AA) for rs in PCR])
RNG = np.random.default_rng(543)
WINCOL = np.array([CAND[k][1] for k in RNG.choice(5, NPC, p=[0.34, 0.28, 0.18, 0.12, 0.08])], np.uint8)   # illustrative
ORDER = RNG.permutation(NPC)                              # order the copies land in
RANK = np.empty(NPC, int); RANK[ORDER] = np.arange(NPC)
FLIP = RNG.random(NPC) < 0.55                             # "close races" that flip
FLIP_AT = 65.46 + 3.8 * RNG.random(NPC)
SECOND = RNG.random(NPC) < 0.9                            # where the purple party comes 2nd
SEC_AT = 60.18 + 2.3 * (CENT[:, 1] / BH) + 0.2 * RNG.random(NPC)
ORANGE = np.array(CAND[0][1], np.uint8); OR = CAND[0][1]

def map_img(cols=None, lines=1.0, reveal=None):
    """The map. cols: (NPC,3) colours or None (paper); reveal: 0-1 mask array for the PC lines (the cutter)."""
    c = blank(); c.alpha_composite(IND_FILL)
    if cols is not None:
        lut = np.zeros((NPC + 1, 4), np.uint8); lut[1:, :3] = cols; lut[1:, 3] = 255
        c.alpha_composite(Image.fromarray(lut[IDX], "RGBA"))
    if lines > 0:
        pl = PC_LINE
        if reveal is not None:
            a = np.array(pl); a[..., 3] = (a[..., 3] * reveal).astype(np.uint8); pl = Image.fromarray(a, "RGBA")
        c.alpha_composite(pl)
    c.alpha_composite(IND_LINE); return c

YY, XX = np.mgrid[0:BH, 0:BW]
def pizza_cutter(d, x, y, a):
    d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=SILVER, outline=INK, width=5)
    for k in range(6): d.line((x, y, x + 40 * math.cos(a + k * math.pi / 3), y + 40 * math.sin(a + k * math.pi / 3)), fill=(150, 154, 160), width=3)
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=INK)
    d.line((x, y, x + 120, y - 120), fill=INK, width=16); d.line((x + 70, y - 70, x + 150, y - 150), fill=RED, width=24)

def g_map(t):                                            # 543: the cutter rolls across on "cut", the real outlines appear
    cx = -120 + (BW + 240) * e_io(prog(t, 8.95, 9.75)); cy = 80 + 500 * e_io(prog(t, 8.95, 9.75))
    pos = cx + cy                                         # everything up-left of the cutter is cut
    rv = np.clip((pos - (XX + YY)) / 60.0, 0, 1) if t < 9.75 else None
    c = map_img(None, 1.0 if t >= 8.95 else 0.0, rv); d = ImageDraw.Draw(c)
    if 8.9 <= t < 10.2: pizza_cutter(d, cx, cy, -q12(t) * 9)
    if t >= 9.52:
        put(c, label("543", 70, RED), 600, 120, pop(t, 9.52, 0.2), -4)
        put(c, label("CONSTITUENCIES", 26, YEL, INK), 600, 190, pop(t, 10.6, 0.2), -4)
    put(c, credit("Official boundary · seats: Arun Ganesh / DataMeet, CC0"), 390, 622, 1, 0, 1, False)
    return c

PICK = int(np.argmin([abs(c[0] - 330) + abs(c[1] - 250) for c in CENT]))   # one seat in the north
def zoomed(base, t, a, b, cx, cy, z, to=(200, 360)):
    k = e_io(prog(t, a, b)); s = 1 + (z - 1) * k        # the seat ends up at `to` in the box (clear of the bars)
    w, h = BW / s, BH / s; x0 = cx + (390 - cx) * (1 - k) - to[0] / s * k - (BW / 2 / s) * (1 - k); y0 = cy + (320 - cy) * (1 - k) - to[1] / s * k - (BH / 2 / s) * (1 - k)
    return base.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((BW, BH), Image.LANCZOS)
def bars(c, t, at, x0=420, y0=560, sc=8.0, crown_at=None):
    d = ImageDraw.Draw(c)
    d.rounded_rectangle((x0 - 30, y0 - 360, x0 + 330, y0 + 46), 18, fill=(252, 250, 244), outline=INK, width=4)
    for i, (nm, col, v) in enumerate(CAND):
        g = e_out(prog(q12(t), at + 0.12 * i, at + 0.12 * i + 0.5)); hh = v * sc * g
        x = x0 + i * 64; d.rectangle((x, y0 - hh, x + 46, y0), fill=col, outline=INK, width=3)
        c.alpha_composite(text(nm, "anton", 30, INK, 0), (x + 14, y0 + 6))
    if crown_at and t >= crown_at:
        k = pop(t, crown_at, 0.22); cr = Image.new("RGBA", (90, 64), (0, 0, 0, 0)); e = ImageDraw.Draw(cr)
        e.polygon([(4, 60), (4, 18), (24, 38), (45, 4), (66, 38), (86, 18), (86, 60)], fill=YEL, outline=INK)
        put(c, cr, x0 + 23, y0 - 35 * sc - 46, k, 0, 1, False)
        put(c, label("WINS", 30, RED), x0 + 150, y0 - 330, pop(t, crown_at + 0.05, 0.2), 4)
def g_one(t):                                            # EACH: zoom into one seat, the most votes wins
    cols = np.zeros((NPC, 3), np.uint8) + np.array((236, 232, 222), np.uint8); cols[PICK] = YEL
    base = map_img(cols if t >= 12.54 else None); c = zoomed(base, t, 12.6, 13.5, *CENT[PICK], 5.5)
    if t >= 13.2: put(c, label("ONE CONSTITUENCY", 32, INK), 220, 80, pop(t, 13.2, 0.2), -3)
    if t >= 13.78: bars(c, t, 13.78, crown_at=15.64)
    return c

def g_ribbon(t):                                         # NOT A MAJORITY: the 50% ribbon is not even needed
    c = blank(); d = ImageDraw.Draw(c); gy = 590; sc = 9.0
    d.line((0, gy, BW, gy), fill=INK, width=5)
    for p in range(0, 61, 10):                            # a % scale on the left
        y = gy - p * sc; d.line((40, y, 62, y), fill=INK, width=3); c.alpha_composite(text(f"{p}%", "i7", 20, INK, 0), (70, int(y) - 12))
    ry = gy - 50 * sc + 6 * math.sin(q12(t) * 6)          # the ribbon, flapping, at 50%
    d.line((140, gy, 140, gy - 520), fill=INK, width=8); d.line((740, gy, 740, gy - 520), fill=INK, width=8)
    d.line((140, gy - 50 * sc, 440, ry, 740, gy - 50 * sc), fill=RED, width=12, joint="curve")
    c.alpha_composite(label("MAJORITY: 50%", 26, RED), (300, int(ry) - 64))
    wx = 250 + 260 * e_io(prog(q12(t), 17.2, 18.6))        # A (35%) strolls under it
    a = runner("A", CAND[0][1], t, 1.0 if 17.2 < t < 18.6 else 0, (0.9, -0.6), int(35 * sc) - 60, 0)
    put(c, a, wx, gy - a.height / 2 + 16, 1, wob(t, 300, 1.5), 1, False)
    if t >= 18.0:
        k = pop(t, 18.0, 0.18); st = label("NOT NEEDED", 44, WHITE, RED)
        put(c, st, 450, gy - 50 * sc - 100, k * 1.0, -8, 0.95, False)
    if t >= 19.48:                                        # just more than anyone else: B is a little shorter
        b = runner("B", CAND[1][1], t, 0, (-0.9, -0.6), int(25 * sc) - 60, 1)
        put(c, b, 640, gy - b.height / 2 + 16, pop(t, 19.48, 0.2), wob(t, 301, 1.5), 1, False)
    if t >= 20.74:
        d.line((560, gy - 35 * sc, 700, gy - 35 * sc), fill=INK, width=3); d.line((560, gy - 25 * sc, 700, gy - 25 * sc), fill=INK, width=3)
        put(c, label("+10 IS ENOUGH", 24, YEL, INK), 610, gy - 30 * sc - 120, pop(t, 20.74, 0.2), 3)
    return c

TRACK0, TRK = 150, 15.5                                   # start line, px per %
def g_horse(t):                                          # IMAGINE: 5 candidates, each runs to its share of the votes
    c = blank(); d = ImageDraw.Draw(c)
    d.line((TRACK0, 70, TRACK0, 600), fill=INK, width=4)
    for p in range(0, 41, 10):
        x = TRACK0 + p * TRK; d.line((x, 590, x, 606), fill=INK, width=3); c.alpha_composite(text(f"{p}%", "i7", 18, INK, 0), (int(x) - 16, 610))
    if t >= 23.18: put(c, label("ONE CONSTITUENCY. 5 CANDIDATES.", 28, INK), 390, 34, pop(t, 23.18, 0.2), -1)
    for i, (nm, col, v) in enumerate(CAND):
        y = 120 + i * 104; d.line((TRACK0, y + 46, BW - 30, y + 46), fill=(200, 192, 176), width=2)
        if t < 25.32 + 0.1 * i: continue
        at = HITS[i]; k = e_out(prog(q12(t), at - 0.35, at)); x = TRACK0 - 40 + (v * TRK) * k
        run = 1.0 if at - 0.35 < t < at else 0.0
        r = runner(nm, col, t, run, (0.9, 0.0) if t < 36.2 or i else (-0.9, 0.0), 64, i)
        put(c, r, x, y, 0.8 * pop(t, 25.32 + 0.1 * i, 0.2), wob(t, 400 + i, 1), 1, False)
        if t >= at: put(c, label(f"{v}%", 30, col), x + 74, y - 6, pop(t, at, 0.18), -3)
    if t >= 36.3: sweat(d, TRACK0 + 8 * TRK - 10, 120 + 4 * 104 - 34 + 4 * (int(q12(t) * 12) % 3), 0.8)
    return c

def garland(d, x, y):
    for k in range(14):
        a = math.pi * (0.1 + 0.8 * k / 13); d.ellipse((x + 46 * math.cos(a) - 9, y + 40 * math.sin(a) - 9, x + 46 * math.cos(a) + 9, y + 40 * math.sin(a) + 9),
                                                      fill=(250, 160, 40) if k % 2 else (240, 120, 30), outline=INK)
def g_parl(t):                                           # A WINS: garland + the one chair, off to parliament (the pile)
    c = blank(); d = ImageDraw.Draw(c); d.line((0, 560, BW, 560), fill=INK, width=5)
    wk = e_io(prog(q12(t), 39.3, 40.4)); x = 470 - 640 * wk
    for i in range(1, 5):                                 # the others stay behind, eyes on the chair
        nm, col, v = CAND[i]; r = runner(nm, col, t, 0, (-0.9, 0.2), 120, i)
        put(c, r, 600 + 40 * i, 560 - r.height / 2 + 14, 0.8, wob(t, 500 + i, 1), 1, False)
    ch = V1.CHAIR.resize((100, 150), Image.LANCZOS)
    a = runner("A", CAND[0][1], t, 1.0 if 39.3 < t < 40.4 else 0, (-0.9, -0.3), 150, 0)
    if t >= 38.24: put(c, ch, x - 50, 560 - 160 - 20 * wk, pop(t, 38.24, 0.2), 10 * wk, 1, False)
    put(c, a, x, 560 - a.height / 2 + 16, 1, wob(t, 510, 1.5), 1, False)
    if t >= 38.24:
        g = Image.new("RGBA", (140, 120), (0, 0, 0, 0)); garland(ImageDraw.Draw(g), 70, 20)
        put(c, g, x, 560 - a.height + 100 - 200 * (1 - e_out(prog(q12(t), 38.24, 38.5))), 1, 0, 1, False)
        put(c, label("A WINS", 40, RED), 360, 120, pop(t, 38.24, 0.2), -3)
    if t >= 39.3: put(c, label("<- TO PARLIAMENT", 28, YEL, INK), 220, 200, pop(t, 39.3, 0.2), 2)
    return c

VOTE_GRID = [(i % 10, i // 10) for i in range(100)]
VOTE_PARTY = [0] * 35 + [1] * 25 + [2] * 20 + [3] * 12 + [4] * 8
VSPOT = np.random.default_rng(65).permutation(100)       # who sits where
def mini_voter(col):
    im = Image.new("RGBA", (36, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 16, 30, 46), 8, fill=col, outline=INK, width=2); d.ellipse((9, 1, 27, 19), fill=(176, 122, 84), outline=INK, width=2)
    return im
MV = {c: mini_voter(c) for c in [x[1] for x in CAND] + [(170, 170, 170)]}
def nobody_chair(c, t, x, y, lab_at):
    put(c, V1.CHAIR.resize((120, 180), Image.LANCZOS), x, y, 1, wob(t, 600, 0.6), 1, False)
    if t >= lab_at: put(c, label("ELECTS: NOBODY", 26, WHITE, INK), x, y - 130, pop(t, lab_at, 0.2), -4)
def g_nobody(t):                                         # THE OTHER 65%
    c = blank(); d = ImageDraw.Draw(c)
    gr = e_io(prog(t, 41.5, 42.0))
    for n, (gx, gy) in enumerate(VOTE_GRID):
        p = VOTE_PARTY[VSPOT[n]]; grey = p > 0 and gr * 100 > (n * 37) % 100
        put(c, MV[(170, 170, 170) if grey else CAND[p][1]], 60 + gx * 44, 110 + gy * 50, 1, 0, 1, False)
    if t >= 41.5: put(c, label("65%", 64, INK), 600, 120, pop(t, 41.5, 0.2), -4)
    if t >= 41.5: put(c, text("didn't vote for A", "marker", 34, INK), 600, 200, pop(t, 41.8, 0.2), -3, 1, False)
    nobody_chair(c, t, 620, 470, 45.38)
    if 43.96 <= t < 45.6:                                 # their ballots fly into the empty chair
        for k in range(14):
            s = prog(t, 43.96 + k * 0.08, 44.6 + k * 0.08)
            if 0 < s < 1:
                n = (k * 41) % 100; gx, gy = VOTE_GRID[n]; x0, y0 = 60 + gx * 44, 110 + gy * 50
                put(c, BALLOT, x0 + (620 - x0) * s, y0 + (470 - y0) * s - 120 * math.sin(math.pi * s), 1, 0, 1, False)
    return c

def calc(d, x, y, shown, err):
    d.rounded_rectangle((x, y, x + 170, y + 230), 16, fill=(60, 64, 72), outline=INK, width=4)
    d.rectangle((x + 16, y + 16, x + 154, y + 66), fill=(255, 120, 110) if err else (190, 214, 170), outline=INK, width=3)
    d.text((x + 146, y + 22), shown, font=V1.font("type", 34), fill=INK, anchor="ra")
    for r in range(3):
        for k in range(3): d.rounded_rectangle((x + 18 + k * 48, y + 84 + r * 46, x + 56 + k * 48, y + 120 + r * 46), 6, fill=(210, 210, 205), outline=INK, width=2)
def hat(d, x, y):
    d.ellipse((x - 110, y - 18, x + 110, y + 18), fill=INK); d.rectangle((x - 70, y - 160, x + 70, y), fill=INK)
    d.rectangle((x - 70, y - 50, x + 70, y - 28), fill=RED)
BALLOT = Image.new("RGBA", (26, 32), WHITE + (255,)); ImageDraw.Draw(BALLOT).rectangle((0, 0, 25, 31), outline=INK, width=2)
PUFF = []
for _r in (50, 70, 90):
    _p = Image.new("RGBA", (2 * _r, 2 * _r), (0, 0, 0, 0)); ImageDraw.Draw(_p).ellipse((2, 2, 2 * _r - 2, 2 * _r - 2), fill=(238, 238, 236), outline=INK, width=3); PUFF.append(_p)
POOF = [np.random.default_rng(800 + k).random(3) for k in range(9)]
def g_vanish(t):                                         # GONE: no carry forward, no adding up, poof
    c = blank(); d = ImageDraw.Draw(c); d.line((0, 590, BW, 590), fill=INK, width=5)
    gone = t >= 52.3; px = 200 + 60 * math.sin(math.pi * prog(t, 48.4, 48.9))
    if not gone:                                          # the stack of wasted ballots
        for k in range(9): d.rectangle((px - 90 + (k % 2) * 6, 570 - k * 16, px + 90 + (k % 2) * 6, 586 - k * 16), fill=WHITE, outline=INK, width=2)
        put(c, label("65% OF THE VOTES", 22, INK), px, 410, 1, -3)
    if t >= 48.38:                                        # the sign: no carry forward
        k = pop(t, 48.38, 0.2); sg = Image.new("RGBA", (220, 330), (0, 0, 0, 0)); e = ImageDraw.Draw(sg)
        e.rectangle((104, 150, 116, 330), fill=(130, 130, 130), outline=INK); e.ellipse((10, 10, 210, 210), fill=WHITE, outline=RED, width=18)
        e.polygon([(50, 100), (140, 100), (140, 70), (180, 112), (140, 154), (140, 124), (50, 124)], fill=INK); e.line((40, 175, 180, 45), fill=RED, width=18)
        put(c, sg, 400, 590 - 165, k, wob(t, 610, 0.8), 1, False)
        put(c, label("NO CARRY FORWARD", 22, RED), 400, 230, k, 2)
    if t >= 49.58:
        e = ImageDraw.Draw(c); sh = "65+?" if t < 50.22 else "ERROR"; calc(e, 560, 250, sh, t >= 50.22)
        if t >= 50.22: put(c, text("doesn't add up", "marker", 30, INK), 640, 520, pop(t, 50.22, 0.2), -4, 1, False)
    if t >= 52.02:                                        # the magician's hat drops on the stack
        hy = 586 - 300 * (1 - e_out(prog(q12(t), 52.02, 52.3))); hat(d, px, hy)
    if 52.3 <= t < 53.2:                                  # poof
        s = e_out(prog(t, 52.3, 53.0)); al = 1 - prog(t, 52.7, 53.2)
        for r in POOF:
            put(c, PUFF[int(r[2] * 3)], px + (r[0] - 0.5) * 260 * s, 420 + (r[1] - 0.5) * 160 * s, 1 + s, 0, al, False)
    if t >= 52.5: put(c, label("GONE.", 40, INK), px, 300, pop(t, 52.5, 0.2), -4)
    return c

def copier(d, x, y, t):
    d.rectangle((x - 120, y - 120, x + 120, y), fill=(220, 222, 226), outline=INK, width=4)
    d.rectangle((x - 130, y - 140, x + 130, y - 118), fill=(180, 184, 190), outline=INK, width=4)
    lit = int(q12(t) * 12) % 2; d.rectangle((x - 100, y - 100, x - 40, y - 80), fill=(120, 230, 120) if lit else (60, 120, 60), outline=INK, width=2)
    d.rectangle((x + 120, y - 60, x + 170, y - 50), fill=(160, 160, 160), outline=INK, width=2)
def landed(t, a, b):                                     # how many of the 543 copies have landed by t
    return int(NPC * e_io(prog(t, a, b)))
def colours_at(t):                                       # the illustrative results map as it fills / flips
    cols = np.zeros((NPC, 3), np.uint8) + np.array((236, 232, 222), np.uint8)
    n = landed(t, 55.3, 57.6); m = RANK < n; cols[m] = WINCOL[m]
    if t >= 65.46: f = FLIP & (t >= FLIP_AT); cols[f] = ORANGE
    return cols
def g_copy(t):                                           # x543: the photocopier
    m = map_img(colours_at(t)).resize((520, 427), Image.LANCZOS)
    c = blank(); d = ImageDraw.Draw(c); c.alpha_composite(m, (250, 30)); copier(d, 150, 600, t)
    if t >= 55.2:
        for k in range(4):                                # sheets flying from the copier to the map
            s = ((t - 55.2) * 2.2 + k / 4) % 1
            if t < 57.6: put(c, label(" ", 10, WHITE, INK), 330 + (510 - 330) * s, 560 - 380 * s + 80 * math.sin(math.pi * s), 1, 360 * s, 1, False)
    n = landed(t, 55.3, 57.6)
    if t >= 55.16: put(c, label(f"x {max(1, n)}", 52, RED), 150, 330, pop(t, 55.16, 0.2), -4)
    put(c, credit("illustrative results · real constituency outlines"), 510, 470, 1, 0, 1, False)
    return c

def g_second(t):                                         # 2ND: second almost everywhere, 0 seats
    c = map_img(colours_at(t)); d = ImageDraw.Draw(c)
    put(c, credit("illustrative results · real constituency outlines"), 390, 626, 1, 0, 1, False)
    for i in np.where(SECOND & (t >= SEC_AT))[0]:
        x, y = CENT[i]; d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=SILVER, outline=INK)
    if t >= 59.0:
        p = runner("P", PURPLE, t, 0, (0.4, -0.7), 130, 9); put(c, p, 90, 520, pop(t, 59.0, 0.2), wob(t, 700, 1), 1, False)
        md = Image.new("RGBA", (70, 90), (0, 0, 0, 0)); e = ImageDraw.Draw(md)
        e.polygon([(20, 0), (50, 0), (44, 40), (26, 40)], fill=BLUE); e.ellipse((8, 34, 62, 88), fill=SILVER, outline=INK, width=3)
        e.text((35, 61), "2", font=V1.font("anton", 34), fill=INK, anchor="mm")
        if t >= 60.56: put(c, md, 165, 560, pop(t, 60.56, 0.2), wob(t, 701, 3), 1, False)
    if t >= 60.56: put(c, label("2ND, 2ND, 2ND, 2ND...", 26, SILVER, INK), 560, 60, pop(t, 60.56, 0.2), 3)
    if t >= 63.92:
        put(c, label("SEATS WON:", 30, INK), 140, 90, pop(t, 63.92, 0.18), -3)
        put(c, text("0", "anton", 150, RED), 130, 210, pop(t, 63.92, 0.2), -6)
    if t >= 62.4:                                         # guess who peeks in
        k = e_out(prog(q12(t), 62.4, 62.9)); el = elephant(0.34, look=(-0.9, -0.5)).transpose(Image.FLIP_LEFT_RIGHT)
        _paste(c, el, int(BW - el.width * k + 30), BH - el.height + 10)
        if t >= 64.05: put(c, bubble("...hello again", 30, "right"), BW - 230, BH - 200, pop(t, 64.05, 0.18), 3, 1, False)
    return c

CHAIR_S = P1B.CHAIR_S
def g_close(t):                                          # CLOSE RACES -> GIANT MAJORITY, MOST VOTED FOR SOMEONE ELSE
    base = map_img(colours_at(t)); fade = prog(t, 70.6, 71.1)
    c = blank(); c.alpha_composite(base if fade <= 0 else Image.blend(base, blank(), 0.7 * fade)); d = ImageDraw.Draw(c)
    if fade < 1: put(c, credit("illustrative results · real constituency outlines"), 390, 626, 1, 0, 1 - fade, False)
    if 66.9 <= t < 69.6:
        put(c, label("CLOSE RACE: 34% vs 32%", 24, INK), 560, 600, pop(t, 66.9, 0.2), 2)
    if t >= 66.08:                                        # the seat balloon
        n = int(282 * e_io(prog(t, 66.2, 69.72))); r = 40 + 80 * e_io(prog(t, 66.2, 69.72))
        bx, by = 640, 170 - 10 * math.sin(q12(t) * 3)
        d.line((bx, by + r, bx - 10, by + r + 160), fill=INK, width=3)
        d.ellipse((bx - r, by - r * 1.1, bx + r, by + r), fill=OR, outline=INK, width=4)
        d.text((bx, by), f"{n}", font=V1.font("anton", int(30 + r * 0.6)), fill=WHITE, anchor="mm")
        if t >= 69.72: put(c, label("GIANT MAJORITY", 28, RED), bx - 20, by + r + 60, pop(t, 69.72, 0.2), -4)
    if t >= 71.16:                                        # the vote pie: under a third
        k = e_out(prog(q12(t), 71.16, 71.6)); pr = 110; px, py = 150, 470
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=(190, 186, 176), outline=INK, width=4)
        d.pieslice((px - pr, py - pr, px + pr, py + pr), -90, -90 + 360 * 0.31 * k, fill=OR, outline=INK, width=4)
        put(c, label("VOTES: 31%", 24, INK), px, py - pr - 34, pop(t, 71.3, 0.2), -3)
        if t >= 72.26: put(c, label("69%: SOMEONE ELSE", 24, WHITE, INK), px + 30, py + pr + 30, pop(t, 72.26, 0.2), 3)
    if t >= 71.42:                                        # the 31% lifter is back with his tower
        wk = e_out(prog(q12(t), 71.42, 72.0)); lx = 900 - 470 * wk
        for k in range(9):
            r = P1B.TOWER[k]; wx = (k ** 1.2) * 1.3 * math.sin(q12(t) * 3 + 0.4)
            put(c, CHAIR_S, lx + (r[0] - 0.5) * 30 + wx * 2, 400 - 62 * k * 0.8, 0.8, (r[1] - 0.5) * 26, 1, False)
        li = P1B.lifter(t, 0.7); put(c, li, lx, 640 - li.height * 0.8 / 2 + 6, 0.8, wob(t, 33, 1.5), 1, False)
        if t >= 73.12: sweat(d, lx + 50, 380 + 5 * (int(q12(t) * 12) % 3), 0.8)
    return c

GAGS = [(0.0, g_race, "FIRST PAST THE POST"), (7.6, g_map, "INDIA, CUT INTO 543"), (12.2, g_one, "IN EACH ONE..."),
        (16.9, g_ribbon, "MAJORITY? NOT NEEDED"), (22.4, g_horse, "IMAGINE..."), (37.0, g_parl, "A WINS"),
        (40.6, g_nobody, "THE OTHER 65%"), (47.0, g_vanish, "WHERE DID THEIR VOTES GO?"), (54.2, g_copy, "NOW DO THAT 543 TIMES"),
        (58.0, g_second, "SECOND EVERYWHERE"), (64.75, g_close, "CLOSE RACES")]
def draw_box(cv, t):
    i = max(k for k, g in enumerate(GAGS) if t >= g[0]); content = GAGS[i][1](t); tab = GAGS[i][2]
    if i > 0 and t < GAGS[i][0] + 0.3:                   # paper swap: the new sheet slides down over the old one
        prev = GAGS[i - 1][1](t); x = e_out(prog(t, GAGS[i][0], GAGS[i][0] + 0.3)); base = prev.copy()
        base.alpha_composite(content.crop((0, int(BH * (1 - x)), BW, BH)), (0, 0)); content = base
    fr = Image.new("RGBA", (BW + 20, BH + 20), INK + (255,)); fr.alpha_composite(content, (10, 10))
    put(cv, fr, BOX_C[0], BOX_C[1], 1, 1.2 + wob(t, 60, 0.2))
    tb = label(tab, 26, YEL, INK); put(cv, tb, BOX_C[0] - BW / 2 + tb.width / 2 + 10, BOX_C[1] - BH / 2 - 34, 1, 1.2, 1, True)

# ---------- scenes ----------
def s_turn(t):                                           # 0 - 2.0: Part 1b's last frame (the card) shrinks into the gag box
    if t < 1.23: return CARD_LAST
    w = race_world(t); k = e_io(prog(t, 1.35, 2.0))
    if k <= 0: return w
    cv = BG_KRAFT.copy(); draw_pile(cv, t, slide=k)
    crop = [a + (b - a) * k for a, b in zip((0, 0, W, H), CROP_C)]
    dw, dh = int(W + (BW + 20 - W) * k), int(H + (BH + 20 - H) * k)
    im = w.crop(tuple(int(v) for v in crop)).resize((dw, dh), Image.LANCZOS)
    b = int(10 * k)
    if b: fr = Image.new("RGBA", (dw, dh), INK + (255,)); fr.alpha_composite(im.crop((b, b, dw - b, dh - b)), (b, b)); im = fr
    cx, cy = W / 2 + (BOX_C[0] - W / 2) * k, H / 2 + (BOX_C[1] - H / 2) * k
    put(cv, im, cx, cy, 1, 1.2 * k, 1, k > 0.6)
    if k > 0.8:
        tb = label(GAGS[0][2], 26, YEL, INK); put(cv, tb, BOX_C[0] - BW / 2 + tb.width / 2 + 10, BOX_C[1] - BH / 2 - 34, pop(t, 1.9, 0.15), 1.2, 1, True)
    return cv
def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t); return cv

SCENES = [(0, s_turn), (2.0, s_desk)]
def frame(t):
    cv = [f for s, f in SCENES if t >= s][-1](t).copy(); cv.alpha_composite(GRAIN); return cv.convert("RGB")

if __name__ == "__main__":
    if arg("still"):
        for s in arg("still").split(","):
            frame(float(s)).save(arg("still-out", "still_{}.png").format(s))
        sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    TRIM = float(arg("trim-head", 0))                    # owner rule: only the VO's head/tail silence may be trimmed
    for n in range(int(round(T0 * FPS)), int(round((T1 - TRIM) * FPS))):  # --from/--to in OUTPUT time; frame() in VO time
        ff.stdin.write(frame(n / FPS + TRIM).tobytes())
        if n % 150 == 0: print("t", n / FPS, flush=True)
    ff.stdin.close(); ff.wait(); print("content ->", OUT)

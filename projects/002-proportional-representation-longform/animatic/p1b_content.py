#!/usr/bin/env python3
"""Part 1b CONTENT animatic (owner directed 2026-12-03: the star picks + max quirk), timed to the untouched VO.

  python3 p1b_content.py --assets <dir> --out content_1b.mp4 [--from 0 --to 46.53] [--still 9.5 --still-out f.png]

CONTINUITY: frame 0 = Part 1a's last frame (full-screen "0.", elephant on the floor under the spotlight).
The spotlight swings off the elephant to the right, the whole scene shrinks INTO the gag box (it becomes
beat 1's gag), and the desk + photo pile slide back in. Ends on the chapter card (Part 2 starts from it).
<dir> = Part 1a assets + real1b/ (photos) + cap/ (research captures: R2 ECI ADR CAD LC .mp4/.json).
Beats (VO word times):
  0.00 TURN   (silence)            spotlight swings, full screen -> gag box, pile slides back
  0.83 31%    "In the same election, a party which secured 31% ... full majority on its own"
              L: owner's 2014 photo, then Wikipedia 2014 infobox (31% -> 282 circled)
              R: "31%" weightlifter lifts a tower of 282 chairs; the 0-seat elephant watches, sweating
 10.42 ECI    "So I opened the Election Commission's numbers"   L: eci.gov.in statistical reports, 2014
 13.76 ADR    "a 56-page report by the ADR"                     L: ADR 2014 PDF p.3 (331 / 61% line)
 20.46 CAD    "and the Constituent Assembly debates from 1949"  L: CAD 4 Jan 1949 ("proportional representation")
              R (10.42-24.2): DETECTIVE ELEPHANT: deerstalker + magnifier, page counter 1->56, chai cups, dust sneeze
 24.34 ACC    "what I found is that this was no accident"       R: ACCIDENT REPORT form, tick NO, stamp
 27.96 DES    "And this is how our system is designed to work"  R: BLUEPRINT "system design": votes -> seats / WASTED
 33.72 WHO    "Somebody argued against it in 1949"              L: Constituent Assembly photo (PD) + "?"  R: WHO? poster
 37.36 FIX    "in 1999, India's own Law Commission recommended a fix"  L: Law Commission 170th report p.10
              R: the shiny FIX toolbox ("+25% seats by list")
 43.14 SHELF  "But it's still sitting on a shelf"  L: real files in a govt office  R: toolbox -> dusty shelf, cobwebs
 44.95 CARD   (silence)  CHAPTER 1: FIRST PAST THE POST (racecourse finishing post)
"""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import p1a_content as V1
import p1a_content_v2 as V2
from p1a_content import (arg, W, H, FPS, INK, CREAM, RED, BLUE, L, text, bordered, label, credit,
                         q12, clamp, prog, e_out, e_io, e_back, wob, put, _paste, pop)
from p1a_content_v2 import (YEL, googly, bubble, sweat, star, elephant, card, fit, BW, BH, BOX_C, blank,
                            TAPE, BG_CREAM, BG_KRAFT, GRAIN, LEFT_C, LMAX, EYE)
A = arg("assets"); OUT = arg("out", "content_1b.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 46.53))
GREEN, BROWN, BLUEPR = (70, 150, 90), (120, 82, 50), (28, 70, 130)
TA0 = 617 / 30                                          # Part 1a's last frame (its s_zero time)

# ---------- research windows (real captures) ----------
class Cap:
    def __init__(self, name, url, start):              # start = timeline time of capture t=0
        self.v = cv2.VideoCapture(f"{A}/cap/{name}.mp4"); self.n = int(self.v.get(cv2.CAP_PROP_FRAME_COUNT))
        self.j = json.load(open(f"{A}/cap/{name}.json")); self.url, self.start, self.cache = url, start, {}
    def frame(self, t):
        i = int(clamp((t - self.start) * 30, 0, self.n - 1))
        if i not in self.cache:
            self.v.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = self.v.read(); self.cache.clear()
            self.cache[i] = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert("RGBA")
        return self.cache[i]
    def window(self, t, land):
        page = self.frame(t); s = 0.8; pw, ph = int(page.width * s), int(page.height * s)
        im = Image.new("RGBA", (pw + 16, ph + 76), (250, 250, 248, 255)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, 60), fill=(222, 224, 228))
        for k, col in enumerate(((236, 95, 85), (240, 190, 70), (98, 190, 90))): d.ellipse((16 + k * 26, 22, 32 + k * 26, 38), fill=col)
        d.rounded_rectangle((100, 13, im.width - 16, 47), 16, fill=(255, 255, 255))
        n = int(len(self.url) * prog(t, land, land + 0.35))
        d.text((118, 19), self.url[:n] + ("|" if n < len(self.url) else ""), font=V1.font("i7", 20), fill=(60, 60, 60))
        im.alpha_composite(page.resize((pw, ph)), (8, 68))
        for h in self.j["highlights"]:                  # hand-drawn box right after each highlight
            at = self.start + h["at"] + 0.12
            if t >= at:
                V1.hand_ellipse(im, 8 + (h["x"] + h["w"] / 2) * s, 68 + (h["y"] + h["h"] / 2) * s,
                                h["w"] / 2 * s + 14, h["h"] / 2 * s + 8, e_out(prog(q12(t), at, at + 0.35)))
        return im

R2 = Cap("R2", "en.wikipedia.org/wiki/2014_Indian_general_election", 4.60 - 2.43)
ECI = Cap("ECI", "eci.gov.in/statistical-reports", 13.04 - 2.43)
ADR = Cap("ADR", "adrindia.org/.../Lok_Sabha_2014_Vote_Share_Report.pdf", 16.16 - 2.87)
CAD = Cap("CAD", "constitutionofindia.net/debates/04-jan-1949", 22.46 - 2.43)
LC = Cap("LC", "lawcommissionofindia.nic.in/.../170th-report.pdf", 41.18 - 3.17)
R1_LAST = V2.r1_card(20.5)                               # Part 1a's research window, as it was left

# ---------- the pile (continues Part 1a's) ----------
OWNER = card("real1b/owner_modi2014.webp", 760, 560)
ASSEMBLY = card("real1b/Indian_Constituent_Assembly.JPG", 820, 600)
FILES = card("real1b/files_govt.jpg", 780, 580)
PILE = [  # entry time, card or capture, label, credit, rotation
    (-3.0, card("real/colombo_crowd.jpg"), "", "", 2.0),
    (-2.0, card("real/parl_deepak.jpg"), "", "", -1.5),
    (-1.0, R1_LAST, "SOURCE: WIKIPEDIA, BAHUJAN SAMAJ PARTY", "Lok Sabha results table, 2014 row", 1.0),
    (0.95, OWNER, "SAME ELECTION, 2014: BJP", "Photo: [credit to add, owner's pick]", -2.5),
    (2.20, (R2, 2.20), "SOURCE: WIKIPEDIA, 2014 INDIAN GENERAL ELECTION", "BJP: 31% of the votes -> 282 of 543 seats", 1.5),
    (10.60, (ECI, 10.60), "SOURCE: ELECTION COMMISSION OF INDIA", "eci.gov.in · statistical reports · 2014", -1.0),
    (13.76, (ADR, 13.76), "SOURCE: ADR, LOK SABHA 2014 REPORT (56 PAGES)", "Association for Democratic Reforms · p.3", 1.8),
    (20.55, (CAD, 20.55), "SOURCE: CONSTITUENT ASSEMBLY DEBATES, 4 JAN 1949", "constitutionofindia.net", -1.2),
    (33.65, ASSEMBLY, "THE CONSTITUENT ASSEMBLY OF INDIA (1946-50)", "Photo: public domain (Wikimedia Commons)", 2.2),
    (37.30, (LC, 37.30), "SOURCE: LAW COMMISSION OF INDIA, 170TH REPORT (1999)", "\"Reform of the Electoral Laws\" · p.10", -1.6),
    (43.10, FILES, "MEANWHILE, IN A GOVERNMENT OFFICE...", "Photo: Ganesh Dhamodkar, CC BY 2.0", 2.4),
]
def scale_for(cd): return min(LMAX[0] / cd.width, LMAX[1] / cd.height)
def pile_card(t, cd):
    return cd[0].window(t, cd[1]) if isinstance(cd, tuple) else cd

def draw_pile(cv, t, slide=1.0):
    live = [i for i, p in enumerate(PILE) if t >= p[0]]
    dx = -1000 * (1 - slide)
    for i in live[-3:]:
        at, cd, lb, cr, rot = PILE[i]; cd = pile_card(t, cd); s = scale_for(cd)
        x = prog(q12(t), at, at + 0.32); k = e_back(x) if x < 1 else 1
        depth = live[-1] - i
        cx = LEFT_C[0] - 60 * (1 - k) - depth * 18 + dx; cy = LEFT_C[1] - 240 * (1 - k) + depth * 10
        r = rot + 9 * (1 - k) + depth * 2.5 * (1 if i % 2 else -1)
        put(cv, cd, cx, cy, s * (1 + 0.12 * (1 - k)), r + wob(t, 50 + i, 0.25))
        if depth == 0 and k >= 1 and not isinstance(PILE[i][1], tuple) and i != 2:
            put(cv, TAPE[i % 3], cx - cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, 25, 1, False)
            put(cv, TAPE[(i + 1) % 3], cx + cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, -22, 1, False)
        if i == 8 and depth == 0 and t >= 34.0:          # "somebody in this room": a big hand-drawn ? on the photo
            put(cv, text("?", "marker", 200, RED), cx + 330, cy - 230, pop(t, 34.0, 0.2), 8 + wob(t, 81, 1.5), 1, False)
    at, cd, lb, cr, rot = PILE[live[-1]]
    if lb:
        put(cv, label(lb, 28), LEFT_C[0] - 20 + dx, 860, pop(t, max(at + 0.2, 0.9), 0.18), -1.5)
        put(cv, credit(cr), LEFT_C[0] + dx, 912, 1, 0, 1, False)

# ---------- the world of beat 1 (continues Part 1a's "0." scene, in 1920x1080 coordinates) ----------
CROP = (202, 0, 1518, 1080)                              # what the gag box shows of it (box aspect 780:640)
DUST = V2.DUST
CHAIR_S = V1.CHAIR.resize((72, 108), Image.LANCZOS)
TOWER = [np.random.default_rng(300 + k).random(2) for k in range(16)]
def lifter(t, strain):
    im = Image.new("RGBA", (300, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for sx in (-1, 1):                                   # legs, knees bent when straining
        d.line((150 + 30 * sx, 290, 150 + (55 + 15 * strain) * sx, 330, 150 + 40 * sx, 372), fill=INK, width=12, joint="curve")
        d.line((150 + 62 * sx, 170, 150 + 118 * sx, 110, 150 + 100 * sx, 20), fill=INK, width=12, joint="curve")   # arms up
    d.ellipse((60, 120, 240, 300), fill=(250, 246, 236), outline=INK, width=6)              # round paper body
    t31 = text("31%", "anton", 78, RED); im.alpha_composite(t31, (150 - t31.width // 2, 205 - t31.height // 2))
    d.ellipse((100, 40, 200, 140), fill=(250, 246, 236), outline=INK, width=6)               # head
    googly(d, 132, 86, 17, (0.1, -0.8) if strain > 0.3 else (0.5, 0.1), strain > 0.6); googly(d, 168, 86, 17, (0.1, -0.8) if strain > 0.3 else (0.5, 0.1), strain > 0.6)
    d.arc((128, 102, 172, 130), 200, 340, fill=INK, width=4) if strain > 0.3 else d.arc((128, 96, 172, 126), 20, 160, fill=INK, width=4)
    return im

def world1(t):
    """t = Part 1b time. Same coordinates as Part 1a's s_zero (frame 0 == its last frame)."""
    ta = TA0 + t
    cv = BG_CREAM.copy()
    sw = e_io(prog(t, 0.05, 0.75))                       # the spotlight swings to the right
    bx = 960 + 300 * sw; tx = 960 + 160 * sw
    dim = Image.new("L", (W, H), int(80 * sw)); ImageDraw.Draw(dim).polygon([(tx - 200, -10), (tx + 200, -10), (bx + 520, 900), (bx - 520, 900)], fill=0)
    ov = Image.new("RGBA", cv.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    o.polygon([(tx - 200, -10), (tx + 200, -10), (bx + 520, 900), (bx - 520, 900)], fill=(255, 236, 150, 110))
    o.ellipse((bx - 520, 850, bx + 520, 950), fill=(255, 236, 150, 140)); cv.alpha_composite(ov)
    d = ImageDraw.Draw(cv); d.line((0, 900, W, 900), fill=INK, width=5)
    # the elephant: still dizzy, scoots left, then stares at the lifter
    mv = e_io(prog(t, 0.35, 1.3)); sc = 1.15 - 0.30 * mv
    if t < 1.0: look = (math.cos(q12(ta) * 7) * 0.8, math.sin(q12(ta) * 7) * 0.8)
    else: look = (0.95, -0.5 if t > 5.5 else 0.1)
    el = elephant(sc, look=look, wide=True)
    ex = 760 - 300 * mv; ey = 900 - el.height / 2 + 30 * (1 - mv) + 10 * mv
    put(cv, el, ex, ey, 1, -7 * (1 - mv) + wob(ta, 21, 0.6), 1, False)
    if t < 1.1:                                          # dizzy stars fade out
        hx, hy = ex + 120 * sc / 1.15, ey - el.height / 2 - 10
        for j in range(4 - int(4 * prog(t, 0.5, 1.1))):
            a = q12(ta) * 5 + j * math.pi / 2; star(d, hx + 150 * math.cos(a), hy + 36 * math.sin(a), 22)
    put(cv, label("0 SEATS", int(54 - 10 * mv), INK), ex - 60 * sc / 1.15, ey + 30, 1, 10, 1, True)
    s0 = 1 - e_io(prog(t, 0.08, 0.35))                   # Part 1a's "0." and the typed aside leave
    if s0 > 0.02: put(cv, text("0.", "anton", 330, RED), 1500 + 200 * (1 - s0), 420, s0, -6 + wob(ta, 23, 1))
    al = 1 - prog(t, 0.0, 0.3)
    if al > 0.02: put(cv, text("(the elephant would like a word.)", "type", 52, INK), 960, 1000, 1, 0, al, False)
    if t >= 1.0 and t < 8.0: sweat(d, ex + 120, ey - 60 + 6 * (int(q12(t) * 12) % 3), 1.0)
    # the 31% lifter walks into the light, lifts a tower of chairs
    if t >= 2.45:
        wk = e_out(prog(q12(t), 2.45, 3.1)); lx = 1600 - 420 * wk
        lift = e_out(prog(q12(t), 6.78, 7.9)); strain = prog(t, 6.6, 7.0) * (1 - prog(t, 8.2, 8.5))
        n = int(len(TOWER) * lift)
        for k in range(n):                               # a teetering tower (goes out of the top)
            r = TOWER[k]; wob_x = (k ** 1.2) * 1.3 * math.sin(q12(t) * 3 + 0.4) * (0.4 + 0.6 * strain)
            put(cv, CHAIR_S, lx + (r[0] - 0.5) * 30 + wob_x * 2, 700 - 62 * k, 1, (r[1] - 0.5) * 26, 1, False)
        li = lifter(t, strain); put(cv, li, lx, 900 - li.height / 2 + 8 - 6 * (int(q12(t) * 12) % 2) * strain, 1, wob(t, 33, 1.5), 1, False)
        if t >= 7.0:
            cnt = int(282 * e_out(prog(t, 7.0, 7.9)))
            put(cv, label(f"{cnt} SEATS", 46, RED), lx + 165, 420, pop(t, 7.0, 0.18), 5)
        if t >= 7.48: put(cv, label("MAJORITY  ✓", 38, GREEN), lx + 170, 500, pop(t, 7.48, 0.18), -3)
        if t >= 7.95:
            s = "(on its own.)"; m = int(len(s) * prog(t, 7.95, 8.5))
            put(cv, text(s[:m], "type", 50, INK), lx - 300, 300, 1, 0, 1, False)
        if 5.6 <= t < 9.0 and strain > 0.5: sweat(d, lx + 60, 660 + 5 * (int(q12(t) * 12) % 3), 0.9)
    if t >= 8.9:                                          # in the owner's pause: silence, just a look
        put(cv, bubble("...282??", 46, "right"), ex + 40, ey - 330, pop(t, 8.9, 0.2), -3, 1, False)
    if t >= 9.5: put(cv, label("SAME ELECTION. SAME RULES.", 40, YEL, INK), 860, 1000, pop(t, 9.5, 0.2), -2)
    return cv

def g_world1(t):
    return world1(t).crop(CROP).resize((BW, BH), Image.LANCZOS)

# ---------- gags in the box (780 x 640) ----------
FLOOR = BH - 60
def deerstalker(d, x, y, s):
    d.pieslice((x - 70 * s, y - 70 * s, x + 70 * s, y + 50 * s), 180, 360, fill=(150, 120, 80), outline=INK, width=4)
    d.polygon([(x - 90 * s, y - 10 * s), (x + 90 * s, y - 10 * s), (x + 70 * s, y + 6 * s), (x - 70 * s, y + 6 * s)], fill=(130, 100, 64), outline=INK)
    for k in range(-3, 4): d.line((x + k * 18 * s, y - 60 * s + abs(k) * 8 * s, x + k * 18 * s, y - 10 * s), fill=(110, 84, 54), width=2)
    d.ellipse((x - 9 * s, y - 80 * s, x + 9 * s, y - 62 * s), fill=(130, 100, 64), outline=INK, width=2)

def magnifier(c, x, y, r, inner=None):
    ov = Image.new("RGBA", c.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    o.line((x + r * 0.7, y + r * 0.7, x + r * 1.7, y + r * 1.9), fill=BROWN, width=int(r * 0.28))
    o.ellipse((x - r, y - r, x + r, y + r), fill=(200, 230, 250, 90), outline=INK, width=8)
    c.alpha_composite(ov)
    if inner is not None: put(c, inner, x, y, 1, 0, 1, False)
    ImageDraw.Draw(c).arc((x - r * 0.7, y - r * 0.7, x + r * 0.2, y + r * 0.2), 190, 250, fill=(255, 255, 255), width=6)

def book(w, h, col, title, sub=""):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 8, w - 1, h - 1), fill=(244, 240, 228), outline=INK, width=3)                # pages
    d.rounded_rectangle((0, 0, w - 8, h - 10), 8, fill=col, outline=INK, width=4)
    t1 = text(title, "i9", int(w / 9), (255, 255, 255), 0); im.alpha_composite(t1, ((w - 8 - t1.width) // 2, h // 3 - t1.height // 2))
    if sub: t2 = text(sub, "i7", int(w / 14), (255, 255, 255), 0); im.alpha_composite(t2, ((w - 8 - t2.width) // 2, h // 3 + 30))
    return im
ADR_BOOK = book(260, 330, (40, 90, 160), "ADR", "LOK SABHA 2014")
CAD_BOOK = book(300, 360, (110, 70, 40), "DEBATES", "CONSTITUENT ASSEMBLY · 1949")
NUMS = ["31.3%", "282", "0", "2,29,46,182", "543", "4.19%", "17.2 cr", "66.4%"]
CUPS = [(470, 0), (520, 4), (430, 8), (560, -3), (495, 2)]
def chai(d, x, y):
    d.polygon([(x - 20, y - 46), (x + 20, y - 46), (x + 15, y), (x - 15, y)], fill=(240, 235, 225), outline=INK)
    d.rectangle((x - 18, y - 42, x + 18, y - 30), fill=(196, 140, 90))
    for k in range(2): d.arc((x - 12 + k * 12, y - 80, x + 2 + k * 12, y - 48), 200, 340, fill=(150, 150, 150), width=2)

def g_detective(t):
    c = blank(); d = ImageDraw.Draw(c)
    d.rectangle((0, FLOOR - 10, BW, BH), fill=(186, 140, 96)); d.line((0, FLOOR - 10, BW, FLOOR - 10), fill=INK, width=4)   # desk top
    up = e_back(prog(q12(t), 10.45, 10.85))
    el = elephant(0.62, look=(0.9, 0.4) if t < 20.5 else (0.6, -0.2), wide=t >= 22.4)
    ex, ey = 230, FLOOR - el.height / 2 + 10 + 260 * (1 - up)
    put(c, el, ex, ey, 1, wob(t, 91, 1.0), 1, False); d = ImageDraw.Draw(c)
    deerstalker(d, ex + 40, ey - el.height / 2 + 30, 0.9)
    if 13.0 <= t < 14.3:                                 # the numbers fly past
        for k, s in enumerate(NUMS):
            x = BW + 100 - (q12(t) - 13.0 - k * 0.08) * 1100; y = 90 + (k * 67) % 300
            if -200 < x < BW + 200: put(c, label(s, 30, [INK, RED, BLUE][k % 3]), x, y, 1, wob(t, 100 + k, 6), 1, True)
    if t >= 13.76:                                       # the 56-page ADR report
        k = e_back(prog(q12(t), 13.76, 14.05)); bx, by = 540, FLOOR - 165 - 300 * (1 - k)
        put(c, ADR_BOOK, bx, by, 1, -4, 1, True)
        pg = 1 + int(55 * prog(t, 14.0, 19.0))
        put(c, label(f"p. {pg} / 56", 34, YEL, INK), bx, by - 210, pop(t, 14.0, 0.18), 3)
        if 14.0 <= t < 19.0:                              # pages riffle
            for j in range(3):
                a = ((q12(t) * 6 + j / 3) % 1) * math.pi
                d.polygon([(bx + 2, by - 150), (bx + 2 + 120 * math.cos(a), by - 150 - 40 * math.sin(a)),
                           (bx + 2 + 120 * math.cos(a), by + 140 - 40 * math.sin(a)), (bx + 2, by + 150)], fill=(250, 248, 240), outline=INK)
        for j, (cx_, rot) in enumerate(CUPS):            # chai cups pile up: it's a long read
            if t >= 15.0 + j * 0.9: chai(d, 120 + j * 55 if j < 3 else 640 + (j - 3) * 50, FLOOR - 12)
    if 18.8 <= t < 20.4: put(c, bubble("...page 56. done.", 30, "left"), 330, 120, pop(t, 18.8, 0.18), 2, 1, False)
    if t >= 20.55:                                       # the 1949 debates thump down, dust everywhere
        k = e_back(prog(q12(t), 20.55, 20.85)); put(c, CAD_BOOK, 560, FLOOR - 190 - 320 * (1 - k), 1, 3, 1, True)
        if t >= 22.40:
            kk = prog(q12(t), 22.40, 23.3); ov = Image.new("RGBA", c.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
            for j, r in enumerate(V2.DUST):
                px = 560 + (r[0] - 0.5) * 520 * (0.4 + kk); py = FLOOR - 200 - r[1] * 160 * kk; rr = 16 + 46 * kk * r[2]
                o.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(214, 204, 184, int(230 * (1 - kk))), outline=INK + (int(140 * (1 - kk)),), width=3)
            c.alpha_composite(ov)
        if t >= 22.6: put(c, bubble("AAA-CHOO!", 44, "left"), 300, 110, pop(t, 22.6, 0.15), -6 + wob(t, 95, 3), 1, False)
        put(c, label("1949", 40, RED), 680, FLOOR - 330 - 320 * (1 - k), pop(t, 22.46, 0.18), 8)
    magnifier(c, ex + 190, ey - 30 + 6 * math.sin(q12(t) * 4), 52)
    return c, "THE INVESTIGATION"

def g_accident(t):
    c = blank(); d = ImageDraw.Draw(c)
    k = e_back(prog(q12(t), 24.3, 24.65)); ox, oy = 150, int(40 + 600 * (1 - k))
    d.rounded_rectangle((ox, oy, ox + 480, oy + 560), 14, fill=(150, 110, 70), outline=INK, width=5)            # clipboard
    d.rectangle((ox + 24, oy + 40, ox + 456, oy + 544), fill=(252, 250, 244), outline=INK, width=3)
    d.rounded_rectangle((ox + 170, oy - 14, ox + 310, oy + 34), 8, fill=(170, 170, 176), outline=INK, width=4)
    c.alpha_composite(text("ACCIDENT REPORT", "i9", 40, INK, 0), (ox + 52, oy + 70))
    c.alpha_composite(text("Form 2014-B  ·  Lok Sabha", "i7", 20, (110, 110, 110), 0), (ox + 54, oy + 124))
    for j, ln in enumerate(["Party: the elephant", "Votes: 2,29,46,182", "Seats: 0"]):
        c.alpha_composite(text(ln, "type", 28, INK, 0), (ox + 54, oy + 170 + j * 44))
    c.alpha_composite(text("Was this an accident?", "i7", 30, INK, 0), (ox + 54, oy + 320))
    for j, s in enumerate(["YES", "NO"]):
        bx = ox + 70 + j * 200; by = oy + 380
        d.rectangle((bx, by, bx + 44, by + 44), outline=INK, width=4); c.alpha_composite(text(s, "i9", 34, INK, 0), (bx + 60, by + 2))
    hover = 26.0 <= t < 27.1                              # in the owner's pause the pen hovers: yes... no...
    px = ox + 92 + (200 if (int(q12(t) * 3) % 2 or t >= 27.1) else 0) if hover or t >= 27.1 else ox + 400
    if t >= 27.1:
        x = e_out(prog(q12(t), 27.1, 27.4)); bx, by = ox + 270, oy + 380
        pts = [(bx + 6, by + 22), (bx + 18, by + 38), (bx + 52, by - 14)]
        seg = pts[:1 + int(2 * x)] + ([(pts[1][0] + (pts[2][0] - pts[1][0]) * (x * 2 - 1), pts[1][1] + (pts[2][1] - pts[1][1]) * (x * 2 - 1))] if x > 0.5 else [])
        if len(seg) > 1: d.line(seg, fill=RED, width=9, joint="curve")
    if t >= 25.0:                                        # the pen
        py = oy + 360 - (14 if hover and int(q12(t) * 6) % 2 else 0)
        d.polygon([(px, py + 40), (px + 10, py + 10), (px + 120, py - 90), (px + 130, py - 80), (px + 20, py + 20)], fill=YEL, outline=INK)
    if t >= 27.32: put(c, label("NOT AN ACCIDENT", 56, RED), ox + 250, oy + 480, pop(t, 27.32, 0.14), -12 + wob(t, 97, 1), 1, True)
    el = elephant(0.36, look=(0.6, -0.6), wide=t >= 27.3)
    _paste(c, el, BW - el.width + 40, BH - el.height + 40)
    return c, "THE FINDING"

GEARS = [(250, 280, 70, 1), (360, 330, 50, -1.4), (300, 400, 40, 1.8)]
DROPS = [np.random.default_rng(500 + k).random(3) for k in range(40)]
def gear(d, x, y, r, a):
    pts = []
    for k in range(24):
        rr = r if k % 2 == 0 else r * 0.8; aa = a + k * math.pi / 12; pts.append((x + rr * math.cos(aa), y + rr * math.sin(aa)))
    d.polygon(pts, outline=(255, 255, 255), width=3); d.ellipse((x - r * 0.25, y - r * 0.25, x + r * 0.25, y + r * 0.25), outline=(255, 255, 255), width=3)

def g_blueprint(t):
    c = Image.new("RGBA", (BW, BH), BLUEPR + (255,)); d = ImageDraw.Draw(c); WH = (255, 255, 255)
    for x in range(0, BW, 30): d.line((x, 0, x, BH), fill=(60, 100, 160), width=1)
    for y in range(0, BH, 30): d.line((0, y, BW, y), fill=(60, 100, 160), width=1)
    draw = prog(t, 29.2, 30.4)                            # the drawing draws itself
    c.alpha_composite(text("SYSTEM DESIGN", "i9", 40, WH, 0), (30, 22)); c.alpha_composite(text("FIRST PAST THE POST · since 1951", "type", 24, WH, 0), (32, 72))
    if draw > 0.1: d.polygon([(220, 130), (420, 130), (350, 210), (290, 210)], outline=WH, width=4); c.alpha_composite(text("VOTES IN", "i7", 22, WH, 0), (432, 150))
    if draw > 0.35: d.rectangle((180, 210, 460, 460), outline=WH, width=4)
    if draw > 0.5:
        for gx, gy, gr, sp in GEARS: gear(d, gx, gy, gr, q12(t) * sp * 2)
    if draw > 0.7:
        d.line((460, 300, 620, 380), fill=WH, width=4); d.line((460, 340, 600, 420), fill=WH, width=4)      # chute right: seats
        d.line((180, 380, 90, 470), fill=WH, width=4); d.line((180, 420, 120, 480), fill=WH, width=4)       # chute left: bin
        d.rectangle((40, 470, 190, 590), outline=WH, width=4); c.alpha_composite(text("WASTED", "i9", 26, RED, 0), (62, 520))
        c.alpha_composite(text("SEATS", "i9", 26, YEL, 0), (600, 570))
    if t >= 30.2:                                        # votes rain in: most fall into the bin, a few pile up as seats
        for k, r in enumerate(DROPS):
            ph = (q12(t) - 30.2 - r[0] * 1.5) / 1.1
            if ph < 0: continue
            ph = ph % 1; win = k % 3 == 0
            if ph < 0.4: x, y = 320 + (r[1] - 0.5) * 120, 60 + ph / 0.4 * 160
            elif win: x, y = 460 + (ph - 0.4) / 0.6 * 170, 300 + (ph - 0.4) / 0.6 * 250
            else: x, y = 180 - (ph - 0.4) / 0.6 * 90 + r[2] * 30, 380 + (ph - 0.4) / 0.6 * 180
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=YEL if win else (230, 230, 240), outline=INK)
        h = 30 + 60 * prog(t, 30.2, 32.5); d.polygon([(560, 600), (720, 600), (640, 600 - h)], fill=YEL, outline=INK)
    if t >= 31.14: put(c, label("WORKING AS DESIGNED  ✓", 40, GREEN), BW / 2 + 60, 250, pop(t, 31.14, 0.16), -8 + wob(t, 99, 1))
    if t >= 30.0:
        el = elephant(0.3, look=(-0.7, 0.7), wide=True); _paste(c, el, 230, int(BH - el.height - 40 + 20 * (1 - prog(t, 30.0, 30.4))))
    return c, "THE BLUEPRINT"

def g_who(t):
    c = blank(); d = ImageDraw.Draw(c)
    k = e_back(prog(q12(t), 33.65, 34.0)); px, py = 300, int(320 - 500 * (1 - k))
    pw, ph = 380, 500
    d.rectangle((px - pw / 2, py - ph / 2, px + pw / 2, py + ph / 2), fill=(232, 214, 170), outline=INK, width=5)  # sepia poster
    d.rectangle((px - pw / 2 + 14, py - ph / 2 + 14, px + pw / 2 - 14, py + ph / 2 - 14), outline=(140, 100, 60), width=2)
    c.alpha_composite(text("WHO WAS HE?", "anton", 64, INK, 0), (int(px - 150), int(py - ph / 2 + 30)))
    d.ellipse((px - 60, py - 120, px + 60, py), fill=(60, 50, 44)); d.pieslice((px - 130, py - 10, px + 130, py + 210), 180, 360, fill=(60, 50, 44))  # silhouette
    put(c, text("?", "anton", 150, (232, 214, 170)), px, py - 40, 1, 0, 1, False)
    c.alpha_composite(text("ARGUED AGAINST IT · 1949", "i9", 22, INK, 0), (int(px - 150), int(py + 120)))
    c.alpha_composite(text("(answer: later in this video)", "type", 20, (90, 70, 50), 0), (int(px - 150), int(py + 165)))
    for sx in (-1, 1): put(c, TAPE[1 + sx], px + sx * 150, py - ph / 2 + 4, 0.5, 20 * sx, 1, False)
    el = elephant(0.40, look=(-0.8, -0.4)); ex = BW - 120; ey = BH - el.height / 2 - 30
    put(c, el, ex, ey, 1, wob(t, 101, 1), 1, False); d = ImageDraw.Draw(c)
    deerstalker(d, ex + 25, ey - el.height / 2 + 25, 0.6)
    magnifier(c, px + 2, py - 50 + 8 * math.sin(q12(t) * 3), 64)
    return c, "THE MYSTERY"

SPARK = [np.random.default_rng(700 + k).random(3) for k in range(12)]
def toolbox(open_):
    im = Image.new("RGBA", (360, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 110, 340, 290), 16, fill=RED, outline=INK, width=6)
    d.arc((120, 60, 240, 160), 180, 360, fill=INK, width=12)
    if open_: d.polygon([(20, 110), (340, 110), (300, 40), (60, 40)], fill=(170, 30, 25), outline=INK)
    else: d.rectangle((14, 100, 346, 130), fill=(170, 30, 25), outline=INK, width=5)
    t1 = text("THE FIX", "anton", 64, (255, 255, 255)); im.alpha_composite(t1, (180 - t1.width // 2, 140))
    t2 = text("Law Commission · 1999", "i7", 18, (255, 240, 220)); im.alpha_composite(t2, (180 - t2.width // 2, 226))
    return im
BOX_SHUT, BOX_OPEN = toolbox(False), toolbox(True)
def g_fix(t):
    c = blank(); ov = Image.new("RGBA", c.size, (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
    k = e_back(prog(q12(t), 37.4, 37.8)); bx, by = 480, FLOOR - 140 - 500 * (1 - k)
    opn = t >= 41.18
    if opn:                                              # light beams out of the box
        for j in range(7):
            a = -math.pi / 2 + (j - 3) * 0.22 + 0.05 * math.sin(q12(t) * 5 + j)
            o.polygon([(bx, by - 60), (bx + 600 * math.cos(a - 0.06), by - 60 + 600 * math.sin(a - 0.06)), (bx + 600 * math.cos(a + 0.06), by - 60 + 600 * math.sin(a + 0.06))], fill=(255, 236, 150, 120))
    c.alpha_composite(ov); d = ImageDraw.Draw(c)
    d.line((0, FLOOR, BW, FLOOR), fill=INK, width=4)
    put(c, BOX_OPEN if opn else BOX_SHUT, bx, by, 1, wob(t, 103, 1.2), 1, True)
    if opn: put(c, label("+25% SEATS, FILLED BY VOTE SHARE", 30, GREEN), bx, 110, pop(t, 41.3, 0.18), -3)
    for j, r in enumerate(SPARK):                        # sparkle
        if t >= 38.0 + r[0] * 0.5 and (int(q12(t) * 12) + j) % 3: star(d, bx + (r[1] - 0.5) * 420, by - 160 + (r[2] - 0.5) * 220, 10 + 8 * r[0], (255, 255, 255))
    hop = 16 * abs(math.sin(q12(t) * 8)) if t >= 39.5 else 0
    el = elephant(0.42, look=(0.9, -0.3), wide=True); ex, ey = 130, FLOOR - el.height / 2 - hop
    put(c, el, ex, ey, 1, wob(t, 105, 1), 1, False); d = ImageDraw.Draw(c)
    if t >= 39.6:
        for j in range(2): star(d, ex + 40 + j * 46, ey - 70, 16, YEL)      # starry eyes, a little hope
    if t >= 40.0: put(c, bubble("a FIX?!", 36, "left"), ex + 120, ey - 170, pop(t, 40.0, 0.18), 4, 1, False)
    return c, "THE FIX"

WEBS = [(0, 0, 1), (BW, 0, -1)]
def g_shelf(t):
    c = blank(); d = ImageDraw.Draw(c)
    sy = 250
    d.rectangle((40, sy, BW - 40, sy + 24), fill=(150, 110, 70), outline=INK, width=4)        # the shelf
    for x in (90, BW - 90): d.polygon([(x - 8, sy + 24), (x + 8, sy + 24), (x + 30, sy + 80), (x + 14, sy + 80)], fill=(120, 84, 50), outline=INK)
    for j in range(5):                                   # dusty old files already on it
        d.rectangle((60 + j * 40, sy - 150 + (j % 2) * 20, 96 + j * 40, sy), fill=[(200, 180, 140), (180, 160, 120)][j % 2], outline=INK, width=3)
    up = e_io(prog(q12(t), 43.2, 44.5)); bx = 480 + 0 * up; by = FLOOR - 140 - (FLOOR - 140 - (sy - 105)) * up
    tilt = 8 * math.sin(up * math.pi)
    put(c, BOX_SHUT.resize((260, 216)), bx, by, 1, tilt, 1, True)
    if t >= 43.2 and up < 1:                             # a paper hand pushes it up
        _paste(c, V2.HAND.rotate(90, expand=True).resize((110, 330)), int(bx - 40), int(by + 100))
    dust = prog(t, 44.55, 45.8)
    if dust > 0:
        ov = Image.new("RGBA", c.size, (190, 180, 160, 0)); o = ImageDraw.Draw(ov)
        o.rectangle((bx - 130, by - 108, bx + 130, by + 108), fill=(190, 180, 160, int(150 * dust))); c.alpha_composite(ov); d = ImageDraw.Draw(c)
        for (wx, wy, sx) in WEBS:                         # cobwebs grow in the corners
            n = int(6 * dust)
            for j in range(1, n + 1): d.arc((wx - j * 26, wy - j * 26, wx + j * 26, wy + j * 26), 0 if sx > 0 else 90, 90 if sx > 0 else 180, fill=(120, 120, 120), width=2)
            for a in range(4): d.line((wx, wy, wx + sx * 170 * math.cos(a * 0.5), 170 * math.sin(a * 0.5)), fill=(120, 120, 120), width=2)
        spy = 40 + 160 * e_out(prog(q12(t), 44.8, 45.6)); d.line((BW - 200, 0, BW - 200, spy), fill=(90, 90, 90), width=2)
        d.ellipse((BW - 214, spy, BW - 186, spy + 26), fill=INK)
        for j in range(4): d.line((BW - 214 + 4, spy + 6 + j * 5, BW - 228, spy + j * 7), fill=INK, width=2); d.line((BW - 190, spy + 6 + j * 5, BW - 172, spy + j * 7), fill=INK, width=2)
    if t >= 43.9:
        yrs = ["1999", "2004", "2009", "2014", "2019", "2024", "TODAY"]
        y = yrs[min(6, int(prog(t, 43.9, 45.2) * 7))]
        put(c, label(y, 54, INK if y != "TODAY" else RED), 600, 420, 1, 4, 1, True)
    if t >= 44.54: put(c, label("STILL ON THE SHELF.", 40, YEL, INK), 470, 560, pop(t, 44.54, 0.15), -3)
    el = elephant(0.34, look=(0.5, -0.95)); _paste(c, el, 30, BH - el.height - 20)
    return c, "THE SHELF"

GAGS = [(0.0, g_world1, "SAME ELECTION, 2014"), (10.42, g_detective, None), (24.30, g_accident, None),
        (29.15, g_blueprint, None), (33.60, g_who, None), (37.30, g_fix, None), (43.10, g_shelf, None)]
def gag_at(t):
    i = max(k for k, g in enumerate(GAGS) if t >= g[0]); s, g, tab = GAGS[i]
    r = g(t); return (r, tab) if not isinstance(r, tuple) else r

def draw_box(cv, t):
    content, tab = gag_at(t)
    i = max(k for k, g in enumerate(GAGS) if t >= g[0])
    if i > 0 and t < GAGS[i][0] + 0.3:                   # paper swap: the new sheet slides down over the old one
        prev, _ = GAGS[i - 1][1](t), None
        prev = prev[0] if isinstance(prev, tuple) else prev
        x = e_out(prog(t, GAGS[i][0], GAGS[i][0] + 0.3)); base = prev.copy()
        base.alpha_composite(content.crop((0, int(BH * (1 - x)), BW, BH)), (0, 0)); content = base
    fr = Image.new("RGBA", (BW + 20, BH + 20), INK + (255,)); fr.alpha_composite(content, (10, 10))
    put(cv, fr, BOX_C[0], BOX_C[1], 1, 1.2 + wob(t, 60, 0.2))
    tb = label(tab, 26, YEL, INK); put(cv, tb, BOX_C[0] - BW / 2 + tb.width / 2 + 10, BOX_C[1] - BH / 2 - 34, 1, 1.2, 1, True)

# ---------- scenes ----------
def s_turn(t):                                           # 0 - 0.85: Part 1a's last frame shrinks into the gag box
    w = world1(t); k = e_io(prog(t, 0.25, 0.85))
    if k <= 0: return w
    cv = BG_KRAFT.copy(); draw_pile(cv, max(t, 0.0), slide=k)
    crop = [a + (b - a) * k for a, b in zip((0, 0, W, H), CROP)]
    dw, dh = int(W + (BW + 20 - W) * k), int(H + (BH + 20 - H) * k)
    im = w.crop(tuple(int(v) for v in crop)).resize((dw, dh), Image.LANCZOS)
    b = int(10 * k)
    if b: fr = Image.new("RGBA", (dw, dh), INK + (255,)); fr.alpha_composite(im.crop((b, b, dw - b, dh - b)), (b, b)); im = fr
    cx, cy = W / 2 + (BOX_C[0] - W / 2) * k, H / 2 + (BOX_C[1] - H / 2) * k
    put(cv, im, cx, cy, 1, 1.2 * k, 1, k > 0.6)
    return cv

def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t); return cv

def s_card(t):                                           # 44.95 -> : CHAPTER 1 card (racecourse), drops over the desk
    k = e_back(prog(q12(t), 44.95, 45.3), 1.2)
    cd = BG_CREAM.copy(); d = ImageDraw.Draw(cd)
    d.rectangle((0, 820, W, H), fill=GREEN); d.line((0, 820, W, 820), fill=INK, width=5)                 # turf
    for x in range(-40, W, 160): d.rectangle((x, 700, x + 18, 830), fill=(250, 250, 250), outline=INK, width=3)
    d.rectangle((0, 712, W, 736), fill=(250, 250, 250), outline=INK, width=3)                           # the rail
    px = 1500; d.rectangle((px - 14, 330, px + 14, 830), fill=(250, 250, 250), outline=INK, width=4)    # the finishing post
    d.ellipse((px - 120, 180, px + 120, 420), fill=(250, 250, 250), outline=INK, width=6)
    for j in range(6): d.pieslice((px - 120, 180, px + 120, 420), j * 60, j * 60 + 30, fill=RED)
    d.ellipse((px - 70, 230, px + 70, 370), fill=(250, 250, 250), outline=INK, width=4)
    cd.alpha_composite(text("WINNING", "i9", 26, INK, 0), (px - 58, 270)); cd.alpha_composite(text("POST", "i9", 26, INK, 0), (px - 34, 302))
    put(cd, label("CHAPTER 1", 40, YEL, INK), 330, 170, 1, -3, 1, True)
    put(cd, text("FIRST PAST", "anton", 190, INK), 560, 330, 1, -2, 1, False)
    put(cd, text("THE POST", "anton", 190, RED), 520, 515, 1, -2, 1, False)
    if t >= 45.5:
        s = "(how 31% of the votes wins a majority)"; n = int(len(s) * prog(t, 45.5, 46.3))
        if n: put(cd, text(s[:n], "type", 46, INK), 560, 650, 1, 0, 1, False)
    el = elephant(0.5, look=(0.95, -0.2)); ex = 160; put(cd, el, ex, 820 - el.height / 2 + 10, 1, wob(t, 107, 0.8), 1, False)
    put(cd, label("0", 40, (250, 250, 250), INK), ex + 10, 820 - el.height / 2 + 40, 1, 6, 1, True)     # race bib "0"
    cv = s_desk(t); put(cv, cd, W / 2, H / 2 - (1 - k) * (H + 40), 1, 2 * (1 - k), 1, True)
    return cv

SCENES = [(0, s_turn), (0.85, s_desk), (44.95, s_card)]
def frame(t):
    cv = [f for s, f in SCENES if t >= s][-1](t).copy(); cv.alpha_composite(GRAIN); return cv.convert("RGB")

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

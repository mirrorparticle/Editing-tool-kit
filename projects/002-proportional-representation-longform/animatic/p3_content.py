#!/usr/bin/env python3
"""Part 3 CONTENT animatic: CHAPTER 4 · 1949 (VO "Voice_over_part_3", 124.68 s, voice 0.44-123.56: no trim needed).
Owner (2026-12-04): "make it a bit funkier this time visually. More quirk. Break patterns and get back to patterns.
Do something that is unexpected but relevant."  -> EDITOR'S CUT:
  BREAK  the 2b case file opens -> a film-leader countdown -> 1949 plays as an old sepia NEWSREEL (flicker, scratches,
         gate weave, intertitles, Art-Deco sunburst title). The three reasons = three BOXING ROUNDS (bell, round cards).
         "He lost." = a hard cut to black and one red stamp.
  BACK   "But here's the part almost nobody mentions" -> THE END card, the film JAMS and BURNS through to our colour
         desk (box + evidence pile): the detective elephant shows PR was USED (Rajya Sabha, President, Vice-President).
  TONE   Ambedkar's quote: everything quiet, a dignified card with his (public-domain) portrait; the quote VERBATIM.
  CALL   back to Part 1a's elephant: 2 crore votes, VALUE?
Research windows stay in modern colour even inside the newsreel (the human researching NOW, looking at 1949).

  python3 p3_content.py --assets <dir> --out content_3.mp4 [--from 0 --to 124.68] [--still a,b --still-out f_{}.png]
"""
import math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import p2b_content as P2B
from p2b_content import (P2A, V1, P1B, arg, W, H, FPS, INK, RED, text, label, credit, bordered, q12, clamp, prog, e_out,
                         e_io, e_back, wob, put, pop, YEL, googly, bubble, sweat, star, elephant, fit, BW, BH, BOX_C, blank,
                         TAPE, BG_CREAM, BG_KRAFT, GRAIN, LEFT_C, GREY, GOLD, WHITE, person, ground)
A = arg("assets"); OUT = arg("out", "content_3.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 124.68))
TC3 = 1789 / 30                                           # Part 2b's last frame
GREEN = (60, 150, 80)
rng0 = np.random.default_rng(1949)

# ---------- the NEWSREEL look ----------
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - 0.55 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)).clip(0.25, 1)
CORNER = np.ones((H, W), np.float32); cm = Image.new("L", (W, H), 0); ImageDraw.Draw(cm).rounded_rectangle((40, 30, W - 40, H - 30), 70, fill=255)
CORNER = np.asarray(cm).astype(np.float32) / 255
def newsreel(img, t, strength=1.0):
    n = int(q12(t) * 12); r = np.random.default_rng(n)
    a = np.asarray(img.convert("L")).astype(np.float32)
    a = a * (1 + 0.06 * r.standard_normal()) + 6 * r.standard_normal()          # flicker
    dx, dy = int(r.integers(-3, 4)), int(r.integers(-2, 3)); a = np.roll(np.roll(a, dy, 0), dx, 1)   # gate weave
    a = a * VIG
    for _ in range(r.integers(0, 3)):                                            # scratches
        x = int(r.integers(80, W - 80)); a[:, x:x + 2] = np.clip(a[:, x:x + 2] + 70, 0, 255)
    for _ in range(r.integers(2, 7)):                                            # dust
        x, y = int(r.integers(60, W - 60)), int(r.integers(60, H - 60)); a[y:y + 5, x:x + 4] *= 0.3
    rgb = np.stack([a * 1.04 + 14, a * 0.93 + 4, a * 0.74 - 4], 2).clip(0, 255)
    rgb = rgb * CORNER[..., None]
    out = Image.fromarray(rgb.astype(np.uint8)).convert("RGBA")
    if strength < 1: out = Image.blend(img.convert("RGBA"), out, strength)
    return out
def paper(): return BG_CREAM.copy()
def intertitle(lines, sizes=None):
    cv = Image.new("RGBA", (W, H), (22, 20, 18, 255)); d = ImageDraw.Draw(cv)
    d.rectangle((260, 190, W - 260, H - 190), outline=(230, 220, 200), width=6); d.rectangle((285, 215, W - 285, H - 215), outline=(230, 220, 200), width=2)
    for k in range(4): d.line((260 + (W - 520) * (k % 2), 190 + (H - 380) * (k // 2), 260 + (W - 520) * (k % 2) + (60 if k % 2 == 0 else -60), 190 + (H - 380) * (k // 2)), fill=(230, 220, 200), width=6)
    y = H / 2 - (len(lines) - 1) * 70
    for i, s in enumerate(lines):
        put(cv, text(s, "anton", (sizes or [96] * 9)[i], (236, 228, 210)), W / 2, y + i * 140, 1, 0, 1, False)
    return cv

# ---------- research windows ----------
def warped(name, url, keys, crop=None): return P2B.warped(name, url, keys, crop)
CAD = "constitutionofindia.net/debates/04-jan-1949/"
P3A = warped("P3A", CAD, [(8.30, 0), (12.30, 3.13), (14.0, 4.9)])
P3B = warped("P3B", CAD, [(22.70, 0), (24.60, 3.17), (26.6, 4.93)])
P3C = warped("P3C", CAD, [(81.24, 0), (85.22, 3.17), (86.4, 4.93)])
P3D = warped("P3D", "constitutionofindia.net/articles/article-80-composition-of-the-council-of-states/", [(86.56, 0), (88.80, 3.17), (90.5, 4.93)])
P3E = warped("P3E", "constitutionofindia.net/articles/article-55-manner-of-election-of-president/", [(90.82, 0), (91.90, 3.17), (93.4, 4.93)])
R6 = warped("R6", "constitutionofindia.net/debates/25-nov-1949/", [(102.58, 0), (111.0, 2.53), (113.0, 3.8)])
def cap_overlay(cv, cap, land, t, cx, cy, s=0.78, rot=-2.0, out_at=None):
    if t < land: return
    k = e_back(prog(q12(t), land, land + 0.32)); o = 0 if out_at is None else e_io(prog(t, out_at, out_at + 0.3))
    if o >= 1: return
    win = cap.window(t, land); put(cv, win, cx + 900 * o, cy + 200 * (1 - k), s * (0.9 + 0.1 * k), rot + 6 * (1 - k), 1, True)

CA = Image.open(f"{A}/real1b/Indian_Constituent_Assembly.JPG").convert("RGB")
PARL = Image.open(f"{A}/real/parl_deepak.jpg").convert("RGB")
AMB = Image.open(f"{A}/real3/ambedkar.jpg").convert("RGB")
def kenburns(im, t, t0, dur, z0=1.0, z1=1.12, d=(0.0, 0.0)):
    x = e_io(clamp((t - t0) / dur)); z = z0 + (z1 - z0) * x; iw, ih = im.size; r = max(W / iw, H / ih)
    cw, ch = W / (r * z), H / (r * z); cx = iw / 2 + d[0] * iw * x; cy = ih / 2 + d[1] * ih * x
    return im.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")

# ---------- 0 - 4.5 : the case file opens -> film leader -> newsreel title ----------
def s_open(t):
    base = P2B.s_desk(TC3 + t)
    if t < 0.4: return base
    z = e_io(prog(t, 0.4, 2.2)); s = 1 + 5.5 * z                     # push into the case file on the pile
    cx = W / 2 + (LEFT_C[0] - W / 2) * z; cy = H / 2 + (LEFT_C[1] - H / 2) * z
    cw, ch = W / s, H / s; im = base.resize((W, H), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2))
    if t > 1.9:                                                        # the folder cover swings open
        k = e_io(prog(t, 1.9, 2.3)); lead = leader(t)
        wv = int(W * (1 - k)); im = im.resize((max(2, wv), H)) if wv > 2 else None
        out = lead.copy()
        if im is not None: out.alpha_composite(im.convert("RGBA"), (0, 0))
        return out
    return im.convert("RGBA")
def leader(t):                                                         # the classic film countdown 3-2-1
    cv = Image.new("RGBA", (W, H), (205, 196, 176, 255)); d = ImageDraw.Draw(cv); cx, cy = W / 2, H / 2
    n = 3 - int(clamp((t - 2.3) / 0.43, 0, 2.99)); ph = ((t - 2.3) / 0.43) % 1
    d.pieslice((cx - 700, cy - 700, cx + 700, cy + 700), -90, -90 + 360 * ph, fill=(160, 150, 130))
    for r in (300, 360): d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(30, 28, 24), width=10)
    d.line((0, cy, W, cy), fill=(30, 28, 24), width=6); d.line((cx, 0, cx, H), fill=(30, 28, 24), width=6)
    put(cv, text(str(n), "anton", 420, (30, 28, 24)), cx, cy, 1, 0, 1, False)
    return cv
def sunburst(t):
    cv = Image.new("RGBA", (W, H), (210, 196, 168, 255)); d = ImageDraw.Draw(cv); cx, cy = W / 2, H / 2 + 60; a0 = q12(t) * 6
    for k in range(24):
        a = math.radians(a0 + k * 15); b = math.radians(a0 + k * 15 + 7.5)
        d.polygon([(cx, cy), (cx + 2400 * math.cos(a), cy + 2400 * math.sin(a)), (cx + 2400 * math.cos(b), cy + 2400 * math.sin(b))], fill=(176, 158, 124))
    return cv
def s_title(t):                                                        # 3.58 - 4.5 (holds under the first words)
    cv = sunburst(t)
    put(cv, label("CHAPTER 4", 54, (30, 28, 24), (236, 228, 210)), W / 2, 250, pop(t, 3.0, 0.2), -2, 1, True)
    put(cv, text("1949", "anton", 420, (30, 28, 24)), W / 2, 560, 0.4 + 0.6 * e_back(prog(q12(t), 3.0, 3.35), 1.4), 0, 1, False)
    put(cv, text("THE ASSEMBLY DECIDES", "type", 60, (30, 28, 24)), W / 2, 850, pop(t, 3.4, 0.2), 0, 1, False)
    return cv

# ---------- 4.5 - 14.16 : the Assembly, Baig, his amendment ----------
def lower_third(cv, s1, s2, t, at):
    if t < at: return
    k = e_out(prog(q12(t), at, at + 0.3)); d = ImageDraw.Draw(cv); x = -900 + 900 * k
    d.rectangle((x + 80, 830, x + 1100, 990), fill=(22, 20, 18)); d.rectangle((x + 80, 830, x + 96, 990), fill=(236, 228, 210))
    cv.alpha_composite(text(s1, "anton", 64, (236, 228, 210)), (int(x + 120), 838)); cv.alpha_composite(text(s2, "type", 36, (236, 228, 210)), (int(x + 124), 930))
def s_baig(t):
    cv = kenburns(CA, t, 4.5, 10.0, 1.0, 1.18, (0.06, 0.02)); cv = newsreel(cv, t)
    lower_third(cv, "MAHBOOB ALI BAIG", "member from Madras  ·  (the Assembly in session, archive photo)", t, 5.24)
    cap_overlay(cv, P3A, 8.30, t, 1330, 470, 0.75, -2.5)
    if t >= 9.08:                                                      # "kept moving amendments": the count goes up
        n = 1 + int(clamp((t - 9.08) / 1.2, 0, 3)); put(cv, label(f"AMENDMENT x{n}", 40, RED, (255, 255, 255)), 1330, 120, pop(t, 9.08, 0.2), 4)
    return cv

# ---------- 14.16 - 26.78 : his argument (an old educational-film diagram) ----------
GROUPS = [(9, (120, 120, 120)), (3, (200, 120, 60)), (2, (80, 140, 200)), (2, (150, 90, 160)), (1, (90, 160, 110))]
PEOPLE = []
_r = np.random.default_rng(3)
for g, (n, col) in enumerate(GROUPS):
    for k in range(n): PEOPLE.append((g, col, k))
def s_argue(t):
    cv = paper(); d = ImageDraw.Draw(cv)
    put(cv, label("HIS ARGUMENT", 46, INK), W / 2, 110, pop(t, 14.3, 0.2), -2)
    d.rounded_rectangle((260, 250, 1660, 900), 30, outline=INK, width=8)
    put(cv, text("ONE CONSTITUENCY", "type", 40, INK), 960, 290, 1, 0, 1, False)
    if t >= 16.78: put(cv, text("a country this DIVERSE", "marker", 56, RED), 960, 960, pop(t, 17.86, 0.2), -2, 1, False)
    slots = {0: (520, 640), 1: (980, 520), 2: (1300, 520), 3: (1020, 780), 4: (1420, 760)}
    for i, (g, col, k) in enumerate(PEOPLE):
        bx, by = slots[g]; cols_ = 3 if g == 0 else 2; x = bx + (k % cols_) * 95 - (cols_ - 1) * 47; y = by + (k // cols_) * 120 - 60
        appear = 14.3 + 0.05 * i
        if t < appear: continue
        p = person(col, 100, "up" if (g == 0 and t >= 21.84) else "down", i, t, (0.5, 0.0) if g == 0 else (-0.3, 0.3))
        put(cv, p, x, y, pop(t, appear, 0.15), wob(t, 200 + i, 2), 1, False)
    if t >= 21.84:                                                     # "the biggest group wins": crown + microphone
        P2B.crown(cv, 520, 420, 1.2 * pop(t, 21.84, 0.2)); put(cv, label("WINS", 40, GREEN, (255, 255, 255)), 520, 330, pop(t, 21.84, 0.2), -3)
    if t >= 23.26:                                                     # "smaller groups will never get a fair voice": zipped
        for g, (bx, by) in list(slots.items())[1:]:
            k = pop(t, 23.4 + 0.12 * g, 0.15)
            if k > 0: put(cv, bubble("...", 30), bx + 40, by - 150, k, 0, 1, False)
        if t >= 25.08: put(cv, label("NO FAIR VOICE", 46, WHITE, RED), 1200, 950, pop(t, 25.08, 0.2), 2)
    cv = newsreel(cv, t)
    cap_overlay(cv, P3B, 22.70, t, 1500, 330, 0.55, 3, out_at=26.4)
    return cv

# ---------- 26.78 - 35.88 : January 1949, he brought it back anyway ----------
def s_jan(t):
    if t < 28.8: return newsreel(intertitle(["JANUARY 1949", "THE HOUSE"], [130, 80]), t)
    cv = kenburns(PARL, t, 28.8, 7.0, 1.05, 1.2, (-0.05, 0.0)); cv = newsreel(cv, t)
    lower_third(cv, "COUNCIL HOUSE, NEW DELHI", "where the Assembly met (today's Parliament House)  ·  photo: Deepak Gupta, CC BY-SA", t, 28.9)
    if t >= 30.78: put(cv, label("THE HOUSE: NOT IN FAVOUR", 50, (22, 20, 18), (236, 228, 210)), W / 2, 200, pop(t, 30.78, 0.2), -2)
    if t >= 33.5:                                                      # "he brought it back anyway": the amendment slams back in
        for k in range(3):
            at = 33.5 + 0.22 * k
            if t >= at: put(cv, label("AMENDMENT: PROPORTIONAL REPRESENTATION", 40, (236, 228, 210), (22, 20, 18)), W / 2 + 40 * k, 420 + 70 * k, pop(t, at, 0.15), -3 + 3 * k)
    return cv

def s_lost(t):                                                         # "He lost." the pattern breaks: black + one stamp
    cv = Image.new("RGBA", (W, H), (10, 10, 10, 255))
    if t >= 35.98: put(cv, text("LOST", "anton", 360, RED), W / 2, H / 2, 0.4 + 0.6 * e_back(prog(q12(t), 35.98, 36.2), 1.6), -8, 1, False)
    return cv

# ---------- 37.30 - 74.60 : THREE ROUNDS ----------
def ring():
    cv = paper(); d = ImageDraw.Draw(cv)
    d.polygon([(160, 980), (1760, 980), (1560, 640), (360, 640)], fill=(222, 210, 186), outline=INK)
    for x in (360, 1560, 160, 1760): d.rectangle((x - 14, (640 if x in (360, 1560) else 980) - 330, x + 14, 640 if x in (360, 1560) else 980), fill=RED, outline=INK, width=3)
    for k, y in enumerate((380, 470, 560)):
        d.line((360, y, 1560, y), fill=INK, width=6); d.line((160, y + 340, 360, y), fill=INK, width=6); d.line((1760, y + 340, 1560, y), fill=INK, width=6)
    return cv
RING = ring()
ROUNDS = [(40.08, 40.94, "1", "LITERACY"), (51.64, 52.84, "2", "STABILITY"), (61.26, 62.12, "3", "DIVISION")]
def round_card(cv, t):
    r = [x for x in ROUNDS if t >= x[0]]
    if not r: return
    at, wat, n, word = r[-1]
    put(cv, label(f"ROUND {n}", 54, YEL, INK), 250, 140, pop(t, at, 0.2), -6 + wob(t, 300, 2))
    if t >= wat:                                                       # the title slam
        k = e_back(prog(q12(t), wat, wat + 0.25), 1.8); put(cv, text(word, "anton", 210, INK), W / 2 + 120, 170, 0.5 + 0.5 * k, -2, 1, False)
def s_rounds(t):
    cv = RING.copy(); d = ImageDraw.Draw(cv)
    if t < 40.08:                                                      # "the reasons he lost were serious": the case against
        put(cv, label("THE CASE AGAINST P.R.", 64, INK), W / 2, 200, pop(t, 37.5, 0.2), -2)
        put(cv, text("3 ROUNDS", "anton", 140, RED), W / 2, 420, pop(t, 38.6, 0.2), 3, 1, False)
    round_card(cv, t)
    if 42.10 <= t < 51.64:                                             # ROUND 1: literacy
        put(cv, label("1951", 44, INK), 1600, 330, pop(t, 42.12, 0.2), 3)
        for k in range(5):
            p = person((150, 150, 150) if k else (236, 180, 40), 130, "up" if (k == 0 and t >= 44.24) else "down", k, t, (0.3, -0.2))
            x = 620 + k * 170; put(cv, p, x, 800, pop(t, 42.3 + 0.08 * k, 0.15), wob(t, 400 + k, 2), 1, False)
        if t >= 44.24:
            d = ImageDraw.Draw(cv); d.rectangle((590, 650, 650, 690), fill=WHITE, outline=INK, width=3); d.line((620, 650, 620, 690), fill=INK, width=2)
            put(cv, label("1 IN 5 COULD READ  (18%)", 40, WHITE, RED), 960, 560, pop(t, 44.78, 0.2), -2)
        if t >= 47.18:                                                 # a ranked ballot unrolls ... and unrolls ...
            ln = e_out(prog(q12(t), 47.18, 50.4)); d = ImageDraw.Draw(cv); x0 = 1400; y1 = 320 + 700 * ln
            d.rectangle((x0, 300, x0 + 300, y1), fill=(250, 248, 240), outline=INK, width=4)
            for j in range(int((y1 - 330) / 48)):
                y = 330 + j * 48; d.rectangle((x0 + 20, y, x0 + 52, y + 32), outline=INK, width=3)
                cv.alpha_composite(text(f"RANK {j + 1}", "type", 26, INK, 0), (x0 + 70, int(y)))
            if t >= 50.82: put(cv, text("IMPOSSIBLE?", "anton", 120, RED), 900, 470, pop(t, 50.82, 0.2), -6, 1, False)
    if 53.88 <= t < 61.26:                                             # ROUND 2: stability
        d = ImageDraw.Draw(cv); cx = 600                                # a newborn country in a cradle
        d.arc((cx - 170, 700, cx + 170, 960), 0, 180, fill=INK, width=10); d.line((cx - 170, 830, cx + 170, 830), fill=INK, width=8)
        bb = person((250, 246, 236), 80, "up", 9, t, (0.4, -0.3)); put(cv, bb, cx, 790, pop(t, 54.1, 0.2), wob(t, 501, 3), 1, False)
        put(cv, label("NEWBORN · 1947", 34, YEL, INK), cx, 1010, pop(t, 54.1, 0.2), -2)
        if t >= 55.76: put(cv, label("MONTHS AFTER PARTITION", 34, INK), cx, 600, pop(t, 56.06, 0.2), 2)
        if t >= 57.64:                                                 # coalition house of cards: up, then down every year
            yrs = ["1950", "1951", "1952"]; ph = prog(t, 58.0, 61.2) * 3; i = min(2, int(ph)); f = ph - i
            fall = clamp((f - 0.55) / 0.3); bx = 1320
            for r_ in range(3):
                for c_ in range(3 - r_):
                    x = bx - (2 - r_) * 70 + c_ * 140 + 60 * r_ - 60; y = 880 - r_ * 140
                    rot = (25 + 30 * c_) * fall * (1 if c_ % 2 else -1); yy_ = y + 200 * fall * (r_ + 1) / 3
                    cd = Image.new("RGBA", (90, 130), (250, 248, 240, 255)); ImageDraw.Draw(cd).rectangle((0, 0, 89, 129), outline=INK, width=4)
                    put(cv, cd, x, yy_, 1, rot + 8 * (1 if (r_ + c_) % 2 else -1), 1, False)
            put(cv, label("COALITION", 34, WHITE, INK), bx, 460, 1, -2); put(cv, label(yrs[i], 40, YEL, INK), bx + 260, 400, 1, 4)
            if fall > 0.3: put(cv, text("CRASH!", "marker", 80, RED), bx + 120, 560, 1, -10, 1, False)
    if 63.24 <= t < 74.60:                                             # ROUND 3: division -> locked blocs
        cols = [(200, 120, 60), (80, 140, 200), (150, 90, 160), (90, 160, 110)]
        lock = e_io(prog(q12(t), 66.4, 67.2))
        for b in range(4):
            px = 520 + b * 300; d = ImageDraw.Draw(cv)
            for k in range(3):
                sx = 760 + ((b * 3 + k) * 97) % 420 - 200; x = sx + (px + (k - 1) * 70 - sx) * lock
                p = person(cols[b], 110, "down", b * 3 + k, t, (0.0, 0.3)); put(cv, p, x, 800, pop(t, 63.4 + 0.04 * (b * 3 + k), 0.15), wob(t, 600 + b * 3 + k, 2), 1, False)
            if lock > 0.5:
                d = ImageDraw.Draw(cv); d.rectangle((px - 125, 690, px + 125, 880), outline=INK, width=8)
                for j in range(5): d.line((px - 125 + j * 62, 690, px - 125 + j * 62, 880), fill=INK, width=5)
                d.rectangle((px - 22, 650, px + 22, 690), fill=GOLD, outline=INK, width=3); d.arc((px - 16, 620, px + 16, 662), 180, 360, fill=INK, width=6)
                put(cv, label("BLOC", 28, INK), px, 930, 1, 0, 1, False)
        if t >= 68.52: put(cv, label("LOCKED INTO BLOCS?", 44, WHITE, RED), W / 2, 480, pop(t, 68.52, 0.2), -2)
        if t >= 71.38: put(cv, text("<- the very thing they were moving AWAY from", "marker", 50, INK), W / 2, 580, pop(t, 71.38, 0.2), 1, 1, False)
    return newsreel(cv, t)

def s_fears(t):                                                        # 74.60 - 78.22 : reasonable fears (in 1949)
    cv = RING.copy()
    for k, (_, _, n, word) in enumerate(ROUNDS):
        put(cv, label(f"{n}. {word}", 56, (236, 228, 210), INK), 560 + k * 400, 520, pop(t, 74.7 + 0.15 * k, 0.2), -3 + 3 * k)
    if t >= 76.78: put(cv, label("REASONABLE FEARS  ·  IN 1949", 58, YEL, INK), W / 2, 760, pop(t, 76.78, 0.2), -2)
    return newsreel(cv, t)
def s_burn(t):                                                         # 78.22 : THE END ... the film jams and BURNS
    if t < 78.6: return newsreel(intertitle(["THE END?"], [200]), t)
    under = s_desk(t); k = prog(t, 78.6, 79.4)
    film = newsreel(intertitle(["THE END?"], [200]), 78.58)
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m); r = 1500 * e_io(k)
    for cx, cy, s in ((900, 520, 1.0), (1300, 380, 0.7), (500, 760, 0.6)):
        d.ellipse((cx - r * s, cy - r * s, cx + r * s, cy + r * s), fill=255)
    rim = Image.new("RGBA", (W, H), (255, 150, 40, 255)); edge = Image.new("L", (W, H), 0); de = ImageDraw.Draw(edge)
    for cx, cy, s in ((900, 520, 1.0), (1300, 380, 0.7), (500, 760, 0.6)):
        rr = r * s + 40; de.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=255)
    out = film.copy(); out.paste(rim, (0, 0), edge); out.paste(under, (0, 0), m); return out

# ---------- 78.6 - end : BACK on our colour desk ----------
CASE_OPEN = P2B.CASE
CA_PRINT = bordered(fit(CA.convert("RGBA"), 760, 430), 16)
R1_LAST = bordered(fit(V1.r1_frame(99), 760, 520), 16)
PILE = [
    (-2.0, CASE_OPEN, "", "", 2.0),
    (-1.0, CA_PRINT, "", "", -1.5),
    (81.24, (P3C, 81.24), "SOURCE: CONSTITUENT ASSEMBLY DEBATES, 4 JAN 1949", "Baig: PR was ACCEPTED \"yesterday\" for the Council of States (Rajya Sabha)", 1.4),
    (86.56, (P3D, 86.56), "SOURCE: CONSTITUTION OF INDIA, ARTICLE 80(4)", "Rajya Sabha: elected by proportional representation (single transferable vote)", -1.5),
    (90.82, (P3E, 90.82), "SOURCE: CONSTITUTION OF INDIA, ARTICLE 55(3)", "President (and, Art. 66, the Vice-President): proportional representation", 1.6),
    (102.58, (R6, 102.58), "SOURCE: CONSTITUENT ASSEMBLY DEBATES, 25 NOV 1949", "Dr B. R. Ambedkar, final speech to the Assembly", -1.2),
    (119.28, R1_LAST, "PART 1: THE ELEPHANT, 2014", "BSP: 2,29,46,182 votes -> 0 seats (Wikipedia, 2014 Indian general election)", 1.8),
]
def draw_pile(cv, t):
    P2A.PILE, saved = PILE, P2A.PILE
    try: P2A.draw_pile(cv, t)
    finally: P2A.PILE = saved

def g_psst(t):
    c = blank(); gy = ground(c); up = e_back(prog(q12(t), 78.9, 79.3), 1.5)
    el = elephant(0.75, look=(0.9, -0.2)); ex, ey = 360, gy - el.height / 2 + 6 + 300 * (1 - up)
    put(c, el, ex, ey, 1, wob(t, 95, 1.0), 1, False); d = ImageDraw.Draw(c); P1B.deerstalker(d, ex + 10, ey - el.height / 2 + 34, 1.0)
    if t >= 79.43: put(c, bubble("psst!", 44, "left"), 560, 200, pop(t, 79.43, 0.2), 4, 1, False)
    if t >= 79.84: put(c, label("THE PART NOBODY MENTIONS", 28, YEL, INK), 390, 60, pop(t, 79.84, 0.2), -2)
    return c
CARDS = [("RAJYA SABHA", 86.56), ("PRESIDENT", 91.28), ("VICE-PRESIDENT", 92.40)]
def tick(d, x, y, s, col=GREEN):
    d.line((x - 22 * s, y, x - 6 * s, y + 18 * s, x + 26 * s, y - 22 * s), fill=col, width=int(10 * s), joint="curve")
def g_used(t):
    c = blank(); d = ImageDraw.Draw(c)
    if t < 86.0:
        put(c, text("REJECTED", "anton", 140, RED), 390, 260, pop(t, 82.98, 0.2), -8, 1, False)
        if t >= 84.0:                                                  # crossed out
            k = e_out(prog(q12(t), 84.0, 84.4)); d.line((120, 330, 120 + 540 * k, 190), fill=INK, width=16)
        if t >= 85.22: put(c, text("USED IT.", "anton", 150, GREEN), 390, 470, pop(t, 85.22, 0.2), 3, 1, False)
        return c
    k = e_back(prog(q12(t), 86.0, 86.4))                               # the Constitution opens: PR inside
    d.rectangle((100, 420, 680, 600), fill=(60, 90, 140), outline=INK, width=6); put(c, text("THE CONSTITUTION", "i9", 34, WHITE), 390, 470, 1, 0, 1, False)
    for i, (nm, at) in enumerate(CARDS):
        if t < at: continue
        kk = pop(t, at, 0.2); y = 120 + i * 95
        put(c, label(nm, 34, WHITE, INK), 330, y, kk, -2 + 2 * i)
        d = ImageDraw.Draw(c); put(c, label("P.R.", 30, WHITE, GREEN), 600, y, kk, 3)
        if kk >= 1: tick(d, 680, y, 1.0)
    if t >= 88.2: put(c, text("ELECTED BY PROPORTIONAL REPRESENTATION", "type", 26, INK), 390, 560, 1, 0, 1, False)
    return c
def g_lounge(t):                                                       # trusted for MLAs + MPs ... not for us
    c = blank(); gy = ground(c); d = ImageDraw.Draw(c)
    d.rectangle((470, 120, 740, gy), fill=(120, 40, 60), outline=INK, width=6); put(c, label("P.R. LOUNGE", 30, GOLD, INK), 605, 95, 1, 0)
    open_ = t < 97.54 + 0.2
    for k in range(4):                                                 # MLAs and MPs walk in
        at = 93.9 + 0.55 * k; x = 120 + (560 - 120) * e_io(prog(q12(t), at, at + 1.2))
        if x >= 560: continue
        p = person((70, 70, 70), 110, "down", k, t, (0.8, 0.0)); put(c, p, x, gy - 70, 1, wob(t, 700 + k, 2), 1, False)
        put(c, label("MLA" if k % 2 == 0 else "MP", 18, GOLD, INK), x, gy - 150, 1, 0, 1, False)
    d = ImageDraw.Draw(c)                                              # the velvet rope
    d.rectangle((380, gy - 130, 392, gy), fill=GOLD, outline=INK); d.rectangle((440, gy - 130, 452, gy), fill=GOLD, outline=INK)
    if not open_ or t >= 97.54: d.arc((386, gy - 160, 446, gy - 60), 0, 180, fill=RED, width=10)
    if t >= 96.6:                                                      # us: a voter with an inked finger, kept outside
        v = person((236, 180, 40), 110, "down", 21, t, (0.9, 0.2)); put(c, v, 240, gy - 70, pop(t, 96.6, 0.2), 0, 1, False)
        put(c, label("US", 22, YEL, INK), 240, gy - 150, 1, 0, 1, False)
    if t >= 97.54:
        put(c, label("FPTP FOR YOU", 28, WHITE, RED), 300, 150, pop(t, 97.54, 0.2), -4)
        d = ImageDraw.Draw(c); sweat(d, 270, gy - 150)
    return c
QUOTE = ["In politics", "we will be recognizing", "the principle of", "one man one vote", "and one vote one value."]
QT = [106.64, 108.28, 109.46, 110.88, 112.78]
def g_quote(t):
    c = Image.new("RGBA", (BW, BH), (24, 22, 20, 255)); d = ImageDraw.Draw(c)
    p = AMB.copy(); p.thumbnail((260, 340)); p = bordered(p.convert("L").convert("RGBA"), 10)
    put(c, p, 170, 230, pop(t, 99.8, 0.25), -2, 1, True)
    put(c, text("Dr B. R. AMBEDKAR", "i9", 30, (236, 228, 210)), 520, 130, 1, 0, 1, False)
    if t >= 100.54: put(c, text("25 NOVEMBER 1949", "type", 30, (236, 228, 210)), 520, 180, pop(t, 100.54, 0.2), 0, 1, False)
    if t >= 102.8: put(c, text("final speech to the Assembly", "type", 26, (200, 190, 170)), 520, 225, 1, 0, 1, False)
    put(c, credit("Photo: Wikimedia Commons, public domain (India)"), 170, 420, 1, 0, 1, False)
    for i, (s, at) in enumerate(zip(QUOTE, QT)):
        if t < at: continue
        col = YEL if i >= 3 else (236, 228, 210)
        put(c, text(s, "type", 34, col), 390, 460 + i * 36 if i < 3 else 470 + i * 36, 1, 0, 1, False)
    return c
def g_onevote(t):
    c = Image.new("RGBA", (BW, BH), (24, 22, 20, 255))
    put(c, text("ONE VOTE", "anton", 150, (236, 228, 210)), 390, 220, 0.4 + 0.6 * e_back(prog(q12(t), 116.36, 116.6), 1.6), -2, 1, False)
    if t >= 117.44: put(c, text("ONE VALUE", "anton", 150, YEL), 390, 420, 0.4 + 0.6 * e_back(prog(q12(t), 117.44, 117.7), 1.6), 2, 1, False)
    return c
def g_value(t):                                                        # callback: the elephant, 2 crore votes, VALUE?
    c = blank(); gy = ground(c)
    el = elephant(0.7, look=(0.6, 0.3)); ex = 250 + 30 * e_out(prog(q12(t), 119.3, 119.8))
    put(c, el, ex, gy - el.height / 2 + 6, 1, wob(t, 96, 1.0), 1, False)
    if t >= 120.08:
        put(c, text("2,29,46,182", "anton", 70, INK), 560, 170, pop(t, 120.08, 0.2), -2, 1, False)
        put(c, text("votes", "type", 36, INK), 560, 230, pop(t, 120.42, 0.2), 0, 1, False)
    if t >= 122.76:                                                    # the price tag
        d = ImageDraw.Draw(c); k = pop(t, 122.76, 0.2); x, y = 560, 390
        tag = Image.new("RGBA", (300, 160), (0, 0, 0, 0)); dt = ImageDraw.Draw(tag)
        dt.polygon([(0, 80), (50, 0), (300, 0), (300, 160), (50, 160)], fill=(250, 246, 236), outline=INK); dt.ellipse((30, 68, 54, 92), outline=INK, width=4)
        tag.alpha_composite(text("VALUE:", "i9", 34, INK, 0), (80, 20))
        v = "?" if t < 123.26 + 0.25 else "0"
        tag.alpha_composite(text(v, "anton", 70, RED, 0), (150, 60))
        put(c, tag, x, y, k, -8 + wob(t, 97, 3), 1, True)
    return c
GAGS = [(78.6, g_psst, "PSST"), (81.24, g_used, "REJECTED? NO."), (93.64, g_lounge, "TRUSTED... FOR WHOM?"),
        (99.58, g_quote, "25 NOVEMBER 1949"), (116.36, g_onevote, "ONE VOTE, ONE VALUE"), (119.28, g_value, "BACK TO THE ELEPHANT")]
def draw_box(cv, t):
    P2A.GAGS, saved = GAGS, P2A.GAGS
    try: P2A.draw_box(cv, t)
    finally: P2A.GAGS = saved
def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t)
    if 99.4 <= t < 118.8:                                              # tone: the room goes quiet for Ambedkar
        k = min(e_io(prog(t, 99.4, 100.2)), 1 - e_io(prog(t, 118.2, 118.8)))
        dim = Image.new("RGBA", (W, H), (0, 0, 0, int(110 * k))); cv.alpha_composite(dim)
        draw_box(cv, t)
    return cv

SCENES = [(0, s_open), (3.0, s_title), (4.5, s_baig), (14.16, s_argue), (26.78, s_jan), (35.88, s_lost),
          (37.30, s_rounds), (74.60, s_fears), (78.22, s_burn), (79.4, s_desk)]
def frame(t):
    sc = [f for s, f in SCENES if t >= s][-1]
    if sc is s_title: cv = newsreel(s_title(t), t, e_io(prog(t, 3.0, 3.3)))
    elif sc is s_open and t >= 2.3: cv = newsreel(s_open(t), t)
    else: cv = sc(t)
    cv = cv.copy(); cv.alpha_composite(GRAIN); return cv.convert("RGB")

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

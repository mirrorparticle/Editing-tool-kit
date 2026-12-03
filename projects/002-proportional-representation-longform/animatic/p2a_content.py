#!/usr/bin/env python3
"""Part 2a CONTENT animatic (VO "Voice_over_part_2a", the owner: "not going to give specific instructions this time.
Let's see what you do" + the chapter title from the script: PART 2 · THE DATA). Timed to the untouched VO.

  python3 p2a_content.py --assets <dir> --out content_2a.mp4 [--from 0 --to 92.0] [--trim-head S] [--still a,b --still-out f_{}.png]

CONTINUITY: frame 0 = Part 1c's last frame (desk, gag box "CLOSE RACES" with the 31% lifter, pile topped by the
Wikipedia 2014 window). All times below are ORIGINAL VO time (the head silence is trimmed at render with --trim-head).
Beats:
  0.72 OFTEN   "But how often does this actually happen? I went looking for the real number"
               R: the lifter asks "HOW OFTEN?"; the DETECTIVE ELEPHANT (1b callback) arrives with the magnifier
  6.25 CARD    (owner's pause) CHAPTER 2 · THE DATA: a ledger of numbers under a giant magnifier, card drops + lifts
  7.78 331     "The ADR report on the 2014 election has one line on page three. 331 of the 543 winners ..."
               L: ADR 2014 PDF p.3 (331 / 61% line)  R: Lok Sabha HEMICYCLE, 543 seats; 331 turn red ON "331"
 19.66 <50     "won with less than 50% of the votes polled in their own constituency"  R: each red seat under 50%
 28.20 61%     "That's 61% of the parliament"   R: 61% stamp
 31.76 2024    "In 2024, it was 263 out of 542. Almost exactly half."   L: ADR 2024 analysis (263 line)
               R: the hemicycle redraws for 2024: 542 seats, 263 red, a dashed line at half
 39.82 PARTY   "And it's every party ... 58% Congress, 86% Samajwadi, 31% BJP"  L: ADR 2024 (3 highlights, ON the words)
               R: three bars land on the spoken numbers (one neutral colour: the SYSTEM is the subject)
 55.04 AGAINST "in half the seats more people voted against the person who now represents them than for them"
               R: one MP on a podium; the AGAINST crowd is bigger than the FOR crowd; the MP sweats
 66.80 WORSE   "there's a number that's even worse. Those percentages only count the people who turned up"
               R: a sealed envelope EVEN WORSE, then the booth (counted) vs the sofa at home (not counted)
               L: the real queue photo (1a): "the people who turned up"
 76.24 ALL     "Count every registered voter ... only 4 MPs out of 543 had the support of more than half"
               L: ADR 2014 PDF p.5 "Only 4 MPs out of 543"  R: the hemicycle goes grey; only 4 seats light up
 90.52 FOUR    "Four."  R: a giant 4 slams into the box. Silence.
"""
import json, math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import p1a_content as V1
import p1b_content as P1B
import p1c_content as P1C
from p1a_content import (arg, W, H, FPS, INK, CREAM, RED, BLUE, L, text, label, credit, bordered,
                         q12, clamp, prog, e_out, e_io, e_back, wob, put, _paste, pop)
from p1a_content_v2 import (YEL, googly, bubble, sweat, star, elephant, card, fit, BW, BH, BOX_C, blank,
                            TAPE, BG_CREAM, BG_KRAFT, GRAIN, LEFT_C, LMAX)
A = arg("assets"); OUT = arg("out", "content_2a.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 92.0))
GREEN, GOLD, GREY, WHITE = P1B.GREEN, (236, 180, 40), (178, 174, 166), (250, 250, 250)
TC = 2245 / 30                                            # Part 1c's last frame, in its own (VO) time
SEAMLESS = 0.72                                          # until the first word we ARE Part 1c's last scene

# ---------- research windows ----------
ADR3 = P1B.Cap("ADR", "adrindia.org/.../Lok_Sabha_2014_Vote_Share_Report.pdf", 15.06 + 0.25 - 2.87)
A24 = P1B.Cap("A24", "adrindia.org/content/ls-poll-winners-won-average-of-5058-pc-...", 34.35 + 0.5 - 3.0)
A24P = P1B.Cap("A24P", "adrindia.org/content/ls-poll-winners-won-average-of-5058-pc-...", 0)
A24P_KEYS = [(40.0, 0.0), (43.30, 2.5), (45.70, 4.27), (49.20, 6.53), (52.0, 8.3)]   # 58 / 86 / 31 land ON the words
def _a24p_frame(t, _f=P1B.Cap.frame):
    ct = float(np.interp(t, [k[0] for k in A24P_KEYS], [k[1] for k in A24P_KEYS]))
    A24P.start = 0; return _f(A24P, ct)
A24P.frame = _a24p_frame
def _a24p_window(t, land, _w=P1B.Cap.window):            # the hand-drawn circles follow the warped highlights
    A24P.start = 0; saved = A24P.j["highlights"]
    A24P.j = dict(A24P.j, highlights=[dict(h, at=float(np.interp(h["at"], [k[1] for k in A24P_KEYS], [k[0] for k in A24P_KEYS])))
                                     for h in saved])
    im = _w(A24P, t, land); A24P.j = dict(A24P.j, highlights=saved); return im
A24P.window = _a24p_window
ADR4 = P1B.Cap("ADR4", "adrindia.org/.../Lok_Sabha_2014_Vote_Share_Report.pdf  (p.5)", 82.02 + 0.15 - 2.43)
QUEUE = bordered(fit(V1.QUEUE, 760, 520), 16)

class Photo:                                            # a real photo with a slow push-in (Ken Burns) while it is on top
    tape = True
    def __init__(s, pid, push=0.14, drift=(0.04, -0.02), w=760, h=520):
        s.im = Image.open(f"{A}/photos/{pid}.jpg").convert("RGB"); s.push, s.drift, s.w, s.h = push, drift, w, h
        iw, ih = s.im.size; r = max(w / iw, h / ih); s.base = s.im.resize((round(iw * r), round(ih * r)), Image.LANCZOS)
    def window(s, t, land):
        x = clamp((q12(t) - land) / 9.0, 0, 1); z = 1 + s.push * e_io(x)
        bw, bh = s.base.size; cw, ch = s.w / z, s.h / z
        cx = bw / 2 + s.drift[0] * bw * e_io(x); cy = bh / 2 + s.drift[1] * bh * e_io(x)
        box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        return bordered(s.base.resize((s.w, s.h), Image.LANCZOS, box=box).convert("RGBA"), 16)
PR = "Photo: Public.Resource.Org, CC BY 2.0 (Indian elections)"

PILE = [  # entry time, card or capture, label, credit, rotation   (starts as Part 1c left it)
    (-3.0, P1C.PCS.window(TC, 8.16), "", "", 1.5),
    (-2.0, P1C.PARL, "", "", -1.8),
    (-1.0, P1C.PILE[6][1], "SOURCE: WIKIPEDIA, 2014 INDIAN GENERAL ELECTION", "BJP: 31% of the votes -> 282 of 543 seats", 1.2),
    (2.72, (Photo("0210cbb3", drift=(0.05, 0.0)), 2.72), "POLLING DAY: ONE VOTER, ONE MACHINE", PR, -2.0),
    (7.90, (ADR3, 7.90), "SOURCE: ADR, LOK SABHA 2014 REPORT · PAGE 3", "Association for Democratic Reforms · adrindia.org", -1.4),
    (23.90, (Photo("6b997887", 0.10, (-0.05, 0.0)), 23.90), "EVERY SEAT = ONE CONSTITUENCY, ONE WINNER", PR, 1.8),
    (28.20, (Photo("5a02df90", 0.12, (0.03, 0.03)), 28.20), "COUNTING DAY", PR, -1.6),
    (31.80, (A24, 31.80), "SOURCE: ADR / NEW, LOK SABHA 2024 ANALYSIS", "542 of 543 seats analysed (Surat: elected unopposed)", 1.6),
    (37.10, (Photo("014bf49e", 0.12, (0.0, 0.04)), 37.10), "EVERY MACHINE GETS COUNTED", PR, 2.2),
    (40.00, (A24P, 40.00), "SOURCE: ADR / NEW, LOK SABHA 2024 ANALYSIS", "winners who won with less than 50% of the votes polled", -1.2),
    (53.00, (Photo("9fec62e1", 0.12, (0.04, 0.0)), 53.00), "POLLING OFFICIALS AT WORK", PR, -1.8),
    (58.30, (Photo("71f5148b", 0.14, (-0.03, 0.02)), 58.30), "EVERY VOTE COUNTS... TOWARDS SOMETHING?", PR, 1.4),
    (63.00, (Photo("774c7484", 0.10, (0.04, 0.02)), 63.00), "ELECTION DAY CROWD", PR, -2.2),
    (70.80, QUEUE, "THE PEOPLE WHO TURNED UP", "Photo: Al Jazeera English, CC BY-SA 2.0 (2009 general election)", 2.0),
    (76.40, (Photo("35b1ec4f", 0.12, (0.0, 0.03)), 76.40), "A COUNTING HALL: ONLY THE VOTES CAST GET COUNTED", PR, 1.4),
    (79.90, (ADR4, 79.90), "SOURCE: ADR, LOK SABHA 2014 REPORT · PAGE 5", "\"representativeness\" = winner's votes / ALL registered voters", -1.6),
]
def scale_for(cd): return min(LMAX[0] / cd.width, LMAX[1] / cd.height)
def draw_pile(cv, t):
    live = [i for i, p in enumerate(PILE) if t >= p[0]]
    for i in live[-3:]:
        at, cd, lb, cr, rot = PILE[i]; cd = cd[0].window(t, cd[1]) if isinstance(cd, tuple) else cd; s = scale_for(cd)
        x = prog(q12(t), at, at + 0.32); k = e_back(x) if x < 1 else 1; depth = live[-1] - i
        cx = LEFT_C[0] - 60 * (1 - k) - depth * 18; cy = LEFT_C[1] - 240 * (1 - k) + depth * 10
        r = rot + 9 * (1 - k) + depth * 2.5 * (1 if i % 2 else -1)
        put(cv, cd, cx, cy, s * (1 + 0.12 * (1 - k)), r + wob(t, 50 + i, 0.25))
        if depth == 0 and k >= 1 and (getattr(PILE[i][1][0], 'tape', False) if isinstance(PILE[i][1], tuple) else True) and i not in (0, 2):
            put(cv, TAPE[i % 3], cx - cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, 25, 1, False)
            put(cv, TAPE[(i + 1) % 3], cx + cd.width * s * 0.33, cy - cd.height * s / 2 + 6, 0.5, -22, 1, False)
    at, cd, lb, cr, rot = PILE[live[-1]]
    if lb:
        put(cv, label(lb, 28), LEFT_C[0] - 20, 860, pop(t, at + 0.2, 0.18) if at > 0 else 1, -1.5)
        put(cv, credit(cr), LEFT_C[0], 912, 1, 0, 1, False)

# ---------- the Lok Sabha hemicycle (543 / 542 seats) ----------
def hemicycle(n, cx=390, cy=500, r0=175, r1=345, rows=12):
    radii = np.linspace(r0, r1, rows); w = radii / radii.sum(); per = np.floor(w * n).astype(int)
    per[-1] += n - per.sum(); pts = []
    for r, k in zip(radii, per):
        for j in range(k): a = math.pi * (j + 0.5) / k; pts.append((math.pi - a, cx - r * math.cos(a), cy - r * math.sin(a)))
    pts.sort(key=lambda p: -p[0]); return np.array([(p[1], p[2]) for p in pts])
H543, H542 = hemicycle(543), hemicycle(542)
RANK = np.random.default_rng(331).permutation(543)        # which seats light up first (spread, not a sweep)
FOUR = [40, 170, 351, 498]                                # 4 lonely seats (illustrative positions)
def seats(c, pts, cols, r=7.5):
    d = ImageDraw.Draw(c)
    for (x, y), col in zip(pts, cols): d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=INK, width=2)
def g_hemi(t):                                           # 2014: 331 of 543 under 50% -> 61% of parliament
    c = blank(); d = ImageDraw.Draw(c)
    k = e_out(prog(q12(t), 8.0, 8.6)); n_on = int(543 * k)
    red = int(331 * e_io(prog(t, 15.06, 16.5)))
    cols = [(GREY if i < n_on else (236, 232, 222)) for i in range(543)]
    for i in RANK[:red]: cols[i] = RED
    seats(c, H543, cols)
    put(c, label("LOK SABHA 2014", 26, INK), 390, 545, pop(t, 8.4, 0.2), 0)
    if t >= 15.06: put(c, text(f"{red}", "anton", 110, RED), 390, 420, pop(t, 15.06, 0.2), 0, 1, False)
    if t >= 17.34: put(c, label("OF 543 WINNERS", 22, INK), 390, 482, pop(t, 17.34, 0.2), 0)
    if t >= 19.66:
        put(c, label("won with LESS THAN 50% of the votes", 24, WHITE, RED), 390, 600, pop(t, 19.66, 0.2), -1)
        if t >= 23.4: put(c, text("...in their OWN seat", "marker", 30, INK), 190, 80, pop(t, 23.4, 0.2), -4, 1, False)
    if t >= 28.2:
        k2 = pop(t, 28.2, 0.22); st = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); e = ImageDraw.Draw(st)
        e.ellipse((10, 10, 290, 290), outline=RED, width=14); e.ellipse((34, 34, 266, 266), outline=RED, width=5)
        e.text((150, 130), "61%", font=V1.font("anton", 110), fill=RED, anchor="mm"); e.text((150, 222), "OF PARLIAMENT", font=V1.font("i9", 24), fill=RED, anchor="mm")
        put(c, st, 640, 150, k2 * 0.8, -12, 0.92, False)
    return c
def g_2024(t):                                           # 2024: 263 of 542, almost exactly half
    c = blank(); d = ImageDraw.Draw(c)
    red = int(263 * e_io(prog(t, 34.35, 35.4)))
    rk = np.argsort(np.random.default_rng(263).random(542)); cols = [GREY] * 542
    for i in rk[:red]: cols[i] = RED
    seats(c, H542, cols)
    put(c, label("LOK SABHA 2024", 26, INK), 390, 545, pop(t, 31.9, 0.2), 0)
    if t >= 34.35: put(c, text(f"{red}", "anton", 110, RED), 390, 420, pop(t, 34.35, 0.2), 0, 1, False)
    if t >= 36.18: put(c, label("OF 542", 22, INK), 390, 482, pop(t, 36.18, 0.2), 0)
    if t >= 37.66:                                        # almost exactly half: a dashed line down the middle
        k = e_out(prog(q12(t), 37.66, 38.4))
        for y in range(130, int(130 + 230 * k), 26): d.line((390, y, 390, y + 14), fill=INK, width=5)
        if t >= 38.44: put(c, label("ALMOST EXACTLY HALF", 30, YEL, INK), 390, 80, pop(t, 38.44, 0.2), 3)
    return c

PARTIES = [("CONGRESS", 58, 43.30, "57 of 99"), ("SAMAJWADI PARTY", 86, 45.70, "32 of 37"), ("BJP", 31, 49.20, "75 of 239")]
def g_party(t):                                          # every party (one neutral colour: the system is the subject)
    c = blank(); d = ImageDraw.Draw(c)
    put(c, label("2024: WINNERS WHO WON WITHOUT 50%", 24, INK), 390, 56, pop(t, 40.0, 0.2), -1)
    for i, (nm, v, at, of) in enumerate(PARTIES):
        y = 170 + i * 150; d.rectangle((60, y - 40, 60 + 600, y + 40), outline=(200, 194, 180), width=2)
        k = e_out(prog(q12(t), at - 0.2, at + 0.35)); d.rectangle((60, y - 40, 60 + 6 * v * k, y + 40), fill=RED, outline=INK, width=3)
        c.alpha_composite(text(nm, "i9", 26, INK, 0), (62, y - 78))
        if t >= at: put(c, text(f"{v}%", "anton", 64, INK), 60 + 6 * v + 70, y, pop(t, at, 0.18), 0, 1, False)
        if t >= at + 0.4: c.alpha_composite(text(of, "i7", 20, (90, 86, 80), 0), (int(64 + 6 * v * k) - 92, y + 46))
    d.line((360, 120, 360, 560), fill=INK, width=3)
    for y in range(120, 560, 24): d.line((360, y, 360, y + 12), fill=WHITE, width=3)
    c.alpha_composite(text("50%", "i9", 20, INK, 0), (344, 572))
    if t >= 52.6:
        put(c, label("IT'S EVERY PARTY", 46, WHITE, RED), 400, 340, pop(t, 52.6, 0.2) * 1.0, -9, 0.95, False)
    return c

def person(col, h=110, arms="down", seed=0, t=0.0, look=(0.5, 0.0)):
    im = Image.new("RGBA", (100, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if arms == "crossed": d.line((24, 62, 76, 74), fill=INK, width=8); d.line((24, 74, 76, 62), fill=INK, width=8)
    if arms == "up":
        lift = 8 * ((int(q12(t) * 12) + seed) % 2)
        d.line((30, 60, 10, 20 - lift), fill=INK, width=7); d.line((70, 60, 90, 20 - lift), fill=INK, width=7)
    d.rounded_rectangle((28, 46, 72, h), 14, fill=col, outline=INK, width=3)
    d.ellipse((30, 2, 70, 44), fill=(176, 122, 84), outline=INK, width=3)
    googly(d, 43, 22, 8, look); googly(d, 58, 22, 8, look)
    if arms == "crossed": d.line((28, 70, 72, 70), fill=INK, width=6)
    return im
AG = [person(GREY, 110 + (k * 17) % 30, "crossed", k, look=(-0.6, 0.0)) for k in range(7)]
def g_against(t):                                        # more people voted AGAINST the person who represents them
    c = blank(); d = ImageDraw.Draw(c); gy = 560; d.line((0, gy, BW, gy), fill=INK, width=5)
    d.rectangle((330, gy - 70, 450, gy), fill=(186, 140, 96), outline=INK, width=4)                  # the podium
    mp = P1C.runner("MP", CAND_A, t, 0, (0.9 if (int(q12(t) * 3) % 2 and t > 60.5) else -0.9, 0.1), 140, 0)
    put(c, mp, 390, gy - 70 - mp.height / 2 + 14, 1, wob(t, 800, 1), 1, False)
    g = Image.new("RGBA", (140, 120), (0, 0, 0, 0)); P2_GARLAND(ImageDraw.Draw(g), 70, 20); put(c, g, 390, gy - 70 - 180 + 110, 1, 0, 1, False)
    if t >= 56.36: put(c, label("HALF THE SEATS", 26, INK), 390, 60, pop(t, 56.36, 0.2), -2)
    if t >= 59.38:                                        # the AGAINST crowd (bigger)
        for k in range(7):
            if t >= 59.38 + 0.08 * k:
                p = AG[k]; put(c, p, 520 + (k % 4) * 62 + (k // 4) * 30, gy - p.height / 2 + 10 - (k // 4) * 70, pop(t, 59.38 + 0.08 * k, 0.18), wob(t, 810 + k, 1.5), 1, False)
        if t >= 60.5: put(c, label("AGAINST", 30, WHITE, INK), 640, 200, pop(t, 60.5, 0.2), 3)
    if t >= 62.44: put(c, label("REPRESENTS THEM", 22, YEL, INK), 390, 150, pop(t, 62.44, 0.2), -3)
    if t >= 64.42:                                        # the FOR crowd (smaller)
        for k in range(4):
            p = person(CAND_A, 110 + (k * 23) % 30, "up", k, t, (0.6, -0.3))
            put(c, p, 70 + (k % 3) * 70 + (k // 3) * 35, gy - p.height / 2 + 10 - (k // 3) * 70, pop(t, 64.42 + 0.06 * k, 0.18), wob(t, 820 + k, 1.5), 1, False)
        put(c, label("FOR", 30, WHITE, RED), 140, 260, pop(t, 64.42, 0.2), -3)
    if t >= 60.5: sweat(d, 440, gy - 230 + 5 * (int(q12(t) * 12) % 3), 0.9)
    return c
CAND_A = P1C.CAND[0][1]
P2_GARLAND = P1C.garland

def envelope(d, x, y, s=1.0, open_=0.0):
    w, h = 300 * s, 200 * s
    d.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(236, 224, 196), outline=INK, width=4)
    fy = y - h / 2 - open_ * h * 0.9
    d.polygon([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x, fy + h * 0.55 * (1 - 2 * open_))], fill=(222, 206, 172), outline=INK)
    d.ellipse((x - 26 * s, y - 26 * s - h * 0.05, x + 26 * s, y + 26 * s - h * 0.05), fill=RED, outline=INK, width=3)
def sofa_person(d, x, y, col):
    d.rounded_rectangle((x - 20, y - 50, x + 20, y), 12, fill=col, outline=INK, width=3); d.ellipse((x - 17, y - 84, x + 17, y - 50), fill=(176, 122, 84), outline=INK, width=3)
    d.line((x - 8, y - 66, x - 2, y - 66), fill=INK, width=3); d.line((x + 2, y - 66, x + 8, y - 66), fill=INK, width=3)   # sleepy eyes
def g_worse(t):                                          # EVEN WORSE: the sealed envelope, then who was counted
    c = blank(); d = ImageDraw.Draw(c)
    if t < 70.76:
        sh = 6 * math.sin(q12(t) * 30) if t >= 68.9 else 0
        envelope(d, 390 + sh, 330, 1.3, 0)
        put(c, label("EVEN WORSE", 40, WHITE, RED), 390 + sh, 170, pop(t, 69.0, 0.2), -4)
        if t < 69.0: put(c, text("one more number...", "marker", 34, INK), 390, 520, pop(t, 67.4, 0.2), -2, 1, False)
        return c
    gy = 560; d.line((0, gy, BW, gy), fill=INK, width=5)
    bx = 210                                              # the polling booth: the people who turned up (counted)
    d.rectangle((bx - 150, gy - 300, bx + 150, gy), fill=(245, 240, 228), outline=INK, width=4)
    c.alpha_composite(label("POLLING BOOTH", 22, INK), (bx - 110, gy - 340))
    for k in range(6):
        p = person([(230, 120, 60), (70, 140, 120), (232, 190, 70), (180, 70, 90), (90, 110, 190), (200, 120, 160)][k], 96, "down", k, look=(0.4, 0.0))
        put(c, p, bx - 110 + k * 44, gy - p.height / 2 + 8, 0.9, wob(t, 840 + k, 1.2), 1, False)
    if t >= 71.82: put(c, label("COUNTED", 26, WHITE, GREEN), bx, 605, pop(t, 71.82, 0.2), -3)
    hx = 590                                              # the house: registered, but stayed home (not counted)
    d.polygon([(hx - 170, gy - 250), (hx, gy - 380), (hx + 170, gy - 250)], fill=(200, 120, 90), outline=INK)
    d.rectangle((hx - 150, gy - 250, hx + 150, gy), fill=(240, 228, 206), outline=INK, width=4)
    d.rounded_rectangle((hx - 120, gy - 90, hx + 120, gy - 10), 16, fill=(120, 90, 160), outline=INK, width=4)   # the sofa
    for k in range(4): sofa_person(d, hx - 90 + k * 60, gy - 60, GREY)
    if t >= 74.0:
        for k in range(3): put(c, text("z", "marker", 30 + 8 * k, INK), hx + 60 + k * 26, gy - 200 - k * 30 - 8 * math.sin(q12(t) * 3 + k), 1, 0, 1, False)
    if t >= 73.6: put(c, label("NOT COUNTED", 26, WHITE, INK), hx, 605, pop(t, 73.6, 0.2), 3)
    if t >= 76.62:                                        # count EVERY registered voter: one bracket over all of them
        k = e_out(prog(q12(t), 76.62, 77.3)); d.line((40, 160, 40 + 700 * k, 160), fill=RED, width=8)
        d.line((40, 160, 40, 190), fill=RED, width=8); d.line((40 + 700 * k, 160, 40 + 700 * k, 190), fill=RED, width=8)
        if t >= 77.1: put(c, label("ALL REGISTERED VOTERS", 28, WHITE, RED), 390, 130, pop(t, 77.1, 0.2), 0)
    return c

def g_four(t):                                           # only 4 MPs of 543 had more than half of ALL their voters
    c = blank(); d = ImageDraw.Draw(c)
    cols = [GREY] * 543; lit = t >= 82.02
    for i in FOUR: cols[i] = GOLD if lit else GREY
    seats(c, H543, cols)
    if lit:
        for j, i in enumerate(FOUR):
            x, y = H543[i]; k = pop(t, 82.02 + 0.1 * j, 0.2)
            if k > 0: star(d, x, y - 26, 16 * k)
    put(c, label("LOK SABHA 2014 · ALL REGISTERED VOTERS", 22, INK), 390, 545, 1, 0)
    if t >= 82.02: put(c, text("4", "anton", 130, GOLD), 390, 415, pop(t, 82.02, 0.2), 0, 1, False)
    if t >= 84.16: put(c, label("OUT OF 543", 22, INK), 390, 482, pop(t, 84.16, 0.2), 0)
    if t >= 87.1: put(c, label("had MORE THAN HALF of their voters", 24, WHITE, RED), 390, 600, pop(t, 87.1, 0.2), -1)
    if t >= 90.52:                                        # "Four."  everything goes quiet, a giant 4 lands
        k = e_back(prog(q12(t), 90.52, 90.8), 1.3); dim = Image.new("RGBA", c.size, (240, 232, 214, int(210 * min(1, k))))
        c.alpha_composite(dim); big = text("4", "anton", 560, RED)
        put(c, big, 390, 330, 0.3 + 0.7 * k, -4 + wob(t, 900, 0.6), 1, True)
    return c

def g_often(t):                                          # HOW OFTEN? The detective elephant is back on the case
    c = blank(); d = ImageDraw.Draw(c); gy = BH - 70
    d.rectangle((0, gy - 10, BW, BH), fill=(186, 140, 96)); d.line((0, gy - 10, BW, gy - 10), fill=INK, width=4)
    li = P1B.lifter(t, 0.0); put(c, li, 180, gy - li.height * 0.75 / 2, 0.75, wob(t, 33, 1.5), 1, False)
    if t >= 1.04: put(c, bubble("how OFTEN?", 34, "left"), 260, 150, pop(t, 1.04, 0.2), 3, 1, False)
    if t >= 2.72: put(c, text("?", "marker", 160, RED), 120, 120, pop(t, 2.72, 0.2), -8 + wob(t, 901, 3), 1, False)
    if t >= 4.16:                                         # the detective walks in from the right
        k = e_out(prog(q12(t), 4.16, 5.0)); el = elephant(0.62, look=(-0.9, 0.3))
        ex, ey = 860 - 320 * k, gy - el.height / 2 + 6; el = el.transpose(Image.FLIP_LEFT_RIGHT)
        put(c, el, ex, ey, 1, wob(t, 91, 1.0), 1, False); d = ImageDraw.Draw(c); P1B.deerstalker(d, ex - 40, ey - el.height / 2 + 30, 0.9)
        P1B.magnifier(c, ex - 190, ey - 30 + 6 * math.sin(q12(t) * 4), 52, text("#", "anton", 60, INK) if t >= 5.98 else None)
        if t >= 5.98: put(c, label("THE REAL NUMBER", 26, YEL, INK), 520, 120, pop(t, 5.98, 0.2), -3)
    return c

GAGS = [(0.0, lambda t: P1C.g_close(TC + t), "CLOSE RACES"), (0.72, g_often, "HOW OFTEN?"),
        (7.78, g_hemi, "ADR: LOK SABHA 2014"), (31.76, g_2024, "AND IN 2024?"), (39.82, g_party, "EVERY PARTY"),
        (55.04, g_against, "AGAINST > FOR"), (66.8, g_worse, "EVEN WORSE"), (79.84, g_four, "ONLY 4")]
def draw_box(cv, t):
    i = max(k for k, g in enumerate(GAGS) if t >= g[0]); content = GAGS[i][1](t); tab = GAGS[i][2]
    if i > 0 and t < GAGS[i][0] + 0.3:
        prev = GAGS[i - 1][1](t); x = e_out(prog(t, GAGS[i][0], GAGS[i][0] + 0.3)); base = prev.copy()
        base.alpha_composite(content.crop((0, int(BH * (1 - x)), BW, BH)), (0, 0)); content = base
    fr = Image.new("RGBA", (BW + 20, BH + 20), INK + (255,)); fr.alpha_composite(content, (10, 10))
    put(cv, fr, BOX_C[0], BOX_C[1], 1, 1.2 + wob(t, 60, 0.2))
    tb = label(tab, 26, YEL, INK); put(cv, tb, BOX_C[0] - BW / 2 + tb.width / 2 + 10, BOX_C[1] - BH / 2 - 34, 1, 1.2, 1, True)

# ---------- CHAPTER 2 card: THE DATA ----------
LEDGER = ["331", "543", "61%", "263", "542", "58%", "86%", "31%", "4"]
def card2_img(t):
    cd = BG_CREAM.copy(); d = ImageDraw.Draw(cd)
    d.rectangle((1180, 120, 1760, 980), fill=(250, 248, 238), outline=INK, width=5)          # a ledger page of numbers
    for k in range(14):
        y = 170 + k * 56; d.line((1210, y + 40, 1730, y + 40), fill=(170, 200, 230), width=2)
        if k < len(LEDGER): cd.alpha_composite(text(LEDGER[k], "type", 40, INK, 0), (1250 + (k * 97) % 300, y))
    d.line((1290, 120, 1290, 980), fill=(230, 140, 140), width=3)
    P1B.magnifier(cd, 1480 + 40 * math.sin(q12(t) * 2), 430, 150, text("61%", "anton", 120, RED))
    put(cd, label("CHAPTER 2", 40, YEL, INK), 330, 200, 1, -3, 1, True)
    put(cd, text("THE DATA", "anton", 230, INK), 600, 400, 1, -2, 1, False)
    s = "(how often does this actually happen?)"; n = int(len(s) * prog(t, 6.6, 7.3))
    if n: put(cd, text(s[:n], "type", 40, INK), 600, 590, 1, 0, 1, False)
    el = elephant(0.5, look=(0.95, -0.4)); put(cd, el, 260, 1080 - el.height / 2 - 30, 1, wob(t, 107, 0.8), 1, False)
    d = ImageDraw.Draw(cd); P1B.deerstalker(d, 300, 1080 - el.height - 10, 0.75)
    return cd
def s_card2(t):
    k = e_back(prog(q12(t), 6.25, 6.55), 1.2) * (1 - e_io(prog(t, 7.62, 7.95)))
    cv = s_desk(t)
    if k > 0.001: put(cv, card2_img(t), W / 2, H / 2 - (1 - k) * (H + 40), 1, 2 * (1 - k), 1, True)
    return cv

def s_desk(t):
    if t < SEAMLESS: return P1C.s_desk(TC + t)            # still Part 1c's last scene until the first word
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t); return cv
SCENES = [(0, s_desk), (6.25, s_card2), (7.96, s_desk)]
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
    for n in range(int(round(T0 * FPS)), int(round((T1 - TRIM) * FPS))):
        ff.stdin.write(frame(n / FPS + TRIM).tobytes())
        if n % 150 == 0: print("t", n / FPS, flush=True)
    ff.stdin.close(); ff.wait(); print("content ->", OUT)

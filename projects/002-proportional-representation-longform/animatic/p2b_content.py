#!/usr/bin/env python3
"""Part 2b CONTENT animatic (VO "Voice_over_part_2b", 59.65 s, clip already tight: no trim). Section of script v3:
PART 2 · VOTES vs SEATS, with its own title -> CHAPTER 3 · VOTES vs SEATS. Owner: "render 2a and 2b together ...
in 2b, bring some real pictures and stuff" (the pitch's star options, part2b_pitch.md).

  python3 p2b_content.py --assets <dir> --out content_2b.mp4 [--from 0 --to 59.65] [--still a,b --still-out f_{}.png]

CONTINUITY: frame 0 = Part 2a's last frame (the giant "4" in the box, ADR p.5 on the pile).
   0.00 ZOOM    "Now zoom out to the whole country"  the whole desk shrinks into ONE tile of 543 on the OFFICIAL India map
                (incl. PoK + Aksai Chin); the other 542 tiles pop in; title CHAPTER 3 · VOTES vs SEATS in the gap (3.10)
   3.94 2014    L: Wikipedia 2014 infobox (31% / 282 highlighted ON the words)  R: votes vs seats bars + the lifter
  11.46 2019    L: Wikipedia 2019 infobox (37.36% / 303)                       R: second pair; bigger barbell
  18.10 2024    L: Wikipedia 2024 infobox (36.56% / 240)   R: third pair; on "fall" the seats bar drops, barbell on his foot
  25.26 POWER   "Almost the same votes, a very different power"  R: two equal ballot piles, a big crown vs a small crown, a
                not-equal stamp on "power"   L: real photos of Raisina Hill
  30.20 PARTY   "this isn't about one party"  R: a desk calendar flips back to 1984   L: a real voter photo (2009)
  34.30 1984    L: Wikipedia 1984 page ("404 of the 514 seats", "more than 400")  R: a sepia 1984 lifter, 48% -> 400+ seats,
                a three-quarters pie on "three quarters"
  45.34 (pause) R: hall of fame, all four lifters   L: real photo: voting ink
  48.14 SIDES   "Every side has been on both ends of this"  R: a see-saw, two neutral figures swap ends
  52.36 WHO     "So the next question is obvious. Who chose this system?"  R: the detective elephant turns to us;
                L: a CASE FILE 1949 card lands on the pile (graphic, not a document): the cliffhanger into Part 3
Party numbers: ONE neutral colour (the system is the subject).  Wikipedia infobox maps are CROPPED OUT (they use the
de-facto boundary; the owner's rule: India maps always show the official boundary).
"""
import math, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import p2a_content as P2A
from p2a_content import (V1, P1B, P1C, arg, W, H, FPS, INK, CREAM, RED, L, text, label, credit, bordered, q12, clamp,
                         prog, e_out, e_io, e_back, wob, put, pop, YEL, googly, bubble, sweat, star, elephant, fit, BW, BH,
                         BOX_C, blank, TAPE, BG_CREAM, BG_KRAFT, GRAIN, LEFT_C, LMAX, GREY, GOLD, WHITE, Photo, PR, person)
A = arg("assets"); OUT = arg("out", "content_2b.mp4"); T0, T1 = float(arg("from", 0)), float(arg("to", 59.65))
TC2 = 2748 / 30 + 0.366667                                # Part 2a's last frame, in 2a VO time
SEPIA = (112, 78, 40)

# ---------- research windows (time-warped so each highlight lands ON its word) ----------
def warped(name, url, keys, crop=None):
    cap = P1B.Cap(name, url, 0); ks, cs = [k[0] for k in keys], [k[1] for k in keys]
    f0, w0 = P1B.Cap.frame, P1B.Cap.window
    def frame(t):
        cap.start = 0; im = f0(cap, float(np.interp(t, ks, cs)))
        return im.crop((0, 0, im.width, crop)) if crop else im
    def window(t, land):
        cap.start = 0; saved = cap.j["highlights"]
        cap.j = dict(cap.j, highlights=[dict(h, at=float(np.interp(h["at"], cs, ks))) for h in saved])
        im = w0(cap, t, land); cap.j = dict(cap.j, highlights=saved); return im
    cap.frame, cap.window = frame, window; return cap
WK = "en.wikipedia.org/wiki/"
W14 = warped("W14", WK + "2014_Indian_general_election", [(3.94, 0), (6.56, 2.43), (9.16, 4.13), (11.0, 5.9)], 500)
W19 = warped("W19", WK + "2019_Indian_general_election", [(11.46, 0), (13.10, 2.43), (15.34, 4.13), (17.2, 5.9)], 500)
W24 = warped("W24", WK + "2024_Indian_general_election", [(18.10, 0), (20.76, 2.43), (23.88, 4.13), (25.2, 5.9)], 500)
W84 = warped("W84", "en.m.wikipedia.org/wiki/1984_Indian_general_election", [(34.30, 0), (41.82, 3.17), (43.9, 5.33), (45.3, 7.1)])
HAUGEN = "Photo: Christian Haugen, CC BY 2.0 (Flickr)"

def case_file():                                          # a GRAPHIC (not a document): the next chapter's case file
    im = Image.new("RGBA", (700, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 40, 700, 500), 18, fill=(214, 178, 120), outline=INK, width=5)
    d.rounded_rectangle((30, 0, 300, 70), 14, fill=(214, 178, 120), outline=INK, width=5)
    d.rectangle((8, 60, 692, 80), fill=(214, 178, 120))
    put(im, text("CASE FILE", "type", 46, INK), 165, 36, 1, 0, 1, False)
    put(im, text("1949", "anton", 190, INK), 350, 250, 1, -2, 1, False)
    put(im, text("WHO CHOSE THIS SYSTEM?", "type", 40, INK), 350, 400, 1, 0, 1, False)
    st = text("OPEN", "anton", 70, RED); put(im, st, 560, 120, 1, 14, 0.85, False)
    return im
CASE = case_file()

ADR4_END = P2A.ADR4.window(TC2, 79.90)                    # what lies on the pile at the end of 2a
PILE = [  # entry time, card or capture, label, credit, rotation
    (-2.0, P2A.QUEUE, "", "", 2.0),
    (-1.0, ADR4_END, "", "", -1.6),
    (3.94, (W14, 3.94), "SOURCE: WIKIPEDIA, 2014 INDIAN GENERAL ELECTION", "BJP: 31% of the votes -> 282 of 543 seats (52%)", 1.4),
    (11.46, (W19, 11.46), "SOURCE: WIKIPEDIA, 2019 INDIAN GENERAL ELECTION", "BJP: 37.36% of the votes -> 303 of 543 seats (56%)", -1.5),
    (18.10, (W24, 18.10), "SOURCE: WIKIPEDIA, 2024 INDIAN GENERAL ELECTION", "BJP: 36.56% of the votes -> 240 of 543 seats (44%)", 1.6),
    (25.26, (Photo("7754da22", 0.12, (0.0, 0.03)), 25.26), "RAISINA HILL, NEW DELHI: WHERE POWER SITS", HAUGEN, -2.0),
    (28.36, (Photo("fccbf28c", 0.10, (0.04, 0.0)), 28.36), "NORTH BLOCK: THE SEAT OF GOVERNMENT", HAUGEN, 1.8),
    (30.20, (Photo("658ea5d0", 0.12, (0.0, -0.03), 520, 640), 30.20), "A VOTER WITH HER ID, 2009 GENERAL ELECTION",
     "Photo: Diganta Talukdar, CC BY 2.0 (Flickr)", -1.4),
    (34.30, (W84, 34.30), "SOURCE: WIKIPEDIA, 1984 INDIAN GENERAL ELECTION", "Congress: 404 of the 514 seats polled in Dec 1984 (+10 in 1985)", 1.2),
    (45.34, (Photo("a60f3e1e", 0.14, (0.03, 0.03)), 45.34), "THE INK ON EVERY VOTER'S FINGER", "Photo: Tracy Hunter, CC BY 2.0 (Flickr)", -1.8),
    (48.14, (Photo("ecd53ed9", 0.12, (0.03, 0.0)), 48.14), "EVERY ELECTION, THE SAME RULES", PR, 1.6),
    (52.36, (Photo("500f5978", 0.12, (-0.03, 0.02)), 52.36), "SEALING THE MACHINES", PR, -1.2),
    (56.74, CASE, "NEXT: 1949", "", 2.4),
]
def draw_pile(cv, t):
    P2A.PILE, saved = PILE, P2A.PILE
    try: P2A.draw_pile(cv, t)
    finally: P2A.PILE = saved

# ---------- the official India map with 543 seat tiles ----------
MAP_C, MAP_Z = np.array(V1.wpt(81.0, 22.5)), 1.02
MAP_O = np.array([1240.0, 560.0])
def mp(p): return (np.asarray(p) - MAP_C) * MAP_Z + MAP_O
INDP = max(V1.IND, key=len)                               # mainland polygon (incl. PoK + Aksai Chin)
_ip = mp(INDP).astype(np.float32)
def _inside(x, y): return cv2.pointPolygonTest(_ip, (float(x), float(y)), False) > 0
def _tiles(s):
    xs = np.arange(_ip[:, 0].min(), _ip[:, 0].max(), s); ys = np.arange(_ip[:, 1].min(), _ip[:, 1].max(), s)
    return [(x + s / 2 * (j % 2), y) for j, y in enumerate(ys) for x in xs if _inside(x + s / 2 * (j % 2), y)]
lo, hi = 5.0, 60.0
for _ in range(40):
    mid = (lo + hi) / 2; lo, hi = (mid, hi) if len(_tiles(mid)) > 543 else (lo, mid)
TILE_S = lo; TILES = _tiles(TILE_S)[:543]
DELHI = mp(V1.wpt(77.2, 28.6))
HOME = int(np.argmin([np.hypot(x - DELHI[0], y - DELHI[1]) for x, y in TILES]))   # the desk becomes the Delhi tile
DIST = np.array([np.hypot(x - TILES[HOME][0], y - TILES[HOME][1]) for x, y in TILES]); DIST /= DIST.max()
def map_img():
    im = V1.BG_NEWS.convert("RGBA").copy(); ov = Image.new("RGBA", im.size, (200, 225, 240, 70)); im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    for nm, ps in V1.COUNTRIES.items():
        for p in ps:
            q = [tuple(v) for v in mp(p)]
            if len(q) > 2: d.polygon(q, fill=(238, 232, 214) if nm != "India" else (214, 176, 120), outline=(120, 110, 95))
    for p in V1.IND:
        q = [tuple(v) for v in mp(p)]
        if len(q) > 2: d.line(q + [q[0]], fill=INK, width=4)
    return im
MAP = map_img()
def s_zoom(t):
    cv = MAP.copy(); d = ImageDraw.Draw(cv); r = TILE_S * 0.42
    z = e_io(prog(t, 0.36, 2.5))                          # the desk shrinks into its tile
    grow = prog(t, 0.9, 2.55)
    for i, (x, y) in enumerate(TILES):
        if i == HOME: continue
        k = clamp((grow - DIST[i] * 0.85) / 0.15)
        if k > 0: rr = r * (0.4 + 0.6 * k); d.rectangle((x - rr, y - rr, x + rr, y + rr), fill=(250, 246, 236), outline=INK)
    hx, hy = TILES[HOME]; tile = TILE_S * 0.84
    s = (1 - z) * 1.0 + z * (tile / W); cx = (1 - z) * W / 2 + z * hx; cy = (1 - z) * H / 2 + z * hy
    desk = P2A.s_desk(TC2 + t)
    if s > 0.02:
        sm = desk.resize((max(2, int(W * s)), max(2, int(H * s))), Image.LANCZOS)
        if z > 0.05: ImageDraw.Draw(sm).rectangle((0, 0, sm.width - 1, sm.height - 1), outline=INK, width=max(1, int(8 * s)))
        cv.alpha_composite(sm, (int(cx - sm.width / 2), int(cy - sm.height / 2)))
    else: d.rectangle((hx - r, hy - r, hx + r, hy + r), fill=RED, outline=INK)
    if t >= 2.5:
        k = pop(t, 2.5, 0.2); put(cv, label("543 SEATS · ONE COUNTRY", 30, INK), 1240, 1010, k, -1)
    if t >= 3.10:                                         # the title stamps in, in the owner's gap
        put(cv, label("CHAPTER 3", 40, YEL, INK), 330, 250, pop(t, 3.10, 0.2), -3, 1, True)
        put(cv, text("VOTES", "anton", 200, INK), 400, 420, pop(t, 3.18, 0.22), -2, 1, False)
        put(cv, text("vs", "marker", 110, RED), 400, 560, pop(t, 3.30, 0.2), 4, 1, False)
        put(cv, text("SEATS", "anton", 200, RED), 400, 700, pop(t, 3.40, 0.22), -2, 1, False)
    return cv

# ---------- the gag box ----------
def lifter2(t, num, strain=0.0, sepia=False, mous=False):
    im = Image.new("RGBA", (300, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ink = SEPIA if sepia else INK
    body = (240, 226, 196) if sepia else (250, 246, 236)
    for sx in (-1, 1):
        d.line((150 + 30 * sx, 290, 150 + (55 + 15 * strain) * sx, 330, 150 + 40 * sx, 372), fill=ink, width=12, joint="curve")
        d.line((150 + 62 * sx, 170, 150 + 118 * sx, 110, 150 + 100 * sx, 20), fill=ink, width=12, joint="curve")
    d.ellipse((60, 120, 240, 300), fill=body, outline=ink, width=6)
    tn = text(num, "anton", 78 if len(num) < 4 else 62, RED if not sepia else (150, 60, 40)); im.alpha_composite(tn, (150 - tn.width // 2, 205 - tn.height // 2))
    d.ellipse((100, 40, 200, 140), fill=body, outline=ink, width=6)
    lk = (0.1, -0.8) if strain > 0.3 else (0.5, 0.1)
    googly(d, 132, 86, 17, lk, strain > 0.6); googly(d, 168, 86, 17, lk, strain > 0.6)
    if mous: d.chord((122, 104, 178, 128), 180, 360, fill=ink); d.rectangle((96, 56, 204, 66), fill=(200, 60, 50))   # moustache + headband
    else: d.arc((128, 102, 172, 130), 200, 340, fill=ink, width=4) if strain > 0.3 else d.arc((128, 96, 172, 126), 20, 160, fill=ink, width=4)
    return im
def barbell(c, cx, cy, wdt, plate, lab, col=INK):
    d = ImageDraw.Draw(c); d.line((cx - wdt / 2, cy, cx + wdt / 2, cy), fill=col, width=10)
    for sx in (-1, 1):
        x = cx + sx * (wdt / 2 - 22)
        d.rounded_rectangle((x - 16, cy - plate, x + 16, cy + plate), 6, fill=(60, 60, 60), outline=col, width=3)
    if lab: put(c, label(lab, 26, YEL, INK), cx, cy - plate - 26, 1, 0, 1, False)
def ground(c):
    d = ImageDraw.Draw(c); gy = BH - 60; d.rectangle((0, gy, BW, BH), fill=(186, 140, 96)); d.line((0, gy, BW, gy), fill=INK, width=4); return gy

YEARS = [  # year, appear, votes %, votes t, seats %, seats t, seat label
    ("2014", 3.94, 31.0, 6.56, 52.0, 9.16), ("2019", 11.46, 37.4, 13.10, 56.0, 15.34), ("2024", 18.10, 36.6, 20.76, 44.0, 23.88)]
PX = 6.0                                                  # px per percent
def g_years(t):
    c = blank(); d = ImageDraw.Draw(c); gy = ground(c)
    put(c, label("VOTES", 22, GREY, INK), 190, 40, 1, 0, 1, False); put(c, label("SEATS", 22, WHITE, RED), 300, 40, 1, 0, 1, False)
    cur = None
    for k, (yr, ap, vp, vt, sp, st) in enumerate(YEARS):
        if t < ap: continue
        cur = k; y = 130 + k * 145
        put(c, label(yr, 30, YEL, INK), 70, y, pop(t, ap, 0.2), -2, 1, False)
        v = vp * e_out(prog(q12(t), vt, vt + 0.5))
        if yr == "2024":                                  # the seats rise like 2019, then FALL on "fall"
            s = 56.0 * e_out(prog(q12(t), 20.9, 21.5))
            if t >= 22.84: s = 56.0 + (44.0 - 56.0) * e_back(prog(q12(t), 22.84, 23.3), 1.2)
        else: s = sp * e_out(prog(q12(t), st, st + 0.5))
        x0 = 140
        if v > 0:
            d.rectangle((x0, y - 34, x0 + v * PX, y - 4), fill=GREY, outline=INK, width=3)
            if t >= vt + 0.3: put(c, text(f"{vp:.0f}%" if yr != "2024" else "~37%", "anton", 34, INK), x0 + v * PX + 42, y - 19, 1, 0, 1, False)
        if s > 0:
            d.rectangle((x0, y + 4, x0 + s * PX, y + 34), fill=RED, outline=INK, width=3)
            show = t >= st + 0.3 if yr != "2024" else t >= 21.4
            if show: put(c, text(f"{s:.0f}%", "anton", 34, RED), x0 + s * PX + 42, y + 19, 1, 0, 1, False)
    if cur is not None:                                   # the running gag: the lifter (votes) lifts the seats
        yr, ap, vp, vt, sp, st = YEARS[cur]
        num = f"{vp:.0f}%" if t >= vt else "?"; lx, base = 640, gy
        dropped = yr == "2024" and t >= 22.84; strain = 0.7 if (cur == 1 and t >= st) else 0.2
        li = lifter2(t, num, 0.9 if dropped else strain); sc = 0.55
        put(c, li, lx, base - li.height * sc / 2 + 4, sc, wob(t, 33, 1.5), 1, False)
        seats = (56 if yr == "2024" and not dropped else sp) if t >= (st if yr != "2024" else 21.4) else None
        if seats and not dropped: barbell(c, lx, base - li.height * sc + 8, 190, 14 + seats * 0.6, f"{seats:.0f}% SEATS")
        if dropped:                                       # the barbell lands on his foot
            fall = e_out(prog(q12(t), 22.84, 23.1)); by = (base - li.height * sc + 8) * (1 - fall) + (base - 30) * fall
            barbell(c, lx + 30, by, 190, 40, "44% SEATS" if t >= 23.88 else ""); d = ImageDraw.Draw(c)
            if t >= 23.1: star(d, lx + 70, base - 60, 22 * pop(t, 23.1, 0.15)); sweat(d, lx - 40, base - 200)
    return c

def ballots(c, cx, base, h, lab):
    d = ImageDraw.Draw(c)
    for k in range(int(h / 9)):
        y = base - k * 9; o = 4 * math.sin(k * 1.7)
        d.rectangle((cx - 70 + o, y - 8, cx + 70 + o, y), fill=(250, 248, 240), outline=INK, width=2)
    put(c, label(lab, 24, GREY, INK), cx, base + 30, 1, 0, 1, False)
def crown(c, cx, cy, s, col=GOLD):
    d = ImageDraw.Draw(c); w, h = 120 * s, 80 * s
    pts = [(cx - w / 2, cy + h / 2), (cx - w / 2, cy - h / 2), (cx - w / 4, cy), (cx, cy - h / 2 - 10 * s), (cx + w / 4, cy),
           (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2)]
    d.polygon(pts, fill=col, outline=INK); d.line(pts + [pts[0]], fill=INK, width=max(2, int(5 * s)))
    for k in (-1, 0, 1): d.ellipse((cx + k * w / 3 - 7 * s, cy + h / 4 - 7 * s, cx + k * w / 3 + 7 * s, cy + h / 4 + 7 * s), fill=RED, outline=INK)
def noteq(c, cx, cy, k):
    d = ImageDraw.Draw(c); w = 60 * k
    if w <= 1: return
    d.line((cx - w, cy - 16, cx + w, cy - 16), fill=RED, width=14); d.line((cx - w, cy + 16, cx + w, cy + 16), fill=RED, width=14)
    d.line((cx - w * 0.5, cy + 50 * k, cx + w * 0.5, cy - 50 * k), fill=RED, width=14)
def g_power(t):
    c = blank(); gy = ground(c)
    h = 230 * e_out(prog(q12(t), 25.3, 25.9))
    ballots(c, 230, gy - 10, h, "2019 · ~37% votes"); ballots(c, 550, gy - 10, h, "2024 · ~37% votes")
    if t >= 25.96:
        d = ImageDraw.Draw(c); k = pop(t, 25.96, 0.2)
        d.line((370, gy - 140, 410, gy - 140), fill=INK, width=12); d.line((370, gy - 110, 410, gy - 110), fill=INK, width=12)
        if t < 28.36: put(c, label("ALMOST THE SAME VOTES", 26, YEL, INK), 390, 60, k, -2, 1, False)
    if t >= 27.68:
        top = gy - 10 - 230 - 90
        crown(c, 230, top - 10, 1.6 * pop(t, 27.68, 0.25)); crown(c, 550, top + 30, 0.7 * pop(t, 27.9, 0.25))
        put(c, text("56% of seats", "type", 30, INK), 230, top - 125, pop(t, 27.68, 0.2), 0, 1, False)
        put(c, text("44% of seats", "type", 30, INK), 550, top - 40, pop(t, 27.9, 0.2), 0, 1, False)
    if t >= 28.36:
        c2 = Image.new("RGBA", c.size, (0, 0, 0, 0)); noteq(c2, 390, 250, pop(t, 28.36, 0.2)); c.alpha_composite(c2)
        put(c, label("VERY DIFFERENT POWER", 28, WHITE, RED), 390, 60, pop(t, 28.36, 0.2), 2)
    return c

CAL = ["2024", "2019", "2014", "2009", "2004", "1999", "1998", "1996", "1991", "1989", "1984"]
def g_party(t):
    c = blank(); gy = ground(c)
    if t >= 30.6: put(c, label("NOT ABOUT ONE PARTY", 30, YEL, INK), 390, 70, pop(t, 30.6, 0.2), -2)
    k = prog(t, 32.0, 34.4); idx = min(len(CAL) - 1, int(e_io(k) * (len(CAL) - 1) + 0.0001))
    d = ImageDraw.Draw(c); cx, cy = 390, 340
    d.rounded_rectangle((cx - 190, cy - 170, cx + 190, cy + 190), 16, fill=(250, 248, 240), outline=INK, width=6)
    d.rectangle((cx - 190, cy - 170, cx + 190, cy - 90), fill=RED, outline=INK, width=6)
    for r in (-120, -40, 40, 120): d.ellipse((cx + r - 10, cy - 190, cx + r + 10, cy - 150), fill=INK)
    put(c, text("GENERAL ELECTION", "i7", 28, WHITE), cx, cy - 130, 1, 0, 1, False)
    yr = CAL[idx]; col = SEPIA if yr == "1984" else INK
    put(c, text(yr, "anton", 170, col), cx, cy + 40, 1, 0, 1, False)
    if 0 < k < 1 and idx < len(CAL) - 1:                  # a page flipping over
        ph = (e_io(k) * (len(CAL) - 1)) % 1; hh = int(180 * (1 - ph))
        d.rectangle((cx - 186, cy - 86, cx + 186, cy - 86 + hh), fill=(240, 236, 224), outline=INK, width=2)
    return c

def sepia_tone(c):
    a = np.asarray(c.convert("RGB")).astype(np.float32); g = a.mean(2, keepdims=True)
    s = np.concatenate([g * 1.07 + 18, g * 0.92 + 8, g * 0.72 - 6], 2).clip(0, 255).astype(np.uint8)
    return Image.fromarray(s).convert("RGBA")
def g_1984(t):
    c = blank(); gy = ground(c)
    put(c, label("1984", 34, YEL, INK), 90, 60, 1, -3, 1, False)
    lx = 260; li = lifter2(t, "48%" if t >= 38.28 else "?", 0.1, True, True); sc = 0.75
    put(c, li, lx, gy - li.height * sc / 2 + 4, sc, wob(t, 34, 1.5), 1, False)
    if t >= 38.28: put(c, text("48% of the votes", "type", 30, INK), lx, gy + 30, pop(t, 38.28, 0.2), 0, 1, False)
    if t >= 41.82:                                        # "more than 400 seats": a HUGE barbell, lifted with ease
        barbell(c, lx, gy - li.height * sc + 10, 330, 70, "400+ SEATS")
    if t >= 43.54:                                        # "about three quarters of the Lok Sabha"
        d = ImageDraw.Draw(c); k = pop(t, 43.54, 0.25); cx, cy, r = 600, 300, 120 * k
        if r > 2:
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 246, 236), outline=INK, width=5)
            d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 270 * e_out(prog(q12(t), 43.7, 44.4)), fill=(150, 60, 40), outline=INK, width=4)
        if t >= 44.2: put(c, label("3/4 OF THE LOK SABHA", 24, WHITE, INK), cx, cy + 165, pop(t, 44.2, 0.2), -2, 1, False)
    return sepia_tone(c)

HOF = [("2014", "31%", "52%", False), ("2019", "37%", "56%", False), ("2024", "37%", "44%", False), ("1984", "48%", "3/4", True)]
def g_hall(t):
    c = blank(); gy = ground(c)
    put(c, label("VOTES -> SEATS", 28, YEL, INK), 390, 60, pop(t, 45.4, 0.2), -2)
    for k, (yr, v, s, old) in enumerate(HOF):
        x = 105 + k * 190; at = 45.45 + 0.35 * k
        if t < at: continue
        li = lifter2(t, v, 0.2, old, old); sc = 0.42 * pop(t, at, 0.2)
        if sc <= 0.01: continue
        put(c, li, x, gy - li.height * sc / 2 + 2, sc, wob(t, 40 + k, 1.5), 1, False)
        barbell(c, x, gy - li.height * sc + 6, 150, 12 + 14 * (k == 3), s)
        put(c, label(yr, 24, (150, 60, 40) if old else INK), x, gy + 30, 1, 0, 1, False)
    return c

def g_seesaw(t):
    c = blank(); gy = ground(c); d = ImageDraw.Draw(c); cx, py = 390, gy - 90
    d.polygon([(cx - 60, gy), (cx + 60, gy), (cx, py)], fill=GREY, outline=INK)
    seq = [(48.14, -1), (50.78, 1), (51.18, -1), (51.92, 1)]
    a0 = [s for tt, s in seq if t >= tt][-1]; prev = [s for tt, s in seq if t >= tt]
    pa = prev[-2] if len(prev) > 1 else a0; tt0 = [tt for tt, s in seq if t >= tt][-1]
    ang = (pa + (a0 - pa) * e_back(prog(q12(t), tt0, tt0 + 0.3), 1.4)) * 14
    r = math.radians(ang); half = 300
    x1, y1 = cx - half * math.cos(r), py - half * math.sin(r); x2, y2 = cx + half * math.cos(r), py + half * math.sin(r)
    d.line((x1, y1, x2, y2), fill=(140, 96, 60), width=22); d.line((x1, y1, x2, y2), fill=INK, width=4)
    for (x, y), col, sd in (((x1 + 40 * math.cos(r), y1 + 40 * math.sin(r)), (150, 150, 150), 1), ((x2 - 40 * math.cos(r), y2 - 40 * math.sin(r)), (110, 110, 110), 2)):
        up = y < py - 10; p = person(col, 110, "up" if up else "down", sd, t, (0.5, -0.6) if up else (0.2, 0.4))
        put(c, p, x, y - p.height / 2 + 6, 1.0, wob(t, 70 + sd, 2), 1, False)
    if t >= 48.48: put(c, label("EVERY SIDE", 28, YEL, INK), 230, 70, pop(t, 48.48, 0.2), -2)
    if t >= 50.78: put(c, label("BOTH ENDS", 28, WHITE, RED), 560, 70, pop(t, 50.78, 0.2), 2)
    return c

def g_who(t):
    c = blank(); gy = ground(c)
    turn = e_io(prog(q12(t), 52.4, 52.9))
    el = elephant(0.8, look=(0.9 - 0.9 * turn, 0.2 - 0.3 * turn)); ex, ey = 300, gy - el.height / 2 + 6
    put(c, el, ex, ey, 1, wob(t, 95, 1.0), 1, False); d = ImageDraw.Draw(c); P1B.deerstalker(d, ex + 10, ey - el.height / 2 + 34, 1.1)
    inner = text("?", "anton", 90, RED) if t < 58.08 else text("1949", "anton", 56, INK)
    P1B.magnifier(c, 600, 260 + 8 * math.sin(q12(t) * 3), 90, inner)
    if t >= 53.24: put(c, label("THE NEXT QUESTION", 26, YEL, INK), 390, 60, pop(t, 53.24, 0.2), -2)
    if t >= 56.74:
        s = "who CHOSE this system?"; n = int(len(s) * prog(t, 56.74, 58.4))
        if n: put(c, bubble(s[:n], 34, "left"), 470, 440, 1, 2, 1, False)
    return c

GAGS = [(3.94, g_years, "2014 · 2019 · 2024"), (25.26, g_power, "SAME VOTES?"), (30.20, g_party, "AND BEFORE THAT?"),
        (34.30, g_1984, "1984"), (45.34, g_hall, "VOTES vs SEATS"), (48.14, g_seesaw, "EVERY SIDE"), (52.36, g_who, "WHO CHOSE IT?")]
def draw_box(cv, t):
    P2A.GAGS, saved = GAGS, P2A.GAGS
    try: P2A.draw_box(cv, t)
    finally: P2A.GAGS = saved

def s_desk(t):
    cv = BG_KRAFT.copy(); draw_box(cv, t); draw_pile(cv, t); return cv
def s_lift(t):                                            # 3.94: the map lifts off like a card, the desk is underneath
    cv = s_desk(t); k = e_io(prog(t, 3.94, 4.30))
    if k < 1: put(cv, s_zoom(t), W / 2, H / 2 - k * (H + 60), 1, -2 * k, 1, True)
    return cv
SCENES = [(0, s_zoom), (3.94, s_lift), (4.31, s_desk)]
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

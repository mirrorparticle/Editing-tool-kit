#!/usr/bin/env python3
"""Part 6b CONTENT animatic: CLOSING + THE OUTRO (VO "Voice_over_part_6b", 51.30 s, voice 0.00-50.60, untouched)
+ a 25.7 s music-only outro. Owner: "the last part ... at the end do something that makes the viewer appreciate the
video more, gets enchanted, the music and the story linger, they share it and subscribe."
  0     starts on Part 6a's last frame. "So here's where we are": the camera pulls back from the desk to the whole
        EVIDENCE BOARD (every real source of the video, pinned, red strings to the desk)
  2.98  the board -> the BSP 2014 card: 2.3 crore votes, the elephant presses the button: 0 MPs
  9.10  -> the ADR card: 331 of 543 MPs had more votes against them than for them
  18.16 -> the Assembly photo: a newborn India, 1947 / 1951 (literacy 18%)
  26.02 BREAK SPLIT SCREEN: THEN (1951) | NOW (2026): the country CHANGED / the system: UNCHANGED
  30.20 BREAK AMBEDKAR: "ONE VOTE." solid; "ONE VALUE." hollow, filling up to HALF ("the second half of that promise")
  42.20 BREAK THE SWITCH: a real wall switch FIRST PAST THE POST | PROPORTIONAL; "Can we? And how?" a finger stops
        before it; "Tell me in the comments": comment bubbles. The switch is NOT flipped (the viewer decides).
  51.30 OUTRO (music only, owner v3: "crisper, end by ~1:05, me on the TV for longer"): the signature TV OPEN IN
        REVERSE: we fly back out through the glass while the WHOLE VIDEO replays on the TV as a memory reel (with two
        3-frame flashes of the owner at 55.4 / 56.7);
  57.80 THE GLIMPSE straight after the reel: static -> the OWNER (signature clip, motion-interpolated to half speed,
        4.7 s), the screen's light spills into the room, the camera leans in; beside the TV the end card builds
        (ONE VOTE. / ONE VALUE. half, "If this story stays with you, pass it on.", SHARE, SUBSCRIBE, bell, "the next
        story is already on the desk"); "YOUR MOVE." lands over the owner (61.55); 62.50 click off, a dot; END 64.8.
  python3 p6b_content.py --assets <dir> --clip <p5 clip jpgs> --tv <tvintro dir> --reel <reel dir> --me <owner clip, 60 fps> --out content_6b.mp4
"""
import glob, json, math, os, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw
import p6a_content as P6
from p6a_content import (P5, P4, P3, P2A, P2B, arg, W, H, FPS, INK, RED, text, label, credit, bordered, q12, clamp, prog,
                         e_out, e_io, e_back, wob, put, pop, YEL, fit, BW, BH, BG_KRAFT, GRAIN, GOLD, WHITE, GREY, PARTY, star)
A = arg("assets"); TV = arg("tv"); REEL = arg("reel"); ME = arg("me"); OUT = arg("out", "content_6b.mp4")
END = 65.0; T0, T1 = float(arg("from", 0)), float(arg("to", END))
P6_END = 977 / 30
P1B = P2A.P1B
CREAM = (250, 246, 236)

# ---------- the EVIDENCE BOARD (5760 x 3240, the desk = Part 6a's last frame at 1:1 in the middle) ----------
BWB, BHB = 5760, 3240
def cap_card(name, url, wmax=820):
    im = P1B.Cap(name, url, 0).window(60.0, 0.0); return fit(im, wmax, 700)
def photo_card(path, wmax=640):
    im = Image.open(f"{A}/{path}").convert("RGB"); im = fit(im, wmax - 32, 560); return bordered(im.convert("RGBA"), 16)
CARDS = None; BOARD = None
def build_board():
    global BOARD, CARDS
    b = Image.new("RGBA", (BWB, BHB), (150, 112, 74, 255)); g = np.random.default_rng(5)
    a = np.asarray(b).astype(np.int16).copy(); a[..., :3] += g.integers(-10, 10, (BHB, BWB, 1)).astype(np.int16); b = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(b)
    desk = P6.s_desk(P6_END); b.alpha_composite(desk, (1920, 1080)); d.rectangle((1912, 1072, 3848, 2168), outline=INK, width=16)
    WK = "en.wikipedia.org/wiki/"
    CARDS = {
        "R1": ((900, 1620), P3.R1_LAST, -2.0), "ADR": ((4860, 1620), cap_card("ADR", "adrindia.org/.../Lok_Sabha_2014_Vote_Share_Report.pdf"), 1.6),
        "CA": ((620, 2700), photo_card("real1b/Indian_Constituent_Assembly.JPG", 760), -1.4),
        "R2": ((620, 520), cap_card("R2", WK + "2014_Indian_general_election"), 1.5), "W19": ((1520, 470), cap_card("W19", WK + "2019_Indian_general_election"), -1.8),
        "W24": ((2420, 540), cap_card("W24", WK + "2024_Indian_general_election"), 1.2), "ECI": ((3330, 480), cap_card("ECI", "results.eci.gov.in"), -1.5),
        "A24": ((4230, 530), cap_card("A24", "adrindia.org/content/ls-poll-winners..."), 2.0), "PCS": ((5150, 500), cap_card("PCS", "results.eci.gov.in"), -1.2),
        "CAD": ((1520, 2740), cap_card("CAD", "constitutionofindia.net/debates/04-jan-1949/"), 1.8), "R6": ((2420, 2700), cap_card("R6", "constitutionofindia.net/debates/25-nov-1949/"), -1.6),
        "LC": ((3330, 2760), cap_card("LC", "lawcommissionofindia.nic.in (170th report)"), 1.4), "P4UK": ((4230, 2700), cap_card("P4UK", "en.m.wikipedia.org/wiki/2024_United_Kingdom_general_election"), -1.8),
        "P5LL": ((5150, 2740), cap_card("P5LL", "livelaw.in"), 1.6),
    }
    PH = [((1180, 1130), "real/ink2014.jpg", 6), ((1150, 2180), "photos/in_queue.jpg", -5), ((4580, 1100), "photos/nz_beehive.jpg", 5),
          ((4600, 2180), "photos/ch_bundeshaus.jpg", -4), ((300, 1640), "photos/uk_westminster.jpg", 4), ((5480, 1640), "photos/500f5978.jpg", -6)]
    for (x, y), p, r in PH: put(b, photo_card(p, 460), x, y, 1, r, 1, True)
    for k, ((x, y), im, r) in CARDS.items():
        put(b, im, x, y, 1, r, 1, True)
    for k, ((x, y), im, r) in CARDS.items():                     # red strings from each pin to the desk
        py = y - im.height / 2 + 20; d.line((x, py, 2880, 1620), fill=(190, 30, 30, 200), width=6)
    for k, ((x, y), im, r) in CARDS.items():
        py = y - im.height / 2 + 20; d.ellipse((x - 22, py - 22, x + 22, py + 22), fill=(210, 40, 40), outline=INK, width=4)
    b.alpha_composite(desk, (1920, 1080))                         # the strings run UNDER the desk (frame 0 = Part 6a's last frame)
    BOARD = b.convert("RGB")
CAMK = [(0.00, (2880, 1620, 1920)), (0.40, (2880, 1620, 1920)), (2.60, (2880, 1620, 5760)), (2.98, (2880, 1620, 5760)),
        (3.70, (1404, 1620, 2200)), (8.70, (1440, 1630, 2150)), (9.10, (1440, 1630, 2150)), (9.80, (4356, 1620, 2200)),
        (17.40, (4320, 1630, 2150)), (18.16, (4320, 1630, 2150)), (18.90, (1160, 2600, 2300)), (26.02, (1200, 2580, 2250))]
def cam(t):
    for (a, ka), (b, kb) in zip(CAMK, CAMK[1:]):
        if a <= t <= b:
            k = e_io(prog(t, a, b)); return tuple(ka[i] + (kb[i] - ka[i]) * k for i in range(3))
    return CAMK[-1][1]
def board_view(t):
    if BOARD is None: build_board()
    cx, cy, cw = cam(t); ch = cw * 9 / 16
    cx = clamp(cx, cw / 2, BWB - cw / 2); cy = clamp(cy, ch / 2, BHB - ch / 2)
    return BOARD.resize((W, H), Image.BILINEAR if cw > 2400 else Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).convert("RGBA")
def panel():
    c = Image.new("RGBA", (820, 700), CREAM + (255,)); ImageDraw.Draw(c).rectangle((0, 0, 819, 699), outline=INK, width=10); return c
BTN = None
def p_bsp(t):
    c = panel(); d = ImageDraw.Draw(c)
    put(c, label("2014", 40, INK, WHITE), 410, 60, 1, -2)
    if t >= 4.50: put(c, text("2.3 CRORE VOTES", "anton", 74, INK), 410, 150, pop(t, 4.50, 0.2), 0, 1, False)
    press = 6.1 <= t < 6.5
    d.ellipse((470, 470 + (10 if press else 0), 650, 560), fill=(200, 40, 40), outline=INK, width=6); d.rectangle((450, 520, 670, 600), fill=(90, 90, 96), outline=INK, width=6)
    el = P3.elephant(0.85, (0.6, 0.3), t >= 7.74)
    put(c, el, 250, 440 + (8 if press else 0), 1, wob(t, 3, 0.4), 1, False)
    if t >= 7.24:
        n = "0"; put(c, label("MPs ELECTED:", 34, INK, YEL), 300, 640, pop(t, 7.24, 0.2), -2)
        if t >= 8.08: put(c, text(n, "anton", 190, RED), 640, 330, pop(t, 8.08, 0.22), 8, 1, False)
    return c
H543 = P2A.hemicycle(543, 410, 520, 170, 340, 12); O543 = np.argsort(H543[:, 0])
RED331 = set(np.random.default_rng(31).choice(543, 331, replace=False).tolist())
def p_adr(t):
    c = panel(); d = ImageDraw.Draw(c)
    put(c, label("THE SAME PARLIAMENT · 2014", 32, INK, WHITE), 410, 60, 1, -1)
    lit = int(331 * e_out(prog(q12(t), 12.26, 13.6)))
    seen = 0
    for i, (x, y) in enumerate(H543):
        col = (190, 190, 186)
        if i in RED331:
            if seen < lit: col = RED
            seen += 1
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=col, outline=INK, width=1)
    if t >= 12.6: put(c, text("331", "anton", 130, RED), 410, 470, pop(t, 12.6, 0.2), 0, 1, False)
    if t >= 12.86: put(c, text("of 543 MPs", "i9", 34, INK), 410, 560, 1, 0, 1, False)
    if t >= 14.1: put(c, label("MORE VOTES AGAINST THEM THAN FOR THEM", 24, RED, WHITE), 410, 630, pop(t, 14.1, 0.2), -1)
    return c
def p_born(t):
    c = panel(); d = ImageDraw.Draw(c)
    if t >= 20.3: put(c, label("CHOSEN FOR", 34, INK, WHITE), 410, 70, pop(t, 20.3, 0.2), -2)
    if t >= 21.08: put(c, text("A NEWBORN INDIA", "anton", 84, INK), 410, 170, pop(t, 21.08, 0.2), 0, 1, False)
    if t >= 22.62:
        put(c, text("1951 literacy", "type", 36, INK), 260, 300, 1, 0, 1, False)
        L = int(560 * 0.183 * e_out(prog(q12(t), 22.88, 23.4))); d.rectangle((90, 340, 90 + 560, 400), outline=INK, width=4); d.rectangle((90, 340, 90 + L, 400), fill=GREY)
        if L > 50: c.alpha_composite(text("18%", "anton", 50, INK, 0), (110 + L, 342))
    if t >= 23.82:
        put(c, text("1947", "anton", 130, (120, 30, 30)), 410, 530, pop(t, 23.82, 0.25), -2, 1, False)
        put(c, text("a fresh wound: Partition", "type", 34, (120, 30, 30)), 410, 630, 1, 0, 1, False)
    return c
def s_board(t):
    cv = board_view(t)
    if 3.5 <= t < 8.95: put(cv, p_bsp(t), 1380, 560, pop(t, 3.5, 0.25) * 0.95, 1.2 + wob(t, 1, 0.2))
    if 9.6 <= t < 17.9: put(cv, p_adr(t), 540, 560, pop(t, 9.6, 0.25) * 0.95, -1.2 + wob(t, 2, 0.2))
    if 18.7 <= t < 26.1: put(cv, p_born(t), 1380, 520, pop(t, 18.7, 0.25) * 0.95, 1.0 + wob(t, 3, 0.2))
    if t < 0.4: return cv
    if 0.6 <= t < 2.9: put(cv, label("SO, HERE'S WHERE WE ARE", 44, YEL, INK), W / 2, 90, pop(t, 0.82, 0.2), -1)
    return cv

# ---------- 26.02 - 30.2 : BREAK, SPLIT SCREEN: THEN | NOW ----------
def half(im, z, t0, t, sep=False):
    iw, ih = im.size; r = max(W / 2 / iw, H / ih) * (1 + 0.06 * prog(t, t0, t0 + 5)); cw, ch = W / 2 / r, H / r
    out = im.resize((W // 2, H), Image.LANCZOS, box=(iw / 2 - cw / 2, ih / 2 - ch / 2, iw / 2 + cw / 2, ih / 2 + ch / 2)).convert("RGBA")
    if sep:
        a = np.asarray(out.convert("L")).astype(np.float32); out = Image.fromarray(np.stack([a * 1.05 + 10, a * 0.92, a * 0.72], 2).clip(0, 255).astype(np.uint8)).convert("RGBA")
    return out
SPLIT = None
def s_split(t):
    global SPLIT
    if SPLIT is None: SPLIT = (Image.open(f"{A}/real1b/Indian_Constituent_Assembly.JPG").convert("RGB"), Image.open(f"{A}/photos/in_queue.jpg").convert("RGB"))
    cv = Image.new("RGBA", (W, H), (20, 18, 16, 255)); k = e_out(prog(q12(t), 26.02, 26.4))
    L = half(SPLIT[0], 1, 26.02, t, True); R = half(SPLIT[1], 1, 26.02, t)
    cv.alpha_composite(L, (int(-W / 2 * (1 - k)), 0)); cv.alpha_composite(R, (int(W / 2 + W / 2 * (1 - k)), 0))
    d = ImageDraw.Draw(cv); d.rectangle((W / 2 - 6, 0, W / 2 + 6, H), fill=WHITE)
    put(cv, label("THEN · 1951", 40, INK, WHITE), 300, 90, pop(t, 26.18, 0.2), -2)
    put(cv, label("NOW", 40, WHITE, INK), W - 220, 90, pop(t, 26.30, 0.2), 2)
    if t >= 26.94: put(cv, label("THE COUNTRY: CHANGED", 40, (60, 150, 80), WHITE), W * 0.75, 840, pop(t, 26.94, 0.2), -2)
    if t >= 28.26:
        bar = Image.new("RGBA", (W, 110), (22, 20, 18, 235)); bar.alpha_composite(text("THE VOTING SYSTEM: FIRST PAST THE POST", "anton", 64, WHITE, 0), (360, 14))
        cv.alpha_composite(bar, (0, int(H - 110 * e_out(prog(q12(t), 28.26, 28.5)))))
    if t >= 29.24:
        s = Image.new("RGBA", (760, 160), (0, 0, 0, 0)); g = ImageDraw.Draw(s); g.rounded_rectangle((5, 5, 755, 155), 18, outline=RED, width=11)
        s.alpha_composite(text("UNCHANGED", "anton", 110, RED, 0), (60, 10)); put(cv, s, W / 2, 520, 1.6 - 0.6 * e_out(prog(q12(t), 29.24, 29.4)), -7, 0.95, False)
    put(cv, credit("Photos: Constituent Assembly (Wikimedia Commons, PD) · Al Jazeera English, CC BY-SA 2.0"), W / 2, 30, 1, 0, 1, False)
    return cv

# ---------- 30.2 - 42.2 : BREAK, AMBEDKAR: one vote, one (half a) value ----------
def hollow(s, size, fill_k, col=GOLD):
    t1 = text(s, "anton", size, col, 0); im = Image.new("RGBA", t1.size, (0, 0, 0, 0))
    m = t1.getchannel("A"); edge = m.filter(__import__("PIL.ImageFilter", fromlist=["x"]).FIND_EDGES).point(lambda v: 255 if v > 40 else 0)
    ol = Image.new("RGBA", t1.size, col + (255,)); ol.putalpha(edge.filter(__import__("PIL.ImageFilter", fromlist=["x"]).MaxFilter(5))); im.alpha_composite(ol)
    if fill_k > 0:
        w = int(t1.width * fill_k); fl = t1.crop((0, 0, w, t1.height)); im.alpha_composite(fl, (0, 0))
    return im
def s_amb(t):
    cv = Image.new("RGBA", (W, H), (22, 20, 18, 255))
    ph = P3.kenburns(P3.AMB, t, 30.2, 12.0, 1.0, 1.12, (0.0, -0.03)).convert("L").resize((W, H)).convert("RGBA")
    p = ph.crop((W // 2 - 380, 0, W // 2 + 380, H)); cv.alpha_composite(Image.blend(p, Image.new("RGBA", p.size, (22, 20, 18, 255)), 0.25), (90, 0))
    put(cv, credit("Dr B. R. Ambedkar · Photo: Wikimedia Commons, public domain (India)"), 470, 1050, 1, 0, 1, False)
    put(cv, text("25 NOVEMBER 1949", "type", 34, (236, 228, 210)), 1350, 170, pop(t, 30.74, 0.2), 0, 1, False)
    if t >= 32.02: put(cv, text("ONE VOTE.", "anton", 170, WHITE), 1350, 380, pop(t, 32.02, 0.22), 0, 1, False)
    if t >= 33.40:
        fk = 0.5 * e_io(prog(t, 37.0, 38.9))                  # "still waiting for the second half": it fills to HALF
        put(cv, hollow("ONE VALUE.", 170, fk), 1350, 600, pop(t, 33.40, 0.22), 0, 1, False)
    if t >= 35.04:
        yr = 1949 + int(77 * e_io(prog(q12(t), 35.04, 36.0)))
        put(cv, text(f"{yr}", "anton", 70, (236, 228, 210)), 1350, 820, 1, 0, 1, False)
        put(cv, text("75+ years later", "type", 34, (200, 190, 170)), 1350, 890, 1, 0, 1, False)
    if t >= 38.38: put(cv, label("STILL WAITING", 34, RED, WHITE), 1700, 700, pop(t, 38.38, 0.2), 6)
    return cv

# ---------- 42.2 - 51.3 : BREAK, THE SWITCH (not flipped: the viewer decides) ----------
WALL = Image.new("RGBA", (W, H), (226, 214, 190, 255))
_d = ImageDraw.Draw(WALL)
for _y in range(0, H, 6): _d.line((0, _y, W, _y), fill=(222, 210, 186), width=1)
def switch_img():
    im = Image.new("RGBA", (560, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 540, 740), 40, fill=(246, 242, 232), outline=INK, width=8)
    for y in (80, 680): d.ellipse((260, y - 18, 300, y + 18), fill=(200, 196, 186), outline=INK, width=3); d.line((266, y, 294, y), fill=INK, width=3)
    d.rounded_rectangle((170, 160, 390, 600), 30, fill=(214, 208, 196), outline=INK, width=6)
    d.rounded_rectangle((190, 180, 370, 380), 24, fill=WHITE, outline=INK, width=6)       # the rocker: TOP pressed = FPTP
    d.line((200, 380, 360, 380), fill=(150, 146, 136), width=10)
    return im
SW = None
def hand():
    im = Image.new("RGBA", (420, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((120, 50, 420, 170), 50, fill=(205, 150, 110), outline=INK, width=6)
    d.rounded_rectangle((0, 70, 190, 120), 25, fill=(205, 150, 110), outline=INK, width=6)
    d.line((210, 60, 210, 160), fill=(170, 110, 80), width=4); return im
def s_switch(t):
    global SW
    if SW is None: SW = switch_img()
    cv = WALL.copy(); d = ImageDraw.Draw(cv)
    put(cv, SW, W / 2, 560, pop(t, 42.3, 0.3) if t < 43 else 1, 0, 1, True)
    put(cv, label("FIRST PAST THE POST", 34, INK, WHITE), W / 2 - 470, 400, pop(t, 42.84, 0.2), -2)
    put(cv, label("PROPORTIONAL", 34, GOLD, INK), W / 2 + 430, 720, pop(t, 43.0, 0.2), 2)
    if t >= 42.74: put(cv, text("SHOULD INDIA SWITCH?", "anton", 96, INK), W / 2, 110, pop(t, 42.74, 0.22), 0, 1, False)
    if t >= 46.32:                                          # "Can we?": a finger reaches in ... and stops
        k = e_out(prog(q12(t), 46.32, 47.4)); x = W + 260 - 760 * k + 6 * math.sin(t * 9) * (t >= 48.5)
        put(cv, hand(), x, 520, 1, 0, 1, True)
    if t >= 48.5:
        for i, (x, y, r) in enumerate(((1300, 260, 8), (1480, 330, -10), (1620, 230, 12))):
            put(cv, text("?", "anton", 120, RED), x, y, pop(t, 48.5 + i * 0.12, 0.2), r, 1, False)
    if t >= 49.72:
        put(cv, label("TELL ME IN THE COMMENTS", 40, INK, YEL), W / 2, 980, pop(t, 49.72, 0.2), -1)
        for i, x in enumerate((360, 560, 1360, 1560)):
            b = P3.bubble("..." if i % 2 else "?", 40, "left" if i < 2 else "right")
            put(cv, b, x, 860 - (i % 2) * 70, pop(t, 49.9 + i * 0.12, 0.2), wob(t, i, 1.5), 1, True)
    return cv

# ---------- 51.3 - 77 : OUTRO, the TV open in REVERSE ----------
TVF = None; TVQ = None
def tv_init():
    global TVF, TVQ, REELIM
    cap = cv2.VideoCapture(f"{TV}/move_slow.mp4"); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.resize(f, (W, H)))
    TVQ = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/") + "tv_open/move_slow.track.json"))["quads"], np.float32)
    n = min(len(fr), len(TVQ)); TVF = fr[:n]; TVQ = TVQ[:n]
    REELIM = [cv2.imread(p) for p in sorted(glob.glob(f"{REEL}/*.jpg"))]
    global MEF
    cap = cv2.VideoCapture(ME); MEF = []                    # the owner's signature glimpse (their own footage, silent, 2.4 s)
    while True:
        ok, f = cap.read()
        if not ok: break
        MEF.append(beauty(cv2.resize(f, (W, H))))
REELIM = None; MEF = None
VIG = None
def beauty(f):
    """the owner's glimpse: ORIGINAL colours (owner: no B/W, no colour work); a light skin smoothing only; the 16:9 clip
    is cropped to the TV glass shape (~1.22:1) so nothing is squeezed, keeping the GUITAR on the right inside the screen"""
    f = cv2.copyMakeBorder(f[:, int(W * 0.27):], 36, 36, 0, 0, cv2.BORDER_REPLICATE); f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
    sm = cv2.resize(cv2.bilateralFilter(cv2.resize(f, (W // 2, H // 2)), 9, 25, 7), (W, H))
    f = cv2.addWeighted(f, 0.6, sm, 0.4, 0).astype(np.float32)
    return np.clip(f, 0, 255).astype(np.uint8)
REEL_END = 57.80                                            # the memory reel ends -> straight into THE GLIMPSE
GL0 = REEL_END; GL1 = GL0 + 2.5                             # the owner: the best 2.5 s (half speed: rises into the ring, eyes on the lens)
ME_IN = 30                                                  # first frame of the 60-fps clip used (= source frame 15)
MOVE_AT = GL1 - 0.8                                         # "YOUR MOVE." lands over the owner
OFF1 = GL1 + 0.25                                           # click off: squeeze to a line, then a dot
ARC0, ARC1 = OFF1, OFF1 + 1.8                               # then the camera swings back to the 3/4 view for the end card
FLASH = [(55.40, 55.50, 28), (56.70, 56.80, 52)]            # setup: 3-frame flashes of the owner inside the memory reel
def me_card(t):
    i = min(len(MEF) - 1, max(0, ME_IN + int((t - GL0) * 30))); f = MEF[i].astype(np.float32)
    if t < GL0 + 0.14:                                      # channel change: a burst of static, then the picture
        nz = np.random.default_rng(int(t * 1000)).integers(0, 255, (H // 4, W // 4, 1)).astype(np.float32)
        nz = cv2.resize(nz, (W, H), interpolation=cv2.INTER_NEAREST)[..., None]; k = prog(t, GL0, GL0 + 0.14); f = f * k + nz * (1 - k)
    y = int(((t - GL0) * 520) % (H + 300)) - 150; f[max(0, y):max(0, y + 140)] *= 1.07                     # a soft rolling bar
    if t >= MOVE_AT:                                        # YOUR MOVE. lands over the owner
        c = Image.fromarray(cv2.cvtColor(f.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert("RGBA")
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((0, H - 330, W, H), fill=(0, 0, 0, int(140 * prog(t, MOVE_AT, MOVE_AT + 0.2))))
        c.alpha_composite(sh); put(c, text("YOUR MOVE.", "anton", 200, WHITE), W / 2, H - 175, pop(t, MOVE_AT, 0.2), 0, 1, False)
        return cv2.cvtColor(np.asarray(c.convert("RGB")), cv2.COLOR_RGB2BGR)
    return f.clip(0, 255).astype(np.uint8)
EC0 = ARC0 + 0.9                                            # end card: ONE VOTE. ONE VALUE. / pass it on / share, subscribe
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2); r2 = nx * nx + ny * ny
MAPX = (nx * (1 + 0.06 * r2)) * (W / 2) + W / 2; MAPY = (ny * (1 + 0.06 * r2)) * (H / 2) + H / 2
SCANL = (1 - 0.16 * ((np.arange(H) % 4) < 2).astype(np.float32))[:, None, None]
def crt(card):
    c = cv2.remap(card, MAPX, MAPY, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) * SCANL
    return np.clip(c * 0.92 + cv2.GaussianBlur(c, (0, 0), 9) * 0.22, 0, 255)
SRC = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32)
R0, R1 = 52.2, REEL_END                                     # the camera arc, played backwards (faster: crisper ending)
def reel_card(t):
    n = len(REELIM)
    if t >= REEL_END: return REELIM[-1]
    for a, b, i in FLASH:
        if a <= t < b: return MEF[i]
    x = prog(t, R0 - 0.9, REEL_END); i = int(n * (x ** 0.85)); return REELIM[min(n - 1, i)]
LASTCARD = None
def last_card():
    global LASTCARD
    if LASTCARD is None:
        c = Image.new("RGBA", (W, H), (22, 20, 18, 255))
        put(c, text("ONE VOTE.", "anton", 220, WHITE), W / 2, 380, 1, 0, 1, False); put(c, hollow("ONE VALUE.", 220, 0.5), W / 2, 680, 1, 0, 1, False)
        LASTCARD = cv2.cvtColor(np.asarray(c.convert("RGB")), cv2.COLOR_RGB2BGR)
    return LASTCARD
SWITCH_END = None
def tv_frame(t):
    global SWITCH_END
    if TVF is None: tv_init()
    nf = len(TVF)
    if t < ARC0: i = nf - 1                                 # STRAIGHT-ON to the TV through the reel and the glimpse
    else: i = int(round((nf - 1) * (1 - e_io(prog(t, ARC0, ARC1)))))   # then swing back to the 3/4 view
    base = TVF[i]; q = TVQ[i]
    # what plays on the glass
    if t < R0 - 0.9:
        if SWITCH_END is None: SWITCH_END = cv2.cvtColor(np.asarray(s_switch(51.29).convert("RGB")), cv2.COLOR_RGB2BGR)
        card = SWITCH_END
    else:
        card = me_card(t) if t >= GL0 else reel_card(t)
        card = cv2.resize(card, (W, H)) if card.shape[1] != W else card
    on = 1.0; squash = 0.0
    g = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY)
    m = (g > 200).astype(np.uint8) * 255; hull = np.zeros_like(m); cv2.fillConvexPoly(hull, q.astype(np.int32), 255)
    m = cv2.bitwise_and(cv2.dilate(m, np.ones((5, 5), np.uint8)), cv2.dilate(hull, np.ones((15, 15), np.uint8)))
    m = cv2.GaussianBlur(m, (0, 0), 2.0).astype(np.float32)[..., None] / 255
    flick = g.astype(np.float32)[..., None] / 255
    Hc = cv2.getPerspectiveTransform(SRC, q)
    morph = 1 - e_io(prog(t, 51.30, R0 - 0.9)) if t < R0 - 0.9 else 0.0   # reverse dive: full frame -> the glass
    zoom = 1 + 2.2 * morph
    qc = q.mean(0); Z = np.array([[zoom, 0, qc[0] - zoom * qc[0] + morph * (W / 2 - qc[0])], [0, zoom, qc[1] - zoom * qc[1] + morph * (H / 2 - qc[1])], [0, 0, 1]], np.float32)
    HZ = Z @ Hc; HZ = HZ / HZ[2, 2]
    if morph > 0: HZ = (1 - morph ** 0.5) * HZ + morph ** 0.5 * np.eye(3, dtype=np.float32)
    if GL1 <= t < OFF1:                                     # click off: the picture squeezes to a line
        k_ = prog(t, GL1, OFF1); sy = max(0.004, 1 - k_); M = np.array([[1, 0, 0], [0, sy, H / 2 * (1 - sy)], [0, 0, 1]], np.float32)
        card = np.clip(cv2.warpPerspective(me_card(GL1 - 0.01), M, (W, H)).astype(np.float32) + 160 * k_, 0, 255).astype(np.uint8)
    elif t >= OFF1:                                         # the dot, lingering and fading
        card = np.zeros((H, W, 3), np.uint8); a = 1 - prog(t, OFF1, OFF1 + 1.0)
        if a > 0:
            r = int(10 + 40 * (1 - prog(t, OFF1, OFF1 + 0.25))); cv2.circle(card, (W // 2, H // 2), r, (255, 255, 255), -1); card = cv2.GaussianBlur(card, (0, 0), 14)
            card = (card.astype(np.float32) * a * 2.4).clip(0, 255).astype(np.uint8)
    content = crt(card) * (1 - morph) + card.astype(np.float32) * morph if morph > 0 else crt(card)
    baseZ = cv2.warpPerspective(base, Z, (W, H)).astype(np.float32)
    mZ = cv2.warpPerspective(m, Z, (W, H))[..., None] if morph > 0 else m
    if morph > 0:
        mm = cv2.warpPerspective(np.full((H, W), 255, np.uint8), HZ, (W, H)).astype(np.float32)[..., None] / 255
        mZ = np.maximum(mZ * (1 - morph), mm * morph)
    fZ = cv2.warpPerspective(flick, Z, (W, H))[..., None] if morph > 0 else flick
    glass = content.astype(np.float32)
    warped = cv2.warpPerspective(glass, HZ, (W, H))
    off = t >= OFF1
    lit = warped * (0.78 + 0.22 * fZ) + (4 if off else 18)
    if off: baseZ = baseZ * 0.82                            # the room dims when the TV is off
    out = lit * mZ + baseZ * (1 - mZ)
    if off:                                                 # the dark glass keeps a faint reflection, not the white glow
        out = out * (1 - mZ * 0.0)
    if GL0 <= t < OFF1:                                     # the screen's light spills into the room; the room falls back
        spill = cv2.GaussianBlur(lit * mZ, (0, 0), 60); room = 0.86 + 0.14 * (1 - prog(t, GL0, GL0 + 0.6))
        out = out * (mZ + (1 - mZ) * room) + spill * 0.28 * (1 - mZ)
    img = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert("RGBA")
    if t < GL0: z = 1 + 0.06 * e_io(prog(t, 51.3, GL0))    # camera: a slow dolly in, straight on ...
    elif t < OFF1: z = 1.06 + 0.24 * e_io(prog(t, GL0, GL1))   # ... into the screen while the owner is on ...
    else: z = 1.30 - 0.30 * e_io(prog(t, OFF1, ARC1))        # ... and back out as it swings to the end card
    if z > 1.001:
        cx, cy = q.mean(0)
        img = img.resize((W, H), Image.BICUBIC, box=(cx - cx / z, cy - cy / z, cx + (W - cx) / z, cy + (H - cy) / z))
    if t >= EC0: endcard(img, t)                            # the end card rides beside the TV (not zoomed)
    return img
def endcard(cv, t):
    k = e_out(prog(q12(t), EC0, EC0 + 0.6)); d = ImageDraw.Draw(cv)
    put(cv, text("ONE VOTE.", "anton", 70, WHITE), 330, 160, k, 0, k, False); put(cv, hollow("ONE VALUE.", 70, 0.5), 330, 240, k, 0, k, False)
    if t >= EC0 + 0.8: put(cv, text("If this story stays with you,", "marker", 34, (250, 240, 220)), 300, 400, pop(t, EC0 + 0.8, 0.25), -1, 1, False)
    if t >= EC0 + 1.3: put(cv, text("pass it on.", "marker", 56, YEL), 300, 468, pop(t, EC0 + 1.3, 0.25), -1, 1, False)
    if t >= EC0 + 1.9:                                           # SHARE + SUBSCRIBE (drawn buttons)
        sh = Image.new("RGBA", (300, 90), (0, 0, 0, 0)); g = ImageDraw.Draw(sh); g.rounded_rectangle((0, 0, 299, 89), 45, fill=(250, 246, 236), outline=INK, width=4)
        g.polygon([(36, 58), (36, 40), (64, 40), (64, 28), (88, 48), (64, 68), (64, 56), (48, 56)], fill=INK); sh.alpha_composite(text("SHARE", "i9", 36, INK, 0), (108, 24))
        put(cv, sh, 190, 600, pop(t, EC0 + 1.9, 0.22), -2)
    if t >= EC0 + 2.2:
        sb = Image.new("RGBA", (360, 90), (0, 0, 0, 0)); g = ImageDraw.Draw(sb); g.rounded_rectangle((0, 0, 359, 89), 45, fill=(204, 0, 0))
        sb.alpha_composite(text("SUBSCRIBE", "i9", 38, WHITE, 0), (40, 22)); put(cv, sb, 230, 710, pop(t, EC0 + 2.2, 0.22), 2)
        if t >= EC0 + 2.5:                                       # the bell rings
            bl = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); g = ImageDraw.Draw(bl)
            g.pieslice((14, 10, 76, 80), 180, 360, fill=WHITE, outline=INK, width=3); g.rectangle((14, 44, 76, 64), fill=WHITE, outline=INK, width=3); g.ellipse((36, 62, 54, 80), fill=WHITE, outline=INK, width=3)
            put(cv, bl, 465, 710, pop(t, EC0 + 2.5, 0.2), 18 * math.sin((t - EC0 - 2.5) * 18) * math.exp(-(t - EC0 - 2.5) * 2.5), 1, True)
    if t >= EC0 + 2.9: put(cv, text("the next story is already on the desk", "type", 26, (230, 220, 200)), 300, 820, 1, 0, 1, False)
    # (owner 2026-12-04: no dashed end-screen boxes; the YouTube end-screen elements sit on the right, clear of the TV)

SCENES = [(0, s_board), (26.02, s_split), (30.20, s_amb), (42.20, s_switch), (51.30, tv_frame)]
def frame(t):
    sc = [f for s, f in SCENES if t >= s][-1]
    cv = sc(t).copy()
    if 30.2 <= t < 30.5: cv = Image.blend(s_split(30.19), cv, prog(t, 30.2, 30.5))
    if 42.2 <= t < 42.5: cv = Image.blend(s_amb(42.19), cv, prog(t, 42.2, 42.5))
    cv.alpha_composite(GRAIN); return cv.convert("RGB")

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

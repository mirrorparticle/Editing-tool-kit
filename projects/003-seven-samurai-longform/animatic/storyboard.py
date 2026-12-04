#!/usr/bin/env python3
"""storyboard.py - 003 Seven Samurai: the FRAME CHART (storyboard) of the opening ~2 min + the ending.

  python3 projects/003-seven-samurai-longform/animatic/storyboard.py  -> animatic/storyboard_v1.png

Mock-ups only (no real TV footage here: drawn TV). Film frames = exports from the owner's Premiere
sequence "Samurai 1st reel Copy 01" (animatic/frames/, git-ignored).
"""
import math, os, random, textwrap
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FR = os.path.join(HERE, "frames")
FONTS = os.path.join(ROOT, "assets", "fonts")
def F(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
ANTON, INTER, MARK, TYPE = "anton-latin-400-normal.ttf", "inter-latin-700-normal.ttf", "marker.ttf", "typewriter.ttf"

INK = (22, 20, 18); PAPER = (236, 227, 207); RED = (176, 34, 38); W, H = 960, 540
random.seed(7)

def film(name, full=False):
    im = Image.open(os.path.join(FR, name)).convert("RGB")
    return im if full else im.crop((200, 0, 1400, 900))          # the film's own 4:3 picture

def fit(im, w, h):  return ImageOps.fit(im, (w, h), Image.LANCZOS)

def paper(w=W, h=H):
    im = Image.new("RGB", (w, h), PAPER)
    n = Image.effect_noise((w, h), 22).convert("RGB")
    im = Image.blend(im, ImageChops.multiply(im, ImageOps.colorize(n.convert("L"), (180, 170, 150), (255, 255, 255))), 0.55)
    return im

def shadowed(base, im, xy, angle=0, border=14, blur=10):
    ph = ImageOps.expand(im, border, fill=(245, 241, 232)) if border else im
    ph = ph.rotate(angle, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0)) if angle else ph
    ph = ph.convert("RGBA")
    sh = Image.new("RGBA", ph.size, (0, 0, 0, 0)); a = ph.split()[3]
    sh.putalpha(a.point(lambda v: v * 0.55))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.paste(sh, (xy[0] + 8, xy[1] + 12), sh); base.paste(ph, xy, ph)

def crt(im):
    im = im.copy(); d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, im.height, 4): d.line([(0, y), (im.width, y)], fill=(0, 0, 0, 40))
    glow = im.filter(ImageFilter.GaussianBlur(8)); return Image.blend(im, glow, 0.25)

def tv(content=None, state="on", zoom=1.0, label=None):
    """The owner's red set + vintage TV (drawn stand-in for the real footage)."""
    bg = Image.new("RGB", (W, H)); d = ImageDraw.Draw(bg)
    for y in range(H): d.line([(0, y), (W, y)], fill=(int(120 - 60 * y / H), int(18 - 8 * y / H), int(22 - 10 * y / H)))
    cx, cy = W // 2, H // 2 + 10; bw, bh = int(520 * zoom), int(400 * zoom)
    body = [cx - bw // 2, cy - bh // 2, cx + bw // 2, cy + bh // 2]
    d.rounded_rectangle(body, radius=int(40 * zoom), fill=(196, 188, 170), outline=(90, 84, 74), width=4)
    sw, sh = int(bw * 0.68), int(bh * 0.70); sx, sy = body[0] + int(bw * 0.06), body[1] + int(bh * 0.12)
    for k in range(3):   # knobs
        kx, ky = body[2] - int(bw * 0.13), body[1] + int(bh * (0.25 + 0.22 * k))
        r = int(18 * zoom); d.ellipse([kx - r, ky - r, kx + r, ky + r], fill=(60, 56, 50))
    d.rectangle([cx - int(bw * .35), body[3], cx - int(bw * .3), body[3] + 40], fill=(40, 36, 32))
    d.rectangle([cx + int(bw * .3), body[3], cx + int(bw * .35), body[3] + 40], fill=(40, 36, 32))
    mask = Image.new("L", (sw, sh), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw, sh], radius=int(46 * zoom), fill=255)
    if state == "off":
        scr = Image.new("RGB", (sw, sh), (14, 16, 16)); sd = ImageDraw.Draw(scr)
        for r, a in ((60, 30), (26, 120), (8, 255)): sd.ellipse([sw // 2 - r, sh // 2 - r, sw // 2 + r, sh // 2 + r], fill=(a, a, a))
        scr = scr.filter(ImageFilter.GaussianBlur(3))
    else:
        scr = crt(fit(content, sw, sh))
    bg.paste(scr, (sx, sy), mask)
    if label: d.text((sx + 16, sy + sh - 44), label, font=F(MARK, int(26 * zoom)), fill=(255, 255, 255))
    return bg

def arrow(d, pts, col=(255, 255, 255), w=5):
    d.line(pts, fill=col, width=w, joint="curve"); (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    for s in (2.6, -2.6): d.line([(x2, y2), (x2 + 22 * math.cos(a + s), y2 + 22 * math.sin(a + s))], fill=col, width=w)

def hand_circle(d, box, col=RED, w=7):
    x0, y0, x1, y1 = box; cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = [(cx + rx * (1 + .04 * math.sin(t * 3)) * math.cos(t), cy + ry * (1 + .05 * math.cos(t * 2)) * math.sin(t))
           for t in [i / 60 * 2 * math.pi * 1.12 - .4 for i in range(61)]]
    d.line(pts, fill=col, width=w, joint="curve")

def tag(im, text, col=RED):
    d = ImageDraw.Draw(im); f = F(ANTON, 30); tw = d.textlength(text, font=f)
    d.rectangle([0, 0, tw + 28, 46], fill=col); d.text((14, 3), text, font=f, fill=(255, 255, 255)); return im

# ----------------------------------------------------------------------------------------------- panels
P = []
def panel(time, title, see, hear, im, status="NEW"): P.append(dict(time=time, title=title, see=see, hear=hear, im=im, status=status))

panel("0:00.0", "TV POWERS ON", "Our signature. The red set, your vintage TV is dark; a bright dot, a line, the picture opens with a white flash.",
      "CRT switch-on click + hum. Nothing else.", tv(state="off"), "SIGNATURE")

im = tv(film("rgv.jpg", full=True)); d = ImageDraw.Draw(im)
arrow(d, [(110, 470), (170, 500), (260, 512)]); d.text((40, 420), "camera arcs 3/4 -> front", font=F(MARK, 26), fill=(255, 255, 255))
panel("0:00.3 - 0:05", "RGV PLAYS ON THE GLASS", "Your RGV clip ('bound scripts... they are failing') plays inside the TV with the CRT look while the camera arcs in.",
      "RGV's own line. A low taiko pulse under it, very quiet.", im, "YOUR EDIT, ON THE TV")

im = tv(film("titles.jpg", full=True), zoom=1.75); im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), .18); d = ImageDraw.Draw(im)
for k in range(18):
    a = k / 18 * 2 * math.pi; d.line([(W / 2 + 300 * math.cos(a), H / 2 + 300 * math.sin(a)), (W / 2 + 700 * math.cos(a), H / 2 + 700 * math.sin(a))], fill=(255, 255, 255), width=3)
panel("0:05.3", "DIVE THROUGH THE GLASS", "In the pause after 'failing' the camera dives into the screen; the glass morphs into the full frame.",
      "Whoosh into SILENCE.", im, "SIGNATURE")

panel("0:05.5 - 0:09", "'WELL... DIRECTED BY AKIRA KUROSAWA'", "Your title-card punchline lands FULL SCREEN, exactly as you cut it.",
      "Music OUT. One deep taiko hit on 'Kurosawa', then quiet.", fit(film("titles.jpg", full=True), W, H), "KEPT AS IS")

panel("0:10 - 0:37", "YOUR RAIN STREET", "Your night-rain clips, as cut. Only a light grade so they sit with the black-and-white film.",
      "Rain + a soft drone, one breathy shakuhachi phrase.", fit(film("rainstreet.jpg", full=True), W, H), "KEPT AS IS")

a = fit(film("rainstreet.jpg", full=True), W, H); b = fit(film("rainvillage.jpg"), W, H)
m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(560, 0), (W, 0), (W, H), (400, H)], fill=255); a.paste(b, (0, 0), m)
d = ImageDraw.Draw(a); d.line([(560, 0), (400, H)], fill=(255, 255, 255), width=6); d.text((600, 470), "same rain ->", font=F(MARK, 34), fill=(255, 255, 255))
panel("0:37", "MATCH CUT: YOUR RAIN -> KUROSAWA'S RAIN", "Your street rain cuts straight into the film's rain battle. 2026 -> 1954 in one cut.",
      "The rain sound carries straight across the cut.", a)

im = Image.new("RGB", (W, H), (10, 10, 10))
for i, n in enumerate(["raid.jpg", "fire.jpg", "kiku_sky.jpg"]):
    ph = fit(film(n), 420, 315); shadowed(im, ph, (60 + i * 200, 60 + i * 40), angle=(-6, 3, -2)[i], border=0, blur=14)
d = ImageDraw.Draw(im); d.text((40, 470), "48 stills x 8 frames, on the beat", font=F(MARK, 30), fill=(255, 255, 255))
panel("0:40 - 0:53", "THE FLICKER REEL", "Your 48-still burst stays, now cut exactly on the music's beats.",
      "The GROOVE enters (taiko + slap bass + hats); a vinyl scratch on the last still.", im, "YOUR EDIT, ON THE BEAT")

def desk(top=None):
    im = paper()
    for i, n in enumerate(["raid.jpg", "fire.jpg", "camp.jpg", "bandit.jpg", "samurai_sit.jpg", "kiku_rain.jpg"]):
        ph = fit(film(n), 300, 225); shadowed(im, ph, (40 + (i % 3) * 300 + random.randint(-20, 20), 30 + (i // 3) * 250 + random.randint(-15, 15)), angle=random.uniform(-9, 9))
    if top: shadowed(im, fit(film(top), 420, 315), (270, 110), angle=-3, blur=16)
    return im
im = desk(); d = ImageDraw.Draw(im); d.rectangle([500, 456, 930, 516], fill=(245, 241, 232)); d.text((515, 462), "'I couldn't let a frame go'", font=F(MARK, 32), fill=RED)
panel("~0:47", "BASE PATTERN: THE DESK OF STILLS", "Your screenshots printed as photos on a rice-paper desk; we push into the one you are talking about.",
      "YOUR VOICE. Groove drops low under the words.", im)

im = paper(); d = ImageDraw.Draw(im)
hand_circle(d, (360, 70, 600, 310), col=RED, w=16)
d.polygon([(400, 182), (430, 168), (540, 176), (566, 186), (540, 200), (430, 198)], fill=INK)   # brush stroke = kanji "one"
d.text((W / 2, 360), "THE RECRUITMENT", font=F(ANTON, 72), fill=INK, anchor="mm"); d.text((W / 2, 430), "CHAPTER ONE", font=F(TYPE, 28), fill=RED, anchor="mm")
panel("chapters", "INK CHAPTER CARD", "Brush ensō circle in red + the chapter in ink: Recruitment / The Village / Kikuchiyo / The Rain Battle.",
      "Brush swoosh + a seal-stamp thud.", im)

im = paper(); d = ImageDraw.Draw(im)
d.rounded_rectangle([60, 40, 900, 500], radius=14, fill=(250, 250, 250), outline=(120, 120, 120), width=2)
d.rectangle([60, 40, 900, 92], fill=(225, 225, 228)); [d.ellipse([80 + k * 26, 58, 96 + k * 26, 74], fill=c) for k, c in enumerate([(230, 90, 80), (240, 190, 70), (110, 190, 90)])]
d.rounded_rectangle([170, 52, 860, 82], radius=12, fill=(255, 255, 255)); d.text((185, 55), "en.wikipedia.org/wiki/Seven_Samurai", font=F(TYPE, 20), fill=(40, 40, 40))
d.text((100, 120), "Seven Samurai", font=F(INTER, 40), fill=INK)
for k, row in enumerate([("Directed by", "Akira Kurosawa"), ("Release date", "26 April 1954"), ("Running time", "207 minutes"), ("Country", "Japan")]):
    y = 200 + k * 60
    if k == 2: d.rectangle([330, y - 4, 560, y + 34], fill=(255, 226, 80))
    d.text((110, y), row[0], font=F(INTER, 26), fill=(90, 90, 90)); d.text((340, y), row[1], font=F(INTER, 26), fill=INK)
hand_circle(d, (310, 300, 590, 360)); d.text((620, 300), "3.5 hours!", font=F(MARK, 40), fill=RED)
panel("every ~45 s", "RESEARCH BEAT", "A fact at its real source: browser -> URL types in -> highlighter -> hand circle (here: the running time).",
      "Typing, highlighter squeak, one 'tick'.", im, "HOUSE STYLE")

im = paper(); ph = fit(film("kiku_rain.jpg"), 520, 390); shadowed(im, ph, (220, 60), border=10)
d = ImageDraw.Draw(im); hand_circle(d, (530, 210, 790, 470)); d.text((560, 470), "the clown is the heart", font=F(MARK, 36), fill=RED)
d.text((40, 40), "FREEZE", font=F(ANTON, 54), fill=INK)
panel("per opinion", "THE CLIP -> FREEZE -> YOUR POINT", "A short film moment (max ~8 s, 4:3 on paper, no black bars), then it freezes and we circle what you mean.",
      "Film sound up for the clip; record-scratch into the freeze; your voice.", im, "EXAMPLE NOTE")

im = Image.new("RGB", (W, H), (12, 12, 12)); sw = W // 7
for k, n in enumerate(["samurai_sit.jpg", "bow.jpg", "kiku_sky.jpg", "camp.jpg", "fire.jpg", "kiku_rain.jpg", "rainvillage.jpg"]):
    s = fit(film(n), sw - 6, H); im.paste(s, (k * sw + 3, 0))
    ImageDraw.Draw(im).text((k * sw + sw / 2, H - 70), str(k + 1), font=F(ANTON, 64), fill=(255, 255, 255) if k != 6 else RED, anchor="mm")
panel("pattern break", "ROLL CALL: SEVEN STRIPS", "Break: the frame splits into 7 vertical strips, one samurai each, slamming in one by one.",
      "7 taiko hits, then the groove snaps back.", im, "BREAK")

im = desk(top="bow.jpg"); d = ImageDraw.Draw(im); [d.line([(330 + k * 60, 40), (300 + k * 60, 95)], fill=INK, width=4) for k in range(5)]
panel("back to base", "BACK TO THE DESK", "The next still drops onto the pile: we are back in the base pattern until the next break.",
      "A paper flap, the groove at its normal level.", im)

im = tv(film("raid.jpg"), label="memory reel"); d = ImageDraw.Draw(im); arrow(d, [(860, 470), (800, 500), (700, 512)])
d.text((620, 420), "fly back OUT of the glass", font=F(MARK, 26), fill=(255, 255, 255))
panel("the end", "MEMORY REEL ON THE TV", "We fly back out of the glass; the whole video flashes on the TV, with two 3-frame flashes of you.",
      "Accelerating on the beat, then a stop.", im, "SIGNATURE")

sil = Image.new("RGB", (640, 480), (70, 66, 60)); sd = ImageDraw.Draw(sil)
sd.ellipse([250, 80, 390, 230], fill=(30, 28, 26)); sd.rounded_rectangle([190, 220, 450, 520], radius=80, fill=(30, 28, 26))
sd.ellipse([40, 40, 200, 200], outline=(250, 250, 240), width=10)   # ring light
im = tv(sil); d = ImageDraw.Draw(im); d.text((W / 2, 70), "YOUR MOVE.", font=F(ANTON, 60), fill=(255, 255, 255), anchor="mm")
panel("the end", "THE GLIMPSE", "The TV changes channel to YOU: ~2.5 s, straight-on, original colours, guitar in frame. Click off, end card.",
      "Your last line over you; CRT click-off; the theme resolves.", im, "SIGNATURE")

# ----------------------------------------------------------------------------------------------- sheet
COLS, PW = 3, 600; PH = PW * 9 // 16; TXT = 210; GAP = 34; HEAD = 200
rows = math.ceil(len(P) / COLS); SW = COLS * PW + (COLS + 1) * GAP; SH = HEAD + rows * (PH + TXT + GAP) + 80
sheet = paper(SW, SH); d = ImageDraw.Draw(sheet)
d.text((GAP, 36), "003 · SEVEN SAMURAI — FRAME CHART", font=F(ANTON, 64), fill=INK)
d.text((GAP, 120), "Opening (~first 2 min) + the ending. Times follow your current cut; your new voiceover will move them. "
       "Drawn TV = stand-in for your real TV footage.", font=F(INTER, 24), fill=(70, 64, 56))
for i, p in enumerate(P):
    r, c = divmod(i, COLS); x = GAP + c * (PW + GAP); y = HEAD + r * (PH + TXT + GAP)
    shadowed(sheet, fit(p["im"], PW, PH), (x, y), border=0, blur=8)
    tg = Image.new("RGB", (1, 1)); col = {"KEPT AS IS": (60, 110, 60), "SIGNATURE": RED, "BREAK": (200, 120, 0)}.get(p["status"], INK)
    f = F(ANTON, 22); tw = d.textlength(p["status"], font=f); d.rectangle([x + PW - tw - 24, y + 10, x + PW - 10, y + 44], fill=col)
    d.text((x + PW - tw - 17, y + 12), p["status"], font=f, fill=(255, 255, 255))
    d.rectangle([x, y, x + 44, y + 44], fill=INK); d.text((x + 22, y + 22), str(i + 1), font=F(ANTON, 26), fill=(255, 255, 255), anchor="mm")
    ty = y + PH + 12
    d.text((x, ty), p["time"], font=F(TYPE, 22), fill=RED); d.text((x, ty + 28), p["title"], font=F(ANTON, 28), fill=INK)
    yy = ty + 68
    for lab, txt in (("SEE", p["see"]), ("HEAR", p["hear"])):
        lines = textwrap.wrap(txt, 62)
        d.text((x, yy), lab, font=F(INTER, 17), fill=RED)
        for ln in lines: d.text((x + 58, yy), ln, font=F(INTER, 17), fill=(40, 36, 32)); yy += 22
        yy += 6
d.text((GAP, SH - 56), "Sound: all music/effects synthesized by us (copyright-free). Film clips stay short; your voice is never edited between the first and last word.",
       font=F(INTER, 20), fill=(90, 84, 74))
out = os.path.join(HERE, "storyboard_v1.png"); sheet.save(out, optimize=True); print(out, sheet.size)

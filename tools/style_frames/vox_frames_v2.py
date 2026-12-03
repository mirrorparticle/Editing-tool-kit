"""Style frames v2: Vox-collage grammar (docs/STYLE_VOX_COLLAGE.md). Usage: python3 vox_frames_v2.py <workdir>
workdir needs: kit/ (paper_kit.py output), r1.png (BSP capture frame), amb_halftone.png, fonts *.ttf."""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
S = sys.argv[1]; K = S + '/kit'; W, H = 1920, 1080
DESK = (228, 221, 207); RED = (184, 67, 63); HL = (218, 207, 8); INK = (23, 22, 20); PAPER = (238, 236, 232)
F = lambda n, s: ImageFont.truetype(S + '/' + n + '.ttf', s)
def desk():
    base = Image.open(K + '/paper_cream.png').convert('RGB')
    tint = Image.new('RGB', base.size, DESK)
    return Image.blend(base, tint, 0.55).convert('RGBA')
def shadow_place(bg, im, xy, rot=0):
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    a = im.split()[3]; sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste((20, 15, 10, 72), (0, 0), a)
    sh = sh.filter(ImageFilter.GaussianBlur(10)); bg.alpha_composite(sh, (xy[0] + 3, xy[1] + 6)); bg.alpha_composite(im, xy)
def tape(bg, xy, rot, i=1, s=1.0):
    t = Image.open(K + f'/tape_{i}.png').convert('RGBA'); t = t.resize((int(t.width * s), int(t.height * s)))
    t = t.rotate(rot, resample=Image.BICUBIC, expand=True); bg.alpha_composite(t, xy)
def label(text, size=44, pad=(26, 14)):
    f = F('inter-latin-900-normal', size); b = f.getbbox(text)
    im = Image.new('RGBA', (b[2] - b[0] + pad[0] * 2, b[3] - b[1] + pad[1] * 2), (23, 22, 20, 255))
    ImageDraw.Draw(im).text((pad[0] - b[0], pad[1] - b[1]), text, font=f, fill=(238, 236, 232)); return im
def card(w, h):
    return Image.new('RGBA', (w, h), PAPER + (255,))
def hl_under(layer, box):  # multiply highlighter onto a card (under the ink, pre-text)
    x0, y0, x1, y1 = box; hl = Image.new('RGBA', layer.size, (255, 255, 255, 0))
    d = ImageDraw.Draw(hl); rng = np.random.default_rng(2)
    pts = [(x0 + i, y0 + rng.integers(-3, 4)) for i in range(0, x1 - x0, 12)] + [(x1, y1 + rng.integers(-3, 4))] + \
          [(x0 + i, y1 + rng.integers(-3, 4)) for i in range(x1 - x0, 0, -12)]
    d.polygon(pts, fill=HL + (230,))
    rgb = ImageChops.multiply(layer.convert('RGB'), Image.composite(hl, Image.new('RGBA', layer.size, (255, 255, 255, 255)), hl).convert('RGB'))
    out = rgb.convert('RGBA'); out.putalpha(layer.split()[3]); return out
def red_loop(d, box, w=8, seed=1):
    x0, y0, x1, y1 = box; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; rx, ry = (x1 - x0) / 2 + 26, (y1 - y0) / 2 + 20
    pts = []
    for i in range(80):
        a = -1.95 + i / 79 * math.pi * 2.15; j = 1 + 0.035 * math.sin(i * 0.4 + seed); g = 1 + 0.06 * i / 80
        pts.append((cx + rx * j * g * math.cos(a), cy + ry * j * g * math.sin(a)))
    d.line(pts, fill=RED + (235,), width=w, joint='curve')

# -------- V2-A: evidence fills the frame --------
bg = desk()
r1 = Image.open(S + '/r1.png').convert('RGBA').crop((0, 180, 960, 860)).resize((1340, 949))
sheet = Image.new('RGBA', (r1.width + 36, r1.height + 36), PAPER + (255,)); sheet.alpha_composite(r1, (18, 18))
shadow_place(bg, sheet, (120, 70), rot=-1.2)
tape(bg, (230, 40), -7, 1, 1.2); tape(bg, (1240, 52), 9, 2, 1.2)
d = ImageDraw.Draw(bg)
red_loop(d, (590, 372, 900, 440), seed=2)                       # around "0 / 543" in the 2014 row
lab = label('BSP · LOK SABHA 2014'); bg.alpha_composite(lab, (1290, 860))
d.text((1300, 930), 'Source: Wikipedia, results table', font=F('typewriter', 28), fill=(70, 64, 58))
bg.convert('RGB').save(S + '/v2_evidence.png')

# -------- V2-B: the quote, archive print + card --------
bg = desk()
amb = Image.open(S + '/amb_halftone.png').convert('RGBA'); amb = amb.resize((620, int(620 * amb.height / amb.width)))
shadow_place(bg, amb, (110, 120), rot=-2.5)
tape(bg, (190, 92), -10, 1); tape(bg, (560, 860), 8, 3)
c = card(1000, 560); cd = ImageDraw.Draw(c)
c = hl_under(c, (50, 452, 860, 556)); cd = ImageDraw.Draw(c)
fq = F('anton-latin-400-normal', 96)
cd.text((60, 60), '“In politics we will be', font=fq, fill=INK)
cd.text((60, 190), 'recognizing the principle of', font=F('anton-latin-400-normal', 82), fill=INK)
cd.text((60, 330), 'one man one vote and', font=fq, fill=INK)
cd.text((60, 440), 'one vote one value.”', font=fq, fill=INK)
shadow_place(bg, c, (820, 180), rot=1.2)
d = ImageDraw.Draw(bg)
d.line([(888, 752), (1100, 757), (1350, 750), (1660, 756)], fill=RED + (235,), width=8, joint="curve")   # hand underline (stacked lines: never circle through text)
lab = label('DR. B.R. AMBEDKAR · 25 NOV 1949', 38); bg.alpha_composite(lab, (140, 940))
bg.convert('RGB').save(S + '/v2_quote.png')
print('v2 ok')

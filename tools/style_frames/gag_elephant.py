"""Gag frame: 'the elephant with no seat' (002). Usage: python3 gag_elephant.py <workdir>
workdir: kit/ (paper_kit), img/ele_cut.png (cut-out of a public-domain engraving), fonts *.ttf"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = sys.argv[1]; K = S + '/kit'; W, H = 1920, 1080
DESK = (228, 221, 207); RED = (184, 67, 63); INK = (23, 22, 20)
F = lambda n, s: ImageFont.truetype(S + '/' + n + '.ttf', s)
bg = Image.blend(Image.open(K + '/paper_cream.png').convert('RGB'), Image.new('RGB', (W, H), DESK), 0.55).convert('RGBA')
rng = np.random.default_rng(5)
# --- paper Parliament: 543 paper seats, all taken ---
cx, cy = 960, 860
rows, r0, r1 = 13, 250, 690
radii = [r0 + (r1 - r0) * i / (rows - 1) for i in range(rows)]
tot = sum(radii); counts = [round(543 * r / tot) for r in radii]; counts[-1] += 543 - sum(counts)
cols = [(126, 110, 98), (150, 120, 96), (104, 112, 118), (132, 128, 112), (118, 96, 92), (96, 104, 96)]
seats = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(seats)
shad = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hd = ImageDraw.Draw(shad)
for i, r in enumerate(radii):
    k = counts[i]
    for j in range(k):
        a = math.pi + 0.08 + (j / (k - 1)) * (math.pi - 0.16)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        s = 9 + i * 0.35; c = cols[int(rng.integers(0, len(cols)))]
        hd.ellipse([x - s + 2, y - s + 4, x + s + 2, y + s + 4], fill=(30, 20, 10, 60))
        sd.ellipse([x - s, y - s, x + s, y + s], fill=c + (255,))
        sd.ellipse([x - s * 0.45, y - s * 0.6, x + s * 0.2, y - s * 0.1], fill=(255, 255, 255, 50))
bg.alpha_composite(shad.filter(ImageFilter.GaussianBlur(3))); bg.alpha_composite(seats)
# --- elephant sticker (white border) in the well ---
el = Image.open(S + '/img/ele_cut.png').convert('RGBA')
el = el.resize((470, int(470 * el.height / el.width)), Image.LANCZOS)
a = el.split()[3].point(lambda v: 255 if v > 60 else 0)
pad = 18; big = Image.new('L', (el.width + pad * 2, el.height + pad * 2), 0); big.paste(a, (pad, pad))
rim = big.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1))
st = Image.new('RGBA', big.size, (0, 0, 0, 0)); st.paste((241, 239, 233, 255), (0, 0), rim); st.alpha_composite(el, (pad, pad))
st = st.rotate(-3, resample=Image.BICUBIC, expand=True)
sh = Image.new('RGBA', st.size, (0, 0, 0, 0)); sh.paste((25, 15, 8, 80), (0, 0), st.split()[3]); sh = sh.filter(ImageFilter.GaussianBlur(9))
ex, ey = 700, 640
bg.alpha_composite(sh, (ex + 4, ey + 8)); bg.alpha_composite(st, (ex, ey))
d = ImageDraw.Draw(bg)
# --- '0 SEATS' tag on a red string ---
tag_f = F('inter-latin-900-normal', 54); b = tag_f.getbbox('0 SEATS')
tag = Image.new('RGBA', (b[2] - b[0] + 56, b[3] - b[1] + 34), INK + (255,))
ImageDraw.Draw(tag).text((28 - b[0], 17 - b[1]), '0 SEATS', font=tag_f, fill=(238, 236, 232))
tag = tag.rotate(8, resample=Image.BICUBIC, expand=True)
d.line([(1035, 930), (1150, 965), (1250, 930)], fill=RED + (255,), width=5, joint='curve')
bg.alpha_composite(tag, (1240, 880))
# --- typed label + marker aside ---
lab_f = F('inter-latin-900-normal', 40); t = 'LOK SABHA 2014 · 543 SEATS · ALL TAKEN'; b = lab_f.getbbox(t)
lab = Image.new('RGBA', (b[2] - b[0] + 52, b[3] - b[1] + 28), INK + (255,)); ImageDraw.Draw(lab).text((26 - b[0], 14 - b[1]), t, font=lab_f, fill=(238, 236, 232))
bg.alpha_composite(lab, (520, 70))
d.text((80, 900), '2,29,46,182 votes...', font=F('marker', 54), fill=INK)
d.text((80, 975), '...and nowhere to sit.', font=F('marker', 54), fill=RED)
d.line([(600, 1000), (660, 985), (700, 950)], fill=RED + (230,), width=6, joint='curve')
d.polygon([(706, 942), (684, 950), (700, 966)], fill=RED)
d.text((1380, 1040), 'Elephant: public-domain engraving (BHL)', font=F('typewriter', 22), fill=(90, 84, 76))
bg.convert('RGB').save(S + '/gag_elephant.png'); print('gag ok')

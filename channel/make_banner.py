#!/usr/bin/env python3
"""YouTube channel banner (2560x1440; text + TV inside the 1546x423 safe area all devices show).
  python3 channel/make_banner.py <frame from ~/toolkit_assets/tv_open/tv.mp4 at 0 s, 3840x2160 png> ~/toolkit_assets/paper/kit
Writes "Unkempt banner 2560x1440.jpg" + preview_guides.jpg (green = safe area, blue = desktop strip) in the cwd."""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os; FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/"); KIT = sys.argv[2]
W, H = 2560, 1440
SX0, SX1, SY0, SY1 = 507, 2053, 508, 931          # YouTube safe area (all devices)
fr = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB)
# background: the same room, blurred, covering the full banner (seen on TVs)
src = np.concatenate([fr[:, 2700:3840][:, ::-1], fr[:, 2700:3840]], 1)     # the room WITHOUT the TV (mirrored bokeh)
bg = cv2.resize(src, (W, H))
bg = cv2.GaussianBlur(bg, (0, 0), 25).astype(np.float32) * 0.92
# the TV, sharp, scaled so it fits inside the safe height
s = 0.42; fw, fh = int(3840 * s), int(2160 * s); f = cv2.resize(fr, (fw, fh), interpolation=cv2.INTER_AREA).astype(np.float32)
q = np.array([[1498, 823], [2407, 720], [2535, 1471], [1587, 1576]], np.float32) * s
ox, oy = 1640 - int(q[:, 0].mean()) + 60, 735 - int(q[:, 1].mean()) + 20     # screen centre near (1700,755)
# screen content: UNKEMPT, ink on the glowing glass, scanlines
sc = Image.new("RGB", (900, 760), (238, 242, 246)); d = ImageDraw.Draw(sc)
fa = ImageFont.truetype(FD + "anton-latin-400-normal.ttf", 250); d.text((450, 330), "UNKEMPT", font=fa, fill=(18, 18, 22), anchor="mm")
ft = ImageFont.truetype(FD + "typewriter.ttf", 64); d.text((450, 560), "now playing", font=ft, fill=(200, 40, 40), anchor="mm")
a = np.asarray(sc).astype(np.float32); a[::6] *= 0.86
yy, xx = np.mgrid[0:760, 0:900]; r = ((xx - 450) / 450) ** 2 + ((yy - 380) / 380) ** 2; a *= (1 - 0.35 * np.clip(r, 0, 1) ** 2)[..., None]
M = cv2.getPerspectiveTransform(np.float32([[0, 0], [900, 0], [900, 760], [0, 760]]), q)
warp = cv2.warpPerspective(a, M, (fw, fh)); mask = cv2.warpPerspective(np.ones((760, 900), np.float32), M, (fw, fh))
mask = cv2.GaussianBlur(cv2.erode(mask, np.ones((9, 9))), (0, 0), 3)[..., None]
f = f * (1 - mask) + warp * mask
# paste the frame with feathered edges
fm = np.zeros((fh, fw), np.float32); fm[200:-200, 260:-260] = 1; fm = cv2.GaussianBlur(fm, (0, 0), 140)[..., None]
x0, y0 = ox, oy; xa, ya = max(0, x0), max(0, y0); xb, yb = min(W, x0 + fw), min(H, y0 + fh)
sub = bg[ya:yb, xa:xb]; fs = f[ya - y0:yb - y0, xa - x0:xb - x0]; ms = fm[ya - y0:yb - y0, xa - x0:xb - x0]
bg[ya:yb, xa:xb] = sub * (1 - ms) + fs * ms
# left-side darkening so the type reads
xs = np.arange(W, dtype=np.float32); g = np.clip((1350 - xs) / 700, 0, 1) * 0.55; bg *= (1 - g)[None, :, None]
img = Image.fromarray(bg.clip(0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(img)
YEL, CREAM = (255, 204, 41), (246, 238, 222)
F = lambda n, s_: ImageFont.truetype(FD + n, s_)
def shadow(xy, t, font, fill, anchor="la"):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0], xy[1] + 8), t, font=font, fill=(0, 0, 0, 190), anchor=anchor)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); ImageDraw.Draw(img).text(xy, t, font=font, fill=fill, anchor=anchor)
shadow((570, 545), "STORIES,", F("anton-latin-400-normal.ttf", 132), CREAM)
shadow((570, 700), "RESEARCHED.", F("anton-latin-400-normal.ttf", 132), YEL)
# hand-drawn circle around RESEARCHED (our research signature)
c = Image.new("RGBA", img.size, (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
bb = d.textbbox((570, 700), "RESEARCHED.", font=F("anton-latin-400-normal.ttf", 132))
for k in range(3): cd.arc((bb[0] - 40 - 3 * k, bb[1] - 10 - 2 * k, bb[2] + 30 + 2 * k, bb[3] + 25 + 3 * k), 195 + 7 * k, 545 - 5 * k, fill=(226, 35, 35, 235), width=7)
img.alpha_composite(c)
shadow((576, 915), "politics · history · everything in between", F("typewriter.ttf", 40), CREAM, "ls")
# grain
gr = Image.open(KIT + "/grain_overlay.png").convert("RGBA").resize((W, H)); ga = np.asarray(gr).copy(); ga[..., 3] = (ga[..., 3] * 0.35).astype(np.uint8)
img.alpha_composite(Image.fromarray(ga))
out = img.convert("RGB"); out.save("Unkempt banner 2560x1440.jpg", quality=93)
# preview with safe-area guides
p = out.copy(); pd = ImageDraw.Draw(p); pd.rectangle((SX0, SY0, SX1, SY1), outline=(0, 255, 0), width=4)
pd.rectangle((0, SY0, W, SY1), outline=(0, 160, 255), width=3); p.resize((1280, 720)).save("preview_guides.jpg", quality=85)

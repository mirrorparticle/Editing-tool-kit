#!/usr/bin/env python3
"""REMASTER of the early parts (1a, 1b, 1c, 2a, 2b), owner 2026-12-04: apply the later rules to the parts built before
them: BREAK THE PATTERN (visual + sound, a different break each time, relevant, then back), MORE REAL PICTURES, and
break the on-twos look for a moment (every break here moves SMOOTHLY on ones, then the stop-motion base returns).

The approved part is NOT rebuilt: its frames are read from the approved preview and only the break windows are drawn
on top, so timing, continuity (first/last frames) and the voice stay exactly as approved.

  python3 remaster_early.py --part 1b --src "Part 1b.mp4" --assets <dir> --out "Part 1b v2.mp4"
  python3 remaster_early.py --part 1b --assets <dir> --list          # print the break list (for the score)

Break types: PHOTO (full-bleed real photo, smooth push, whip in/out), ZOOM (crash zoom into a detail + hold),
FREEZE (freeze frame, desaturate, stamp), TEXT (black frame, one line), FLIP (the frame turns upside down),
FINISH (photo-finish: freeze, B/W, a finish line sweeps).  Times = OUTPUT time of the part (after any head trim).
"""
import math, subprocess, sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def arg(n, d=None): return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
PART, A = arg("part"), arg("assets")
W, H, FPS = 1920, 1080, 30
INK, WHITE, YEL, RED = (20, 20, 22), (250, 250, 250), (246, 205, 70), (214, 48, 40)
LEFT_C, BOX_C = (555, 470), (1420, 505)

# t = output time of the part; photo credits = CREDITS.md (same files as the earlier parts)
BREAKS = {
    "1a": [dict(k="PHOTO", a=10.36, b=12.30, img="real/colombo_crowd.jpg", top="SRI LANKA", sub="about 2.1 crore people",
                note="fewer than one party's 2.29 crore votes", credit="Colombo · Jerome, Flickr, CC BY 2.0")],
    "1b": [dict(k="ZOOM", a=13.95, b=15.55, c=LEFT_C, z=2.1, top="56 PAGES"),
           dict(k="FREEZE", a=33.72, b=35.40, top="WAIT. SOMEBODY", sub="ARGUED AGAINST IT?"),
           dict(k="PHOTO", a=43.00, b=44.92, img="real1b/files_govt.jpg", top="STILL ON THE SHELF", sub="since 1999",
                credit="Government files · Ganesh Dhamodkar, Flickr, CC BY 2.0", dust=True)],
    "1c": [dict(k="PHOTO", a=3.70, b=6.80, img="real1c/finish_boswell.jpg", top="FIRST PAST", sub="THE POST",
                note="first one past the post wins. nothing else counts.", credit="Photo finish · MJ Boswell, Flickr, CC BY 2.0"),
           dict(k="TEXT", a=40.42, b=42.70, top="THE OTHER 65%", sub="?"),
           dict(k="FINISH", a=66.13, b=67.90, top="CLOSE RACE", sub="34% vs 33%: winner takes the seat")],
    "2a": [dict(k="ZOOM", a=27.88, b=29.70, c=BOX_C, z=1.9, top="61% OF PARLIAMENT"),
           dict(k="FLIP", a=60.13, b=62.40, top="MORE VOTES AGAINST", sub="THAN FOR"),
           dict(k="PHOTO", a=75.36, b=78.30, img="photos/774c7484.jpg", top="COUNT EVERYONE", sub="who could vote",
                credit="Election day · Public.Resource.Org, Flickr, CC BY 2.0")],
    "2b": [dict(k="PHOTO", a=26.30, b=28.90, img="photos/7754da22.jpg", top="SAME VOTES.", sub="DIFFERENT POWER.",
                credit="Raisina Hill · Christian Haugen, Flickr, CC BY 2.0"),
           dict(k="ZOOM", a=56.70, b=58.60, c=BOX_C, z=1.7, top="THE BIG QUESTION")],
}[PART]

def font(name, s):
    f = {"anton": "anton-latin-400-normal.ttf", "i9": "inter-latin-900-normal.ttf", "type": "typewriter.ttf", "marker": "marker.ttf"}[name]
    return ImageFont.truetype(f"{A}/{f}", s)
def txt(s, name, size, fill, pad=8):
    f = font(name, size); x0, y0, x1, y1 = f.getbbox(s)
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - x0, pad - y0), s, font=f, fill=fill); return im
def bar(s, size, bg, fg, name="anton"):
    t = txt(s, name, size, fg, 0); im = Image.new("RGBA", (t.width + size, t.height + int(size * 0.55)), bg + (255,))
    im.alpha_composite(t, (size // 2, int(size * 0.275))); return im
def put(cv, im, cx, cy, s=1.0, rot=0.0, alpha=1.0):
    if s <= 0.01 or alpha <= 0: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: a = im.getchannel("A").point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.35)))
    cv.alpha_composite(sh, (int(cx - im.width / 2 + 8), int(cy - im.height / 2 + 10)))
    cv.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def eout(x): x = min(1, max(0, x)); return 1 - (1 - x) ** 3
def pop(t, at, d=0.22):
    x = (t - at) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return 1 + 0.25 * math.sin(x * math.pi) * (1 - x) + (eout(x) - 1)

def cover(img, s=1.0, dx=0.0, dy=0.0):
    k = max(W / img.width, H / img.height) * s; w, h = int(img.width * k), int(img.height * k)
    im = img.resize((w, h), Image.LANCZOS); x = (w - W) / 2 + dx * (w - W) / 2; y = (h - H) / 2 + dy * (h - H) / 2
    return im.crop((int(x), int(y), int(x) + W, int(y) + H))
PHOTO_CACHE = {}

def fx_photo(base, t, B):
    a, b = B["a"], B["b"]; d = b - a; x = (t - a) / d
    if B["img"] not in PHOTO_CACHE: PHOTO_CACHE[B["img"]] = Image.open(f"{A}/{B['img']}").convert("RGB")
    ph = cover(PHOTO_CACHE[B["img"]], 1.08 + 0.10 * x, 0.25 - 0.5 * x, -0.1)       # smooth Ken Burns ON ONES
    ph = Image.fromarray(np.clip(np.asarray(ph).astype(np.float32) * 0.92 + 6, 0, 255).astype(np.uint8)).convert("RGBA")
    vg = Image.new("L", (W, H), 0); ImageDraw.Draw(vg).rectangle((0, H - 360, W, H), fill=150); vg = vg.filter(ImageFilter.GaussianBlur(120))
    ph.paste((0, 0, 0, 255), (0, 0), vg)
    if B.get("dust"):
        r = np.random.default_rng(7); dd = ImageDraw.Draw(ph)
        for i in range(70):
            px = (r.uniform(0, W) + 30 * math.sin(t * 0.7 + i)) % W; py = (r.uniform(0, H) - 25 * t * r.uniform(0.3, 1)) % H
            rr = r.uniform(1.5, 4); dd.ellipse((px - rr, py - rr, px + rr, py + rr), fill=(255, 240, 210, int(r.uniform(60, 150))))
    put(ph, bar(B["top"], 92, INK, WHITE), 160 + bar(B["top"], 92, INK, WHITE).width / 2, 760, pop(t, a + 0.25), -1.5)
    if B.get("sub"):
        sb = bar(B["sub"], 60, YEL, INK); put(ph, sb, 170 + sb.width / 2, 880, pop(t, a + 0.5), 1.0)
    if B.get("note") and t > a + 0.9:
        nt = txt(B["note"], "type", 34, (240, 236, 226)); ph.alpha_composite(nt, (176, 948))
    cr = txt(B["credit"], "type", 20, (225, 225, 225)); ph.alpha_composite(cr, (W - cr.width - 24, H - cr.height - 16))
    # whip in from the right, whip out to the left (motion-blurred, ON ONES)
    tin, tout = 0.22, 0.22; cv = base.convert("RGBA")
    if t < a + tin: off = (1 - eout((t - a) / tin)) * W
    elif t > b - tout: off = -ease((t - (b - tout)) / tout) * W
    else: off = 0
    if off:
        k = int(abs(off) * 0.06) | 1; ker = np.zeros((1, k), np.float32); ker[0] = 1 / k
        if off > 0: view = Image.new("RGBA", (W, H)); view.paste(cv, (0, 0)); view.paste(ph, (int(off), 0))
        else: view = Image.new("RGBA", (W, H)); view.paste(ph, (int(off), 0)); view.paste(cv, (int(off) + W, 0))
        return Image.fromarray(cv2.filter2D(np.asarray(view.convert("RGB")), -1, ker))
    return ph.convert("RGB")

def zoom_view(img, cx, cy, z):
    w, h = W / z, H / z; x0 = min(max(cx - w / 2, 0), W - w); y0 = min(max(cy - h / 2, 0), H - h)
    return img.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
def fx_zoom(base, t, B):
    a, b = B["a"], B["b"]; cx, cy = B["c"]
    k = eout((t - a) / 0.28) if t < b - 0.28 else 1 - ease((t - (b - 0.28)) / 0.28)
    z = 1 + (B["z"] - 1) * k + 0.04 * k * (t - a)                 # crash in, slow creep, crash out
    cv = zoom_view(base, cx, cy, z).convert("RGBA")
    if 0.02 < k < 0.98:
        cv = Image.fromarray(cv2.GaussianBlur(np.asarray(cv.convert("RGB")), (0, 0), 3 * (1 - abs(2 * k - 1)) + 0.1)).convert("RGBA")
    if a + 0.25 <= t < a + 0.32: cv = Image.blend(cv, Image.new("RGBA", (W, H), WHITE + (255,)), 0.5)
    if t > a + 0.3 and t < b - 0.25:
        lb = bar(B["top"], 84, RED, WHITE); put(cv, lb, W / 2, H - 150, pop(t, a + 0.3), -2)
    return cv.convert("RGB")

FROZEN = {}
def fx_freeze(base, t, B, finish=False):
    a, b = B["a"], B["b"]
    if id(B) not in FROZEN: FROZEN[id(B)] = base.copy()
    fr = FROZEN[id(B)]
    if t > b - 0.12: return base                                       # unfreeze: straight back into the base
    k = ease((t - a) / 0.2)
    g = np.asarray(fr).astype(np.float32); gray = g.mean(2, keepdims=True)
    g = g * (1 - 0.85 * k) + gray * 0.85 * k
    if finish: g = (gray * 1.1 - 10).repeat(3, 2) * k + np.asarray(fr) * (1 - k)
    cv = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8))
    cv = zoom_view(cv, W / 2, H / 2, 1 + 0.05 * k + 0.01 * (t - a)).convert("RGBA")
    d = ImageDraw.Draw(cv)
    if finish:                                                         # the finish line sweeps across, ON ONES
        x = int(200 + (W - 400) * eout((t - a) / 0.6)); d.rectangle((x - 4, 0, x + 4, H), fill=RED)
        for y in range(0, H, 60): d.line((x - 30, y, x - 8, y), fill=WHITE, width=2)
    if a <= t < a + 0.07: cv = Image.blend(cv, Image.new("RGBA", (W, H), WHITE + (255,)), 0.85)
    lb = bar(B["top"], 110, RED if not finish else INK, WHITE); put(cv, lb, W / 2, H / 2 - 70, pop(t, a + 0.12), -3)
    if B.get("sub"):
        sb = bar(B["sub"], 58, YEL, INK, "anton"); put(cv, sb, W / 2, H / 2 + 70, pop(t, a + 0.4), 2)
    return cv.convert("RGB")

def fx_text(base, t, B):
    a, b = B["a"], B["b"]
    if t < a + 0.08 or t > b - 0.08: return Image.blend(base, Image.new("RGB", (W, H), INK), 0.7)
    cv = Image.new("RGBA", (W, H), INK + (255,))
    big = txt(B["top"], "anton", 190, WHITE); put(cv, big, W / 2, H / 2 - 40, 1.0 + 0.04 * (t - a), 0)
    if B.get("sub") and t > a + 0.9:
        q = txt(B["sub"], "anton", 150, RED); put(cv, q, W / 2 + big.width / 2 + 90, H / 2 - 40, pop(t, a + 0.9), 8)
    return cv.convert("RGB")

def fx_flip(base, t, B):
    a, b = B["a"], B["b"]
    if t < a + 0.35: r = 180 * ease((t - a) / 0.35)
    elif t > b - 0.35: r = 180 * (1 - ease((t - (b - 0.35)) / 0.35))
    else: r = 180
    s = 1 - 0.18 * math.sin(math.radians(r))
    im = base.rotate(r, Image.BICUBIC, fillcolor=INK).resize((int(W * s), int(H * s)), Image.BICUBIC)
    cv = Image.new("RGBA", (W, H), INK + (255,)); cv.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    if r > 170:
        lb = bar(B["top"], 84, RED, WHITE); put(cv, lb, W / 2, 140, pop(t, a + 0.4), -2)
        sb = bar(B["sub"], 64, YEL, INK); put(cv, sb, W / 2, 250, pop(t, a + 0.6), 2)
        sm = txt("the world, upside down", "type", 30, WHITE); cv.alpha_composite(sm, (W // 2 - sm.width // 2, H - 90))
    return cv.convert("RGB")

FX = {"PHOTO": fx_photo, "ZOOM": fx_zoom, "FREEZE": fx_freeze, "TEXT": fx_text, "FLIP": fx_flip,
      "FINISH": lambda base, t, B: fx_freeze(base, t, B, True)}

if __name__ == "__main__":
    if "--list" in sys.argv:
        print(json.dumps([{k: v for k, v in B.items() if k in ("k", "a", "b")} for B in BREAKS])); sys.exit()
    SRC, OUT = arg("src"), arg("out")
    if arg("still"):
        for s in arg("still").split(","):
            t = float(s); fr = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            base = Image.frombytes("RGB", (W, H), fr)
            for B in BREAKS:
                if B["k"] in ("FREEZE", "FINISH") and B["a"] <= t < B["b"]:
                    f0 = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{B['a']}", "-i", SRC, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                    FROZEN[id(B)] = Image.frombytes("RGB", (W, H), f0)
                if B["a"] <= t < B["b"]: base = FX[B["k"]](base, t, B)
            base.save(arg("still-out", "st_{}.png").format(s))
        sys.exit()
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    n = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = n / FPS; hit = [B for B in BREAKS if B["a"] <= t < B["b"]]
        if hit:
            im = Image.frombytes("RGB", (W, H), raw)
            for B in hit: im = FX[B["k"]](im, t, B)
            raw = im.tobytes()
        enc.stdin.write(raw); n += 1
    enc.stdin.close(); enc.wait(); print("frames", n, "->", OUT)

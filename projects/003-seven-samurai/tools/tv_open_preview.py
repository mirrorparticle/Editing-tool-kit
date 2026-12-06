"""Seven Samurai: TV-open PREVIEW (animatic for the owner to direct; not the final AE/Premiere build).

Timeline (sequence "Samurai 1st reel Copy 01", times unchanged):
  0.000 - 5.533  RGV clip, full screen (as edited)
  5.533 - DIVE0  TV (TV screen_1.mp4, real camera move, 1x speed) switches on; the owner's title cuts play on the glass
  DIVE0 - 10.267 push + dive through the glass; the rainy-night footage takes over the glass, lands full screen
  10.267 -       rainy-night footage as edited
Audio = the sequence's own mix (voice untouched).
Usage: python tv_open_preview.py <out.mp4> [--dive0 9.35] [--end 16.1]
"""
import argparse, subprocess
import numpy as np, cv2, imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1920, 1080, 30
TV = r"F:\Projects\New beginning\The Story teller\Satire\TV screen_1.mp4"
RGV = r"C:\Users\user\Downloads\Did a bound script lead to RGVs downfall_ @Gamechangersofindia.mp4"
TITLES = r"C:\Users\user\Videos\Seven samurai titles.mp4"
TG = r"C:\Users\user\Downloads\Telegram Desktop"
T_TV, T_LAND = 5.533, 10.267


class Reader:
    """Sequential frame reader for one source segment (src_in onward), scaled to fit 1920x1080."""
    def __init__(self, path, src_in, fit="pad"):
        vf = (f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2"
              if fit == "pad" else f"fps={FPS},scale={W}:{H}")
        self.p = subprocess.Popen([FF, "-v", "error", "-ss", str(src_in), "-i", path, "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        self.last = np.zeros((H, W, 3), np.uint8)

    def next(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3:
            self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        return self.last


class RawReader(Reader):
    """Native-size reader (for the tiny 224x426 RGV clip)."""
    def __init__(self, path, src_in, w, h):
        self.w, self.h = w, h
        self.p = subprocess.Popen([FF, "-v", "error", "-ss", str(src_in), "-i", path, "-vf", f"fps={FPS}",
                                   "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        self.last = np.zeros((h, w, 3), np.uint8)

    def next(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        if len(b) == self.w * self.h * 3:
            self.last = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3).copy()
        return self.last


RGV_CROP = (80, 314)  # rows of the picture band ABOVE the burned subtitles; drops title, logo, subs


def rgv_frame(raw):
    """Clean 16:9 frame from the vertical RGV clip: picture band only (no channel logo, title or burned
    subtitles), upscaled sharp in the centre, a blurred darkened copy of itself filling the sides."""
    band = raw[RGV_CROP[0]:RGV_CROP[1]]
    bh, bw = band.shape[:2]
    fw = int(round(bw * H / bh))
    fg = cv2.resize(band, (fw, H), interpolation=cv2.INTER_LANCZOS4)
    fg = cv2.addWeighted(fg, 1.5, cv2.GaussianBlur(fg, (0, 0), 3), -0.5, 0)  # unsharp
    bgw = W; bgh = int(round(bh * W / bw))
    bg = cv2.resize(band, (bgw, bgh), interpolation=cv2.INTER_LINEAR)
    y0 = (bgh - H) // 2
    bg = cv2.GaussianBlur(bg[y0:y0 + H], (0, 0), 45) * 0.42
    out = bg.astype(np.uint8)
    x0 = (W - fw) // 2
    # soft edge between the picture and its blurred wings
    ramp = np.clip(np.minimum(np.arange(fw), np.arange(fw)[::-1]) / 40.0, 0, 1)[None, :, None]
    out[:, x0:x0 + fw] = (fg * ramp + out[:, x0:x0 + fw] * (1 - ramp)).astype(np.uint8)
    return out


FONT_DIR = r"G:\Claude Projects\Seven Samurai\_reference\Editing-tool-kit\assets\fonts"


def parse_srt(path):
    import re
    cues = []
    for block in open(path, encoding="utf-8").read().strip().split("\n\n"):
        lines = block.strip().splitlines()
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", lines[1])
        g = [int(x) for x in m.groups()]
        t0 = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        t1 = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append((t0, t1, " ".join(lines[2:])))
    return cues


class Captions:
    """Phrase captions: Inter Bold, white, soft shadow, lower third; 0.12 s fades."""
    def __init__(self, srt):
        from PIL import ImageFont
        self.cues = parse_srt(srt) if srt else []
        self.font = ImageFont.truetype(FONT_DIR + r"\inter-latin-700-normal.ttf", 50)
        self.cache = {}

    def card(self, text):
        if text not in self.cache:
            from PIL import Image, ImageDraw, ImageFilter
            d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
            x0, y0, x1, y1 = d.textbbox((0, 0), text, font=self.font)
            pad = 30
            im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((pad - x0 + 2, pad - y0 + 3), text, font=self.font, fill=(0, 0, 0, 230))
            sh = sh.filter(ImageFilter.GaussianBlur(5))
            im = Image.alpha_composite(sh, im)
            ImageDraw.Draw(im).text((pad - x0, pad - y0), text, font=self.font, fill=(255, 255, 255, 255))
            a = np.array(im)
            self.cache[text] = (a[..., [2, 1, 0]].astype(np.float32), a[..., 3:4].astype(np.float32) / 255)
        return self.cache[text]

    def draw(self, frame, t):
        for t0, t1, text in self.cues:
            if t0 <= t < t1:
                fade = min(1.0, (t - t0) / 0.12, (t1 - t) / 0.12)
                col, al = self.card(text)
                h, w = al.shape[:2]
                x, y = (W - w) // 2, int(H * 0.86) - h // 2
                roi = frame[y:y + h, x:x + w].astype(np.float32)
                frame[y:y + h, x:x + w] = (roi * (1 - al * fade) + col * al * fade).astype(np.uint8)
        return frame


def credit(frame, text):
    cv2.putText(frame, text, (40, H - 36), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (190, 190, 190), 1, cv2.LINE_AA)
    return frame


class Track:
    """Timeline track = list of (timeline start, path, src_in); returns the frame at time t (sequential)."""
    def __init__(self, clips):
        self.clips, self.cur, self.r = clips, None, None

    def at(self, t):
        idx = max(i for i, c in enumerate(self.clips) if c[0] <= t + 1e-6)
        if idx != self.cur:
            self.cur, self.r = idx, Reader(self.clips[idx][1], self.clips[idx][2])
        return self.r.next()


def track_glass(frames):
    """Corners (tl,tr,br,bl) + mask of the glowing glass per TV frame, smoothed."""
    quads, masks = [], []
    for f in frames:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        _, th = cv2.threshold(g, 205, 255, cv2.THRESH_BINARY)
        th = cv2.morphologyEx(th, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        cs, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        hull = cv2.convexHull(c)
        m = np.zeros(g.shape, np.uint8); cv2.drawContours(m, [hull], -1, 255, -1)
        p = hull[:, 0, :].astype(np.float32)
        s, d = p.sum(1), p[:, 0] - p[:, 1]
        quads.append([p[s.argmin()], p[d.argmax()], p[s.argmax()], p[d.argmin()]])
        masks.append(m)
    q = np.array(quads, np.float32)
    k = 7  # moving average against flicker
    pad = np.concatenate([q[:1].repeat(k // 2, 0), q, q[-1:].repeat(k // 2, 0)])
    q = np.stack([pad[i:i + len(q)] for i in range(k)]).mean(0)
    return q, masks


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def crt(img, mask, glow):
    """Scanlines + bloom + barrel-free tube look, only inside the glass mask."""
    out = img.astype(np.float32)
    out[::4] *= 0.84
    bloom = cv2.GaussianBlur(out, (0, 0), 9)
    out = out * 0.82 + bloom * 0.30 + glow
    a = (cv2.GaussianBlur(mask, (0, 0), 1.5).astype(np.float32) / 255)[..., None]
    return np.clip(out, 0, 255), a


def cover_crop(img, aspect):
    """Centre-crop a 16:9 frame to the glass aspect."""
    h, w = img.shape[:2]
    cw = int(h * aspect)
    if cw <= w:
        x0 = (w - cw) // 2
        return img[:, x0:x0 + cw]
    ch = int(w / aspect); y0 = (h - ch) // 2
    return img[y0:y0 + ch]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("--dive0", type=float, default=9.35)
    ap.add_argument("--start", type=float, default=0.0); ap.add_argument("--end", type=float, default=16.1)
    ap.add_argument("--audio", default="opening_mix_0-140.wav")
    ap.add_argument("--tv", default=TV, help="TV plate (e.g. the slowed move)")
    ap.add_argument("--captions", default=None, help="SRT burned in (preview only)")
    ap.add_argument("--land", type=float, default=None,
                    help="option B: land full screen here; the night footage plays INSIDE the TV from 10.267")
    a = ap.parse_args()
    global T_LAND
    night_in_tv = a.land is not None
    if night_in_tv:
        T_LAND = a.land

    tv_r = Reader(a.tv, 0, fit="stretch")
    n_tv = int(round((T_LAND - T_TV) * FPS)) + 2
    tv_frames = [tv_r.next() for _ in range(n_tv)]
    quads, masks = track_glass(tv_frames)

    rgv = RawReader(RGV, 19.467 + a.start, 224, 426)
    caps = Captions(a.captions)
    titles = Track([(T_TV, TITLES, 24.8), (6.0, TITLES, 25.5), (6.433, TITLES, 25.933), (8.533, TITLES, 28.033)])
    n13_in = (10.267, 22.033) if night_in_tv else (0, 22.033 - (T_LAND - a.dive0))
    night = Track([(n13_in[0], TG + r"\video_2026-09-03_18-25-13.mp4", n13_in[1]),
                   (14.8, TG + r"\video_2026-09-03_18-25-17.mp4", 2.867),
                   (15.267, TG + r"\video_2026-09-03_18-25-17.mp4", 8.267),
                   (16.133, TG + r"\video_2026-09-03_18-25-17.mp4", 27.333),
                   # the rest of the owner's rainy-night cut (V1, unchanged)
                   (25.367, TG + r"\video_2026-09-03_18-25-22.mp4", 12.333),
                   (29.367, TG + r"\video_2026-09-03_18-27-11.mp4", 2.5),
                   (33.1, TG + r"\video_2026-09-03_18-27-12.mp4", 2.533)])

    enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-ss", str(a.start), "-t", str(a.end - a.start), "-i", a.audio,
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out],
                           stdin=subprocess.PIPE)
    full = np.float32([[0, 0], [W, 0], [W, H], [0, H]])
    for fi in range(int(a.start * FPS), int(a.end * FPS)):
        t = fi / FPS
        if t < T_TV:
            frame = credit(rgv_frame(rgv.next()), "Video: Game Changers (YouTube)")
        elif t >= T_LAND:
            frame = night.at(t)
        else:
            k = min(int(round((t - T_TV) * FPS)), len(tv_frames) - 1)
            plate, quad, mask = tv_frames[k].copy(), quads[k].copy(), masks[k]
            quad = quad.mean(0) + (quad - quad.mean(0)) * 1.045  # cover the rounded glass to its rim
            if night_in_tv:  # option B: your cuts play on the glass (titles, then the night street at 10.267)
                ct = titles.at(t) if t < 10.267 else night.at(t)
            else:
                ct = titles.at(t)
            if not night_in_tv and t >= a.dive0:  # option A: the night footage takes over the glass late in the dive
                span = T_LAND - a.dive0
                mix = ease((t - (a.dive0 + 0.55 * span)) / (0.4 * span))
                ct = cv2.addWeighted(ct, 1 - mix, night.at(t), mix, 0)
            # power-on (first 0.3 s): black -> dot -> line -> picture with a white flash
            on = (t - T_TV) / 0.3
            if on < 1:
                pw = np.zeros_like(ct)
                cx, cy = W // 2, H // 2
                if on > 0.15:
                    hw = int(W / 2 * ease((on - 0.15) / 0.45)); hh = int(max(3, H / 2 * ease((on - 0.6) / 0.4)))
                    pw[cy - hh:cy + hh, cx - hw:cx + hw] = 255 if on < 0.6 else ct[cy - hh:cy + hh, cx - hw:cx + hw]
                    if on >= 0.6:
                        pw = cv2.addWeighted(pw, 1, np.full_like(pw, 255), 0.6 * (1 - on), 0)
                ct = pw
            aspect = np.linalg.norm(quad[1] - quad[0]) / np.linalg.norm(quad[3] - quad[0])
            src = cover_crop(ct, aspect)
            sh, sw = src.shape[:2]
            # dive: camera zoom about the glass centre, then the glass morphs into the frame
            d = ease((t - a.dive0) / (T_LAND - a.dive0)) if t >= a.dive0 else 0.0
            push = 1 + 0.08 * ease((t - (a.dive0 - 1.6)) / 1.6) if t < a.dive0 else 1.08
            cen = quad.mean(0)
            zmax = min(W / (quad[:, 0].max() - quad[:, 0].min()), H / (quad[:, 1].max() - quad[:, 1].min()))
            z = push * (1 + (zmax * 1.15 - 1) * d ** 1.6)
            Z = np.float32([[z, 0, W / 2 - z * cen[0] * (1 - d) - z * cen[0] * d + (W / 2 - W / 2) ],
                            [0, z, H / 2 - z * cen[1]]])
            # keep the glass centre drifting to frame centre as we dive
            Z[0, 2] = (1 - d) * (cen[0] * (1 - z)) + d * (W / 2 - z * cen[0])
            Z[1, 2] = (1 - d) * (cen[1] * (1 - z)) + d * (H / 2 - z * cen[1])
            plate = cv2.warpAffine(plate, Z, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            mask = cv2.warpAffine(mask, Z, (W, H))
            q = np.hstack([quad, np.ones((4, 1), np.float32)]) @ Z.T
            morph = ease((d - 0.65) / 0.35)
            q = q * (1 - morph) + full * morph
            M = cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), q.astype(np.float32))
            warped = cv2.warpPerspective(src, M, (W, H))
            qm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(qm, q.astype(np.int32), 255)
            gm = cv2.bitwise_and(mask, qm) if morph < 1 else qm
            gm = np.maximum(gm, (qm.astype(np.float32) * morph).astype(np.uint8))
            glow = 18 * (1 - morph)
            col, al = crt(warped, gm, glow)
            if morph > 0:  # CRT fades out as we land
                col = col * (1 - morph) + warped.astype(np.float32) * morph
            frame = (plate.astype(np.float32) * (1 - al) + col * al)
            flash = max(0.0, 1 - abs(d - 0.8) / 0.12) * 0.35  # soft glass flash on the way through
            frame = np.clip(frame + 255 * flash, 0, 255).astype(np.uint8)
        frame = caps.draw(np.ascontiguousarray(frame), t)
        enc.stdin.write(frame.tobytes())
    enc.stdin.close(); enc.wait()
    print("wrote", a.out)


if __name__ == "__main__":
    main()

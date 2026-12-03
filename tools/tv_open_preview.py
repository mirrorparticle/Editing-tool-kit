#!/usr/bin/env python3
"""tv_open_preview.py - ANIMATIC of the signature TV open (the real build happens in After Effects).

  python3 tools/tv_open_preview.py --move move_slow.mp4 --track move_slow.track.json \
      --cards cards_dir --cues cues.json --voice vo.wav --out preview.mp4 [--hold-end 10.86 --dive-end 12.25]
  python3 tools/tv_open_preview.py --move move_fast.mp4 --track move_fast.track.json \
      --content content.mp4 --voice vo.wav --out preview.mp4 --hold-end 2.95 --dive-end 3.55 [--sfx sfx.json]

move/track : the camera-move footage of the TV and its per-frame screen quads (tl,tr,br,bl) in px
cues.json  : [[start_s, "card.png"], ...] what plays (inside the TV, then full screen after the dive)
content    : OR a 1920x1080 30 fps video of the whole part (animated beats); frame n plays at output frame n
sfx.json   : optional [[time_s, "file.wav", gain_db], ...] mixed UNDER the voice (the voice itself is untouched)
Timeline   : 0..len(move) real camera arc | ..hold-end slow push on the last frame | ..dive-end
             accelerating dive through the glass (content stays sharp, TV flies past) | then full screen.
CRT look   : barrel bulge, scanlines, bloom, tube flicker taken from the real screen's brightness.
The voice is muxed untouched.
"""
import json, subprocess, sys, math
import numpy as np, cv2

def arg(n, d=None):
    return sys.argv[sys.argv.index("--" + n) + 1] if "--" + n in sys.argv else d
MOVE, TRACK, CARDS, CUES, VOICE, OUT = arg("move"), arg("track"), arg("cards"), arg("cues"), arg("voice"), arg("out")
CONTENT, SFX = arg("content"), arg("sfx")
HOLD_END, DIVE_END = float(arg("hold-end", 10.86)), float(arg("dive-end", 12.25))
W, H, FPS = 1920, 1080, 30
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE],
                           capture_output=True, text=True).stdout)
quads = np.array(json.load(open(TRACK))["quads"], np.float32)
cap = cv2.VideoCapture(MOVE); frames = []
while True:
    ok, f = cap.read()
    if not ok: break
    frames.append(cv2.resize(f, (W, H)))
NM = min(len(frames), len(quads)); MOVE_END = NM / FPS
if CONTENT:
    ccap = cv2.VideoCapture(CONTENT); _last = [None]
    def card_at(t):                                    # called once per output frame, in order
        ok, f = ccap.read()
        if ok: _last[0] = cv2.resize(f, (W, H)) if f.shape[1] != W else f
        return _last[0]
else:
    cues = json.load(open(CUES)); cards = {c: cv2.imread(f"{CARDS}/{c}") for _, c in cues}

def _card_at_cues(t):
    cur = cues[0][1]
    for s, c in cues:
        if t >= s: cur = c
    return cards[cur]
if not CONTENT: card_at = _card_at_cues

# CRT barrel map (applied to the card before it goes on the glass)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
nx, ny = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
r2 = nx * nx + ny * ny; k = 0.06
mapx = (nx * (1 + k * r2)) * (W / 2) + W / 2; mapy = (ny * (1 + k * r2)) * (H / 2) + H / 2
scan = (1 - 0.16 * ((np.arange(H) % 4) < 2).astype(np.float32))[:, None, None]

def crt(card):
    c = cv2.remap(card, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
    c *= scan
    bloom = cv2.GaussianBlur(c, (0, 0), 9)
    return np.clip(c * 0.92 + bloom * 0.22, 0, 255)

def ease_in(x): return x ** 3
def zoom_matrix(z, cx, cy, recenter=0.0):
    """zoom about the screen centre; drift it toward frame centre by `recenter`; never expose the frame edge"""
    tx = cx - z * cx + recenter * (W / 2 - cx); ty = cy - z * cy + recenter * (H / 2 - cy)
    tx = min(0.0, max(W - z * W, tx)); ty = min(0.0, max(H - z * H, ty))
    return np.array([[z, 0, tx], [0, z, ty], [0, 0, 1]], np.float32)

src_rect = np.array([[0, 0], [W, 0], [W, H], [0, H]], np.float32)
last_q = quads[NM - 1]; qc = last_q.mean(0)
fill_w = np.linalg.norm(last_q[1] - last_q[0]); z_hold, z_dive = 1.08, 1.18 * W / fill_w
audio_in, amap, afilt = ["-i", VOICE], "1:a", []
if SFX:                                                 # sound effects sit under the voice; voice gain stays 0 dB
    fx = json.load(open(SFX)); parts = []
    for k, (ts, f, g) in enumerate(fx):
        audio_in += ["-i", f]; parts.append(f"[{k + 2}:a]aresample=48000,volume={g}dB,adelay={int(ts * 1000)}:all=1[f{k}]")
    mix = "".join(f"[f{k}]" for k in range(len(fx)))
    afilt = ["-filter_complex", ";".join(parts) + f";[1:a]aresample=48000[v];[v]{mix}amix=inputs={len(fx) + 1}:normalize=0:duration=first[a]"]
    amap = "[a]"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-"] + audio_in + afilt + ["-map", "0:v", "-map", amap, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "256k", "-shortest", OUT], stdin=subprocess.PIPE)
for n in range(int(dur * FPS)):
    t = n / FPS
    card = card_at(t)
    if t >= DIVE_END:                                   # inside: the video plays full screen
        ff.stdin.write(card.tobytes()); continue
    if t < MOVE_END:
        i = min(NM - 1, n); base = frames[i]; q = quads[i]; Z = np.eye(3, dtype=np.float32)
    else:
        base = frames[NM - 1]; q = last_q
        if t < HOLD_END:
            z = 1 + (z_hold - 1) * (t - MOVE_END) / max(0.01, HOLD_END - MOVE_END)
        else:
            x = (t - HOLD_END) / (DIVE_END - HOLD_END)
            z = z_hold + (z_dive - z_hold) * ease_in(x)
        rc = 0.0 if t < HOLD_END else min(1.0, (t - HOLD_END) / (DIVE_END - HOLD_END)) ** 2
        Z = zoom_matrix(z, qc[0], qc[1], rc)
    # screen mask = the real glowing glass (exact rounded CRT shape), from this frame
    g = cv2.cvtColor(base, cv2.COLOR_BGR2GRAY)
    m = (g > 200).astype(np.uint8) * 255
    hull = np.zeros_like(m); cv2.fillConvexPoly(hull, q.astype(np.int32), 255)
    m = cv2.bitwise_and(cv2.dilate(m, np.ones((5, 5), np.uint8)), cv2.dilate(hull, np.ones((15, 15), np.uint8)))
    m = cv2.GaussianBlur(m, (0, 0), 2.0)
    flick = g.astype(np.float32) / 255.0                # tube flicker from the real screen
    Hc = cv2.getPerspectiveTransform(src_rect, q)
    HZ = Z @ Hc
    morph = 0.0
    if t >= HOLD_END:                                   # last 35% of the dive: the glass morphs into the frame
        x = (t - HOLD_END) / (DIVE_END - HOLD_END)
        morph = 0.0 if x < 0.65 else ((x - 0.65) / 0.35) ** 2
        if morph > 0:
            HZ = HZ / HZ[2, 2]
            HZ = (1 - morph) * HZ + morph * np.eye(3, dtype=np.float32)
    content = cv2.warpPerspective(crt(card) * (1 - morph) + card.astype(np.float32) * morph, HZ, (W, H)).astype(np.float32)
    baseZ = cv2.warpPerspective(base, Z, (W, H)).astype(np.float32)
    mZ = cv2.warpPerspective(m, Z, (W, H)).astype(np.float32)[..., None] / 255.0
    if morph > 0:                                       # glass mask follows the morph to full frame
        mm = cv2.warpPerspective(np.full((H, W), 255, np.uint8), HZ, (W, H)).astype(np.float32)[..., None] / 255.0
        mZ = np.maximum(mZ * (1 - morph), mm * morph)
    fZ = cv2.warpPerspective(flick, Z, (W, H))[..., None]
    lit = content * (0.78 + 0.22 * fZ) + 18                # glass glow + flicker
    out = lit * mZ + baseZ * (1 - mZ)
    if morph > 0:                                       # soft glass flash as we pass through
        out = out + 32 * math.sin(math.pi * morph)
    ff.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); print("preview ->", OUT)

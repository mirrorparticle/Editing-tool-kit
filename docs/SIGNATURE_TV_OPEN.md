# Signature: THE TV OPEN (every video starts like this)

The owner's trademark (2026-12-03). Every video opens on the vintage TV (Soviet "Elektronika" on a moody
red set). The video's own cold open plays **inside the TV screen**; the camera arcs/pushes toward it in
rhythm with the voice; at a natural pause we **dive through the glass** and the video continues full screen.
What plays on the TV changes per video (it is that video's cold open), the ritual never does.

## Footage (owner's PC, not in git)
- `TV locked 4K`: 3840×2160, 25 fps, 29.6 s, static camera, white glowing screen, 3/4 angle.
- `TV move`: 1920×1080, 30 fps, 5.57 s, real camera arc 3/4 → front + push in (same TV, same set).
- The move is slowed to ~9 s with motion interpolation:
  `ffmpeg -i ref_move.mp4 -an -vf "setpts=1.627*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1" move_slow.mp4`
  (change 1.627 to fit the voice: slow factor = desired seconds / 5.53).
- Screen corners per frame: `tools/screen_track.py` → cleaned (outliers > 6 % area jump interpolated,
  7-frame moving average) → `assets/tv_open/move_slow.track.json` (269 frames, tl/tr/br/bl in 1080p px).

## Timing rule (tie it to the voice, never to a fixed clock)
1. 0 → end of move (~9 s): real camera arc; content on the glass is the cold open, beat-synced to the voice.
2. → the first natural pause after the hook's first idea: very slow push (1.00 → 1.08).
3. **Dive inside that pause** (~1–1.5 s): ease-in zoom toward the screen; in the last 35 % the glass
   shape morphs into the full frame (homography → identity), CRT effects fade out, a soft glass flash.
4. Land full screen exactly on the next spoken line.
For 002: move 0–9.0 s, hold 9.0–10.86, dive 10.86–12.25 (pause after "…Sri Lanka."), land on "And in parliament,".

## CRT look on the glass
Barrel bulge (k≈0.06), scanlines (every 4 px, −16 %), bloom (blur 9, +22 %), tube flicker = the real
screen's brightness (content × (0.78 + 0.22 × luma) + glow), mask = the real glowing glass shape (exact
rounded CRT corners) ∩ tracked quad.

## Tools
- Preview animatic (cloud, to direct the pace): `tools/tv_open_preview.py` (voice muxed untouched).
- AE build: corner-pin keyframes from the track JSON + CRT effects + dive (to be built as `KIT.tvOpen`).

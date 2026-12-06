# Signature: THE TV OPEN (every video starts like this)

The owner's trademark (2026-12-03). Every video opens on the vintage TV (Soviet "Elektronika" on a moody
red set). The video's own cold open plays **inside the TV screen**; the camera arcs/pushes toward it in
rhythm with the voice; at a natural pause we **dive through the glass** and the video continues full screen.
What plays on the TV changes per video (it is that video's cold open), the ritual never does.

## Footage (owner's PC, not in git)
**Where it is on the owner's PC (owner, 2026-12-07): `F:\Projects\New beginning\The Story teller\Satire\TV screen_1.mp4`**
(the TV camera move, ~5 s; the longer `TV screen.mp4` sits beside it). Use this when the assets zip is not at hand.
- `TV locked 4K`: 3840×2160, 25 fps, 29.6 s, static camera, white glowing screen, 3/4 angle.
- `TV move`: 1920×1080, 30 fps, 5.57 s, real camera arc 3/4 → front + push in (same TV, same set).
- The move is slowed to ~9 s with motion interpolation:
  `ffmpeg -i ref_move.mp4 -an -vf "setpts=1.627*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1" move_slow.mp4`
  (change 1.627 to fit the voice: slow factor = desired seconds / 5.53).
- Screen corners per frame: `tools/screen_track.py` → cleaned (outliers > 6 % area jump interpolated,
  7-frame moving average) → `assets/tv_open/move_slow.track.json` (269 frames, tl/tr/br/bl in 1080p px).

## Timing rule: the HOOK decides how long the TV stays (owner, 2026-12-03)
The TV is a signature, not the show. **Never let it eat the hook.** The TV only carries the first spoken
phrase (~2.5-3.5 s); every punchline of the hook (the reveal, the twist, the joke) plays FULL SCREEN.
1. 0 -> ~2.6 s: the real camera arc, sped up (`setpts=0.47*PTS` on the 5.57 s reference = 2.6 s), cold open on
   the glass, beat-synced to the voice (first number / first image only).
2. A short push (1.00 -> 1.08) until the first micro-pause.
3. **Dive inside that pause** (0.5-0.7 s is enough): fast ease-in zoom; in the last 35 % the glass shape morphs
   into the full frame (homography -> identity), CRT fades out, soft glass flash, whoosh.
4. Land full screen just before the next spoken word.
For 002 Part 1a: move 0-2.6, hold 2.6-2.95, dive 2.95-3.55 (pause 3.05-3.49 after "...Indians"), land before
"walked" (3.74). Track: `assets/tv_open/move_fast.track.json` (78 frames). The old 12 s version spoiled the hook.

## The power-on hook (0.0-0.3 s, every video)
The TV switches on in the first 0.3 s: black -> bright dot -> line -> the picture opens with a white flash, on
the signature switch-on sound (docs/SOUND.md). Then the cold open's first image/word lands on a tabla "dha".

## CRT look on the glass
Barrel bulge (k≈0.06), scanlines (every 4 px, −16 %), bloom (blur 9, +22 %), tube flicker = the real
screen's brightness (content × (0.78 + 0.22 × luma) + glow), mask = the real glowing glass shape (exact
rounded CRT corners) ∩ tracked quad.

## Tools
- Preview animatic (cloud, to direct the pace): `tools/tv_open_preview.py` (voice muxed untouched).
  `--content part.mp4` plays a moving animatic inside the glass; `--sfx sfx.json` mixes effects under the voice.
- AE build: corner-pin keyframes from the track JSON + CRT effects + dive (to be built as `KIT.tvOpen`).

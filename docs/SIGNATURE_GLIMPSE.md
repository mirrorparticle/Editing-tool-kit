# Signature closing: THE GLIMPSE

Owner's request (2026-12-04): "a glimpse of mine to have that suspense and the feeling of wanting more ... not in the
beginning ... my work should speak first before my physical appearance ... at the end inside the TV".

Footage: the owner's clip `Meeeeee.mp4` (1920x1080, 30 fps, 2.4 s, silent): the owner seen THROUGH a ring light (the ring
and the phone holder hide part of the face = mystery built in). Keep it out of git; the owner has it on the PC
(`G:\Claude Projects\...\assets`). Render with `--me <path>` (animatic/p6b_content.py).

## Recipe (video 002, Part 6b v4: owner "reduce the time I appear ... most beautiful frames ... keep the guitar in the frame ... I look better straight", and "don't do anything with the colour, don't turn it black and white")
| when | what | sound |
|---|---|---|
| memory reel on the TV (accelerating, ~6 s) | the camera holds STRAIGHT-ON to the TV (front view of the TV footage) with a slow dolly-in (6 %); SETUP: 2 flashes of the owner, 3 frames each (002: 55.40, 56.70) | a tiny static burst on each |
| straight after the reel (002: 57.80) | PAYOFF: static = the channel changes to the owner. ONLY THE BEST 2.5 s: frames 30-105 of the 60-fps clip (source 0.5-1.75 s: rising into the ring, eyes on the lens), at half speed. ORIGINAL colours (no grade, no B/W: owner), a light skin smoothing only. The 16:9 clip is CROPPED to the glass shape (~1.22:1, left 27 % off) so the face is not squeezed and the guitar stays inside the screen. The camera pushes straight into the screen (1.06 -> 1.30) | the finale's climb LANDS on the high D at the cut; pad + strings; the theme on a music box (only the notes that fit); soft lo-fi pulse |
| last 0.8 s of the glimpse | "YOUR MOVE." over the owner on a dark lower band | the music hushes, a reverse swell into it |
| glimpse ends (002: 60.30) | click OFF (squeeze to a line, a dot); the camera swings back to the 3/4 view (1.8 s) and pulls out; the end card builds beside the TV: ONE VOTE. / ONE VALUE., "If this story stays with you, pass it on.", SHARE, SUBSCRIBE, bell, "the next story is already on the desk"; END 65.0 | click; tabla "dha" + music-box D: the theme resolves; the pad stays under the end card; the bell |

Footage tip: the clip's best frames are the second half of the rise (eye contact); the start looks down. A straight-on TV
shows the face undistorted; never squeeze a 16:9 clip into the ~4:3 glass, crop it.

Make the slow clip once: `ffmpeg -i Meeeeee.mp4 -an -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" me60.mp4`
(141 frames), then read it at 30 fps.

Rules: a glimpse = about 2.5 s (the best frames), never longer than the half-speed clip (4.7 s); never re-colour the owner unless asked; never the owner's voice; never before the end card; the message of the video stays the
last words on screen. In AE: a precomp "GLIMPSE" on the TV screen layer (corner-pin to the TV track), CRT effects.

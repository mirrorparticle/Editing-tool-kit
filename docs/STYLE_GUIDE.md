# Style guide: the visual language (v1)

> **2026-12-03 direction under discussion (002 long-form): PAPER-CUT DOCUMENTARY** (Vox-style collage):
> paper backgrounds (cream / kraft / newsprint / dark), torn-edge photo cut-outs with a white paper rim,
> masking tape, torn label strips for numbers, marker handwriting (Permanent Marker) + typewriter captions
> (Special Elite) + Anton headlines, highlighter under the ink, hand-drawn red circles, grain overlay,
> stop-motion wiggle (posterizeTime 10–12 + small wiggle on position/rotation), real archive photos only.
> Assets: `tools/paper_kit.py` (procedural PNGs, light on the PC). Mock-ups: `tools/style_frames/`.
> **Grammar learned from real Vox/Johnny Harris measurements: `docs/STYLE_VOX_COLLAGE.md` (read it first).**
> Owner decides after seeing the style frames; the v1 dark style below stays for Short 001.

Defined once in AE comp **`00 STYLE (edit me)`**; templates read it live through expressions.

## Palette (roles, not colours)
| Role | Default | Use for |
|---|---|---|
| BG | `#07090F` | background (shared comp `00 BG (shared) WxH`, subtle grid) |
| Surface | `#141B2B` | cards, tracks, placeholders |
| Text | `#F5F7FA` | headlines, numbers |
| Muted | `#8A93A6` | labels, sources, inactive data |
| Accent | `#FF8A1F` | **the** colour of the story's subject / winner / key number |
| Accent 2 | `#2F7BFF` | the "other side", comparisons |
| Positive | `#1FE0A8` | solutions, fixes, "what should be" |
| Negative | `#FF3B4E` | losses, zero, "elect nobody", warnings |
| Highlight | `#FFC83D` | stamps, winner tags, highlighter on documents |

Rule: **one accent per frame**. Colour carries meaning; keep it the same for the whole video
(e.g. Accent = the party/person the story follows; Negative = what's wrong; Positive = the fix).

## Type
- Headlines and numbers: **FONT DISPLAY** (Impact). ALL CAPS. 1–4 words per line.
- Labels, sources, kicker lines: **FONT BODY** (Arial Black), tracking 60–150, ALL CAPS, Muted.
- Every on-screen number states its **source** (small, Muted).
- Change fonts by setting the font on the `FONT DISPLAY` / `FONT BODY` layers in STYLE.

## Motion
- In: pop with ~10% overshoot (0.3 s), or rise 80 px + fade (0.4 s). Stagger elements 0.05–0.1 s.
- Data: always **animate from zero** (counters, bars, rings, dots) when the number is spoken.
- Out: 0.3 s fade at the comp's end (automatic: change the comp duration, the out follows).
- Emphasis: stamp slam (260% → 100%, rotated −6…−8°), 3D word spin-in, 2–3 frame shake on "zero".
- Camera: slow push (100 → 110–128%) on documents and photos; never static for more than ~3 s.

## Layout
- 9:16: content block centred at 43% height; keep the top 220 px and bottom 420 px clear (platform UI).
  Captions live just under the content block.
- 16:9: content block centred; leave the lower third free for captions/lower thirds.
- Templates are designed inside a ~1000 × 1000 central block so the same template works in both formats.

## Research-documentary language (house style)
- Browser window: light chrome (#EEF0F5), three traffic-light dots, rounded 22 px, soft drop shadow,
  tilted ±1.2°, pops up from below (0.35 s). URL types into the address bar (0.6 s).
- Inside: the REAL page or PDF (never a mock-up), recorded frame-by-frame with a visible cursor.
- Highlighter: #FFC83D, multiply, sweeps left→right following the cursor (like a person dragging).
- Hand-drawn circle: Negative colour, 7 px round-cap stroke, slightly open loop, draws in 0.45 s right
  when the highlighter finishes. Optional handwritten note (Segoe Print) for asides.
- Rhythm: evidence (research window) → explanation (STYLE graphic) → evidence…
- The URL bar *is* the citation: keep it readable for at least 1 s.

## Sound
- Whoosh on every scene change; pop/click on element entries; ding on a final number;
  stamp/shutter on stamps; boom on the one big reveal per minute (not more).
- Voice: always `tools/studio_voice.py` (studio chain), −14 LUFS, −1 dBTP; SFX 8–12 dB under the voice; music (if any) −20 to −24 dB under voice.

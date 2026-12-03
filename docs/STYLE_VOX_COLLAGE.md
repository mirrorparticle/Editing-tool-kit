# Vox-collage documentary grammar (learned 2026-12-03) → After Effects

Sources studied: huashu-art-motion `references/动画语法/y2_vox.md` (frame-measured study of Vox Missing
Chapter, Vox Borders, a Vox 2019 explainer and Johnny Harris 2026) + lemo-opuscar styles `vintage-collage`,
`visual-investigation`, `halftone-dossier`, `archive-lighttable`, `briefing-board`. Grammar only: copy no
film, character or branding.

## The rules
1. **Real material IS the picture.** Screenshots, clippings, documents, photos fill ≥ 60 % of frame width;
   the camera pushes to the exact line being read. Never two "small picture on a big background" shots in a row.
2. **Two frame rates.** Camera = smooth 24/30 fps. Elements (marker lines, circles, typing, slide-ins,
   map fills) step at **12 fps, "on twos"**. AE: `posterizeTime(12); …` on element properties only.
3. **Paper texture is static** (no per-frame grain: that is Johnny Harris' film look, a different style).
   Shadows weak: blur ~10 px, offset (3,6), opacity ~28 %.
4. **Palette (measured):** desk `#E4DDCF` (or near-black `#171716` cards), paper white `#E0DCDA–#EEEDED`,
   one red in two weights: line `#B8433F`, fill `#93403C`; highlighter `#DACF08` multiply ~90 %;
   old-map `#E4DCCF`, parchment `#CFB195`. No pure white, no pure black.
5. **Photos:** grayscale **45° halftone**, white border, two strips of semi-transparent tape.
   Labels: **black bar, bold white text** (Borders style), typed on at 13 chars/s. Names/places: small serif.
6. **Reveals rotate** (never the same reveal > 3× in a row): appear on the cut · push in · pan to the next
   card · highlighter sweep · red string connects · stamp · pull out to the whole collage.
7. **Text you must read goes on top and is drawn last** (photos/tape/cards never cover it).
8. **Timing (measured):** camera moves 0.7–1.96 s (median 1.29 s), never linear: long moves = easeInOutSine
   (AE Easy Ease); reveals/follow-the-string = long-tail cubic-bezier(.33,0,.2,1). Cards slide in tilted
   5–15° and settle in ~0.8 s (archive photos just appear on the cut). Red underline 0.5–1 s; red circle ~1 s,
   one stroke, open and slightly crossing; highlighter 1.5–3 s **locked to the spoken words**; typing 13 chars/s;
   counters ~1.4 s cubic-out. Hold = camera dead still while something inside the card animates.
9. **Transitions:** mostly hard cuts on sentence breaks; pan along a red string (1.3–1.8 s, sagging string,
   solid red dot at its head); push into a photo → hard cut to the hi-res scan of the same photo; pull out
   from one photo → the whole collage (~1 s). **No torn-paper wipes** (0 in 5 real films: a template cliché).
10. **Pacing:** slow gear ≈ 3.3 s per shot (12 cuts/min), fast gear 1.4–1.8 s per shot. Every word should
    correspond to a movement on screen (Johnny Harris' two-column script rule).
11. **Imperfect on purpose:** "You don't want it to look perfect… more like an ad than an editorial piece"
    (Vox art director).
12. **Marks never cross text.** A circle goes round a single line/number only; for a phrase inside stacked
    lines use a hand underline. Always check the mark lands on the RIGHT row/number (we nearly circled 2019
    instead of 2014): verify against the source before rendering.
13. **One desk world:** consecutive shots live on the same desk under one camera; shots are crops of a
    collage that is shown whole once (pull-back at the end of a section).

## AE implementation (kit roadmap)
| Rule | AE way (light on the PC) |
|---|---|
| Desk + paper | `tools/paper_kit.py` PNGs (static) in a big "DESK" precomp; a 2D **camera null** (parent of everything) does pans/pushes with Easy Ease / long-tail curves |
| On twos | expression on element props: `posterizeTime(12); value` (keyframes stay editable) |
| Halftone photos | pre-processed in the cloud (`tools/halftone.py`, 45° dots) → PNG with white border |
| Black labels | shape rect + bold white text, typewriter range selector at 13 chars/s |
| Red string | shape path with a sag, trim-path drawn on twos, red dot (ellipse) at the head |
| Circles / underline | `KIT.handCircle` (open loop) + a hand-drawn underline path, on twos |
| Highlighter | multiply rect `#DACF08`, scale-X keyed to the spoken words |
| Push-in → hi-res cut | two layers of the same image; hard cut at the frame the push fills the screen |


## Quirk layer (owner's brief 2026-12-03: premium + quirky + human, never AI slop)
Studied: @indianschoolofmotion reel "Comment MOTION" (43 s, 4:3, 183 wpm, a new visual every 1–1.5 s,
continuous motion; lime accent; mostly AI-generated video — we borrow the craft, not the AI footage).
1. **Kinetic type is a lead actor.** Word-by-word on the voice; mixed scale (tiny lead-in + giant key word +
   tiny tail), heavy slab vs light italic serif contrast ("not anymore."), motion-blurred entries.
2. **Type lives in the scene:** words in perspective on the desk/wall, curving round an object, tucked
   behind a cut-out (cut-out photo above the word).
3. **Literal visual jokes** for idioms and claims ("money on fire" → literally burning cash). OURS are made
   from real paper/photo cut-outs, never AI images: ballots into a paper dustbin, a cobweb on the shelved
   report, the elephant cut-out wearing a "0 SEATS" sticker.
4. **One loud accent** for transitions, highlights and Figma-style selection boxes with corner handles
   (ours: highlighter #DACF08).
5. **Glitch-jolt transitions**: theirs pixel blocks; ours a halftone-dot dissolve (on-brand print world).
6. **One gag every ~30 s** (long-form) / ~10 s (Shorts): deadpan typed aside, record-scratch SFX, the
   owner's real hands entering frame to stamp/slap/pin something. Satire targets the system, not persons.
7. **Two gears:** slow ~3 s shots when reading a document; fast 1–1.5 s for montages, lists, punchlines.
8. **Anti-slop rules:** no AI-generated people, places or "photos"; every image is a real archive item,
   a real capture, or our own hand-made paper piece; human hands and handwriting on screen; imperfect timing
   (on twos); real sound effects; the owner's real voice.

### Tone decision (owner, 2026-12-03): **SPICY satire**
- Sharp, funny, absurdist about the SYSTEM (FPTP maths, 31% → 100% power, a 1999 fix on a shelf).
- Guardrails: never mock voters, communities or a party's supporters; jokes about politicians stay on
  documented actions/numbers; no fake quotes, no doctored photos of real people presented as real;
  satire is visibly satire (paper props, stamps, typed asides).
- Signature gag for 002: **the elephant with no seat** — a paper cut-out elephant (generic animal, not the
  party's official symbol artwork) wandering a paper Parliament where all 543 chairs are taken; it ends up
  standing in the aisle with a "0 SEATS" tag. Callback at the end ("what was their value?").

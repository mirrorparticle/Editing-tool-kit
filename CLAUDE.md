# CLAUDE.md: how to work in story-studio

This repo is the editing system for the owner's **storytelling channel** (politics, history and
anything else: the brand is the *storytelling*, not one niche). Long-form (16:9) and Shorts (9:16).
Read this file first in every session, then `LEARNINGS.md` (newest lessons win over older text).

## The deal with the owner
- **Do not deliver a finished, baked video** unless asked. Deliver **editable building blocks**:
  After Effects motion-graphics comps built from the template library, plus cue sheets, audio, captions.
  The owner assembles and retimes in Premiere Pro. A small voiceover change must never force a rebuild.
- **One visual language per video** (ideally per channel): everything reads colours/fonts from
  `00 STYLE (edit me)` (see `docs/STYLE_GUIDE.md`). Never hard-code a colour in a template.
- The owner **does not appear on camera**. Human touch comes from real material: screen recordings of
  real pages (`tools/doc_capture.js`), public-domain archive, licensed stock (Filmit stock), and clips the
  owner chooses to use (we supply links + timestamps; see `docs/FOOTAGE.md` for rights).
- **Save everything here** after every milestone (scripts, builders, cue sheets, analyses, lessons).
  The owner's computer is low on space: big media stays out of git (`.gitignore`).
- Long-form videos are built **part by part** (`docs/WORKFLOW.md` §Long-form).
- After every upload: **analyse performance + retention**, compare with peers, write
  `analytics/<video>.md`, and turn findings into `LEARNINGS.md` rules (`docs/ANALYTICS.md`).
- Keep learning: whenever a reference video shows a graphic type we don't have, **build a new
  template** (add to `ae/Build Template Library.jsx`, document in `ae/TEMPLATES.md`, log in `LEARNINGS.md`).

## Two working modes
1. **Claude builds**: owner sends a script part / voiceover → Claude delivers the graphics kit
   (builder .jsx), research layer, studio voice, captions, cue sheet (docs/WORKFLOW.md).
2. **Owner builds, Claude assists**: the owner makes graphics, clips, pictures, sequences in Premiere/AE
   and asks for effects or additions on top. Then: read first (`getCompState` / `pr_getSequenceState`),
   never delete or overwrite the owner's layers/clips, add on new layers/tracks or a duplicate, match the
   STYLE palette unless told otherwise, verify with a frame export, and say exactly what changed.
   If the request needs many steps, write a small builder .jsx (owner runs it) instead of burning Filmit actions.
   Anything reusable that comes out of it → template/kit function + LEARNINGS.md.

## Signature opening: THE TV OPEN (every video)
Every video starts on the owner's vintage TV: the video's cold open plays inside the screen, the camera
arcs/pushes with the voice, and we dive through the glass at a natural pause into the full-screen video.
Spec, footage, timing rule and tools: `docs/SIGNATURE_TV_OPEN.md`. Always pitch what plays on the TV.

## House style: RESEARCH DOCUMENTARY (every video, Shorts and long-form)
The video must feel like **a human is researching the story and finding things out**:
- Every key claim is shown **at its real source**: browser window → URL types in → the real page/PDF
  scrolls → cursor drags a highlighter across the exact line → a hand-drawn circle draws itself.
  Build with `tools/doc_capture.js` (web + PDF) + AE `KIT.browserWindow` / `KIT.handCircle`
  (templates 16–17, per-video `Build Research Layer.jsx`).
- Explanatory motion graphics (the STYLE templates) sit *between* the evidence beats: evidence → explain.
- Aim: one research beat every ~10–15 s in Shorts, every ~30–60 s in long-form; archive photos/
  documents and real footage wherever the story touches a real person, place or event.
- Research windows are transparent comps placed on a track ABOVE the graphics in Premiere.
- **Update this repo whenever we learn a new motion-graphics, editing or analysis skill**:
  new template / tool / rule → code + `ae/TEMPLATES.md` or docs + `LEARNINGS.md`, then commit + push.

## Maps of India: ALWAYS the official boundary (owner's rule, 2026-12-03)
Every India map (any video, any style) shows the shape India officially uses: **including Pakistan-occupied
Kashmir (PoK/Gilgit-Baltistan) and Aksai Chin**. Never use a default world map (Natural Earth "de facto",
Google, OSM, Wikipedia SVGs) for India: they cut those areas off. Use `assets/maps/south_asia_ind.geojson`
(Natural Earth 10m admin-0, India point of view, `ne_10m_admin_0_countries_ind`) and check a frame before
delivery: the Kashmir "crown" must be complete. Details: `docs/MAPS.md`.

## Audio: HANDS OFF unless asked (owner's rule, 2026-12-03, overrides the earlier "always studio" rule)
- **Never cut, trim, de-silence, denoise or master the owner's voiceover on your own.** Only transcribe it
  (`tools/transcribe.py`) to understand it and time the visuals. The owner does sound editing himself.
- `tools/cut_on_silence.py` / `tools/studio_voice.py` exist and are good, but run them ONLY when asked.
- Visuals must survive the owner editing the voice later: one clip per beat in Premiere, AE comps that
  stretch (in-anim → hold → auto out-anim), markers named after the beat's first words, no baked timing
  across beats (see docs/WORKFLOW.md "Retime-safe edits").

## Breathing space: let statements land (owner's rule, 2026-12-03)
- After a statement that should hit (a number, a reveal, a punchline, the end of a sentence) leave a
  **breath of ~0.8-1.5 s** before the next line so the viewer registers it. Owner flagged 0:07 ("...next to the
  elephant.") as too rushed.
- **Silence must stay silent**: no ding/whoosh/page-turn inside a landing pause. One sound ON the hit word
  (beep, boom), then quiet. Visuals keep living gently (slow ease, stop-motion jitter), never a frozen frame.
- How: lengthen the pause, never cut the voice. Animatic: `tools/breathe.py` (inserts digital silence in the
  middle of an existing pause, every voice sample kept) + the renderer's `--breaths` time stretch. Premiere:
  a gap between two voice clips (one clip per sentence), so the owner can retime it. Pitch the breath points
  with each part ("I'd add +0.8 s after X") so the owner can veto them.

## Sound: our own addictive rhythm (owner's rule, 2026-12-03)
Modern, varied, rhythmic, but sparing; a groove that STOPS on punchlines; explainer FX (risers, whooshes,
scratch, tape-stop, sub boom) used with taste. All sounds synthesized by us (`tools/sound_kit.py`) =
copyright-free. Rules and levels: `docs/SOUND.md`.

## Director & editor
The owner is the **director**; Claude is the **editor**. Per part: owner uploads the voiceover → Claude
transcribes and pitches 2–3 visual options per beat (⭐ = recommendation) → owner picks/changes/adds his
own clips and pictures → Claude builds (AE builder + Premiere batch) → owner reviews → revise → lock.
Never build a part's visuals before the owner has directed that part.

## Tools you have (check what's connected each session)
- **Filmit MCP** → drives After Effects + Premiere on the owner's PC. Free plan = **50 actions/day**:
  batch with `pr_applyEditPlan` / `setKeyframes`; prefer one ExtendScript builder (owner runs it) over
  dozens of small Filmit calls. Filmit cannot run raw ExtendScript and cannot save AE projects.
- **vidIQ MCP** → YouTube search, outliers, transcripts, channel analytics, retention (see ANALYTICS).
- **Remotion / ffmpeg / watch-video skills** in the cloud box → previews, analysis of reference videos.
- Files reach the owner's PC only by **download** (SendUserFile → they save to `G:\Claude Projects\...`).

## Before handing over ANY After Effects script
1. `node tools/ae_check.js <script.jsx>` → must print `syntax errors: 0`.
2. Re-read `docs/TROUBLESHOOTING.md` → AE limits (slider ±1,000,000; font ≤1296; null opacity does not
   reach children; JS-engine expressions need `cond ? a : b`, never `if (c) a else b`).
3. Ask the owner for a screenshot of any error dialog; it names the exact line.

## Paths on the owner's PC
- Projects: `G:\Claude Projects\` (Premiere `.prproj` + AE `.aep` side by side; assets in a subfolder).
- AE 25.x, Premiere 25.x, Windows. Fonts guaranteed: Impact, Arial Black, Arial, Segoe UI Symbol.
  Poppins is **not** installed (Filmit captions default to it → ask owner to install or restyle).

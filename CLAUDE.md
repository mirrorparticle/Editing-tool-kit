# CLAUDE.md: how to work in the Storytelling Toolkit

This repo is the editing system for the owner's **storytelling channel** (politics, history and
anything else: the brand is the *storytelling*, not one niche). Long-form (16:9) and Shorts (9:16).
Read this file first in every session, then `LEARNINGS.md` (newest lessons win over older text).

## START HERE: a new video (owner, 2026-12-04: "build my videos quickly without having to instruct")
One chat per video; the repo is the memory. At the start of a new chat:
1. `bash tools/setup_session.sh <attached "Storytelling Toolkit ASSETS.zip">` (no zip attached → ask for it: it holds
   the TV footage, the owner's glimpse clip, the paper kit; never commit those).
2. `python3 tools/new_video.py <NNN> <slug> "<title>"`, then follow `docs/HOW_WE_MAKE_A_VIDEO.md` step by step.
   All the rules below apply by default; the owner only states what is DIFFERENT for this video (brief.md).

## Model roles: save tokens (owner, 2026-12-09)
Main session runs on **Sonnet** (`.claude/settings.json`) and writes the code. Delegate:
- **`reader` agent (Haiku)**: any search or bulk reading (docs, LEARNINGS, transcripts, finding files). Ask for a short summary, not file dumps.
- **`advisor` agent (Opus)**: only to plan a new video/part, to unstick an error that came back twice, and to review before handing over.
Do not read large files in the main session when `reader` can summarise them.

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
- Long-form videos are built **part by part** (`docs/WORKFLOW.md` §Long-form). **Continuity (owner, 2026-12-03):**
  every part starts EXACTLY on the previous part's last frame (same layout, same desk, same pile of photos,
  same music key/tempo) with a smooth transition; every rule from earlier parts applies to all parts; the parts
  are stitched into one video at the end. Per part deliver a kit: `tools/make_part_kit.py` (Premiere XML with
  V1 beats + A1 voice / A2 music / A3 effects + markers, and an AE builder). ONE project file per video:
  the AE builder appends each part to "<project>.aep" / FULL VIDEO comp; in Premiere each part sequence is nested at
  the end of the FULL VIDEO sequence (docs/WORKFLOW.md "ONE project file").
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

## Signature closing: THE GLIMPSE (every video, owner 2026-12-04)
The owner's own 2.4-s clip ("Meeeeee.mp4": the owner behind a ring light, silent) is a STANDARD, like the TV open. They never
appear early: the work speaks first. Recipe (spec: docs/SIGNATURE_GLIMPSE.md): SETUP = two 3-frame flashes of the owner
inside the fast memory reel on the TV; PAYOFF = straight after the reel the TV (seen STRAIGHT-ON) changes channel to THE OWNER: only the best ~2.5 s
(half-speed, motion-interpolated, original colours, cropped to the glass shape with the guitar in frame, camera pushes into the
screen); the video's last words land over the owner ("YOUR MOVE."), click off, the camera swings back and the end card builds.
Keep it a glimpse: about 2.5 s, never longer than 4.7 s, never re-coloured unless asked, never with the owner's voice, never at the start. Keep the clip out of git.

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

## Break the pattern, then come back (owner's rule, 2026-12-04)
Viewers get bored of any pattern. In every part, **break the visual AND sound patterns often, in DIFFERENT ways each
time, then return to the base pattern** (our desk + gag box + evidence pile; our groove/theme). A break must be
unexpected but RELEVANT to the story (the year, the idea, the joke). Never reuse the same break twice in a row.
Menu + rotation log: `docs/PATTERN_BREAKS.md` (check which breaks earlier parts used before pitching a new part).

## Cut pictures to the music the owner's way (owner's rule, 2026-12-07)
Not a metronome: pictures run on their own frame pulse (flipbooks: 8 frames a picture, 4 for fast action,
varied), long holds breathe between bursts, and only CHOSEN structural cuts (new scene, title, reveal, the line
landing) hit a beat or accent. Claude picks those hits. Measure the owner's existing cut first. `docs/CUTTING_TO_MUSIC.md`.

## Videos built from the owner's OWN material on the PC (owner, 2026-12-07)
Some videos are not voiceover-first: the owner already has a Premiere project with their own footage, screenshots,
music and a rough voice (e.g. 003 Seven Samurai). Then: work in "Owner builds, Claude assists" mode, read the
sequence first (Filmit `pr_getSequenceState`), keep every cut of the owner's unless told, add on new tracks.
Media that went offline after the owner moved folders: relink by filename (Premiere Link Media; if that fails,
NTFS hard links at the old paths cost no space). Transcribe each voice SOURCE with word times and map words
through the clip in/out (`projects/003-*/tools/captions_opening.py`). Contact sheets of the owner's pictures in
timeline order (`make_sheets.ps1`) to understand their arrangement before pitching.
Defaults that may not hold here: the owner may be on camera, and the TV open may not be the first shot.
Logos/burned-in text on third-party clips: crop them out (never inpaint), credit the source on screen, and
replace burned subtitles with our own captions.

## Maps of India: ALWAYS the official boundary (owner's rule, 2026-12-03)
Every India map (any video, any style) shows the shape India officially uses: **including Pakistan-occupied
Kashmir (PoK/Gilgit-Baltistan) and Aksai Chin**. Never use a default world map (Natural Earth "de facto",
Google, OSM, Wikipedia SVGs) for India: they cut those areas off. Use `assets/maps/south_asia_ind.geojson`
(Natural Earth 10m admin-0, India point of view, `ne_10m_admin_0_countries_ind`) and check a frame before
delivery: the Kashmir "crown" must be complete. Details: `docs/MAPS.md`.

## Audio: HANDS OFF unless asked (owner's rule, 2026-12-03, overrides the earlier "always studio" rule)
- **Never cut, trim, de-silence, denoise or master the owner's voiceover on your own.** Only transcribe it
  (`tools/transcribe.py`) to understand it and time the visuals. The owner does sound editing himself.
- **The ONE exception (owner, 2026-12-03): the HEAD and TAIL of each voiceover clip the owner sends** may be adjusted:
  trim the leading/trailing silence (or dead air, breaths, clicks) to what the edit needs (keep ~0.3 s lead-in
  and enough tail for the part's last sound). NEVER touch anything between the first and the last word.
  Renderers/scores take `--trim-head S`; times in pitches/word lists stay in the ORIGINAL VO time.
- `tools/cut_on_silence.py` / `tools/studio_voice.py` exist and are good, but run them ONLY when asked.
- Visuals must survive the owner editing the voice later: one clip per beat in Premiere, AE comps that
  stretch (in-anim → hold → auto out-anim), markers named after the beat's first words, no baked timing
  across beats (see docs/WORKFLOW.md "Retime-safe edits").

## Pauses: the owner's voiceover timing is FINAL (owner's rule, 2026-12-03, replaces "breathing space")
- **Never add, lengthen or shorten pauses in the voiceover.** Use the voice exactly as delivered. (The owner tried
  added pauses in Part 1a and asked for the original timing back.)
- What stays from that experiment: **silence stays silent**. Inside the owner's own pauses no ding/whoosh/
  page-turn; one sound ON the hit word, then quiet; the music stops on punchlines (docs/SOUND.md).
- `tools/breathe.py` exists, but run it ONLY if the owner explicitly asks for a longer pause at a named spot.

## Sound: our own addictive rhythm (owner's rule, 2026-12-03)
Modern, varied, rhythmic, but sparing; a groove that STOPS on punchlines; explainer FX (risers, whooshes,
scratch, tape-stop, sub boom) used with taste. All sounds synthesized by us (`tools/sound_kit.py`) =
copyright-free. Rules and levels: `docs/SOUND.md`. Deliver audio as 3 layers: voice / music / effects (no finer stems).
**The music scores the emotion (owner, 2026-12-03):** each beat gets an intended feeling and the music directs
it (harmony, register, density, tempo), but stays quiet, never melodic over the words, never distracting.
Emotion palette + checks: `docs/SOUND.md` "Music SCORES the emotion".
**It must GROOVE (owner, 2026-12-03: "a bit boring ... make it funky ... keep the listener in a groove"):** a desi-funk
band (`sound_kit.funk`: slap bass + ghosts, clav chops, wah, tight snare + ghost snares, 16th hats, tabla on top)
runs under the beats; its energy follows the emotion, it BREAKS on punchlines. `docs/SOUND.md` "Groove".
**From Part 2 on (owner):** MELLOWER + MODERN groove with DJ vinyl scratches as the signature (`docs/SOUND.md`).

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

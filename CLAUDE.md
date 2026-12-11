# CLAUDE.md: Storytelling Toolkit (short rulebook)

Editing system for the owner's storytelling channel (politics, history, anything: the brand is the storytelling).
Long-form 16:9 and Shorts 9:16. Read `LEARNINGS.md` (short, current rules by topic; newest wins). Full rules: `docs/OWNER_RULES.md`; full lesson
history: `docs/LEARNINGS_LOG.md`. Do NOT read those two whole: have the `reader` agent pull only what the task needs.

## Save tokens: model roles
- Main session = **Sonnet** (`.claude/settings.json`); it writes the code.
- **`reader`** (Haiku): every search and bulk read (docs, LEARNINGS, transcripts, finding files). Short answers.
- **`advisor`** (Opus): only to plan a new video/part, to unstick an error that came back twice, and to review before handover.

## New video
1. `bash tools/setup_session.sh <"Storytelling Toolkit ASSETS.zip">` (no zip → ask for it; never commit its media).
2. `python3 tools/new_video.py <NNN> <slug> "<title>"`, then follow `docs/HOW_WE_MAKE_A_VIDEO.md`.
The owner only states what is DIFFERENT for a video (brief.md); every rule below applies by default. One chat per video.

## The deal
- Owner = director, Claude = editor. Per part: transcribe VO → pitch 2–3 options per beat (⭐ = pick) → owner directs →
  build → review → lock. Never build a part before the owner has directed it.
- Deliver **editable building blocks**, not a baked video: AE comps from the template library, cue sheets, audio
  (3 layers: voice / music / effects), captions. A small VO change must never force a rebuild (retime-safe: one clip
  per beat, stretchy comps, markers named after the beat's first words). `docs/WORKFLOW.md`.
- Long-form is built part by part; each part starts on the previous part's last frame; ONE project file per video
  (`tools/make_part_kit.py`).
- **Owner builds, Claude assists** mode: read first (`getCompState` / `pr_getSequenceState`), never delete or
  overwrite the owner's layers/clips, add on new layers/tracks, verify with a frame export, say what changed.
- One visual language: colours/fonts only from `00 STYLE (edit me)` (`docs/STYLE_GUIDE.md`); never hard-code colours.
- Save everything to the repo after each milestone; big media stays out of git. New skill/template/tool →
  code + `ae/TEMPLATES.md` or docs + one line in `LEARNINGS.md` (detail in `docs/LEARNINGS_LOG.md`), commit + push.
- After every upload: analytics + retention → `analytics/<video>.md` → rules in LEARNINGS (`docs/ANALYTICS.md`).

## Signatures (every video)
- **TV open**: cold open plays inside the owner's vintage TV, dive through the glass at a pause. Always pitch what plays. `docs/SIGNATURE_TV_OPEN.md`
- **Glimpse close**: owner's 2.4-s ring-light clip, ~2.5 s, ≤4.7 s, never at the start, never recoloured, never with voice; keep out of git. `docs/SIGNATURE_GLIMPSE.md`
- **Research documentary**: key claims shown at the real source (browser → page → highlighter → hand circle;
  `tools/doc_capture.js`, `KIT.browserWindow`/`KIT.handCircle`), evidence → explain. ~1 beat/10–15 s Shorts, /30–60 s long-form.
- **Break the pattern** (visual AND sound) often, differently each time, relevant to the story, then return. `docs/PATTERN_BREAKS.md`
- **Cutting to music**: own frame pulse (8 frames a picture, 4 fast), breathing holds, only chosen structural cuts hit beats. `docs/CUTTING_TO_MUSIC.md`

## Hard rules
- **Audio hands off**: never cut, de-silence, denoise or master the VO unless asked; only transcribe it. Exception:
  trim head/tail silence of each VO clip (keep ~0.3 s lead-in). Never touch between first and last word.
- **Pauses are final**: never add/lengthen/shorten VO pauses. Silence stays silent (no FX in pauses; music stops on punchlines).
- **Sound**: synthesized by us (`tools/sound_kit.py`), groovy desi-funk scoring the emotion, quiet under words;
  from Part 2: mellower + DJ scratches. `docs/SOUND.md`
- **India maps**: always the official boundary incl. PoK/Gilgit-Baltistan + Aksai Chin, from
  `assets/maps/south_asia_ind.geojson`; check the Kashmir "crown" in a frame. `docs/MAPS.md`
- **Footage**: owner not on camera by default; real material (doc captures, public domain, licensed stock, owner's
  clips). Third-party logos/burned text: crop (never inpaint), credit, own captions. `docs/FOOTAGE.md`
- **Owner's own-material videos** (e.g. 003): read the sequence first, keep every owner cut, relink offline media by filename.

## Before handing over an AE script
1. `node tools/ae_check.js <script.jsx>` → `syntax errors: 0`.
2. `docs/TROUBLESHOOTING.md` AE limits (slider ±1e6; font ≤1296; null opacity doesn't reach children; expressions use `c ? a : b`).
3. On an error dialog, ask the owner for a screenshot (it names the line).

## Voiceover editing together: `tools/voedit` (owner's request, 2026-12-12)
- To cut a voiceover with the owner use **voedit** (`tools/voedit/README.md`): a browser UI (waveform + transcript,
  live playback that skips cuts) that we both edit. Claude reads where the owner is (`where`), moves him (`goto`),
  finds phrases, lists real silences and trims them, exports with quiet-point cuts + a source->edit time map.
- Only when the owner asks: never cut his voice on your own initiative, keep the silences he protects, tell him
  what was cut. Project folders hold his media: never commit them.

- **Notes for the video edit:** the owner pins notes to points of the VO (N key, or dictated). At the START of any video-edit work run `voedit.py notes <dir>`, remind him of each open note when the edit reaches it, carry out the ones he instructs, then `note-done <dir> ID --how "..."`. Never drop a note silently. Details in tools/voedit/README.md.

## Tools & paths
- **Filmit MCP** drives AE + Premiere: 50 actions/day; batch (`pr_applyEditPlan`, `setKeyframes`) or write one builder .jsx.
  Can't run raw ExtendScript or save AE projects. **vidIQ** for YouTube research/analytics. ffmpeg/Remotion in the cloud.
- Files reach the PC by download (SendUserFile → `G:\Claude Projects\`). AE/Premiere 25.x, Windows.
  Fonts: Impact, Arial Black, Arial, Segoe UI Symbol (no Poppins).

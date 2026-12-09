# Workflow

## 0. Every video
1. **Script**: `docs/STORYTELLING.md` checklist. Claude drafts or edits; owner's words stay.
2. **Voiceover**: owner records (one take is fine; repeat a line if it goes wrong, the *last* take wins).
3. **Voice: transcribe only** unless the owner asks for cutting/cleaning. (Optional, on request:) **Cut** (cloud): `tools/cut_on_silence.py` with the chosen takes → `cut.wav` (+ keep.json).
   **Pauses:** never change the voiceover timing (no added/removed pauses) unless the owner asks; keep his pauses free of SFX.
   **Studio voice (only on request)**: `python3 -I tools/studio_voice.py cut.wav Voiceover_studio.wav` →
   neural denoise, de-mud, presence, air, de-ess, gentle expander, 2-stage compression, limiter,
   exact -14 LUFS / -1 dBTP, 48 kHz 24-bit. Timing never changes, so cuts/captions stay in sync.
   Never cut on Whisper timings (they drift up to 1 s after pauses).
4. **Transcribe**: `tools/transcribe.py voice_clean.wav words.json` → fix spellings → `tools/make_srt.py`.
5. **Beat sheet** (`projects/<id>/beats.md`): one row per beat:
   `time | line | graphic template | values | footage idea | SFX`.
   A beat = each number, name, place, claim, contrast, quote or question. Aim for a new visual every 2–4 s.
6. **Graphics kit**: a project builder `projects/<id>/ae/Build <id>.jsx` that `#include`s the kit
   and creates one comp per beat from the templates, pre-filled with values and timed to the line.
   Check with `node tools/ae_check.js`. Owner runs it → saves `.aep` in `G:\Claude Projects\<project>\`.
7. **Research layer** (house style): for every key claim pick the real source → `tools/doc_capture.js`
   (web: `--url --find [--within --scope row]`, PDF: `--pdf --page --pdf-scale`) → clips + JSON with highlight
   boxes → `projects/<id>/ae/Build Research Layer.jsx` (browser window + hand-drawn circle per clip).
   Keep captures few and polite (sites rate-limit automated browsing).
8. **Real footage list** (`projects/<id>/footage.md`): page captures we made (`tools/doc_capture.js`),
   archive/stock picks, and suggested clips with links + timestamps for the owner to decide on.
9. **Premiere assembly** (optional, via Filmit, ≤10 actions): sequence, V1 footage, V2 AE comps,
   V4 research windows, A1 voice, A2/A3 SFX, captions on top, markers per beat. Owner edits from there.
10. **Commit + push** everything (no media). Note what changed: one line in `LEARNINGS.md`, detail in `docs/LEARNINGS_LOG.md`.

## Retime-safe edits (owner may re-cut his voice later)
- Premiere: each beat's visual is its own clip, starting at the beat's first word; a marker per beat
  named after its first words. If the owner trims the voice, he ripple-deletes across all tracks and the
  beat clips move with the words.
- AE: every comp = in-animation (first ~0.5-1 s) → hold → automatic out-animation in the last 0.3 s
  (`KIT.addOuts`). Changing the comp duration (or trimming the clip end in Premiere) never breaks it.
- Inside a beat, sub-moments (a number landing on a word) are keyed from the comp start, so a beat whose
  internal wording changes gets its comp re-timed (one keyframe group), not the whole video.

## Shorts (9:16, 45–90 s)
- Hook in the first 1–2 s = the most shocking concrete fact/number (no intro).
- New visual every 2–3 s; one big reveal per ~20 s; end on a line that loops into the first frame.
- Captions always (phrase-level, 2–4 words, highlight the key word).

## Long-form (16:9, 8–20 min): built PART BY PART
Split the script into **parts of 1–3 minutes**, each with its own mini-arc (question → evidence → turn).
For each part, in order:
1. Lock the part's script + record that part's voiceover (can be one file per part).
2. Beat sheet for the part → builder `Build <id> Part <n>.jsx` → owner reviews the comps.
3. Footage list for the part.
4. Only then start the next part. Keep a `projects/<id>/parts.md` status table.
Long-form specifics:
- Open with a cold open (the most dramatic moment of the story), then title card, then the promise.
- Re-hook at the start of every part ("But here's what nobody tells you…").
- Chapter cards (Title Slam template) at each part → YouTube chapters.
- Visual density lower than Shorts: a new visual every 4–8 s; let real footage breathe.


## Continuity between parts (owner, 2026-12-03)
- Part N+1 opens on Part N's LAST FRAME: same layout (EVIDENCE + GAG desk), the photo pile carries over, the
  gag box continues, the groove continues in the same key/tempo (D Bhairav colour, 100 BPM) unless the
  previous part ended on a hard stop, in which case the next part re-enters with a scratch / drop.
- Same process every part: owner sends VO -> transcribe -> pitch beats (2-3 options, star) -> owner directs ->
  animatic (content renderer + TV/sound tools) -> owner reviews -> kit (`tools/make_part_kit.py`) ->
  Premiere + AE on the owner's PC. All rules (map, sound, pauses, real pictures, quirk, research) apply.
- At the end: one master sequence stitching all parts (each part's sequence nested or its clips copied).
- Part 1a ends on: full-screen "0." scene, the elephant sitting on the floor under a spotlight with dizzy
  stars and the "0 SEATS" sticker, the typed aside "(the elephant would like a word.)", music silent.
- Beat pitch format (every part): beat | words | visual options (star) | **mood** | music cue | SFX on the hit word.

## ONE project file for the whole video (owner, 2026-12-03)
- After Effects: every kit ships the same master builder (`tools/ae_master_builder.jsx`, generated per part as
  "Build <Part>.jsx" + "Build Full Video.jsx" in the main folder) and a `part_manifest.jsx` per part. Running it
  opens/creates "<project>.aep" in the main folder, adds ONLY missing parts (imports an existing, edited
  "Part X.aep" instead of rebuilding), appends each part's MASTER comp to the end of "<project> FULL VIDEO"
  (after the last layer's out point, so retimes are respected) and saves. Test: `node tools/ae_master_sim.js <kit root>`.
- Premiere (no script menu): ONE .prproj. Import "<Part>.xml" into it; drag the part sequence to the end of the
  "<project> FULL VIDEO" sequence (a nest, so edits inside the part sequence flow through). First time: right-click
  the Part 1a sequence > New Sequence From Clip, rename it "<project> FULL VIDEO". When Premiere is connected to
  Filmit, Claude does it: pr_importFiles (xml) -> pr_placeClip(item=part sequence, sequence=FULL, mode insert at end).
- Kits are zipped relative to the MAIN folder (Part folders + Build Full Video.jsx), so extracting adds files
  next to the earlier parts.

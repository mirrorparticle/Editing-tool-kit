# How we make a video (voiceover → upload), the whole pipeline

This is the order Claude follows for EVERY new video without being told. The owner directs; Claude edits.
Rules live in `CLAUDE.md` + `LEARNINGS.md` (newest lesson wins). Video 002 (`projects/002-*`) is the worked example
of every step: copy its files when in doubt.

## 0. Start a new chat for each video
1. Owner: open a new Claude Code chat on this repo, attach **`Storytelling Toolkit ASSETS.zip`** (kept on the PC),
   and say the topic.
2. Claude runs `bash tools/setup_session.sh <zip>`: deps, DeepFilterNet weights, assets → `~/toolkit_assets`, skills.
3. Claude runs `python3 tools/new_video.py <NNN> <slug> "<title>"`, which creates `projects/<NNN>-<slug>-longform/` (brief, parts,
   credits, publish, shorts, premiere configs). Fill `brief.md` with the owner (story, hook, what plays on the TV).

## 1. Voiceover in → words
- Owner uploads Part N's voiceover (never edited by us except head/tail silence: CLAUDE.md "Audio").
- `python3 -I tools/transcribe.py vo.wav partN_words.json`: word timings in ORIGINAL VO time.

## 2. Pitch (owner directs before anything is built)
- First study 3–10 reference videos on the topic/style: `python3 tools/watch/watch.py <urls...> --out $S/watch/refs`
  (tools/watch/README.md): hook shapes, beat lengths, visual moves we don't have yet.
- `projects/<video>/partN_pitch.md`: beats (first words + time), 2–3 visual options per beat (⭐ = recommendation),
  the research beats (real source pages), the pattern break(s) for this part (check `docs/PATTERN_BREAKS.md` log),
  the music emotion per beat (`docs/SOUND.md`), continuity from the previous part's last frame.
- Part 1 always pitches THE TV OPEN (`docs/SIGNATURE_TV_OPEN.md`). The last part always ends with THE GLIMPSE
  (`docs/SIGNATURE_GLIMPSE.md`).
- Wait for the owner's picks / own clips / photos.

## 3. Build the part
- Research pages: `node tools/doc_capture.js` (browser → URL → scroll → highlight → hand circle).
- Visuals: AE templates (`ae/Build Template Library.jsx`, `ae/TEMPLATES.md`), STYLE comp colours only;
  collage/paper look: `tools/paper_kit.py`, `tools/halftone.py`, fonts in `assets/fonts/`.
- Maps of India: `assets/maps/*_ind.geojson` only; check the Kashmir crown on a frame.
- Sound: `tools/sound_kit.py` (mellow modern desi-funk groove + vinyl scratches, stops on punchlines; silence stays silent).
- Preview render (animatic): `projects/<video>/animatic/pN_content.py` + `pN_score.py` (copy 002's as the pattern).
- Kit for the PC: `python3 tools/make_part_kit.py --cfg partN_kit.json --out kit/`: Premiere XML (V1 beats, A1 voice /
  A2 music / A3 effects, markers) + AE builder appended to the ONE `<project>.aep`. Check every .jsx with
  `node tools/ae_check.js` (syntax errors: 0).
- Send (SendUserFile) → owner reviews → revise → lock. Log the part in `parts.md`.

## 4. The whole video
- `python3 tools/make_full_premiere.py --cfg full_premiere.json --out prem/`: one Premiere sequence, video + Voice /
  Music / Effects as separate WAVs, a marker at each part.

## 5. Final upload file (only when the owner asks for the "final file")
- Studio voice ONLY when asked: `python3 -I tools/studio_voice.py Voice.wav voice_studio.wav`.
- `python3 tools/master_youtube.py --voice-raw ... --voice-studio ... --music ... --sfx ... --out-dir final/`:
  same relative balance, -14 LUFS, < -1 dBTP, float stems.
- Mux with the full video (two-pass x264 ~4 Mbps if it must fit the 400 MB send limit; AAC 320k).

## 6. Shorts + Reels
- Pick 5–7 self-contained stretches (hook in the first second, one idea, a question at the end) → `shorts.json`.
- `python3 tools/transcribe.py` on the final voice → words.json, then
  `python3 tools/make_shorts.py --cfg shorts.json --video final.mp4 --stems final/ --words words.json --fonts assets/fonts --out-dir shorts/`.
- Plan: `shorts_plan.md` (teaser the evening before, one a day at 7 PM IST after; YouTube titles/descriptions +
  Instagram captions; Related video = the long video).

## 7. Thumbnail + title + timing
- 3–4 thumbnails (pattern: `projects/002-*/thumbnails/make_thumbs_v2.py`): one focal point, a face/hand, <= 4 words,
  huge contrast, readable at phone size, TRUE. Title adds to the thumbnail. Use YouTube "Test & compare" with 3.
- `publish.md`: title, description, chapters from the final cut, upload time (default Sun 6:30 PM IST).

## 8. After upload
- Watch the PUBLISHED video (`tools/watch/watch.py <url> --every 1`) and line each retention drop up with its frame + line.
- 48 h + 7 days: `analytics/<video>.md` (`docs/ANALYTICS.md`) → new rules into `LEARNINGS.md`.
- Anything new we learned (template, tool, rule) → code + docs + `LEARNINGS.md`, commit + push.

## Where things live
| What | Where |
|---|---|
| Rules (always on) | `CLAUDE.md`, `LEARNINGS.md` |
| Signature open / close | `docs/SIGNATURE_TV_OPEN.md`, `docs/SIGNATURE_GLIMPSE.md` |
| Look / sound | `docs/STYLE_GUIDE.md`, `docs/STYLE_VOX_COLLAGE.md`, `docs/SOUND.md` |
| Fonts (OFL/Apache, in git) | `assets/fonts/` |
| TV footage, owner's clip, paper kit, cut-outs (NOT in git) | asset pack zip on the PC → `~/toolkit_assets` |
| Each video | `projects/<NNN>-<slug>/` |

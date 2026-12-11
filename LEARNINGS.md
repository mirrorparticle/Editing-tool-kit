# LEARNINGS: current rules, by topic (short)

Distilled from every lesson so far; superseded rules are left out. Full dated history with numbers, examples and
the owner's exact words: `docs/LEARNINGS_LOG.md` (ask the `reader` agent for a topic instead of reading it whole).
New lesson → one line here under its topic (newest wins) + the detail at the top of the log.

## Process with the owner
- Owner directs, Claude pitches: 2–3 options per beat with ⭐; pitched ideas the owner liked MUST reach the screen.
  If the owner delegates ("let's see what you do"), still write the pitch and build an animatic for review.
- Preview/animatic on the real voice first (owner directs pace); AE/Premiere kit only after the part is locked.
- Music-only direction → deliver a MUSIC PREVIEW (VO + score over a slate of cues) with the visual pitch.
- Never overwrite a part folder the owner works in; a kit zip holds only the new parts + the full-video builder.
- Fact-check dates/claims against the real source (debates, two sources for topical claims); show the verbatim source
  and flag where the VO differs. Keep on-screen claims narrow.
- Ask before any look change on the owner's own material (colour, grade).

## Openings and retention (002 data, provisional: check against 003)
- 002 lost ~54 % by 0:30, then held flat: the OPENING is the problem, the body works.
- First 5 s must ADD to the title/thumbnail (new fact, twist, "you"); max 2 numbers in the first 20 s; story starts
  by ~0:30 (no list of sources first: show research during the story). Split retention by traffic source.
- TV open stays SHORT (~3 s, first phrase, dive in the owner's pause); show only the year first, then a real colour photo.
- First 0.3 s of every video = TV power-on sound + picture (hook).

## Visual storytelling
- Layout: EVIDENCE (real picture, left) + GAG (explanatory/quirky graphic, right); something reacts in every gag.
  Frames never look empty. Style grammar: `docs/STYLE_VOX_COLLAGE.md` (on twos 12 fps, smooth camera, real material
  ≥ 60 % width, no torn-paper transitions, no AI-slop).
- REAL pictures everywhere possible, also inside breaks; in data-heavy stretches a new photo/capture every ~5–8 s with
  a slow push-in. Neutral images only (no party flags/symbols); one neutral colour for parties.
- Label photos honestly (year, place; never pass another year off); credit on screen + CREDITS.md; owner-supplied
  agency photos = "owner to confirm". Never circle a real person's face for a "mystery" beat.
- Smooth transitions: keep the layout, swap contents; hard cuts only for a deliberate punchline. Gag swaps slide (0.3 s).
- Continuity between parts: render Part N+1 frame 0 from Part N's last scene code, then shrink that world into the
  gag box (mirror transition). Chapter cards land in the owner's own pauses or use the owner's words as the card.
- Hard-cut "black frame + one stamp + tape-stop" = once per video.

## Pattern breaks and endings
- Break visual AND sound patterns often, a different kind each time, chosen from the content (the year IS the style:
  1949 = newsreel; "the alternative" = game-show door; mechanism = video game), with a motivated return. Log: `docs/PATTERN_BREAKS.md`.
- Base stays stop-motion on twos; breaks move smoothly at 30 fps: the texture change is itself the break.
- Strong sound breaks: a new metre (3/4 waltz), everything stops + crickets, under-water, tape-stop to silence.
- Remastering approved parts: draw only the new breaks over the APPROVED frames; never rebuild them.
- Ending: fly back OUT of the TV with an accelerating memory reel; first and only full statement of the THEME in the
  outro; recap = camera over an evidence board of every real source; one warm, story-tied ask + 2 empty end-screen slots;
  neutral last word ("YOUR MOVE.").
- Glimpse: only the best ~2.5 s (eye contact), straight-on TV view, crop to the glass (~1.22:1) keeping the guitar,
  original colours, set up with 3-frame flashes in the reel. Spec: `docs/SIGNATURE_GLIMPSE.md`.

## Research captures and sources
- `tools/doc_capture.js`: hide Wikipedia popups (.mwe-popups) and fundraising banners; `bypassCSP` for govt sites (ECI);
  lazy images shift layout (re-sync per frame). Keep URLs ≤ ~45 chars. Don't fake searches (type the URL in AE).
- Highlight marks: measure the box from the capture frames (yellow HSV mask), not the JSON y; hug the row.
- Several highlights on separate words: time-warp one capture, don't make several. Parent circles at rest (`KIT.parentAtRest`).
- Wikipedia election infoboxes end with a de-facto India map: crop above it.
- Rate limits from the cloud box: Wikimedia (429 / robot policy: alternate en./en.m., space out, retry loop), Openverse
  (search once, save raw.jsonl), Flickr full-size (use 600 px previews or ask the owner). YouTube blocks yt-dlp; Instagram works.
- Licences: CC0 / CC BY / BY-SA / GODL-India only; never NC/ND (monetised). Prefer our own synthesis over third-party packs.
- Third-party/broadcast clips: CROP logos, bugs, tickers and burned subtitles (never inpaint); credit "Video: <source>";
  our own captions; jump-cut to the lines that matter; clip sound on the EFFECTS layer; no music under real footage.

## Maps
- India = official boundary always: `assets/maps/south_asia_ind.geojson` / `world_ind.geojson`; DataMeet PCs lack
  PoK/Aksai Chin → draw the official outline on top; check the Kashmir crown in a frame (even 8-bit). `docs/MAPS.md`.
- Per-seat colouring: rasterise once to an index image, one LUT per frame. Non-real colouring is labelled "illustrative".

## Music and sound (all synthesized: `tools/sound_kit.py`, `docs/SOUND.md`)
- Set every bus relative to the owner's quiet raw voice (~-35 dBFS), never by absolute peaks. Carve 300–3000 Hz under
  speech; melody only in the owner's gaps; level each section separately, keep sections within ~2 dB.
- The music scores the emotion (harmony, register, density, not volume) and its GENRE follows the subject's weight:
  serious data = cinematic tension; playful = funk/groove. Pitch the genre when the subject turns serious.
- Flat VO → the music carries the energy (pocket from the first word, drops, fills into sections, build).
- THE THEME (D-F#-A-E-F#-A-B-D) returns and grows every part (layers, never louder); longest pause = emotional peak;
  a question ending lands on an unresolved chord. One music language across a chapter pair.
- Sound ON the hit word, silence in the owner's pauses, the groove stops on punchlines.
- Modern sound: no lo-fi low-pass/wobble (sounded dated); add air (high strings, shaker) if the band split is dark.
- Scratch a bright source (chord stab), not a bassy slice. A band-passed "TV speaker" bus loses ~20 dB: compensate.

## Voice (hands off unless asked)
- Raw VO is already clean: do LESS. `studio_voice.py` default = NATURAL; old heavy chain (`--heavy`) was rejected
  (squashed, gated pauses, harsh "s"). A/B against RAW at matched loudness before delivering any voice processing.
- Upload master only when asked: `tools/master_youtube.py`, -14 LUFS / < -1 dBTP, re-align after DeepFilterNet (~10 ms).
- Head/tail trim only (`--trim-head`, frame-exact); pitch times stay in original VO time.
- Whisper can skip one-word lines ("Zero.") and clip words: check before assuming damage. Glue split tokens ("31" "%").

## Delivery: Premiere, AE, files
- Per part: FCP XML (V1 beats, A1 voice / A2 music / A3 effects, markers) + AE builder; ONE project per video:
  AE master builder appends parts; in Premiere nest each part at the end of FULL VIDEO, never regenerate the full XML.
- Full-video handoff: video-only concat FILTER (the demuxer adds frames); music stem = mix − voice − effects; check stems
  sum to the mix (corr > 0.99). Mono + stereo parts → aresample + stereo.
- FCP XML pathurl keeps the colon: `file://localhost/G:/...`. Upload file < 400 MB (2-pass ~3.9 Mbps H.264 + AAC 320k).
- AE: always `node tools/ae_check.js`; simulate builders with `tools/ae_master_sim.js`; ExtendScript allows `File()` without `new`.
- Premiere sequences from an AE comp get 3 video tracks and Filmit can't add tracks: create sequences with spare tracks.
- Filmit 50 actions/day: one builder script + a few Filmit calls.

## Shorts from a finished video (`tools/make_shorts.py`)
- 5–7 standalone moments (shocking number + source, ends on a question), one continuous VO stretch, 23–55 s.
- 9:16: hook title top, 16:9 video centre, captions below (numbers yellow), 2.2-s freeze + CTA at the end.
- Release: teaser the evening before, one at lunch on the day, then one a day at 7 PM IST; Related video = the long video.

## Captions
- Every voice incl. quoted clips: phrase-level, Inter Bold 50 px white, soft shadow, y = 86 %, 0.12-s fades, ellipses for fragments.

## Tooling gotchas
- PIL animatic ~1.7 fps: render parallel --from/--to segments and concat. Max 3 parallel renders while scoring (RAM).
- PIL: an RGBA fill REPLACES alpha; draw overlays on a separate layer and alpha_composite.
- Scripts resolve paths from `__file__`, never /home/user. Skills reinstall: `tools/setup_skills.sh`. Watch videos: `tools/watch`.
- Owner's Windows PC (no admin, no git): `pip install --user imageio-ffmpeg faster-whisper opencv-python-headless pillow`;
  feed faster-whisper numpy audio from ffmpeg; fetch repos as zipball, commit via the GitHub API.
- DeepFilterNet needs a torchaudio shim and weights from raw.githubusercontent.com.

## 2026-12-11 · 002 day-5 retention: the solution chapter gets a re-watch bump
- Viewers skip/rewind to the "what's the fix" chapter (7:00). Promise the payoff in the first 20 s and reach it
  earlier; keep chapters (they are used). The opening drop (~half gone by 0:20) is confirmed with mostly YouTube traffic.

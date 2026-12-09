# LEARNINGS LOG: the full, dated history (moved from LEARNINGS.md on 2026-12-09)

`LEARNINGS.md` holds the short, current rules by topic. This file keeps every entry in full, newest first
(the 2026-12-04 Toolkit and 2026-12-08 entries were appended at the bottom). Add the detail of each new
lesson here and its one-line rule to `LEARNINGS.md`.

## 2026-12-07: 003 Seven Samurai (owner's own Premiere project, screenshots, music)
- CUTTING TO MUSIC (owner's rule): measured on the owner's cut: cuts are NOT on a beat grid (10 % on the beat =
  chance); flipbooks run on a frame pulse (8 frames a picture; 4 for fast action); long holds of 2-8 beats; a few
  CHOSEN hits on beats. docs/CUTTING_TO_MUSIC.md.
- TV open: the owner picked the quick DIVE IN THE PAUSE (A) over keeping the TV up longer with footage playing inside
  it (B): "it was better how it was previously". The TV stays a short signature, as in 002.
- The TV move clip lives at F:\Projects\New beginning\The Story teller\Satire\TV screen_1.mp4 (5.57 s, 1080p30, the
  same move the tracks in assets/tv_open were made from). Slowing it 1.78x with minterpolate looked clean.
- Third-party clip (RGV interview, 224x426 vertical, channel logo + burned title + burned subtitles): crop to the
  picture band above the subtitles, upscale Lanczos + unsharp, fill 16:9 with a blurred darkened copy, small credit
  "Video: <channel> (YouTube)", our own captions instead of theirs.
- Captions (owner wants captions for every voice, incl. quoted clips): phrase-level, Inter Bold 50 px white with a
  soft shadow, lower third (y = 86 %), 0.12 s fades; mark fragments of a cut line with ellipses ("A painting…").
- Windows PC tooling without admin: `pip install --user imageio-ffmpeg faster-whisper opencv-python-headless pillow`;
  faster-whisper's bundled PyAV rejects its own open() args -> feed numpy audio decoded by ffmpeg. No git on the
  PC: fetch repos with `gh api repos/<r>/zipball`, commit with the GitHub contents/git-data API.

## 2026-12-04: promo SHORTS from the finished video (tools/make_shorts.py)
- Pick 5-7 moments that stand alone: a shocking number + its source, ending on a question; ONE continuous stretch each
  (never cut inside the owner's voice), 23-55 s. Transcribe the FINAL voice for word times; fix Whisper spellings in
  shorts.json "fix" and glue split tokens ("31" + "%", "B" + ".R.").
- Layout 9:16: hook title on top, the 16:9 video zoomed 1080 wide in the middle, burned captions below (numbers yellow),
  last frame FREEZES 2.2 s with the cta + "FULL STORY ON THE CHANNEL" while music/effects ring out from the stems.
- Release: teaser the evening before the long video, one more that day at lunch, then one a day at 7 PM IST;
  set YouTube "Related video" = the long video on every Short. Plan: projects/002.../shorts_plan.md.

## 2026-12-04: the FINAL UPLOAD master (owner: "studio quality voice, shouldn't sound different ... perfect balance for YouTube")
- Raw voice stems sit near -33 LUFS (we never master unasked), so a sketch sounds ~20 dB quieter than YouTube (-14).
- When asked: tools/studio_voice.py on the full voice stem (tone kept: within +-1 dB below 2.5 kHz, +2..3 dB presence/air),
  then tools/master_youtube.py: re-align the voice (DeepFilterNet adds ~10 ms latency!), give music + effects the SAME
  gain as the voice, -14 LUFS / < -1 dBTP with a transparent limiter (it touched 0.01 % of samples in 002).
- Upload file must be < 400 MB to send: 2-pass ~3.9 Mbps H.264 slow + AAC 320k for an 11.5-min 1080p30 video.

## 2026-12-04: the FULL-VIDEO Premiere handoff (owner: "video however you give it, but voice / music / effects separate")
- tools/make_full_premiere.py: V1 = all part videos joined frame-exact (video-only concat FILTER; the concat DEMUXER
  adds frames when a part's audio runs longer than its picture), A1 Voice (untouched), A2 Music, A3 Effects, a marker
  per part. Each part's sound starts on its own first frame. Music stem = mix - voice - effects = the music exactly as
  heard (ducking included). Check: stems sum ~ approved mix (corr > 0.99), frame count = sum of the parts.
- FCP XML pathurl: keep the drive colon ("file://localhost/G:/..."), never "G%3A".

## 2026-12-04: THE GLIMPSE v4 (owner: "I am not looking great ... shorter ... best frames ... guitar in frame ... straight")
- Shorter is more flattering AND more suspenseful: use only the best ~2.5 s (eye contact), not the whole clip.
- Show a person on the TV from the STRAIGHT-ON view; a 3/4 view skews the face. Crop 16:9 footage to the glass shape
  (~1.22:1) instead of squeezing it in; frame so meaningful props (the guitar) stay inside the glass.
- Do NOT re-colour the owner (a B/W "beauty" grade was rejected): original colours, light smoothing at most. Ask before any look change.

## 2026-12-04: THE GLIMPSE (owner's signature appearance, at the very end, inside the TV)
- A face shown late, briefly and half-hidden creates more pull than a face shown early: set it up with 3-frame
  flashes inside the memory reel ("who was that?"), pay it off after the end card (the TV clicks back on: the owner).
- Put the video's last line OVER him ("YOUR MOVE."): the narrator appears exactly when they hand the move to the viewer.
- Lift the end with a slow camera push toward the TV during the glimpse (12 %, ease in-out) and resolve the theme
  only after the click off. Spec: docs/SIGNATURE_GLIMPSE.md; rule in CLAUDE.md.
- Memory: four parallel full-HD renders + the score ran out of RAM (one renderer was killed): run at most 3 renders
  while scoring.

## 2026-12-04: REMASTER of Parts 1a-2b (owner: apply the later rules to the early parts, then sketch the full video)
- Don't rebuild approved parts: `animatic/remaster_early.py` reads the APPROVED preview frames and draws only the
  break windows on top (timing, continuity and first/last frames stay identical). 12 breaks, each relevant:
  1a Sri Lanka = full-screen real Colombo photo; 1b crash-zoom "56 PAGES", FREEZE "WAIT. SOMEBODY ARGUED AGAINST IT?",
  real govt-files photo "STILL ON THE SHELF"; 1c real photo-finish "FIRST PAST THE POST", black TEXT beat "THE OTHER
  65% ?", PHOTO-FINISH freeze "CLOSE RACE"; 2a crash-zoom "61%", the frame turns UPSIDE DOWN on "more against than
  for", real crowd "COUNT EVERYONE"; 2b real Raisina Hill "SAME VOTES. DIFFERENT POWER.", zoom "THE BIG QUESTION".
- Breaking on-twos: the base stays stop-motion (12 fps); every break moves SMOOTHLY at 30 fps (whips, pushes,
  crash zooms) and then the stop-motion returns: the change of motion texture itself reads as a break.
- Why the early music sounded dated: K.lofi() low-passes at 4.8 kHz + tape wobble. Re-rendered the same scores with
  MODERN=1 (no wobble, open top, short hall) + `remaster_audio.py` (smile EQ, M/S width, parallel saturation, glue hall,
  level-matched) + one SOUND break per visual break (under-water low-pass, crash whoosh + sub, scratch-stop,
  tape-stop to silence, varispeed spin-down).
- Full-video join: Parts 3-6 previews are mono, 1a-2b stereo -> concat filter with aresample + stereo.
- Titles/thumbnails: projects/002-*/publish.md (true number contrast as the hook, no party named).

## 2026-12-04: Part 6b (CLOSING + OUTRO): how to END a video
- Close the loop with the SIGNATURE: the video opened by diving into the owner's TV, so it ends by flying back OUT
  of the glass (the TV open track played in reverse) while a memory reel of the whole video flashes on the screen,
  accelerating on the beat. Viewers feel the whole journey in 9 seconds.
- Save the THEME for the end: it played only in fragments (gaps, minor, music box) for six parts; the outro is the
  first and only time it plays in full as a melody (bansuri over the Part 1 funk band, climbing) = the earworm.
  Then a hush (music box) and a soft lo-fi loop of it under the end card so it keeps playing in the head.
- Recap = a camera move over an EVIDENCE BOARD built from every real source of the video (strings to the desk).
- Ask once, warmly, tied to the story: "If this story stays with you, pass it on." + SHARE / SUBSCRIBE / bell,
  each landing on a beat; leave 2 empty END-SCREEN slots (YouTube end screen, 20 s max) for the owner.
- Neutral CTA: the FPTP switch is never flipped; the last word is "YOUR MOVE." (the viewer decides).
- Half-filled hollow text = "the second half of the promise" in one image.

## 2026-12-04: Part 6a (CHAPTER 7 · THE THOUGHT)
- Break picked from the words: "just a thought" = a THOUGHT BUBBLE that swells from an idea bulb into the title;
  Switzerland = a POP-UP STORYBOOK (cardboard flats stand up from the page: scale-y from the base, e_back), with
  Swiss props that carry facts (cuckoo clock counts 1959 -> today for "for decades"; a spirit level for "stable").
- A new METRE is a strong sound break: the alpine waltz is in 3/4 after five parts in 4/4.
- Always read the real debate before trusting a date in the VO: Baig's cabinet-by-PR amendment is 30 Dec 1948
  (he cited Switzerland on 3 Jan 1949): show the real dates on screen, flag the VO.

## 2026-12-04: Part 5 (CHAPTER 6 · WOULD IT WORK HERE?) + Part 4 v2 with real pictures
- Owner: "use more real pictures wherever suitable" (also asked to re-do Part 4): real photos now sit INSIDE the
  breaks too, not only on the pile: pixelated photo cards in the 8-bit game, a dimmed real chamber behind a seat chart,
  real parliament photos as "parliament cams" in a weather report, the real Assembly photo as EXHIBIT A.
- Owner-supplied broadcast clips (Sansad TV): REMOVE logos by CROPPING (logo, LIVE bug, tickers), never inpaint a
  watermark; add our own credit "Video: Sansad TV"; jump-cut to the lines that matter (find them with faster-whisper,
  language hi, numpy input); our own English subtitles + a graphic panel beside the footage (division board).
  The clip's sound goes on the EFFECTS layer so the owner's voice file is never touched; no music under real footage.
- A topical callback (a bill just passed) is fact-checked twice: the clip audio (363/166) and a news source (LiveLaw),
  and the claim on screen stays narrow ("up to 850 seats; same system: FPTP").
- New sound kit: smooth_jazz (weather-channel), crickets (the silence gag), gavel, tape_rewind, static_burst, thunder.
- "Nothing happened." = the strongest sound break so far: everything stops, only crickets, colour drains for 1.3 s.

## 2026-12-04: Part 4 (CHAPTER 5 · THE ALTERNATIVE): three new breaks, a new sound world
- Breaks chosen from the CONTENT: "the alternative" = a game-show door; "two votes + top-up" = a video game where
  falling blocks fill each party to its vote line (the mechanism IS the game); "even Britain" = the FPTP crate comes
  back stamped RETURN TO SENDER; "5 seats" = a scale jump with a magnifier.
- New `assets/maps/world_ind.geojson` (Natural Earth 10m, India point of view, simplified 0.05 deg, 3.7 MB): any world
  map. Even an 8-bit (1/4-res, NEAREST) map keeps the full Kashmir crown: check a crop.
- doc_capture now hides Wikipedia fundraising banners/modals (#centralNotice, .frb...). Wikimedia "robot policy"
  blocks: alternate en. and en.m., wait 1-3 min, retry in a background loop (p4/retry.sh).
- PIL: ImageDraw with an RGBA fill REPLACES alpha (scanlines made the game screen transparent): draw overlays on
  a separate layer and alpha_composite.
- NEW sound kit: POP/POP_DARK, synth_bass, gated_snare, fm_bell, poly_brass, synth_pad, chip/chip_noise/coin/blip/
  level_up, chiptune(), synthpop(), tuba + oompah(), organ, buzzer, applause, madal, creak.

## 2026-12-04: RULE: break patterns often, in different ways, then come back (owner)
- Visual AND sound patterns. A different kind of break each time, relevant to the content, with a motivated return
  to the base pattern. Menu + rotation log in docs/PATTERN_BREAKS.md; CLAUDE.md has the rule. Check the log before
  pitching each part.
- Part 3 kit (order 6) packed: master sim ALL PASS with 6 parts (FULL VIDEO 418.6 s).

## 2026-12-04: Part 3 "funkier, more quirk, break patterns and get back" (CHAPTER 4 · 1949)
- PATTERN BREAK that is RELEVANT: the year IS the style. 1949 plays as a 1940s newsreel (p3_content.newsreel(): sepia,
  flicker, gate weave, scratches, dust, vignette, rounded gate; intertitles; film-leader countdown; Art-Deco sunburst).
  Get BACK to the pattern with a motivated exit: THE END? card -> the film burns through to the desk on the VO's turn.
- Keep the researcher in the present: research windows stay in COLOUR on top of the sepia world.
- A list of reasons = BOXING ROUNDS (bell + round card + slam title): turns a list into a fight, and the bell is a
  sound ON the hit word, not in a pause.
- "He lost." = the hardest cut: black frame + one stamp + tape-stop silence. Use once per video.
- NEW sound kit (sound_kit.py): JAZZ_NOIR / JAZZ_BRIGHT chords, upright, brush, ride, jpiano, muted_trumpet, brass,
  timpani (with roll), vibes, ring_bell, old_radio (bus), swing() (walking bass + ride + brushes + Charleston comp).
- Mixing: level each music section on its own window (SECTIONS list in p3_score.py) instead of one global gain.
- Quotes: show the VERBATIM source text even when the VO paraphrases, and flag the difference to the owner.

## 2026-12-04: Part 2a rescored + Part 2b built ("this music is good ... for 2a as well ... bring real pictures")
- One music language across a chapter pair: 2a now uses the 2b epic kit (same 104 BPM, same theme) so the join flows.
- doc_capture: Wikipedia hover previews (.mwe-popups) covered the infobox when the cursor crossed a link -> hidden by CSS.
  Wikimedia blocks the cloud box after a few requests ("robot policy" page / API 429): retry on en.m.wikipedia.org,
  space requests out, and keep a list of what to fetch later.
- Wikipedia election infoboxes END WITH A DE-FACTO INDIA MAP: crop captures above it (warped(..., crop=500)).
- Openverse throttles for hours after ~15 searches: search once, save raw.jsonl, choose from it.
- A zoom-out chapter card: the whole desk shrinks into ONE tile of 543 on the official map (p2b_content.s_zoom); the
  owner's own words ("Now zoom out ...") ARE the card, no pause needed.

## 2026-12-03: Part 2b music: "engaging cinematic like Hans Zimmer / A R Rahman, emotionally connecting, modern"
- New kit (tools/sound_kit.py): epic(), choir(), bansuri(), piano_dry(), dhol(), big_snare(), hybrid_kick(), hall().
- Rule: make the owner's LONGEST pause the emotional peak (the full theme on the lead instrument), and end a part that
  asks a question on an UNRESOLVED chord (sus4) so the cliffhanger is felt.
- Process: when the owner directs only the music, deliver a MUSIC PREVIEW (VO + score over a slate listing the cues)
  together with the visual pitch, and build visuals after direction.
- Analysis trick: measure the music's band split (20-120 / 120-500 / 500-2k / 2-8k / 8k+): my synth orchestra came out
  dark (<2% above 2 kHz), so add high violins + a shaker for air.

## 2026-12-03: Part 2a v3: "much more suspenseful, serious ... tension ... cinematic" (it's a serious issue)
- Rule: the music's GENRE follows the subject's weight. Serious data (the system is broken) = cinematic suspense
  (`K.tension`: string pulse + drone + taikos + clock/heartbeat + braams), not a groove. The pulse keeps it engaging;
  the seriousness comes from minor/Phrygian harmony, low register, and hits that land ON the numbers.
- Pitch the genre per section BEFORE scoring when the subject turns serious (ask: playful or grave?).

## 2026-12-03: Part 2a v2: "not engaging, my VO is dull, music should cover for it, more real images"
- Rule: when the read is calm/flat (data sections), the MUSIC carries the energy: bouncy hip-hop pocket from the first
  word, a drop after the chapter card, a hook riff in the gaps, a fill/scratch/swell INTO every section, a breakdown +
  build, bed ~14 dB under the voice with a deeper carve. Details: docs/SOUND.md "When the VOICE is low-energy".
- Rule: data-heavy stretches need REAL pictures between the captures: a new photo/capture on the pile every ~5–8 s,
  each with a slow push-in (Ken Burns, `Photo` class in animatic/p2a_content.py). Neutral images only: no party
  flags/symbols (dropped an otherwise good photo for that).
- Source: Public.Resource.Org's Flickr set of Indian election photos (CC BY 2.0) via the Openverse API (curl, not urllib).
  Flickr full-size downloads get "Rate limited - CIDR range blocked" from the cloud box: preview with the 600 px
  Openverse thumbnails, fetch full size for the kit (or ask the owner to download them from the listed URLs).

## 2026-12-03: Part 2a built as an EDITOR'S CUT (owner gave no direction: "let's see what you do")
- When the owner delegates direction, still write the plan (part2a_pitch.md) and build the animatic for review.
- Chapter card lands in the owner's first real pause after the bridge line ("...the real number" -> CHAPTER 2).
- New reusable gags: the Lok Sabha HEMICYCLE (543/542 seats, seats light up ON the number), FOR vs AGAINST crowds,
  booth (counted) vs sofa (not counted), giant final number on the punchline.
- One capture, several highlights that must land on separate spoken words: time-warp the capture playback
  (piecewise-linear keys) instead of making several captures.
- Party numbers use ONE neutral colour (the system is the subject, not a party).
- New sound kit: K.lofi_beat / rhodes / rim / soft_kick / round_bass (mellow, modern); scratches only in gaps.

## 2026-12-03: Parts 1b + 1c kits delivered; music direction for Part 2
- Kits built with make_part_kit (1c from the head-trimmed VO and video, beats in output time, order 3);
  ae_check 0 errors, ae_master_sim ALL PASS (FULL VIDEO: 1a 0-20.6, 1b -> 67.1, 1c -> 141.1). Zip = Part 1b +
  Part 1c + Build Full Video.jsx only (the owner already has Part 1a; never overwrite a part folder the owner works in).
- Next section: mellow + modern groove with vinyl scratches (docs/SOUND.md).

## 2026-12-03: owner rules: VO head/tail trim allowed; the music must GROOVE (funk)
- Voice: the owner now allows trimming the HEAD and TAIL of each VO clip (silence/dead air), never the inside.
  Part 1c: lead-in 1.23 s -> 0.36 s (`--trim-head 0.8667` = 26 frames, frame-exact; the renderer and score take it,
  pitch times stay in original VO time). The tail was kept: the final chord needs it to ring out.
- Music: "a bit boring" -> new `sound_kit.funk` (slap bass, clav, wah, ghost snares, 16th hats) under every beat,
  energy per emotion, stops dead on punchlines. Part 1c levels (dB re voice): start -18.6, counting -16.0,
  injustice -19.7, build -16.7, peak -15.3. Tabla on top keeps it desi.

## 2026-12-03: Part 1c built (theme build, real map, mirror transition)
- **Mirror transition between parts:** 1b ended on a full-screen chapter card; 1c holds that exact frame until the
  first word, the title flies off and the card's world shrinks INTO the gag box (the reverse of 1b's opening move).
  Rebuild the card as an animatable "world" with the SAME drawing code, so frame 0 is pixel-identical.
- **Real constituency map:** official India outline (Natural Earth, India view) + the 543 real 2019 PC outlines
  (Arun Ganesh / DataMeet simplified, CC0: check the README per file, the unsimplified set is CC BY-SA 2.5 IN).
  Rasterise once into an index image (cv2.fillPoly with PC id) -> any per-seat colouring is one LUT lookup per frame.
  The DataMeet PCs do not cover PoK/Aksai Chin: ALWAYS draw the official outline on top (crown check done).
  Colours that look like results but are not real are labelled "illustrative" on screen.
- **The theme builds a story:** the 1b hope phrase returns, one layer per beat (tanpura -> tabla -> bass -> hats ->
  kick ...), dips (minor, low, half-time) on the injustice beats, silence on the punchlines, then a long quiet build
  to a peak that lands ON the last hit word; only the chord's tail rings into the final silence.
  Measured (dB re voice): start -24, counting -16, injustice -18, build -18, peak -15 (ceiling -13).
- **Render speed:** the PIL animatic runs ~1.7 fps; render in parallel --from/--to segments (one per core) and
  concat with ffmpeg (frame-exact cut points), instead of one long process.

## 2026-12-03: owner loved the Part 1b hope build -> the score must build a story
- The rising pluck phrase (D-F#-A-E-F#-A-B-D) is now the THEME; it returns and grows every part. Build = layers,
  harmony, register; never louder. Rule in docs/SOUND.md "The score tells a STORY".
- Owner: AE/PR files only after the part is reviewed and finalized (preview first, kit after lock).

## 2026-12-03: one project file for all parts (owner asked)
- AE: master builder + per-part manifest; idempotent, imports edited part .aep files, appends at the FULL comp's
  last out point. Verified with a stateful simulation (tools/ae_master_sim.js): fresh / rerun / edited-1a cases.
- Premiere cannot run scripts from a menu -> nest each part sequence at the end of a FULL VIDEO sequence
  (Filmit pr_placeClip when connected; 2 manual steps otherwise). Never regenerate a full XML: it would
  duplicate the part sequences and lose the owner's edits.
- ExtendScript allows File(...) without `new`; simulators must too.

## 2026-12-03: Part 1b built (owner: "star picks, max quirk, smooth continuous")
- Continuity recipe: render Part N+1 frame 0 from Part N's last scene function (same coordinates), then SHRINK the
  full-screen scene INTO the gag box (crop rect + dest rect interpolate) while the desk + pile slide back in.
  The old punchline scene becomes the next beat's gag: zero visual cut.
- Gag swaps inside the box: the new sheet slides down over the old one (0.3 s), never a hard cut.
- Owner-supplied photos may be agency news photos: use them, but label the credit "owner to confirm" in CREDITS.md.
- Music rule in practice: K.speech_mask / speech_gaps -> melody notes only in the owner's gaps; K.carve dips
  300-3000 Hz while he talks (measured: music speech band ~26 dB under the voice). Emotion per beat via
  instrument + harmony + density; keep section levels within ~2 dB (lift sparse sections, don't let them sink).
- doc_capture: government sites (ECI) block injected styles by CSP -> context uses bypassCSP.
- Never circle a real person in an archive photo for a "mystery" beat (implies identity): put the "?" off the faces.

## 2026-12-03: music must carry the emotion (owner)
- Owner: the music should make the viewer feel what is being said and direct the feel at each instant, but not be
  loud, distracting or overlapping the voice. -> every beat pitch now carries a mood word + music cue; under
  speech = texture only, melody lives in the gaps; emotion via harmony/register/density, not volume.
  Palette in docs/SOUND.md.

## 2026-12-03: Part 1a approved -> kit delivery
- Owner approved v6. Audio = 3 layers only (voice / music / effects). Deliverables per part: Premiere sequence
  as FCP XML (import, then Save As .prproj) + AE builder that saves the .aep; tools/make_part_kit.py.
- Filmit: AE connected, Premiere not; files still reach the PC by download, so the kit is a zip the owner
  extracts into G:\Claude Projects\002 Proportional Representation\.
- ae_check mock learned MarkerValue.

## 2026-12-03: owner reverted the added pauses
- "Restore the original voiceover as it was given to you; don't add extra pauses by yourself." The breathing-space
  rule is replaced by: voice timing is final; we only keep the owner's own pauses free of SFX. breathe.py = on request only.

## 2026-12-03: desi lo-fi + the power-on hook (owner)
- Owner: "use some desi stuff, but in lo-fi" + "the beginning should have sound design that immediately hooks".
  Added synthesized tabla/tanpura/sitar + lo-fi tape bus to sound_kit; the TV power-on (sound + picture) is now
  the first 0.3 s of every video. Tanpura in the TV section made it too loud under the voice: halved it.
- Renderer bug: `--to` had the breath time added; now `--to` is an output time.

## 2026-12-03: the house sound (owner: "modern, addictive rhythm, copyright-free, sparing, beautiful")
- Built tools/sound_kit.py (all synthesized = ours) + p1a_score.py. Design: TV-speaker motif -> riser/drop on
  the dive -> groove that stops dead on "elephant", tape-stops on "Sri Lanka", hard-stops + sub boom on "0",
  ticks + stabs on "Not 2. Not 1.", needle-rip + thud on "0.". Rules in docs/SOUND.md.
- Lessons: the owner's raw voice is quiet (~-35 dBFS speech), so set every bus relative to it, never by
  absolute peaks (first mix had the bed louder than the voice). A band-passed "TV speaker" bus loses ~20 dB:
  compensate. Scratch a BRIGHT source (a chord stab), not a bass-heavy groove slice.
- Owner stopped a download of third-party CC0 packs: prefer our own synthesis.

## 2026-12-03: breathing space (owner review of v2)
- v2 was "good" but rushed: statements need a moment of silence to register, and our SFX were filling the
  pauses. Now: +0.8 s after "...next to the elephant.", +0.3 s after "...Sri Lanka.", +0.7 s after "...0 MPs.";
  removed the ding/page-turn sounds inside those pauses. Rule in CLAUDE.md; tool tools/breathe.py.
- Inserting silence (owner asked for it) is not cutting: verified the voice samples are bit-identical around
  the inserted gaps.

## 2026-12-03: owner review of the Part 1a animatic v1 -> v2
- "Visuals boring, gags bland, frames look empty": v1 put one cut-out on an empty paper frame. Fix: the
  EVIDENCE + GAG split layout and the quirk kit (docs/STYLE_VOX_COLLAGE.md). Something must react in every gag.
- TV open: show ONLY the year first, then the real photo IN COLOUR inside the TV (not halftone).
- Owner liked: the full-screen queue and its transition; the newspapers (keep them up longer, 3+ s).
- Owner wants REAL pictures wherever possible (Parliament House photo, not just a drawn hemicycle):
  real picture on the left, the explanatory/gag graphic on the right.
- Transitions between beats must be smooth: keep the layout constant and swap contents, no hard cuts
  except a deliberate punchline.

## 2026-12-03: India map = official boundary (owner's rule)
- The default Natural Earth / world maps draw India WITHOUT PoK and Aksai Chin. Owner: always show India's
  official shape. Use `assets/maps/south_asia_ind.geojson` (Natural Earth "India point of view"); verified:
  Gilgit, Muzaffarabad and Aksai Chin test points fall inside India. Fixed in 002 Part 1a (map pour).

## 2026-12-03: Part 1a animatic, owner feedback "use the pitched ideas, don't spoil the hook"
- **TV open is short** (~3 s, first phrase only); punchlines play full screen. See docs/SIGNATURE_TV_OPEN.md.
- **Pitched ideas must reach the screen.** If a beat was pitched (and the owner liked it), build it; don't
  fall back to static cards. Animatic = real animation on the real voice, so the owner can direct pace.
- **Real visuals of real events every few seconds**: a 2014 campaign rally, a voters' queue, an inked finger
  (2014), newspapers with the party chief's face. Sources: Openverse API (Flickr CC BY / BY-SA only, never NC/ND
  for a monetised channel), label each honestly (year, place) and keep a credit line on screen + in CREDITS.md.
  If a photo is from another year (queue = 2009), say so; never pass it off as 2014.
- **Map pour (new technique)**: Natural Earth 110m geojson -> world px (equirectangular, cos(lat0)); 1 dot = 1
  lakh people; dots fly on a quadratic Bezier from the source region into the target country, fill it from
  the bottom (hex grid sized by bisection so exactly N dots fit), the extra dots spill into the sea; camera
  pushes from the wide map into the target. Code: projects/002-.../animatic/p1a_content.py (`s_pour`).
- **Hand marks on a research capture**: measure the highlight box from the capture frames (yellow HSV mask),
  don't trust the JSON y when the page scrolled; draw a superellipse box that hugs the row so the mark never
  crosses the neighbouring rows' text.
- Musical-chairs gag for "Not 2. Not 1. 0.": chairs yanked on each number, the elephant tips over on "0.".

## 2026-12-03: signature TV open
- New skills: screen tracking with OpenCV (threshold the glowing glass → convex hull → corners; clean
  flicker outliers, smooth), content warped onto the glass with a CRT pass, "dive through the glass" by
  morphing the screen homography into identity (no ghosting), zoom clamped so frame edges never show.
- A locked 2D shot can't orbit; use the real camera-move clip, slowed with minterpolate (looked clean).
- Preview animatic first (cloud, ~1 min render) so the owner directs the pace before the AE build.

## 2026-12-03: "premium + quirky + human" (owner's reference reel)
- Instagram reels download fine with yt-dlp from the cloud box (YouTube doesn't). Breakdown: 1 fps contact
  sheets + 5–8 fps strips at transitions + Whisper for wpm.
- Quirk layer added to docs/STYLE_VOX_COLLAGE.md: kinetic type as lead actor, literal paper-collage jokes,
  one loud accent, halftone-dot glitch, a gag every ~30 s, two pace gears, explicit anti-AI-slop rules.

## 2026-12-03: learned from the owner's reference skills
- Installed (cloud box) anidoodle, brag/brag-slim, huashu-art-motion (+ lemo-opuscar already an account
  skill); `tools/setup_skills.sh` reinstalls them in a fresh box. manim needs system libs: later.
- Distilled the measured Vox-collage grammar into `docs/STYLE_VOX_COLLAGE.md`. Corrections to my first
  style frames: no torn-paper transitions; paper texture static; photos = grayscale halftone + white border +
  2 tapes; labels = black bars with white bold type; elements on twos (12 fps), camera smooth; real material
  ≥ 60 % of frame width; reveals rotate.

## 2026-12-03: owner direction for the long-form
- Voiceover: transcribe only; no cutting/cleaning unless asked (CLAUDE.md updated).
- Owner is the director: pitch options per beat, build only after he directs.
- Style direction: paper-cut / collage documentary. New skill: `tools/paper_kit.py` generates paper
  backgrounds, torn mattes + rims, tape, label strips, grain as PNGs (10 s, light for AE). Style frames
  composed in `tools/style_frames/paper_frames.py` (fonts: Anton, Permanent Marker, Special Elite: all OFL).
- Real photos: Wikimedia Commons has PIB polling-day photos under GODL-India (open, attribution) and an
  EVM photo (CC BY-SA). Commons rate-limits bursts (429): fetch a few at a time, spaced out.
- vidIQ and Composio credits ran out mid-research; YouTube blocks yt-dlp from the cloud box ("not a bot").

## 2026-12-02: studio-quality voice (rule: always)
- New tool `tools/studio_voice.py`: DeepFilterNet3 (neural) → EQ (−2.5 dB @300 Hz, +2 dB @3.2 kHz,
  +2.5 dB air @10 kHz) → de-esser → gentle expander → 2-stage compression → limiter → exact −14 LUFS.
- 001 Short: speech-to-noise in pauses 32 dB (raw) → 47 dB (old ffmpeg-only cleanup) → 55 dB (studio).
  Loudness −14.1 LUFS, peaks −1.6 dBFS, length unchanged (71.296 s) → drop-in replacement on A1.
- Gotchas: DeepFilterNet needs a torchaudio shim (torchaudio.backend removed) and its weights from
  raw.githubusercontent.com (github.com/.../raw is 403 here). loudnorm linear mode falls short of target
  with peaky voices → measure, apply exact gain, true-peak limit, repeat.
- Whisper may skip an isolated one-word line ("Zero.") — check levels before assuming audio damage.

## 2026-12-02: research layer placed in the Short
- 4 research windows (Wikipedia BSP table, Wikipedia 2014 infobox, ADR PDF, Constituent Assembly debate)
  went on V3 over the graphics, with a pop SFX on entry and a click when the highlight starts. Verified in frames.
- Bug: circles were parented at t=0 while the window was mid pop-in → 140 px high, 116% too big.
  Fixed in the project via setTransform; kit now has `KIT.parentAtRest`.
- Premiere sequences built from an AE comp get only 3 video tracks; Filmit can't add tracks →
  create sequences with spare tracks (ask owner once), or reserve V3 for overlays and put captions on top later.
- Keep URLs short in the window (≤ ~45 chars).

## 2026-12-02: research-documentary house style
- Owner wants every video to look like a human researching: real sources on screen, cursor,
  highlighter, hand-drawn circles, URL bar as citation → now in CLAUDE.md (house style) + STYLE_GUIDE.
- New skill: frame-by-frame page/PDF capture with cursor + highlighter (`tools/doc_capture.js`),
  JSON of highlight boxes → AE circles land exactly. New kit: `KIT.browserWindow`, `KIT.handCircle`;
  templates 16–17.
- Gotchas: lazy-loaded images shift layout (re-sync per frame), sticky containers, Wikipedia 429,
  search engines block headless browsers (don't fake searches; type URL in AE).
- `tools/ae_check.js` caught 2 real bugs (`if…else` expressions): run it on everything.
- Repo moved to `mirrorparticle/Editing-tool-kit`. Rule: update + push the repo after every new skill.

## 2026-12-02: repo created after video 001 (Proportional Representation)
**Workflow**
- Owner wants editable AE building blocks, not baked videos. Consistent style via a STYLE comp.
- Owner won't appear on camera; human touch = real pages/archive/stock/clips.
- Long-form is made part by part.
**What worked**
- Dark navy + saffron/red/teal/gold palette; Impact headlines; data animated from zero; stamps; 3D word
  spins; a "loop" ending that returns to the opening number.
- Dynamic Link workflow: AE comps (one per beat) on V2, V1 free for footage, captions on V3.
- One AE builder script + a ~5-action Filmit assembly beats dozens of Filmit calls (50/day limit).
**What broke (→ docs/TROUBLESHOOTING.md)**
- Slider >1e6, font >1296, null opacity, `if … else` expressions, Poppins missing, H.264 export error 3,
  `.aep` import needs Dynamic Link dialog, Whisper timings clip words.
**Rules added**
- Always `node tools/ae_check.js` before sending a script.
- Cut audio on silences with 0.3 s margins; last take wins.
- Every graphic reads STYLE; never hard-code colours.
**Open questions**
- Which YouTube channel is ours (vidIQ shows several)? → needed for analytics.
- Owner to try the page recorder output in an edit and give feedback.

## 2026-12-04 · The repo is now the STORYTELLING TOOLKIT (owner: "build my videos quickly without having to instruct")
- One chat per video; the repo carries the memory. Start: `tools/setup_session.sh <asset zip>` → `tools/new_video.py` →
  `docs/HOW_WE_MAKE_A_VIDEO.md` (the whole pipeline with commands). Owner's brief only lists what DIFFERS from the defaults.
- Big/personal assets (TV footage, the owner's glimpse clip, paper kit, cut-outs) live in "Storytelling Toolkit ASSETS.zip"
  on the owner's PC, never in git; fonts (OFL/Apache) are in `assets/fonts/`.
- No absolute /home/user paths in scripts: resolve from `__file__` (fresh sessions may clone elsewhere).

## 2026-12-08 · First retention data (002): the OPENING loses viewers, the body holds them (provisional)
- 002 lost ~54% by 0:30 and ~79% by 1:25, then stayed almost flat to the end (body works).
- Rules for the next videos (check against 003's curve):
  1. The first 5 s must ADD to the title/thumbnail (a new fact, a twist, a "you"), never restate it.
  2. Max 2 numbers in the first 20 s.
  3. Start the story by ~0:30: no list of sources/credentials before it (show the research DURING the story instead),
     a preview only as one sentence.
  4. Analytics: always split retention by traffic source; shout-out traffic understates the opening.

## 2026-12-08 · New tool: tools/watch (vendored ootto-watch, MIT)
- Claude can now WATCH any online video: frames + transcript on one timeline → hook/format/structure/pacing/layout
  breakdown, batch mode for patterns across many references. Use it before pitching (references) and after upload
  (the published cut vs the retention graph). `tools/watch/README.md`.

## 2026-12-08 · Studio voice v1 REJECTED: "the recording is much clearer; after your editing it is not satisfactory"
- Measured (002, 60 s): the owner's raw VO is already clean (room ~54 dB below speech). The old chain (DeepFilterNet
  28 dB + gate/expander + presence/air boosts + 2 compressors + limiter) cut the crest factor by ~10 dB (squashed),
  made pauses dead-silent (-76 dB: gated, unnatural), and brightened 2.5–12 kHz by ~2–3 dB (harsher "s").
- Rule: on a clean recording do LESS. `studio_voice.py` default is now NATURAL (HPF 70, -1.5 dB @250, one 2:1 soft-knee
  compressor, light de-esser, loudness). AI denoise only if needed and light (`--clean 8`); the old chain = `--heavy`.
- Always A/B against the RAW at matched loudness before delivering any voice processing (send the owner 30-s clips).

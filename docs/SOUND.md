# Sound design: the house sound (owner's direction, 2026-12-03)

**Goal:** a rhythm so addictive that people keep *listening*: modern, varied, but SPARING and beautiful.
Everything is **copyright-free because we synthesize it ourselves** (`tools/sound_kit.py`): no packs, no licences.

## Rules
1. **The groove carries, the stop punctuates.** A light beat runs under the voice; on a punchline it STOPS
   (hard cut, tape-stop, needle-rip) and the line lands in silence. Then it comes back with a scratch/drop.
2. **One sound ON the hit word, then silence** (beep, sub boom, thud). Never fill the owner's own pauses with SFX.
   Never change the voice timing (CLAUDE.md "Pauses").
3. **Sparing:** ~1 designed sound per beat change; a new sonic element every 5-30 s (Twenty Thousand Hertz rule)
   so the ear never drifts. If you can't say what a sound is doing, delete it.
4. **Signature palette:** pluck motif in D "Bhairav" colour (D Eb F# G A Bb C#): quirky, Indian, ours.
   Modern explainer FX: riser -> drop, reverse swell, whoosh/swish, record scratch, needle-rip, tape-stop,
   808 sub boom, clock ticks for tension, brass-ish stabs on numbers, typewriter for typed asides.
5. **The TV open sounds like the TV**: the motif through a tiny speaker (band-pass, mono, crackle), then the
   dive riser opens into the full-range drop when we land.
6. **Levels are set relative to the voice (voice never touched):** music bed ~15 dB under speech and
   side-chain ducked by the voice; loudest SFX ~6 dB under speech. Check by measurement, not by guess.
7. **Deliver in 3 LAYERS, never one baked mix** (owner, 2026-12-03): **A1 voice** (the owner's original file,
   untouched), **A2 music**, **A3 effects**: three separate files/tracks in Premiere, nothing more granular needed.
   The mixed preview is only for reviewing.

## Music SCORES the emotion (owner, 2026-12-03)
The music is a quiet director: it tells the viewer how to FEEL at each moment, but never competes with the voice.
- **Score every beat with an intended feeling first.** In the beat pitch (cue sheet) each beat gets a mood word
  (curious / ironic / tense / absurd / injustice / hopeful / reveal ...) and the music cue that serves it.
  The owner directs the mood along with the visuals.
- **Under speech the music is texture, not melody:** pad, drone, soft pulse, sparse plucks in the GAPS between
  phrases (call-and-response with the voice). No busy lead lines or vocal-range melodies (approx. 300 Hz-3 kHz)
  while the owner is talking; carve that band (EQ dip) and keep the side-chain duck.
- **Emotion is changed with harmony, register, density and tempo, NOT volume.** The level stays ~15 dB under
  speech (rule 6); a sad beat gets fewer notes and a minor/low register, not a louder swell.
- **Emotion palette** (D Bhairav colour, 100 BPM home tempo):
  | Feeling | What the music does |
  |---|---|
  | curious / setting up | light tabla keherwa, pluck motif, tanpura; bright, mid tempo |
  | ironic / satire | same groove with a "wrong" note (Eb against D), bouncy staccato, playful pizz |
  | tension / build-up | drum drops out, ticking pulse, low drone, slow riser, held cluster |
  | injustice / weight | groove stops; low tanpura + soft sub, sparse minor sitar notes, slower (half-time) |
  | absurd punchline | hard stop -> silence for the line -> one comic sting AFTER it (never on the words) |
  | reveal / big number | short pre-silence, then a drop or stab exactly on the number |
  | hope / solution | major lift (F# -> G natural, Lydian colour), warmer pad, groove returns, fuller |
- **Transitions follow the feeling:** moods change at beat boundaries with a bridge (filter sweep, riser,
  reverse swell, or the groove thinning out), never a random jump. Parts continue in key/tempo (WORKFLOW continuity).
- **Check:** listen to the music layer ALONE and say the feeling of each beat; then with the voice: if any word
  is harder to hear, the music is wrong there (cut notes, not just volume).

## The score tells a STORY: it keeps building (owner, 2026-12-03)
Owner loved the Part 1b "hope" build (~0:40 of the Part 1b preview: warm D add9 pad, the rising pluck phrase
D-F#-A-E-F#-A-B-D, the groove coming back underneath) and wants more of that: the music must BUILD across the video.
- That rising phrase is the video's **THEME**. It comes back in every part and grows: more layers, higher register,
  fuller harmony as the story moves toward its end. Dark beats use it slowed, minor, on one instrument.
- Inside a part: start sparse, **add one layer per beat change**, dip for the heavy beats, then build steadily to the
  part's last line (riser that takes 10-15 s, register climbing, groove filling). The part's last frame hands the
  build to the next part (continuity in sound too).
- Across the whole video: low-key in Part 1, climax near the end. A build is density/harmony/register, NOT volume:
  the bed still sits ~15 dB under speech, melody still only in the gaps, punchline stops still stop.

## Desi lo-fi (owner, 2026-12-03)
The groove is DESI LO-FI: tabla keherwa (dha ge na tin na ka dhin na) tuned to the key, tanpura drone (jawari
shimmer), sitar-style lead with meend slides, lo-fi kick + soft snare + sparse hats + 808, all through the
lo-fi tape bus (wow/flutter, warm low-pass ~4.8 kHz, soft saturation, crackle). Hard stops stay hard after it.

## The signature HOOK at 0:00 (every video)
The TV SWITCHES ON: heavy switch clunk -> static burst -> CRT degauss "bwong" + faint flyback whine
(`K.tv_power_on`), with the matching picture (dot -> line -> screen opens, white flash; `tv_power_on` in the
renderer). The first image/word of the cold open then lands on a tabla "dha" + small sub hit. It should hit
about as loud as the voice: it is the one moment where a sound leads.

## Tools
- `tools/sound_kit.py`  instruments + FX + bus FX (scratch, needle_rip, tape_stop, tv_speaker).
- `K.speech_mask` / `K.speech_gaps` / `K.in_gap` (melody only in the voice's gaps), `K.carve` (dip the speech band
  under the voice), `K.bell`, `K.poof`. Example: `projects/002-.../animatic/p1b_score.py`.
- `projects/<video>/animatic/<part>_score.py`  the arrangement per part (sections, stops, hits) -> stems + preview mix.

## Groove: it must be FUNKY and keep the listener moving (owner, 2026-12-03)
"I feel like the music is getting a bit boring ... make it a little bit funky ... it has to be engaging ... it
should have a groove." The emotion scoring and the theme build stay; the BED becomes a groove:
- `K.funk(t0, t1, add, energy=0..1, ...)`: 2-bar desi-funk loop at 100 BPM, light 16th swing, D7 -> G7 (or minor
  D-m7 -> Bb via `chords`/`root`). Layers: slap bass (syncopated, ghost notes, octave pops), clav chops on the
  off-beats, wah "wakka" on the e-and-a, kick + tight backbeat snare + ghost snares, 16th hats + open hat.
  Tabla (keherwa) on top keeps it desi.
- ENERGY follows the feeling: curious = slap bass alone; playful = full band (+ wah); ironic = bass + clav + ghosts;
  injustice = MINOR, heavy, no hats (still a groove); absurd = bass + tick; the build adds parts back one by one;
  the peak = everything.
- Funk lives on the BREAK: the band stops dead on the punchline and the silence hits harder. The melody rules
  stay (tune only in the gaps, speech band carved, bed ~15-16 dB under the voice).

## From Part 2 on: MELLOW + MODERN groove with vinyl scratches (owner, 2026-12-03)
"Mellow the groove a bit. Use those scratch disc music. Make it modern, from the next section."
- Keep the groove, but mellower: lo-fi / neo-soul hip-hop pocket (laid-back kick + rim/snap, soft 16th hats,
  round sub bass or muted bass instead of busy slap, Rhodes/keys chords instead of bright clav, less wah).
- DJ vinyl SCRATCHES are the signature: `K.scratch` / `K.needle_rip` on transitions and as fills in the owner's
  gaps (the 1b opening scratch is the reference), never over his words.
- Modern: tighter, cleaner low end, sidechain pump on the bed, filter sweeps into sections, tape-stop/turntable
  stops on punchlines. Theme + emotion + build rules unchanged. Part 1c keeps its funk version (locked).

## When the VOICE is low-energy, the MUSIC carries the part (owner, 2026-12-03, Part 2a)
"The music is not engaging. My voice over in this part is a bit dull. Music should be covering for it."
Mellow lo-fi was too sleepy under a calm, data-heavy read. Fix (`K.hiphop_beat`, `K.bell_hook`, `K.glide808`,
`K.snare_roll`, `K.hat_roll`): a bouncy modern hip-hop pocket (~90 bpm, swing, trap hat rolls, 808 glides, a
switch-up every 4th bar) from the FIRST word, never a bare intro.
- A **DROP** after every chapter card (stab + full beat on the first word after the card).
- A catchy **hook riff** (bell, F#-A-B-A / D-B-A) that alternates with the theme, ONLY in the owner's gaps.
- **Ear candy INTO every section** inside the gap before it: snare roll, scratch, reverse swell (never on words).
- **Breakdown** for "even worse": keys + 808 + a clock tick, a rewind scratch in the pause, then the beat sneaks back.
- **Build** to the payoff: the hook goes up, riser, everything in, then the needle rip -> silence -> the punchline.
- Level: bed ~14 dB under the voice (not 17), with a deeper speech-band carve (`depth_db=9`), so it is present
  but the words stay clear. Peak ≤ voice −12 dB.
- Pair it with picture energy: a real photo or capture every ~5–8 s with a slow push-in (`Photo` in p2a_content).

## SERIOUS issue = CINEMATIC SUSPENSE, not a groove (owner, 2026-12-03, Part 2a v3: overrides the v2 hip-hop for it)
"I want a much suspenseful serious kind of music here because it's a serious issue. Some tension, maybe cinematic."
Match the music's GENRE to the subject's weight: funk/hip-hop for playful explainers; for the serious data that
shows something is broken, use `K.tension` (D minor i-VI-iv-V, ~100 BPM): a spiccato string pulse (3-3-2 accents)
keeps it moving (the "engaging" part), with a bowed drone, taikos that grow with the energy, a clock tick, a heartbeat,
and a high semitone `cluster` when it tightens. Phrygian `K.DARK` (Eb over D) for "unfair". The theme turns MINOR on a
dark `K.piano`, only in the gaps. Hits: `K.taiko` on numbers, `K.braam` on stamps and the punchline; hard cut to
silence before the punchline. Level arc: open −17, investigation −15, pressure −13, dread −16, build −13 dB re voice.

## EPIC + EMOTIONAL + MODERN (owner, 2026-12-03, Part 2b: "engaging cinematic, like Hans Zimmer's or A R Rahman's")
The STYLE, never anyone's melody: our theme + our chords. `K.epic` = a Zimmer-style layered build (piano/spiccato
8th ostinato on vi-IV-I-V that gains a layer per beat: sub pulse -> hybrid kick -> trailer snare -> toms -> choir),
fused with Rahman colours: `K.bansuri` (meend slides, delayed vibrato) singing the theme ONLY in the owner's pauses,
`K.choir` (formant aah/ooh), `K.tanpura`, `K.dhol` groove. Modern = sub808 pump + 16th shaker + `K.hall` on the bus.
Emotion map: wonder (wide chord) -> momentum (build) -> held breath (strings only) -> memory (tanpura/dhol) -> the
owner's longest pause = the emotional peak (whole theme on bansuri) -> everything in -> hush -> UNRESOLVED sus chord
as the cliffhanger into the next part. Check the band balance (not only dark lows): violins high + shaker for air.

## A period chapter gets the period's sound (Part 3, 1949: "a different mood, the same quality")
When the picture changes era (newsreel), the music changes with it: newsreel brass fanfare + timpani for the title,
a noir/swing trio (`sound_kit.swing`) through `old_radio` for the archive section, a muted trumpet for theme licks in
the owner's gaps, ring bells for "rounds". When the picture returns to today, the music returns to today (jazz-hop =
`hiphop_beat` with `JAZZ_BRIGHT` chords) so the two worlds are linked by harmony. Emotional peaks (Ambedkar) still use
the strings + choir + bansuri theme: the channel's voice stays the same under every costume.

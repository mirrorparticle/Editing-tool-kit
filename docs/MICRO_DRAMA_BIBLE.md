# MICRO DRAMA SERIES: the bible (handoff document)

Written 2026-12-09 at the end of the planning chat "Micro drama series planning"
(cloud session `session_01TjLmwtDCEm7MVPkp2Pt7EY`, branch `claude/kind-newton-najz7o`).
It records everything decided, built and still open, so another Claude can continue without that chat.
Labels used below: **DECIDED** = the owner said so. **BUILT** = exists in the repo and was shown to the owner.
**PROPOSED** = Claude suggested it and the owner has not confirmed it. **OPEN** = not answered yet.
The owner's newest instruction wins over older text.

---

## 1. What the project is

- **DECIDED.** A new YouTube channel: a **micro-drama series** whose story episodes are cut into many **Shorts**
  (9:16 vertical). The owner wants to **monetize soon** and wants Claude to help run the channel, not just edit.
- **DECIDED.** **Coded, not generated.** No AI video generation. Every frame is made by code (three.js/WebGL in
  headless Chromium, SVG, Python/ffmpeg), and every sound is synthesized by our own code (`tools/sound_kit.py`).
  The owner said: "we are not going to generate videos. We are going to code it."
- **DECIDED.** The stories are **the owner's own stories**, "not typical dramas". So the format is NOT the
  ReelShort-style revenge or family-slap drama. The stories come from **the owner's book** (see §8).
- **DECIDED (owner's working method).** The owner tells (or writes) a story, Claude builds it into a video with
  sound, and then it is cut into Shorts.
- **DECIDED.** The look must be fixed before the series starts ("we won't be able to do much change after the
  series begins"). §3 holds the look as it stands now. It is not formally locked yet (see §9).

## 2. Look history (how we got to the current look)

The owner saw three looks in order. Only the last direction stands.

| # | Look | What the owner said | Status |
|---|---|---|---|
| 1 | **Paper theatre**: flat cut-paper puppets on brass split-pins, layered paper sets, theatre curtain, captions on torn paper strips | Asked to see it, then sent a reference with a different feel | **Superseded** (kept in repo for record) |
| 2 | **Living world**: a coded 3D world (three.js) where nature moves: wind in 140k grass blades, leaves, sky, low sun, moving camera | Came from the owner's reference clip: "the feel of the entire has to be like this. freshness. and a world with a pace, nature." | **Foundation of the current look** (the 3D world and its motion) |
| 3 | **Van Gogh painterly**: the same 3D scenes repainted every frame as flow-aligned oil brush strokes | "make the visuals more like painterly style strokes, maybe of vangogh" | **Current look** (BUILT on The Dark Room; awaiting the owner's verdict) |

So the current style is: **a living, moving 3D world (nature, weather, light, a camera that moves) that is
painted over in Van Gogh-like brush strokes.**

## 3. THE LOOK (current)

### 3.1 Feel (DECIDED from the owner's reference + words)
- **Freshness. A world with a pace. Nature.** The world is always alive: wind, leaves, dust, light, weather.
  Something moves in every frame, and the camera itself never stops moving (it breathes, drifts, pushes, turns).
- One natural force ties shots together (in the reference it is **wind** through every shot).
- Characters are small inside a big world, or seen through what the world does around them. The world
  tells the story as much as the people do.

### 3.2 The owner's reference clip, analysed (uploaded in the chat; not in the repo)
- 15.1 s, 720x1280, 30 fps, a compilation from the account "travel_with_pooh".
- Cuts at **0 / 5.27 / 7.07 / 8.43 / 10.80 / 12.90 s**, so shots last **1.4–5.3 s**:
  1. 0–5.27: a man in white jumps off a dam wall into dark water. One continuous falling, tumbling camera, which ends on his own feet at the edge.
  2. 5.27–7.07: a dark kitchen at night, a curtain blowing hard in from the window, a person at the table.
  3. 7.07–8.43: people lying in wind-flattened grass on a hilltop under a big blue sky.
  4. 8.43–10.80: a storm wave smashing over a coastal road and a bent tree; the spray hits the lens (flashes ~9.3–10.0).
  5. 10.80–12.90: an autumn avenue with leaves blowing across the road, cliffs and a pagoda behind.
  6. 12.90–15.1: a night meadow (3D-rendered look), leaves flying, a glowing cloud.
- Sound: soft sustained music the whole way, plus a big **wind/noise surge from ~4.3 to 8.9 s**. The wind
  carries the energy and the music stays calm.
- Lessons taken: cut every 1.5–5 s; every shot has motion of nature; particles (spray, leaves, dust);
  moving camera; the sound is led by the natural force; mood swings (sunny, then dark, then storm).

### 3.3 The painterly layer (BUILT: `tools/style_frames/painter/painter.js`)
A reusable module. Any three.js scene renders normally, then `makePainter(renderer, W, H, opt)` repaints the frame:
1. **Structure tensor** of the lifted image (half resolution), blurred into a smooth edge-tangent flow.
2. **Underpaint**: a soft, palette-shifted copy of the frame, so there are no holes between strokes.
3. **Three stroke layers** (instanced quads, random paint order, stable positions):
   - body: spacing 9 px, length 34 px, width 11 px, everywhere;
   - detail: spacing 5, length 18, width 6, only where the image has structure (blurred edge > 0.05);
   - contour: spacing 4, length 13, width 2.6, dark-blue strokes on strong edges (raw edge > 0.22).
   (Pixel sizes are for a 720x1280 render.)
4. Each stroke follows the edge flow. Where the image is flat or dark (darkness, plain walls, sky) it follows a
   slow **curl-noise swirl** instead (scale 1.5): the *Starry Night* swirls.
5. **Broken colour**: each stroke leans blue-green or violet; yellow flecks appear in lit areas; green-blue strokes appear in the dark.
   **Bristle streaks** run along each stroke, and an **impasto ridge** is lit from the top-left.
6. **Palette push** (Van Gogh night ramp, mixed 40 % with the saturated original): near-black blue (.025,.035,.08) ≈ `#060912` ->
   ultramarine (.07,.13,.33) -> cobalt (.15,.31,.6) -> pale blue (.42,.6,.72) -> **chrome yellow (.95,.82,.36)**
   -> cream (1,.96,.8). Gamma lift 0.6 before painting, so the darks stay readable.
7. **Painted at 12 frames/s** (each frame doubled to 24 fps on export), with a 1.2 px stroke jitter per painted
   frame, so it "re-paints" like hand-made animation rather than looking like a filter.
- Signature results the owner has seen: a remembered light painted as a **blazing yellow star**;
  dust in a moonbeam as **yellow flecks like stars**; darkness as **slow blue swirls**.
- Defaults: `{ gamma: 0.6, palette: 0.4, swirlScale: 1.5, layers: [...] }`. Change the look here only.

### 3.4 The 3D world underneath (BUILT: living world + dark room)
- Engine: **three.js 0.170.0** (pinned in `tools/style_frames/living_world/package.json`; `node_modules` is
  git-ignored, so run `npm install` there first). It runs in Playwright's Chromium with WebGL2 on SwiftShader
  (CPU) using the flags `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`.
- Render size **720x1280** (upscaled with Lanczos to 1080x1920 on export). Speed here: about 0.5 s per frame for the
  meadow and about 1 s per painted frame.
- Grade before painting: ACES tone mapping, a little bloom, vignette, film grain (grain is switched off when painting).
- Everything is deterministic: `renderAt(t)` draws any frame on its own (closed-form motion, seeded random),
  so any frame or range can be re-rendered.
- Proven building blocks:
  - **Meadow** (`world.html`): procedural hills, 140,000 instanced grass blades with travelling gusts in the
    vertex shader (a gold sheen rolls across the field), a lone tree built from leaf cards that sway, a figure sitting in the grass with
    a red scarf flapping, 700 leaves torn off by the wind, a sky shader with moving clouds and a low sun, fog.
  - **Interior** (`room.html`): a room with real shadow-mapped moonlight through a window, a volumetric beam with
    dust, a shutter that swings on a hinge, a cat, eyelid/blur/flash effects in the grade pass.

### 3.5 Colours (as built; to be confirmed)
- Night/painted: Van Gogh blues (ultramarine, cobalt, prussian) with **chrome yellow and cream for light**.
- Day/meadow (unpainted test): golden hour, peach horizon `#e7b48c` fog, green-gold grass, deep-blue zenith.
- The only warm accent on the human figure so far is a **red scarf**: a possible recurring character mark (PROPOSED).

### 3.6 Characters (as built so far)
- People are **seen small, from behind, or as silhouettes**: the meadow figure (dark coat, red scarf, sitting in
  the grass, back to the camera) and the Dark Room protagonist (point of view: we are his eyes; he is never seen).
- Animals: a black **cat** (simple shapes; it reads well as a silhouette but looks blocky when walking, so it NEEDS
  SCULPTING before reuse). Its eyes glint yellow-green.
- Faces: not designed yet for the current look (the paper-theatre faces in §7 are superseded). **OPEN.**

### 3.7 Camera and pacing (as built, matching the reference)
- The camera always moves: breathing bob, slow push-ins, motivated turns (it turns toward a sound),
  low glides through grass, drone pull-backs, an over-the-shoulder shot.
- Cuts every **1.5–5 s** in multi-shot pieces; a **single continuous point-of-view shot** is allowed when the story is one
  unbroken moment (The Dark Room).
- Dark scenes are tuned for a phone at full brightness: "black but not empty". Whether it is too dark is **OPEN**.

### 3.8 Sound (BUILT, our own synthesis)
- Everything comes from `tools/sound_kit.py` (copyright-free). The natural force leads (wind, room tone, crickets,
  creaks, breath, heartbeat). The music stays sparse and quiet (pads, plucks, sitar/tanpura, a single bell),
  and it **stops dead on the key moment**. Silence is used as a beat. Mix peaks at 0.89, about -15.7 LUFS for the test.
- Synth recipes that worked: wind = filtered noise with gust envelopes; a creak = a stick-slip pulse train with a
  wandering rate through a 350–2500 Hz band-pass; crickets = 4.3 kHz sine chirps in threes; breath = band-passed
  noise with inhale/exhale envelopes; heartbeat = low-passed kick pairs; ear ring = a 3.9 kHz sine fading out.

## 4. The micro-drama format

| Item | Status | Detail |
|---|---|---|
| Platform/format | DECIDED | YouTube Shorts 9:16 (1080x1920), a series that becomes a channel |
| Story source | DECIDED | The owner's own stories (from their book), not typical dramas |
| Production | DECIDED | Coded visuals + synthesized sound; no generated video |
| Workflow | DECIDED | Owner tells or writes the story -> Claude builds the scene(s) -> cut into Shorts |
| Continuity | PROPOSED (by the owner's direction) | The next episode starts on the previous one's last frame (as the owner asks for his long-form parts) |
| Episode length | PROPOSED | 45–75 s, each ending on a cliffhanger. The test pieces are 10–15.5 s |
| Language | OPEN | Hindi / English / Hinglish |
| Voices | OPEN | the owner performs, voice actors, AI voices (would need YouTube's synthetic label), or wordless |
| Narration/text on screen | OPEN | The Dark Room is wordless; the meadow test had one caption line ("That summer, the wind never stopped.", Inter Bold 27 px at 720p, cream with a soft shadow, y≈900/1280) |
| Long-form "full story" cuts | PROPOSED | To earn watch hours alongside Shorts |
| Release cadence | OPEN | (the storytelling channel uses 7 PM IST for Shorts; not decided here) |

Monetization facts told to the owner (verify before relying on them; they change):
- YouTube Partner Program: **1,000 subscribers + 10 M Shorts views in 90 days**, or 1,000 + 4,000 long-form watch hours.
- YouTube's **"inauthentic content"** policy (previously "repetitious content") demonetizes mass-produced,
  template-looking channels. The defence: original stories, a real voice, and visuals that differ from episode to episode. The engine
  must make variety, not only speed.

## 5. Story 1: THE DARK ROOM (the owner's story; BUILT twice)

The owner's brief (paraphrased closely): a person suddenly finds himself awake in a dark room. He can't remember
where he was or how long he has been there. He gathers his memory and recalls seeing **some kind of light** just
before everything went dark. As you do after a long time in the dark, his eyes adjust and he starts to see things.
A little window opens because **a cat or something** moved; **moonlight** comes in; he sees a little of the
furniture and **thick shadows**. "This is the beginning of a story." Asked for: a 10–15 s video with sounds.

Built as one continuous POV shot, **15.5 s** (`tools/style_frames/dark_room/room.html`, `score.py`):

| Time (s) | Picture | Sound |
|---|---|---|
| 0–1.0 | black, faint "eigengrau" specks | near-silence, room tone, one heartbeat at 0.45 |
| 1.0–2.6 | eyelids flutter open (two tries), blurry, still black | a gasp at 1.0, heart racing |
| 2.45–3.4 | **the memory: two pulses of a bright light** (2.85, 3.2/3.32), hot core + horizontal streak | reverse swell, sub boom at 2.85, whoosh, **ear ring** (3.9 kHz) |
| 3.1–5.6 | the light's after-image (green-violet, drifting) fades | breathing begins (every 3 s), a low D drone |
| 4–9 | **dark adaptation**: the wardrobe, the table with a jug, a picture frame and a chair slowly appear; the camera looks around | breathing, heartbeat slowing |
| 9.0–9.25 | — | claws on wood outside |
| 9.35–10.4 | **the shutter swings open**; moonlight pours in as a diagonal shaft with dust; the chair's shadow; the cat silhouetted on the sill | **creak**, knock at 10.42, a gust; wind, leaves and **crickets** fade in; a cold chord (D F A E) + bell at 10.4 |
| 10.4–12.1 | the camera has turned to the window and pushes in slightly | night ambience |
| 12.2–12.75 | the cat jumps in through the beam | swish, soft thud at 12.76 |
| 12.75–13.6 | the cat pads into the dark corner | paw ticks |
| 14.0–14.9 | **two eyes glint** in the corner (they blink once at 14.75) | a glint chime; **the heart and the music stop dead**; the ambience drops |
| 15.0–15.5 | fade to black | one low D note |

Room geometry: 5 x 2.8 x 5 m. The window is in the left wall (z −1.0..0.1, y 1.0..2.0), with outside shutters hinged at the sides.
The moon is a SpotLight at (−8.6, 6.0, 1.6) aimed at (−0.5, 0, −1.1). The camera is a POV from the bed corner (≈1.5, 0.8, 1.4).
The camera look keyframes and the cat path (sill -> (−1.3,0,−0.5) -> corner (−2.05,0,1.95)) are in the code.
Versions: plain 3D (`?paint` off) and **Van Gogh** (`?paint=1`). The owner has the Van Gogh one as the latest.
**OPEN** from the owner: what happens next; what the remembered light actually was (headlights, torch, lightning,
a door...); is the darkness readable on the phone; more colour or this moody blue; bigger/wilder or calmer strokes.

## 6. Other examples made in the chat

- **Living world test** (10 s, 3 shots): 0–3.4 s a low glide through grass toward a lone tree, against the sun; 3.4–6.8 s a high
  drone pull-back revealing a figure under the tree, gusts rolling across the meadow, leaves streaming; 6.8–10 s
  behind the figure (red scarf flapping), a horizon glow, the caption "That summer, the wind never stopped." Sound: close
  wind rush with grass whipping the lens, then open gusty wind, leaf rustle, a warm D-major pad + sparse plucks,
  one bell at the cut. Files: `tools/style_frames/living_world/world.html`, `score_test.py`.
- **Paper theatre test** (superseded; §7).

## 7. Superseded: paper theatre (kept for the record only)

`tools/style_frames/paper_theatre/` (`stage.html`, `render.js`, `score_test.py`). Flat SVG cut-paper puppets with rough
edges, paper fibre, brass split-pin joints, 12 fps stop-motion; a red scalloped valance; a night room set (moon window,
swaying lamp, torn family photo); torn-paper caption strips (Anton); an "EP 01" tag; a cliffhanger freeze as a torn comic
panel with "TO BE CONTINUED…". Palette: night `#1d2740`, cream `#efe3c8`, crimson `#b3262e`, mustard `#d9a441`,
teal `#2b5f5b`. The placeholder story was "The Letter" ("WHO IS RAHUL?" / "RAHUL IS… MY SON."). That placeholder is NOT the
owner's material. Do not use this look unless the owner asks for it again.

## 8. The owner's book and other sessions (OPEN; important)

- The owner said: "Keep checking on my book and try making those stories in my book." The book was **not
  found**: not in the repo, not in Wispr Flow notes or memory, not in Claude artifacts/docs. Google Drive/Docs are **not
  connected** in Composio (no active connection).
- The owner writes the book in **another Claude session** ("book making") and mentions **"Blackbook Studio"**.
  Neither appears in this account's Claude Code session list, so it is probably a claude.ai chat/Project or another
  app, which a Claude Code session cannot read.
- Options given to the owner (no answer yet): (1) **recommended**: the book session commits chapters to this
  repo under `book/`, and a recurring check reads new chapters and pitches Shorts; (2) connect Google Docs via
  Composio (send the owner the connect link); (3) if it is a Claude Code session, message it with `send_message`;
  (4) the owner uploads or pastes chapters. Also asked: what "Blackbook Studio" is (app, Project, or page?).
- Once the book is reachable: set up the recurring check (a scheduled task) and pitch each story as Shorts.

## 9. Open decisions (ask the owner; do not assume)

1. Approve the Van Gogh painted look as the series look (then lock it: palette, stroke sizes, swirl scale).
2. Language; voices; narration or wordless; captions style for this channel.
3. Episode length and the cliffhanger structure; release cadence; channel name.
4. Whether the storytelling-channel signatures (TV open, the glimpse) apply to this channel (CLAUDE.md
   makes them standard for the *storytelling* channel; nobody decided for the micro-drama channel).
5. Character design for faces/people in the painted look; sculpt the cat properly.
6. Where the book lives (§8) and what "Blackbook Studio" is.
7. The Dark Room: what comes next; what the light was; darkness and colour feedback.

## 10. How to reproduce / continue (commands)

```bash
cd tools/style_frames/living_world && npm install          # three@0.170.0 (node_modules is git-ignored)
```
```bash
cd tools/style_frames/dark_room && PAGE='tools/style_frames/dark_room/room.html?paint=1' node render.js /tmp/out/frames anim 12
```
```bash
python3 tools/style_frames/dark_room/score.py /tmp/out/score.wav
```
```bash
ffmpeg -framerate 12 -i /tmp/out/frames/f%04d.png -i /tmp/out/score.wav -vf "fps=24,scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 17 -preset slow -c:a aac -b:a 192k -shortest the_dark_room_vangogh.mp4
```
- Stills: `node render.js <outdir> stills "2.85,10.8,14.4"`. Unpainted: drop `?paint=1` and render at 24 fps.
- Meadow: `cd tools/style_frames/living_world && node render.js <outdir> anim 24`, then `python3 score_test.py <wav>`.
- Rendered media (mp4/png) is git-ignored (the owner's disk is small): re-render from code. Send results with SendUserFile.
- To start a new story: copy `dark_room/` as a template (scene in `room.html` with `renderAt(t)`, a score in
  `score.py` with the same timeline), keep `?paint=1`, and set `window.TOTAL`.
- Follow the repo's general rules in `CLAUDE.md` (save everything, commit + push, run `node tools/ae_check.js` before handing over any AE script).

## 11. Black Book Shorts 10, 1, 8 (BUILT 2026-12-09, session `claude/pensive-mendel-4d98a9`)

The first three Shorts from the owner's book (scenes and lines chosen by a local session that has the book). The owner's
newest direction, applied throughout: **"don't make things look silly, like the cat there. I want things to look more
realistic in appearance and shapes."**

**NO CAPTIONS (owner, 2026-12-09): "I dont want any captions anymore. I want the visuals to do all the work, to tell all
the story."** The Shorts carry no on-screen text; a line from the book is turned into a picture (and a sound) that says it.
Short 1 is rebuilt this way. Shorts 10 and 8 still need it (paused by the owner, see the list below).

### What was built (`tools/style_frames/blackbook/`)
| File | What it is |
|---|---|
| `lib.js` | The stage (renderer, bloom, a grade pass with eyelids, white-out, **drain** (the picture spirals down a hole), eigengrau, flash), the caption typer, procedural textures (worn wood, stained plaster, paper), a real candle (tapered wax with a melted rim and drips, curled wick, glow through the wax, a breathing flame card), a brass candlestick, glass, an environment map for reflections, beveled boxes |
| `props.js` | Realistic props at real scale: turned-leg table, wooden chair with curved slats, paper stacks, a 1910s front-strike **typewriter** (open side frames, four rows of glass-topped keys, type-bar basket, platen, carriage, return lever, a page curling out), **the machine** (an uncapped blown-glass bottle with a pipe and a copper cone, copper pipes with brass couplings, a glass section where steam runs, a turbine rotor, meshing toothed gears, green H2 cartridges in a wire rack, steam puffs), a door-sized **mirror** (molded rusty frame, crest), cloth **curtains** with pleats that billow, the **cat** as a bezier-drawn profile (sitting and leaping) extruded with a deep bevel, glass **ink bottles** |
| `short01.html`, `short10.html`, `short08.html` | The three scenes, each `renderAt(t)` (deterministic), `?paint=1` for the Van Gogh painter |
| `score01.py`, `score10.py`, `score08.py`, `scorelib.py` | The sound, all synthesized (`tools/sound_kit.py` + a typewriter key strike) |
| `timeline.json` | Event times for pictures and sound (no text). Short 1's list of every typewriter strike lives here, read by both the page and the score |
| `captions.local.json` | **Git-ignored.** The owner's lines. The repo is public and the book is unpublished, so the text never goes in git. A new session must recreate this file from the owner (keys: `s01.l1..l4`, `s10.c1..c7`, `s08.c1..c3, placard`; `/` = line break) |
| `build.sh <01|08|10> <workdir> [jobs]` | Unpainted check still(s), painted frames at 12 fps in parallel chunks, the score, the mux to 1080x1920 / 24 fps / AAC at about -15 LUFS |
| `../painter/painter.js` | New optional **vortex** uniform `uVort` (centre, strength, inward pull): the strokes wheel around a point (a candle's halo; water going down a drain). Strength 0 = the painter exactly as before ; and an optional **sharp area** `uSharp` (a screen rectangle where no strokes are laid and the frame shows through in the painter's palette), used so the placard's words read on the lightning flash |

### The three Shorts
- **Short 1 "Because I am a liar"** (18.9 s, wordless): in the dark an old typewriter types by itself, fast and sure
  (each key drops, the type bar swings up, the carriage steps one letter, the margin bell, the carriage return); the
  painted swirls of the dark press in around it, the typing falters and stops; one hesitant key, then another; a candle
  lights beside it and shows the page in the machine is BLANK; the bell rings once; silence. (`makeTypewriter` now has
  `pose(key, press, carriageX)`; the strikes are in `timeline.json` s01.)
- **Short 10 "The way water goes out of a basin"** (42.6 s, one continuous POV shot): a match lights the candle;
  green catches in the machine's cone, steam runs in the glass pipe, the turbine and gears turn ("tuck" per turn,
  same speed curve in picture and sound); the huge sound, white-out; the light drains like water out of a basin (the
  grade's drain + the painter's vortex), the sound sinks and gurgles away; black with eigengrau; eyes open on moonlight
  at the window, curtains flying, a small white cat on the sill gathers and goes out over it (motion-blurred leap
  profile); the camera turns to the door-sized mirror: a red sparkle, then for under a second a face behind the glass
  (only the eyes catch light, reading a page held up to the glass); a stopwatch beeps twice; cut to black.
  Room layout: the POV stands at the front right so the window (right wall) is seen from the side and the cat's leap
  reads as a profile; the mirror leans on the left wall.
- **Short 8 "Check all your pockets before you panic"** (25.5 s): a slow walk along a wet plank catwalk outside an old
  hotel's second floor, sideways monsoon rain, ink bottles on the handrail filling with rain (rings in each), one hotel
  window lit warm (somebody lives here); the catwalk runs into a tree to a little shack with a door and a nailed placard;
  in the dark it can't be read; the lightning blinks twice (thunder right after each) and the painted handwriting reads;
  the storm falls away to near-silence on the last line.

### Realism rules learned (apply to every new scene)
- Build from profiles: lathe for anything turned or blown, extrude + bevel for anything cut, tubes swept along curves.
  Boxes only for things that ARE slabs (walls, planks).
- Living things: a drawn silhouette (bezier profile) at real size, small in frame, backlit, seen from the side, never
  close; a leap is a second drawn pose with motion-blur ghosts. A face: only eyes catching light, soft-edged, under a
  second, behind something (glass, a page).
- Words that must be read in the picture (a placard, a page) do not survive the strokes: keep them in a `uSharp` area for the moment they must read.
- Always render the unpainted frame first and look for silliness; the painter hides nothing about a bad shape.
- Bright mid-tones turn into fields of chrome-yellow strokes when painted: keep a beat's light low if its shapes must read.
- GLSL `smoothstep(a, a, x)` is undefined (it drew a bar across the candle); float rounding can make `pow(negative)` NaN
  (it broke the curtains); a camera's `matrixWorldInverse` is stale until `updateMatrixWorld()` (projecting a point for
  the drain centre went wrong).

### Still OPEN (ask the owner)
0. Paused by the owner after Short 1 (2026-12-09): Shorts 10 and 8 without captions. Plan: Short 10 shows the stopwatch at
   the foot of the mirror (its LCD lights on the beeps; camera tilts down to it from about 39.4 s); Short 8 keeps the
   placard's words as a fading afterimage after the lightning. Their pages no longer show captions (the cues were
   removed from timeline.json) and their scores lost the per-line key sounds, but the new pictures are not built yet.
1. Voice or wordless (the owner chose wordless for now). Language if a voice comes.
2. Is the painted look locked (palette, stroke size, swirl), or more realism under it / fewer strokes?
3. Short 10: is the face in the mirror right (how much to show), and what the stopwatch should look like if seen.
4. Short 8: does the placard's handwriting style suit the book (font: Permanent Marker, cream paint on wood)?
5. Is the Short 1 picture (a typewriter that types a blank page) the right image for the line?

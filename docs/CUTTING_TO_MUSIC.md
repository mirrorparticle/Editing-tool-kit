# Cutting pictures to the music: the owner's rhythm (owner's rule, 2026-12-07)

> "Learn that you visually have to cut things to the music like I have. There is a pattern, a rhythm I have in my
> cuts to the music: sometimes you cut to the beat, sometimes you don't. You choose the beat to cut."

Measured on the owner's own edit (003 Seven Samurai, "Samurai 1st reel Copy 01", 573 picture cuts over
High Noon by The Grey Room, ~67 BPM = 0.89 s a beat). Script: `projects/003-seven-samurai/tools/cut_rhythm.py`.

## What the owner does
1. **The cuts do NOT lock to a beat grid.** Only ~10 % of all cuts land within 1.5 frames of a beat: the same as
   chance. A metronome edit (every cut on the beat) is NOT the style.
2. **A picture pulse of its own.** Screenshot flipbooks run on a FRAME COUNT, not on the beat:
   - **8 frames** a picture (0.27 s, ~3.75 pictures/s) is the base pulse (360 of 573 shots);
   - **4 frames** (0.13 s) when the action is fast (a burst of a running / striking moment);
   - 5-7 and 10-11 frames as variations, so the pulse breathes.
   The pulse slides against the slow beat (about 3.3 pictures per beat): a push-pull, not a march.
3. **Long holds are the breaths.** Between bursts a key picture holds 2-8+ beats (a face, a quiet image, the 終 card).
4. **Chosen hits.** A few structural cuts are placed ON a beat/accent: a new title or chapter, a new scene,
   the reveal, the line the voice is landing on (in 003: "Directed by Akira Kurosawa" at 0:06.4 on the beat,
   the night-street cut at 0:15.3, the first flipbook beat at 0:42.2). Everything else floats.

## How Claude edits with it
- Build flipbooks on the frame pulse (8 / 4 frames, vary), not snapped to beats.
- Pick the hits yourself: before cutting a section, list its 3-6 structural moments and put only those on a
  beat or a strong accent (music onset, drum hit, phrase start). Say in the cue sheet which cuts are hits.
- Holds: give the important image room (2-8 beats), usually after a burst.
- Never let two sections share the same hit pattern (same as docs/PATTERN_BREAKS.md: break, then come back).
- The voice still leads: a hit never lands inside the owner's pause as a sound; picture hits are free.
- Measure before you build: run `cut_rhythm.py` (beat grid of the music actually used on the timeline,
  per-10-s on-beat share, shot lengths in frames/beats) on the owner's existing cut of the same video and
  match its pulse.

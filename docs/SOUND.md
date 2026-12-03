# Sound design: the house sound (owner's direction, 2026-12-03)

**Goal:** a rhythm so addictive that people keep *listening*: modern, varied, but SPARING and beautiful.
Everything is **copyright-free because we synthesize it ourselves** (`tools/sound_kit.py`): no packs, no licences.

## Rules
1. **The groove carries, the stop punctuates.** A light beat runs under the voice; on a punchline it STOPS
   (hard cut, tape-stop, needle-rip) and the line lands in silence. Then it comes back with a scratch/drop.
2. **One sound ON the hit word, then silence** (beep, sub boom, thud). Never fill a breathing pause
   (CLAUDE.md "Breathing space").
3. **Sparing:** ~1 designed sound per beat change; a new sonic element every 5-30 s (Twenty Thousand Hertz rule)
   so the ear never drifts. If you can't say what a sound is doing, delete it.
4. **Signature palette:** pluck motif in D "Bhairav" colour (D Eb F# G A Bb C#): quirky, Indian, ours.
   Modern explainer FX: riser -> drop, reverse swell, whoosh/swish, record scratch, needle-rip, tape-stop,
   808 sub boom, clock ticks for tension, brass-ish stabs on numbers, typewriter for typed asides.
5. **The TV open sounds like the TV**: the motif through a tiny speaker (band-pass, mono, crackle), then the
   dive riser opens into the full-range drop when we land.
6. **Levels are set relative to the voice (voice never touched):** music bed ~15 dB under speech and
   side-chain ducked by the voice; loudest SFX ~6 dB under speech. Check by measurement, not by guess.
7. **Deliver stems** (music.wav, sfx.wav) + the cue list, so the owner can rebalance or move hits in Premiere.

## Tools
- `tools/sound_kit.py`  instruments + FX + bus FX (scratch, needle_rip, tape_stop, tv_speaker).
- `projects/<video>/animatic/<part>_score.py`  the arrangement per part (sections, stops, hits) -> stems + preview mix.

# voedit: edit a voiceover through its transcript

A small local app for cutting a voiceover together (owner + Claude). Waveform on top, transcript below, live
playback that skips the cuts, and a command channel so Claude can see where the owner is and move him around.
Cuts are **non-destructive** (`edl.json`); the audio file is never changed until you export.

## Start
```
pip install faster-whisper imageio-ffmpeg numpy        # once
python tools/voedit/voedit.py init  <project_dir> <voiceover audio or video>   # copies audio.wav + transcribes -> words.json
python tools/voedit/voedit.py serve <project_dir>                              # open http://localhost:8765
```
Project folder (keep it OUT of the repo, it holds the owner's media): `audio.wav`, `words.json`, `edl.json`,
`ui_state.json`, `commands.json`.

## The owner, in the browser
- Click a word = jump there. Drag or shift-click = select. **Delete** cuts, **R** restores, **Ctrl+Z / Ctrl+Y**.
- Silences show as dashed chips (`1.7s`). Red dashed = longer than the "Silences over" box. **K** protects a silence
  (green): *Trim all* never touches it. **T** trims one silence to the "→" length.
- **Trim all** shortens every real silence over N s down to M s, skipping protected ones.
- Double-click a word to fix its spelling (audio unchanged). Wheel on the waveform = zoom, shift+wheel = scroll.
- The clock shows source time and edited time / edited length. **Export WAV** renders the result.

## Claude, from the terminal (same folder)
```
voedit.py where   <dir>                 # what the owner has selected / where the playhead is, with the words
voedit.py find    <dir> "phrase"        # word index + times of a phrase
voedit.py goto    <dir> "phrase"|word:N|SECONDS    # the owner's screen jumps there and highlights it
voedit.py read    <dir> [a b]           # transcript with <pauses> and [[cut words]]
voedit.py cut|uncut|keep|unkeep <dir> a b
voedit.py silences <dir> --min 0.8      # real silences (energy based), protected ones marked
voedit.py trim    <dir> --over 1.0 --to 0.45
voedit.py marks   <dir> file.json       # SUGGEST cuts [{a,b,kind:"repeat"|"silence",note}]: shown orange/blue on the waveform
                                        # and in a list (Go / Accept / dismiss, Accept all). Nothing is cut until he accepts.
voedit.py update  <dir> [out.wav]       # "update the timeline" (only when the owner asks): saves the round as a version,
                                        # exports the edited audio + map.json, writes CHANGES.txt (what was cut / restored, with the words)
voedit.py history <dir>                 # saved versions (auto-saved before bulk actions and every 10 min; max 30, oldest auto ones drop first)
voedit.py snapshot <dir> [label] | restore <dir> ID | restore-kind <dir> silences|repeat|all
voedit.py forget  <dir> --yes           # delete the versions: ask the owner ONCE, when the final voiceover is locked
voedit.py export  <dir> out.wav         # + out.map.json (source time -> edited time, for syncing pictures)
```
The browser picks up Claude's edits within a second ("Updated from Claude"); Claude sees the owner's selection
through `where`. Both write the same `edl.json` (revision-checked, so nothing is silently overwritten).

## The interface
Warm-dark theme; top bar = transport, edit tools (Cut / Restore / Keep / Move / Note), silence trimming, Follow, **More** menu (versions, restore, panels) and **Export**. The right-hand side panel holds four **collapsible cards** (Suggestions with All/Repeats/Silences filter, Moved parts, Notes, Saved versions); click a card header to fold it, badges show counts, and folded/hidden state plus the shortcut strip are remembered in the browser. Click any suggestion / note / move row to jump to it. When extending the UI keep every element id (voedit.py and the code address them) and add new tools as cards.

## Updating the timeline
When the owner says *update the timeline* (or presses **⟳ Update timeline**): `voedit.py update <dir>`. It saves a version, exports `<dir>/updated/voiceover_edited.wav` + exact `.map.json`, and writes the edited `transcript_timed.txt` / `transcript.txt` / `transcript.srt` (words in the NEW order and timing), `silences.txt` (every pause >= 0.35 s in the edited voiceover), `CHANGES.txt` (cuts/restores/moves since the last update, open notes at their new times) and `summary.json` (shown in the *Updated timeline* card, which warns when edits are newer than the update). Words clipped by a join are listed to check by ear. Export snapping is clamped to the gap an edge sits in, so a cut never nibbles into a neighbouring word; an edge the owner deliberately put inside a word stays exactly there.

## Moving parts of the voiceover
Select words, press **M** (or ⇄ Move), then click the word it should go BEFORE (Shift+click = AFTER, or the Start / End buttons).
**Alt+←/→** nudges a selected (or already moved) part one word earlier / later. The transcript is re-ordered to match (moved
words are purple, a purple marker shows the destination; cut words stay struck-through after the words they followed; a selection never crosses a join between moved pieces); playback, the "edit" clock, notes times and the export all follow the new
order. **Moves** lists them with Undo move; Ctrl+Z works too. Stored as `edl.moves` = `[{id,a,b,to}]` (chunk a-b plays right before
source time `to`), applied in order after the cuts; cut edges inside a moved chunk still apply. Export snaps chunk edges to quiet
valleys and fades every join (8 ms); `out.map.json` lists the new source->edit segments and the moves.
CLI: `voedit.py move <dir> selection|A-B|"phrase" start|end|SEC|word:N|"phrase" [--after]`, `moves <dir>`, `unmove <dir> ID|0`.
(`selection` = what the owner has selected right now.) Moves are saved in versions and listed in `update`'s CHANGES.txt.
## Notes for the video edit ("at this point, do X")
The owner pins notes to points of the voiceover (press **N** in the editor, or the 📝 button; the box takes typing or
dictation) and Claude can pin them from chat: `voedit.py note <dir> "phrase"|playhead|SEC "what to do"`. Notes are stored
in `notes.json`, tied to the words (they survive re-cutting) and shown on the waveform (gold flags), in the transcript (📝)
and in the Notes list, with the time in the **edited** voiceover (it follows the cuts, and `update` re-prints it).
**Claude's job during the video edit:** run `voedit.py notes <dir>` FIRST, remind the owner of every open note when the
edit reaches it (say the edited time and the words), do the ones he instructs (he directs, Claude implements in the
shot list / sequence), then `note-done <dir> ID --how "what was done"`. Never drop a note silently; `note-reopen` if a
change is undone. Notes stay with the project folder (never in the repo).

## History and restore
Every cut remembers its kind (`silence`, `trim`, `repeat`, `user`), so **Restore silences** (button / `restore-kind silences`)
puts back exactly the silences that were cut and leaves the rest. **Restore all** puts back everything. **History** lists the
saved versions with *Restore this*; restoring always saves the current state first. **Save round** names a version.
Versions are light (cut lists only, the audio is never changed) and are deleted with `forget --yes` once the voiceover is final.
**Never run test commands on the owner's live project folder**: copy the folder (hard-link audio.wav) and test there.

## How the cuts are made carefully
- **Word times are tightened to the real sound.** Whisper stretches words across pauses and sometimes squeezes a
  word to 0 s; `refine_words` fixes both (energy based, originals kept as `o0/o1`).
- **Silence = real quiet, not "a gap between words".** Breaths and room noise are not silence. Gated recordings have
  exact-zero pauses, so the noise floor never drops below 0.0006.
- **Cut points snap to quiet valleys** (+-120 ms search) so a cut never lands inside a syllable, and every join gets
  an 8 ms fade.
- **Protected silences** (green) are skipped by every automatic trim.

## Rules (the owner's rule from CLAUDE.md still stands)
Claude never trims or cuts the owner's voice on its own initiative. Use voedit when the owner asks, cut what the
owner asked for, keep the pauses he marks as protected, and tell him what was cut.

## Ideas to improve
Forced alignment for exact word edges, repeated-take detector (flag a sentence said twice, keep the better take),
waveform-accurate preview with a crossfade, per-take A/B, markers from the beat sheet, drag cut edges on the waveform.





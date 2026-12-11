# Process: voiceover → finished video

1. **Voiceover** — edit in voedit (`python voedit\voedit.py serve <project>`). Notes dictated at timestamps stay in `notes.json`.
2. **Update timeline** — press ⟳ (or `voedit.py update <project>`). Writes `updated\` and, if `project.json` lists `publish` paths, copies the wav (+ `.map.json`) there, so the final VO sits at one fixed path.
3. **Cue sheet** — VO time → sequence time (offset = where the VO starts) with beat, note, visual plan, picture source. Reminders from notes (e.g. "trim silences") are listed as open items.
4. **Pictures** — index the screenshots once (`index_screens.py`: each screenshot → film time + dialogue). Pick by scene: `shot_sheet.py <from_min> <to_min> <name>`.
5. **Premiere handoff** — new sequence with the opening, the VO, and markers for every cue. The director's own clips and edits are never touched: work on a new sequence, the director drops clips into it.
6. **Director's clips** — re-import his sequence; Claude places the pictures around them and renders.
7. **Change the VO?** Edit in voedit → update → re-run step 5 markers (VO timing map in `.map.json` shifts cues).

Never commit media or project folders to the public repo; tools only.

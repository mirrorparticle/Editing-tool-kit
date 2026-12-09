# Storytelling Toolkit

My signature storytelling style, as a toolkit: everything Claude needs to make my videos without re-instructing.
**New video? Start a new chat, attach the asset pack zip, and Claude follows `docs/HOW_WE_MAKE_A_VIDEO.md`.**

Editing system for my storytelling channel: long-form and Shorts. Claude builds editable After
Effects motion graphics, I assemble in Premiere. Everything we learn goes back into this repo.

| Folder | What's in it |
|---|---|
| `CLAUDE.md` | Rules Claude follows in every session (read first) |
| `docs/HOW_WE_MAKE_A_VIDEO.md` | The whole pipeline, voiceover → upload, with the command for each step |
| `LEARNINGS.md` | Current rules learned so far, short and by topic (full dated history: `docs/LEARNINGS_LOG.md`) |
| `docs/STYLE_GUIDE.md` | The visual language: palette, type, motion, layout, sound |
| `docs/WORKFLOW.md` | Script → voiceover → beats → graphics kit → Premiere (Shorts + long-form part by part) |
| `docs/STORYTELLING.md` | Hooks, structure, retention rules, script checklist |
| `docs/ANALYTICS.md` | How we analyse every upload + peers, and turn it into rules |
| `docs/FOOTAGE.md` | Real footage: screen recordings, archive, stock, clips (and rights) |
| `docs/TROUBLESHOOTING.md` | AE / Premiere / Filmit gotchas we hit, with fixes |
| `ae/` | `Build Template Library.jsx` (15 templates) + `lib/kit.jsxinc` + `TEMPLATES.md` |
| `tools/` | transcribe, cut on silence, captions, page recorder, AE script checker |
| `projects/` | One folder per video: scripts, builders, cue sheets, notes |
| `analytics/` | Per-video performance + retention write-ups |
| `references/` | Reference videos/channels studied and what we took from them |

## Quick start: a new video
1. Script (`docs/STORYTELLING.md` checklist) → record voiceover → send it to Claude.
2. Claude: transcribe → beat sheet → cue sheet → builder script from the template library.
3. Me: run the builder in AE (*File → Scripts → Run Script File*), import comps into Premiere via
   *File → Adobe Dynamic Link → Import After Effects Composition*, edit.
4. After upload: ask Claude for the analytics pass.

## Template library
In AE: *File → Scripts → Run Script File → `ae/Build Template Library.jsx`* → choose 9:16 or 16:9.
Edit colours/fonts once in **`00 STYLE (edit me)`**; every template follows.

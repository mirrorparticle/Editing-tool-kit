# Troubleshooting: things that broke, and the fix

## After Effects scripting (ExtendScript)
| Symptom | Cause | Fix |
|---|---|---|
| `setValueAtTime … Value 22946182 out of range -1000000 to 1000000` | Slider Control is clamped to ±1e6 | Slider = 0–100 % progress; the real number lives in an `EDIT:` guide text layer or in the expression (`KIT.editField`) |
| `Unable to set "fontSize". Value 1300 out of range 0.1 to 1296` | AE max font size 1296 | `KIT.txt` caps at 1200 and scales the layer |
| A group under a null doesn't fade | A null's opacity doesn't reach its children | Animate children, or scale the null to 0 (`KIT.pop` / `KIT.hideUntil`) |
| Expression error `Unexpected token else` | JavaScript expression engine needs real JS | Use `cond ? a : b` (never `if (c) a else b`) |
| 3D text looks tilted/skewed near the frame edge | Left-anchored 3D text + camera perspective | Keep text 2D unless it's centred in a 3D comp |
| A Gaussian Blur glow shows a hard edge | Blur value didn't apply (try/catch hid the error) | Check the effect after building; we removed the glow from BG |
| A glyph renders in a serif fallback | Font missing that glyph or font not applied | Stick to Impact / Arial Black; verify in a frame export |
| A child layer ends up offset/bigger than placed | It was parented while the parent was mid-animation (AE keeps world position at `comp.time`) | Parent at rest: `KIT.parentAtRest(comp, child, parent, t)` |
| Long URL overflows the address bar | the browser-window URL is plain text | keep URLs ≤ ~45 chars (`site › page`) or lower its font size |
| Script stops halfway | First error aborts the run | Re-run after the fix; AE asks to save the half-built project → **Don't Save** |

Always run `node tools/ae_check.js <script>` before sending a script.

## Premiere / Dynamic Link
| Symptom | Fix |
|---|---|
| `.aep` imported via Filmit `pr_importFiles` brings nothing | Owner imports comps: *File → Adobe Dynamic Link → Import After Effects Composition* |
| Export `Error compiling movie … H.264 … Error code 3` | 1) Export → Encoding: **Software**; 2) save the AE project; 3) *Render and Replace* the AE clips (CineForm/ProRes 4444); 4) Renderer: Software Only |
| Captions in a serif font | Filmit captions default to **Poppins**: install Poppins or change the font in Essential Graphics |

## Filmit
- Free plan: 50 actions/day. `filmit_job` checks are free. Organizer tools are Pro-only.
- `pr_applyEditPlan` runs many `pr_*` steps in one action: use it for whole assemblies.
- Filmit can't run ExtendScript or save an AE project: ship a builder `.jsx` for the owner to run.

## Page captures (tools/doc_capture.js)
| Symptom | Fix |
|---|---|
| Highlight lands one row off | lazy images load after measuring → tool now eager-loads images and re-syncs boxes every frame |
| Passage "not found" / table gone | sticky containers removed by the declutter → only small overlays are removed now |
| Wikipedia "Error 429 / automated" | too many captures in a row → wait, capture each page once |
| Search engine returns 403 | they block headless browsers → type the URL in AE's browser window instead |
| Page only fills half the window | narrow layouts → use the builder's content `scale` (e.g. 1.55, anchored top-left, masked) |

## Audio
- Never cut on Whisper word timings (they drift up to 1 s after pauses → clipped words).
  Use `tools/cut_on_silence.py` (ffmpeg silencedetect −38 dB) with 0.3 s margins.
- faster-whisper + PyAV version clash (`metadata_errors`) → load audio with numpy (`tools/transcribe.py` does).

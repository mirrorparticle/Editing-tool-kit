# Learnings log (newest first)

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

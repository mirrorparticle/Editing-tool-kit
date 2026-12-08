# tools/watch: let Claude WATCH a video (frames + transcript on one timeline)

Vendored from **Ootto-AI/ootto-watch** (MIT, © 2026 Ootto-AI, commit 07f95ff; see LICENSE, SKILL.md).

    python3 tools/watch/watch.py "<url>" --out $S/watch/<name> [--max-frames 80] [--every 2] [--no-whisper]
    python3 tools/watch/watch.py "<url1>" "<url2>" ... --out $S/watch/batch     # batch -> batch.json

Needs `yt-dlp` + ffmpeg (`pip install yt-dlp`; faster-whisper only for videos without captions).
Writes frames/fNNN.jpg, transcript.txt, index.json (frame -> t seconds). Then: read the frames as images next to
the transcript and write the breakdown: HOOK (first 3 s) · FORMAT · STRUCTURE (beat by beat with t) · PACING
(beat length, cut rhythm) · VISUAL LAYOUT. Big media stays in the scratchpad, never in git.

## How WE use it (Storytelling Toolkit)
1. **Reference videos** (before pitching a new video, docs/HOW_WE_MAKE_A_VIDEO.md step 2): batch 3–10 outliers in
   the topic/style → shared hook shapes, beat lengths, recurring visual moves → a new template if they use a
   graphic type we don't have (CLAUDE.md "Keep learning"), lessons into LEARNINGS.md.
2. **Our own upload** (after upload, docs/ANALYTICS.md): watch the PUBLISHED version (catches trims the owner made
   in YouTube Studio), then put each drop of the Studio retention graph next to the frame + line at that time.
   Use `--every 1` for the first 90 s (where retention is decided).
3. Shorts/Reels research: batch the top Reels/Shorts of a niche; compare their first second.
**Local files work too** (our patch): `watch.py path/to/video.mp4` (a matching `.srt` next to it is used as the transcript).
Notes: YouTube BLOCKS downloads from our cloud box ("Sign in to confirm you're not a bot", tested 2026-12-08), so for
YouTube: the owner downloads the video (YouTube Studio → Content → ⋮ → Download) and attaches it, or we use our local render.
Other sites (Vimeo, X, …) may work by URL. If so, ask the owner for the file or use the
local render; Instagram often needs a login (don't ask for passwords: use the owner's own file instead).

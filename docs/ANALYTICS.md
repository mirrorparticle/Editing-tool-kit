# Analytics: after every upload

Goal: find **where viewers leave and why**, compare with peers, and turn it into rules.

## Inputs
- Our video: views, impressions CTR, average view duration / % viewed, **audience retention curve**,
  traffic sources, subscribers gained, top comments.
  - Through vidIQ (connect the channel once: `vidiq_authorize_with_youtube`; the owner has several
    channels, so ask which one): `vidiq_video_stats`, `vidiq_channel_analytics(_extended)`,
    `vidiq_channel_performance_trends`, `vidiq_comment_insights`, `vidiq_youtube_ab_test_list`.
  - If per-second retention isn't available through the tools: owner exports it from
    YouTube Studio → Analytics → Advanced mode → Audience retention → export CSV → `analytics/<id>/`.
- Peers: `vidiq_outliers` (same topic, and other storytelling genres: history, true crime, science),
  `vidiq_video_transcript` for their structure, `vidiq_get_videos_by_ids` for stats.

## Write-up `analytics/<video-id>.md`
1. Numbers table (48 h, 7 d, 28 d).
2. Retention: overlay the curve on our **beat sheet** (we know what was on screen every second).
   Mark every drop > 3% within 5 s and every spike. Name the beat that caused it.
3. Hook: % still watching at 0:30 (long) / 0:03 and 0:15 (Shorts) vs peers.
4. CTR vs thumbnail/title; compare to the 3 best peer outliers that week.
5. Comments: what confused people, what they argued about (= next video ideas).
6. **Rules**: 1–3 concrete changes → `LEARNINGS.md` and the relevant doc.

## Peer study (every ~2 weeks)
- 5 outliers in our niche + 5 in other storytelling genres. For each: hook line, structure,
  cut rate, graphic types (→ new templates), length, title pattern. Save in `references/`.

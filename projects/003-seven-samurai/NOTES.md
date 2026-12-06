# 003 · Seven Samurai (personal film essay)

A personal, eclectic video about Kurosawa's *Seven Samurai* (1954): what the owner felt, why they took hundreds of
screenshots ("I just couldn't let a frame go"), the characters (Kikuchiyo above all), with detours to other films.
The owner IS on camera here (the 2026-09-14 talk), unlike 001/002.

## Material on the owner's PC (not in git)
| What | Where |
|---|---|
| Premiere project | `F:\Projects\New beginning\The Story teller\First Project.prproj`, sequence **Samurai 1st reel Copy 01** |
| Screenshots (1,256 VLC PNGs) | `C:\Users\user\Pictures\Seven Samurai Screenshots\` (463 used; hard links at the old `Pictures\` path keep the timeline online) |
| Music | `C:\Users\user\Downloads\High Noon - The Grey Room _ Density & Time.mp3` (YouTube Audio Library), A4, source 42.967-71.567 looped |
| Voice | `...\The Story teller\Story 1\script.wav`, `script seven samurai intro.wav`; talk on camera `C:\Users\user\Videos\2026-09-14 19-12-35.mp4` |
| RGV clip | `C:\Users\user\Downloads\Did a bound script lead to RGVs downfall_ @Gamechangersofindia.mp4` (src 19.467-25) |
| TV open | `F:\Projects\New beginning\The Story teller\Satire\TV screen_1.mp4` |
| Film | `C:\Users\user\Downloads\Seven.Samurai.1954...\` (.mp4 + English .srt) |
| Work folder | `G:\Claude Projects\Seven Samurai\` (pitch, previews, contact sheets) |

## Directions so far (2026-12-07)
- 0:00-0:40 stays exactly as the owner cut it, except: the TV open, the RGV clean-up, captions.
- RGV first (0:00-0:05.5), cleaned: logo, burned title and subtitles cropped out, 16:9 with blurred wings, credit.
- TV open = option A: on "Well, I don't have a script either" the TV switches on with the owner's title cuts on the
  glass (cast list -> 監督 黒澤 明), push, dive in the pause 8.6-10.27, land on the owner's night-street cut at 0:10.27.
- Captions for ALL voice, RGV included (captions_opening_v1.srt for 0:00-1:11).
- Sound: studio quality for the owner's and RGV's voice WITHOUT changing the voice; music + voice done together at
  the end.
- From ~1:14 the film talk is re-recorded; the owner will say which lines of the 2026-09-14 talk to keep.
- The owner's screenshot flipbooks (0:40-8:36) end on the film's 終 card; 10:27-22:58 holds spare pictures.

- WORKFLOW (owner, 2026-12-07): we may not finish in Premiere. Claude renders the video itself
  (`tools/tv_open_preview.py`, now 0:00-0:37.77, through the end of the rainy-night footage); the owner makes
  SAMPLES in Premiere and asks Claude to improve on them.
- RGV's line (owner-corrected): "From the day I started working with bound scripts, they're failing. All of them."
  (then he laughs). Whisper misheard it; always let the owner check quoted clips.

## Files here
- `opening_pitch.md`: beats + options (A chosen).
- `captions_opening_v1.srt`: captions 0:00-1:11.
- `tools/`: `tv_open_preview.py` (animatic: RGV clean-up, TV switch-on, glass, dive, captions), `opening_mix.py`
  (rebuilds the sequence's audible mix), `captions_opening.py` (word times through clip in/outs),
  `cut_rhythm.py` + `cut_rhythm.json` (the owner's cut rhythm), `transcribe.py`, `make_sheets.ps1` (contact sheets).

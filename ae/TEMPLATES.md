# Template library (v1.1: 17 templates)

Build: AE → *File → Scripts → Run Script File → `ae/Build Template Library.jsx`* → 9:16 or 16:9.
All templates: style-linked colours/fonts, `CONTROLS` null for values, `EDIT:` guide layers for long
values, auto fade-out at comp end (change comp duration freely), `BG (turn off to show footage)`.
To use one in a video: duplicate the comp (Ctrl+D), rename, edit text/controls, set duration.

| # | Template | Edit | Use for |
|---|---|---|---|
| 01 | Title Slam | Kicker, Headline text | chapter cards, hooks, key claims |
| 02 | Big Number | `EDIT: target/prefix/suffix`, `Indian format`, `Progress %` keys | any large number counting up (crore/lakh formatting) |
| 03 | Compare Bars | `Value A/B`, `Max`, labels | votes vs seats, before vs after |
| 04 | Ranked Bars | `Value 1–5`, letters | election results, rankings, race |
| 05 | Unit Grid | `Total`, `Highlight`, `Columns` | 543 seats, "1 in N", parts of a whole |
| 06 | Percent Ring | `Percent` | single share, "over 50%" |
| 07 | Stamp | text | verdicts: ELECT NOBODY, FAKE, BANNED |
| 08 | Quote Card | photo layer, quote, attribution | historical quotes, statements |
| 09 | Lower Third | name, role | introducing people/sources |
| 10 | Versus | titles, values | two systems / sides |
| 11 | Document Highlight | replace the screenshot layer; highlighter position | evidence: reports, results, laws (pairs with `tools/doc_capture.js`) |
| 12 | Timeline | years, notes | history sequences |
| 13 | Location Pin | replace the map; place name | where it happened |
| 14 | 3D Word | `WORD FRONT` text | the one-word punch ("ZERO") |
| 15 | End Card Question | question, CTA | ending / comment prompt |
| 16 | Browser Window | replace the CAPTURE layer, edit URL | research evidence: real page/PDF capture in a window, URL types in |
| 17 | Hand Circle | move/scale the loop, note text | circle a line/number on footage; handwritten aside |

Kit functions behind 16–17: `KIT.browserWindow(comp, name, footageOrNull, {url,x,y,cw,ch,inOffset,scale,t0})`,
`KIT.handCircle(comp, name, cx, cy, w, h, t, role, seed)`. Per-video builders call them with the capture JSON.

## Backlog (seen in references, not built yet)
- Hemicycle parliament chart (seat arc) · animated India map choropleth · line chart with moving
  head-dot · news-headline stack (tilted clippings) · tweet/post card · split-screen "said vs did" ·
  kinetic quote with word highlights · progress "chapter" bar.

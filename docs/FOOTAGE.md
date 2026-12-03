# Real footage: the human touch without being on camera

| Source | How | Rights |
|---|---|---|
| **Screen recordings of real pages** (results tables, reports, PDFs, articles, Wikipedia) | `node tools/doc_capture.js --url <URL> --find "<exact text>" --format 9x16` → MP4 that scrolls to the passage and sweeps a highlighter. Drop into V1 or the AE *11 Document Highlight* template. | Citing public pages on screen is normal practice; show the source. |
| **PDF documents** (reports, gazettes, debates) | `node tools/doc_capture.js --pdf file.pdf --page N --find "exact words" --pdf-scale 2.3` → real page rendered with poppler, zoomed to the line, cursor + highlighter | Cite the publisher in the URL bar |
| **Public-domain archive** (Wikimedia Commons, Internet Archive, government archives marked PD) | Search, check the licence field, note it in `footage.md`. | Use only items marked public domain / CC; credit. |
| **Licensed stock b-roll** (crowds, booths, Parliament exteriors, maps) | Filmit `stock_search` → `stock_insert` straight into the project. | Licensed by the provider. |
| **News / YouTube clips** | Claude finds them (vidIQ search + transcripts) and lists **links + exact timestamps**. The owner decides and downloads. | Copyrighted. Fair use for commentary is the owner's call: keep clips short, transformative, credited. Claude does not download other channels' footage into the edit. |
| **Photos of public figures** | Prefer public-domain/CC (e.g. Wikimedia). | Check the licence; credit. |

### doc_capture.js notes
- `--find "a||b"` = several highlights in order; `--within "table.wikitable"` limits the search;
  `--scope row|cell|block|text` decides what gets highlighted.
- Output: `clip.mp4` + `clip.json` (highlight boxes in output px + the time each finished) → feed
  the AE research builder so circles land exactly on the highlight.
- Search engines (Google, DuckDuckGo) block automated browsers: don't fake a search. The address
  bar typing in AE gives the same "looking it up" feel honestly.
- Wikipedia rate-limits bursts (HTTP 429): capture each page once, identify the tool in the UA, wait between runs.

### Finding open-licence images when Wikimedia rate-limits us
- **Openverse API** (`https://api.openverse.org/v1/images/?q=...&license=pdm,cc0`) aggregates Flickr
  Commons (Biodiversity Heritage Library engravings!), museums (Cleveland, Smithsonian), rawpixel PD.
- Cut-outs: `rembg` (isnet-general-use) on the real image, then a paper sticker rim; the image itself
  stays a real archive item (no AI-generated content).

Every project keeps `projects/<id>/footage.md`: what we used, where from, licence.

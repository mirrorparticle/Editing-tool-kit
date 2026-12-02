# Real footage: the human touch without being on camera

| Source | How | Rights |
|---|---|---|
| **Screen recordings of real pages** (results tables, reports, PDFs, articles, Wikipedia) | `node tools/doc_capture.js --url <URL> --find "<exact text>" --format 9x16` → MP4 that scrolls to the passage and sweeps a highlighter. Drop into V1 or the AE *11 Document Highlight* template. | Citing public pages on screen is normal practice; show the source. |
| **Public-domain archive** (Wikimedia Commons, Internet Archive, government archives marked PD) | Search, check the licence field, note it in `footage.md`. | Use only items marked public domain / CC; credit. |
| **Licensed stock b-roll** (crowds, booths, Parliament exteriors, maps) | Filmit `stock_search` → `stock_insert` straight into the project. | Licensed by the provider. |
| **News / YouTube clips** | Claude finds them (vidIQ search + transcripts) and lists **links + exact timestamps**. The owner decides and downloads. | Copyrighted. Fair use for commentary is the owner's call: keep clips short, transformative, credited. Claude does not download other channels' footage into the edit. |
| **Photos of public figures** | Prefer public-domain/CC (e.g. Wikimedia). | Check the licence; credit. |

Every project keeps `projects/<id>/footage.md`: what we used, where from, licence.

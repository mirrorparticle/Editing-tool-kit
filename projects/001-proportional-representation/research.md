# 001 research layer (cue sheet)

| Clip | Source (real) | Shows | Timeline (Short, s) | In-offset |
|---|---|---|---|---|
| R1 | en.wikipedia.org/wiki/Bahujan_Samaj_Party, Lok Sabha results table | 2014 row: 0 / 543 seats, 4.19% votes, highlighted + circled | 3.90 – 6.75 | 0.87 |
| R2 | en.wikipedia.org/wiki/2014_Indian_general_election, infobox | 31% highlighted → 282 seats highlighted, both circled | 10.20 – 15.00 | 0.33 (content ×1.55) |
| R3 | ADR "Lok Sabha 2014 Vote Share and Representativeness Report" (PDF p.3) | "331 (61%) winners have won with less than 50%…" | 40.40 – 44.35 | 0.67 |
| R6 | constitutionofindia.net/debates/25-nov-1949 | Ambedkar: "one man one vote and one vote one value" | 59.80 – 62.30 | 0.73 |

Re-capture commands (run from repo root):
```
node tools/doc_capture.js --url "https://en.wikipedia.org/wiki/Bahujan_Samaj_Party" --find "16th" --within "table.wikitable" --scope row --size 960x1000 --zoom 1.6 --hold 1.2 --out R1_bsp_2014_row.mp4
node tools/doc_capture.js --url "https://en.wikipedia.org/wiki/2014_Indian_general_election" --find "31%||282" --within ".infobox" --size 960x1000 --zoom 1.6 --hold 1 --out R2_2014_31pct_282.mp4
node tools/doc_capture.js --pdf adr2014.pdf --page 3 --pdf-scale 2.3 --find "331 (61%) winners have won with less than 50%" --size 960x1000 --zoom 1.3 --hold 1.5 --out R3_adr_331.mp4
node tools/doc_capture.js --url "https://www.constitutionofindia.net/debates/25-nov-1949/" --find "one man one vote and one vote one value" --size 960x1000 --zoom 1.5 --hold 1 --out R6_ambedkar_25nov1949.mp4
```
(ADR PDF: https://adrindia.org/sites/default/files/Lok_Sabha_2014_Vote_Share_and_Representativeness_Report.pdf)

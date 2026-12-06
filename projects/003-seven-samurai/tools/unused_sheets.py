"""Contact sheets of the screenshots NOT on the owner's timeline, in film order (snapshot clock).
Writes unused.json (index -> filename) + sheets_unused/unused_NN.jpg (labelled with the index)."""
import csv, json, os, re
import numpy as np, cv2

PICS = r"C:\Users\user\Pictures\Seven Samurai Screenshots"
COLS, ROWS, TW, TH = 10, 9, 192, 108


def key(n):
    m = re.search(r"vlcsnap-(\d{4})-(\d\d)-(\d\d)-(\d\d)h(\d\d)m(\d\d)s(\d{3})", n)
    return tuple(map(int, m.groups())) if m else (9999,)


used = {r["name"] for r in csv.DictReader(open("timeline_video_v2.csv", encoding="utf-8-sig"))}
allp = sorted([f for f in os.listdir(PICS) if f.lower().endswith(".png")], key=key)
unused = [f for f in allp if f not in used]
json.dump(unused, open("unused.json", "w"), indent=0)
print(len(allp), "all,", len(unused), "unused")
os.makedirs("sheets_unused", exist_ok=True)
per = COLS * ROWS
for p in range(0, len(unused), per):
    sheet = np.zeros((ROWS * TH, COLS * TW, 3), np.uint8)
    for k, f in enumerate(unused[p:p + per]):
        im = cv2.imread(os.path.join(PICS, f))
        if im is None: continue
        y, x = (k // COLS) * TH, (k % COLS) * TW
        sheet[y:y + TH - 2, x:x + TW - 2] = cv2.resize(im, (TW - 2, TH - 2), interpolation=cv2.INTER_AREA)
        cv2.putText(sheet, str(p + k), (x + 3, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(sheet, str(p + k), (x + 3, y + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
    cv2.imwrite(f"sheets_unused/unused_{p // per:02d}.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 82])

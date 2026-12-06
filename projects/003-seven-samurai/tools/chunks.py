"""The owner's screenshot CHUNKS: what is visible (top-most track) on "Samurai 1st reel Copy 01" from 40.167 s,
split into chunks = runs of pictures from one scene (VLC snapshot clock within GAP s of the previous picture).
Each chunk keeps the owner's own holds (frame counts). Writes chunks.json + chunk sheets (sheets_chunks/).
Usage: python chunks.py
"""
import csv, json, re, os
import numpy as np, cv2

PICS = r"C:\Users\user\Pictures\Seven Samurai Screenshots"
GAP = 12.0     # seconds of film-watching time between snapshots that still count as one scene
T0, T1 = 40.167, 1760.0
FPS = 30


def snap_time(name):
    m = re.search(r"vlcsnap-(\d{4})-(\d\d)-(\d\d)-(\d\d)h(\d\d)m(\d\d)s(\d{3})", name)
    if not m:
        return None
    y, mo, d, h, mi, s, ms = map(int, m.groups())
    return ((d * 24 + h) * 60 + mi) * 60 + s + ms / 1000 + mo * 1e7


def main():
    rows = [r for r in csv.DictReader(open("timeline_video_v2.csv", encoding="utf-8-sig"))
            if r["name"].endswith(".png")]
    for r in rows:
        r["s"], r["e"], r["tr"] = float(r["start"]), float(r["end"]), int(r["track"][1:])
    # visible picture per frame (top-most track wins)
    n = int((T1 - T0) * FPS)
    vis = [None] * n
    for r in sorted(rows, key=lambda r: r["tr"]):
        a, b = int(round((r["s"] - T0) * FPS)), int(round((r["e"] - T0) * FPS))
        for i in range(max(0, a), min(n, b)):
            vis[i] = r["name"]
    # shots = runs of the same visible picture (None = gap: nothing / video only)
    shots, i = [], 0
    while i < n:
        j = i
        while j < n and vis[j] == vis[i]:
            j += 1
        shots.append({"pic": vis[i], "t0": round(T0 + i / FPS, 3), "frames": j - i})
        i = j
    # chunks
    chunks, cur = [], None
    for s in shots:
        if s["pic"] is None:
            if cur: chunks.append(cur); cur = None
            continue
        st = snap_time(s["pic"])
        if cur and st is not None and cur["last_snap"] is not None and abs(st - cur["last_snap"]) <= GAP:
            cur["shots"].append(s); cur["last_snap"] = st
        else:
            if cur: chunks.append(cur)
            cur = {"shots": [s], "last_snap": st}
    if cur: chunks.append(cur)
    out = []
    for k, c in enumerate(chunks):
        fr = [s["frames"] for s in c["shots"]]
        out.append({"id": k, "t0": c["shots"][0]["t0"], "dur": round(sum(fr) / FPS, 3), "n": len(fr),
                    "holds": fr, "pics": [s["pic"] for s in c["shots"]],
                    "uniq": len(set(s["pic"] for s in c["shots"]))})
    json.dump(out, open("chunks.json", "w"), indent=0)
    print(len(shots), "shots,", len(out), "chunks")
    # sheets: one row per chunk = 6 evenly spaced pictures + label
    os.makedirs("sheets_chunks", exist_ok=True)
    TW, TH, per = 200, 150, 12
    for p in range(0, len(out), per):
        sheet = np.zeros((per * (TH + 4), 6 * TW + 260, 3), np.uint8)
        for r, c in enumerate(out[p:p + per]):
            y = r * (TH + 4)
            lab = f"#{c['id']} {int(c['t0']//60)}:{c['t0']%60:04.1f} {c['dur']:.1f}s n{c['n']}"
            cv2.putText(sheet, lab, (6, y + 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 1, cv2.LINE_AA)
            hs = "holds " + ",".join(str(h) for h in c["holds"][:10])
            cv2.putText(sheet, hs[:30], (6, y + 70), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (200, 200, 200), 1, cv2.LINE_AA)
            idx = np.linspace(0, len(c["pics"]) - 1, min(6, len(c["pics"]))).astype(int)
            for q, ii in enumerate(idx):
                im = cv2.imread(os.path.join(PICS, c["pics"][ii]))
                if im is None: continue
                sheet[y:y + TH, 260 + q * TW:260 + q * TW + TW - 2] = cv2.resize(im, (TW - 2, TH))
        cv2.imwrite(f"sheets_chunks/chunks_{p // per:02d}.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 80])


if __name__ == "__main__":
    main()

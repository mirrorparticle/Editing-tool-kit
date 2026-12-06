"""How do the owner's cuts sit on the music? (Seven Samurai, sequence "Samurai 1st reel Copy 01")
Beat grid of the music section actually used (High Noon, source 42.967-71.567 s, looped on A4), mapped to the
timeline; every picture cut (clip start on any video track) measured against beats, half-beats and accents.
Usage: python cut_rhythm.py
"""
import csv, subprocess, json
import numpy as np, imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
MUSIC = r"C:\Users\user\Downloads\High Noon - The Grey Room _ Density & Time.mp3"
SR, HOP = 22050, 256
FR = 1 / 30
# A4 clips: (timeline start, source in, source out)
A4 = [(5.533, 42.967, 57.2), (19.767, 57.2, 59.6), (22.167, 59.6, 64.467), (27.033, 64.467, 71.567)]
A4 += [(34.133 + 28.6 * i, 42.967, 71.567) for i in range(23)]


def load():
    raw = subprocess.run([FF, "-v", "error", "-i", MUSIC, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def onset_env(y):
    n = 2048
    win = np.hanning(n)
    frames = np.lib.stride_tricks.sliding_window_view(y, n)[::HOP] * win
    mag = np.log1p(np.abs(np.fft.rfft(frames, axis=1)) * 10)
    flux = np.maximum(0, np.diff(mag, axis=0)).sum(1)
    flux = np.concatenate([[0], flux])
    flux -= np.convolve(flux, np.ones(16) / 16, "same")
    return np.maximum(flux, 0)


def main():
    y = load()
    env = onset_env(y)
    t_env = np.arange(len(env)) * HOP / SR
    sel = (t_env >= 42.967) & (t_env <= 71.567)
    e, te = env[sel], t_env[sel]
    # tempo by autocorrelation (60-180 BPM)
    ac = np.correlate(e - e.mean(), e - e.mean(), "full")[len(e) - 1:]
    lags = np.arange(len(ac)) * HOP / SR
    ok = (lags > 60 / 180) & (lags < 60 / 60)
    period = lags[ok][np.argmax(ac[ok])]
    # beat phase: offset maximising onset energy on the grid
    phases = np.linspace(0, period, 200, endpoint=False)
    score = [np.interp(np.arange(42.967 + p, 71.567, period), te, e).sum() for p in phases]
    phase = phases[int(np.argmax(score))]
    src_beats = np.arange(42.967 + phase, 71.567, period)
    # accents = strongest onsets (top 15 %) in the used section
    thr = np.quantile(e, 0.985)
    peaks = [te[i] for i in range(1, len(e) - 1) if e[i] > thr and e[i] >= e[i - 1] and e[i] >= e[i + 1]]
    # timeline beats / accents
    tl_beats, tl_acc = [], []
    for s, a, b in A4:
        tl_beats += [s + x - a for x in src_beats if a <= x < b]
        tl_acc += [s + x - a for x in peaks if a <= x < b]
    tl_beats, tl_acc = np.array(sorted(tl_beats)), np.array(sorted(tl_acc))
    half = np.sort(np.concatenate([tl_beats, tl_beats + period / 2]))

    cuts = sorted({round(float(r["start"]), 3) for r in csv.DictReader(open("timeline_video.csv", encoding="utf-8-sig"))})
    cuts = np.array([c for c in cuts if 5.533 <= c <= tl_beats.max()])

    def near(c, grid):
        return np.min(np.abs(grid - c))

    rep = {"bpm": round(60 / period, 2), "beat_s": round(period, 4), "n_cuts": int(len(cuts))}
    for name, grid in [("beat", tl_beats), ("half_beat", half), ("accent", tl_acc)]:
        d = np.array([near(c, grid) for c in cuts])
        win = 1.5 * FR
        chance = min(1, 2 * win / (period if name == "beat" else period / 2 if name == "half_beat" else
                                     (tl_beats.max() - tl_beats.min()) / max(1, len(tl_acc))))
        rep[name] = {"within_1.5_frames": round(float((d <= win).mean()), 3), "chance": round(chance, 3)}
    # stretch-level view: per 10 s window, share of cuts on the beat
    win_rows = []
    for w0 in np.arange(0, cuts.max(), 10):
        cc = cuts[(cuts >= w0) & (cuts < w0 + 10)]
        if len(cc):
            onb = np.mean([near(c, tl_beats) <= 1.5 * FR for c in cc])
            gaps = np.diff(cc)
            win_rows.append({"from": float(w0), "cuts": int(len(cc)), "on_beat": round(float(onb), 2),
                             "median_shot_s": round(float(np.median(gaps)) if len(gaps) else 0, 3),
                             "median_shot_beats": round(float(np.median(gaps) / period) if len(gaps) else 0, 2)})
    rep["per_10s"] = win_rows
    # shot lengths in beats (all cuts)
    g = np.diff(cuts) / period
    rep["shot_len_beats_hist"] = {k: int(v) for k, v in zip(
        ["<0.25", "0.25-0.5", "0.5-1", "1-2", "2-4", "4-8", ">8"],
        np.histogram(g, [0, .25, .5, 1, 2, 4, 8, 1e9])[0])}
    json.dump(rep, open("cut_rhythm.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in rep.items() if k != "per_10s"}, indent=1))
    for r in win_rows:
        print(r)


if __name__ == "__main__":
    main()

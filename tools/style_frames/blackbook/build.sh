#!/usr/bin/env bash
# build.sh <short id 01|08|10> <workdir> [jobs=3]  ->  <workdir>/blackbook_sNN.mp4 (1080x1920, 24 fps, AAC, ~-15 LUFS)
# Painted frames at 12 fps (each shown twice at 24 fps, the bible's hand-made re-paint), rendered in parallel chunks.
set -euo pipefail
ID=$1; OUT=$2; J=${3:-3}; HERE=$(cd "$(dirname "$0")" && pwd)
python3 "$HERE/check_captions.py" | tail -1
TOTAL=$(python3 -c "import json;print(json.load(open('$HERE/timeline.json'))['s$ID']['total'])")
mkdir -p "$OUT/frames"
node "$HERE/render.js" "short$ID.html" "$OUT/plain" stills "${STILLS:-1}"      # unpainted check frame(s)
for j in $(seq 0 $((J-1))); do a=$(python3 -c "print($TOTAL*$j/$J)"); b=$(python3 -c "print($TOTAL*($j+1)/$J)")
  node "$HERE/render.js" "short$ID.html?paint=1" "$OUT/frames" anim 12 "$a" "$b" > "$OUT/render$j.log" 2>&1 & done; wait
python3 "$HERE/score$ID.py" "$OUT/score.wav"
ffmpeg -loglevel error -y -framerate 12 -i "$OUT/frames/f%04d.png" -i "$OUT/score.wav" \
  -vf "fps=24,scale=1080:1920:flags=lanczos,format=yuv420p" -c:v libx264 -crf 17 -preset slow -r 24 \
  -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/raw_s$ID.mp4"
# loudness: measure, then a plain gain + a limiter (one-pass loudnorm missed by up to 2 LU on these sparse tracks)
I=$(ffmpeg -hide_banner -i "$OUT/score.wav" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-15 - ($I), 2))")
ffmpeg -loglevel error -y -i "$OUT/raw_s$ID.mp4" -i "$OUT/score.wav" -map 0:v -map 1:a -c:v copy \
  -af "volume=${G}dB,alimiter=limit=0.7:level=false:attack=1:release=60" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/blackbook_s$ID.mp4"
ffmpeg -hide_banner -i "$OUT/blackbook_s$ID.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2

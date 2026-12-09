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
  -af "loudnorm=I=-15:TP=-1:LRA=11" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT/blackbook_s$ID.mp4"
ffmpeg -hide_banner -i "$OUT/blackbook_s$ID.mp4" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1

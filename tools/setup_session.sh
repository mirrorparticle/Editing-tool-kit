#!/usr/bin/env bash
# setup_session.sh - get a FRESH cloud session ready to make a video (run once, at the start of a new chat).
#
#   bash tools/setup_session.sh [path/to/"Storytelling Toolkit ASSETS.zip"]
#
# 1. Python deps (whisper, DeepFilterNet, soundfile, opencv, pillow, numpy<2) + torch CPU + DFN3 weights
# 2. the asset pack (TV footage, the owner's glimpse clip, paper kit, cut-outs) -> ~/toolkit_assets
#    (TOOLKIT_ASSETS env var points there; the pack is NOT in git: the owner attaches the zip to the chat)
# 3. the reference animation skills (tools/setup_skills.sh)
# Each step is skipped if already done, so it is safe to run twice.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ASSETS="${TOOLKIT_ASSETS:-$HOME/toolkit_assets}"

echo "== 1/3 python deps"
python3 -c "import torch" 2>/dev/null || pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install -q faster-whisper deepfilternet soundfile opencv-python-headless pillow "numpy<2" 2>&1 | grep -v "already satisfied" | tail -3
if [ ! -f "$HOME/.cache/DeepFilterNet/DeepFilterNet3/config.ini" ]; then
  mkdir -p "$HOME/.cache/DeepFilterNet" && cd "$HOME/.cache/DeepFilterNet" &&
  curl -sL -o dfn3.zip https://raw.githubusercontent.com/Rikorose/DeepFilterNet/main/models/DeepFilterNet3.zip &&
  unzip -qo dfn3.zip && rm dfn3.zip; cd "$ROOT"
fi
command -v ffmpeg >/dev/null || echo "!! ffmpeg missing: apt-get install -y ffmpeg"

echo "== 2/3 asset pack"
ZIP="${1:-}"
if [ -n "$ZIP" ] && [ -f "$ZIP" ]; then
  mkdir -p "$ASSETS" && T=$(mktemp -d) && unzip -qo "$ZIP" -d "$T" &&
  cp -r "$T"/"Storytelling Toolkit ASSETS"/* "$ASSETS"/ && rm -rf "$T"
fi
if [ -d "$ASSETS/tv_open" ]; then echo "assets OK in $ASSETS"; ls "$ASSETS"
else echo "!! no asset pack yet: ask the owner to attach 'Storytelling Toolkit ASSETS.zip', then re-run with its path"; fi
grep -q TOOLKIT_ASSETS "$HOME/.bashrc" 2>/dev/null || echo "export TOOLKIT_ASSETS=\"$ASSETS\"" >> "$HOME/.bashrc"

echo "== 3/3 reference skills"
bash "$ROOT/tools/setup_skills.sh" >/dev/null 2>&1 && echo "skills linked" || echo "(skills: skipped, network?)"
echo "fonts: $ROOT/assets/fonts  |  assets: $ASSETS  |  next: python3 tools/new_video.py <NNN> <slug> \"<title>\""

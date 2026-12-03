#!/usr/bin/env bash
# Re-install the reference animation skills in a fresh cloud box (they live outside this repo).
# Usage: bash tools/setup_skills.sh   (clones into ~/refs, links skill folders into ~/.claude/skills)
set -e
mkdir -p ~/refs ~/.claude/skills && cd ~/refs
for r in alexgreensh/anidoodle 3b1b/manim latent-spaces/brag alchaincyf/huashu-art-motion lemomo-ai/lemo-opuscar; do
  n=$(basename $r); [ -d "$n" ] || git clone -q --depth 1 https://github.com/$r $n
done
for d in anidoodle/skills/* brag/skills/*; do [ -f "$d/SKILL.md" ] && ln -sfn "$HOME/refs/$d" ~/.claude/skills/$(basename "$d"); done
ln -sfn "$HOME/refs/huashu-art-motion" ~/.claude/skills/huashu-art-motion
# lemo-opuscar is enabled as an account skill already (anthropic-skills:lemo-opuscar); repo kept for its styles/.
echo "skills linked; restart the session (or start a new one) for them to be listed."
# manim (3b1b, manimgl) needs system libs (pango/cairo dev headers, OpenGL): install only when needed.

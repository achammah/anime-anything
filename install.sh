#!/usr/bin/env bash
# Copy the skill where your agent looks for it.
#   ./install.sh claude     ~/.claude/skills
#   ./install.sh codex      ~/.agents/skills
#   ./install.sh <folder>   any other skills folder
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
case "${1:-}" in
  claude) to="$HOME/.claude/skills" ;;
  codex)  to="$HOME/.agents/skills" ;;
  "")     echo "usage: ./install.sh claude | codex | <skills folder>"; exit 1 ;;
  *)      to="$1" ;;
esac
if [ -e "$to/anime-anything" ]; then
  echo "$to/anime-anything already exists. Move it away first, then run this again."; exit 1
fi
mkdir -p "$to"
cp -R "$here/skills/anime-anything" "$to/anime-anything"
echo "Installed in $to/anime-anything"

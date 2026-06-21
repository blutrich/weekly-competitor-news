#!/usr/bin/env bash
# Installer for the weekly-competitor-news Claude skill.
# Clones into ~/.claude/skills/weekly-competitor-news (won't clobber an existing copy).
set -euo pipefail

REPO="https://github.com/blutrich/weekly-competitor-news.git"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}/weekly-competitor-news"

if [ -d "$DEST" ]; then
  echo "A skill already exists at: $DEST"
  echo "To update it:  git -C \"$DEST\" pull"
  echo "To reinstall:  rm -rf \"$DEST\" and run this again"
  exit 0
fi

mkdir -p "$(dirname "$DEST")"
git clone --depth 1 "$REPO" "$DEST"

echo
echo "Installed to: $DEST"
echo "Next: open Claude Code and say  \"run the weekly competitor news\""
echo "It will walk you through a 3-question setup the first time."

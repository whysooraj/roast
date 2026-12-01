#!/usr/bin/env bash
# Installs all roast skills into detected agent skill dirs (or a specified dir).
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills"
if [ -n "${1:-}" ]; then
  TARGETS=("$1")
else
  TARGETS=()
  for d in "$HOME/.agents/skills" "$HOME/.claude/skills" "$HOME/.gemini/skills" "$HOME/.codex/skills" "$HOME/.config/opencode/skills"; do
    [ -d "$(dirname "$d")" ] && TARGETS+=("$d")
  done
  [ ${#TARGETS[@]} -eq 0 ] && TARGETS=("$HOME/.agents/skills")
fi
for DEST in "${TARGETS[@]}"; do
  mkdir -p "$DEST"
  for d in "$SRC"/*/; do
    cp -r "${d%/}" "$DEST/"
  done
  echo "installed roast skills -> $DEST"
done

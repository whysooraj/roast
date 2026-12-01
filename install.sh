#!/usr/bin/env bash
# Installs all roast skills. Usage: ./install.sh [target_dir]  (default ~/.agents/skills)
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills"
DEST="${1:-$HOME/.agents/skills}"
mkdir -p "$DEST"
for d in "$SRC"/*/; do
  name="$(basename "$d")"
  cp -r "${d%/}" "$DEST/"
  echo "installed $name -> $DEST/$name"
done

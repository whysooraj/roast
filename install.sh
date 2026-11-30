#!/usr/bin/env bash
# Installs the roast skill. Usage: ./install.sh [target_dir]  (default ~/.agents/skills)
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills/roast"
DEST="${1:-$HOME/.agents/skills}"
mkdir -p "$DEST"
cp -r "$SRC" "$DEST/"
echo "installed roast -> $DEST/roast"

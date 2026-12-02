#!/usr/bin/env bash
# Installs, checks, or uninstalls roast skills in detected agent skill dirs (or a specified dir).
set -euo pipefail

DRY_RUN=0
STATUS=0
UNINSTALL=0
TARGET_ARG=""

for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=1 ;;
    --status|--check) STATUS=1 ;;
    --uninstall) UNINSTALL=1 ;;
    *) TARGET_ARG="$arg" ;;
  esac
done

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills"
SKILLS=()
for d in "$SRC"/*/; do
  [ -d "$d" ] || continue
  name="$(basename "${d%/}")"
  if [ ! -f "$d/SKILL.md" ]; then
    echo "skipping $name: missing SKILL.md" >&2
    continue
  fi
  SKILLS+=("$name")
done

if [ ${#SKILLS[@]} -eq 0 ]; then
  echo "error: no valid skills found" >&2
  exit 1
fi

if [ -n "$TARGET_ARG" ]; then
  TARGETS=("$TARGET_ARG")
else
  TARGETS=()
  for d in "$HOME/.agents/skills" "$HOME/.claude/skills" "$HOME/.gemini/skills" "$HOME/.codex/skills" "$HOME/.config/opencode/skills"; do
    [ -d "$(dirname "$d")" ] && TARGETS+=("$d")
  done
  [ ${#TARGETS[@]} -eq 0 ] && TARGETS=("$HOME/.agents/skills")
fi

for DEST in "${TARGETS[@]}"; do
  if [ "$STATUS" -eq 1 ]; then
    installed=()
    missing=()
    for s in "${SKILLS[@]}"; do
      if [ -f "$DEST/$s/SKILL.md" ]; then
        installed+=("$s")
      else
        missing+=("$s")
      fi
    done
    echo "$DEST: installed=[${installed[*]:-}] missing=[${missing[*]:-}]"
    continue
  fi

  if [ "$UNINSTALL" -eq 1 ]; then
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "[dry-run] would uninstall [${SKILLS[*]}] from $DEST"
      continue
    fi
    for s in "${SKILLS[@]}"; do
      rm -rf "$DEST/$s"
    done
    echo "uninstalled [${SKILLS[*]}] from $DEST"
    continue
  fi

  if [ "$DRY_RUN" -eq 1 ]; then
    echo "[dry-run] would install [${SKILLS[*]}] -> $DEST"
    continue
  fi

  mkdir -p "$DEST"
  for s in "${SKILLS[@]}"; do
    cp -r "$SRC/$s" "$DEST/"
  done
  echo "installed [${SKILLS[*]}] -> $DEST"
done

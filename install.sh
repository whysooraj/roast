#!/usr/bin/env bash
# Installs, checks, or uninstalls roast skills in detected agent skill dirs (or a specified dir).
set -euo pipefail

DRY_RUN=0
STATUS=0
UNINSTALL=0
FORCE=0
TARGET_ARG=""

for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=1 ;;
    --status|--check) STATUS=1 ;;
    --uninstall) UNINSTALL=1 ;;
    --force) FORCE=1 ;;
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

validate_manifest_entry() {
  local base="$1"
  local rel="$2"
  [ -z "$rel" ] && return 1
  case "$rel" in
    /*) return 1 ;;
    ..|../*|*/..|*/../*) return 1 ;;
  esac
  local resolved_base resolved_target
  resolved_base="$(realpath -m "$base")"
  resolved_target="$(realpath -m "$base/$rel")"
  case "$resolved_target" in
    "$resolved_base"/*) return 0 ;;
    *) return 1 ;;
  esac
}

  if [ "$UNINSTALL" -eq 1 ]; then
    if [ "$DRY_RUN" -eq 1 ]; then
      echo "[dry-run] would uninstall [${SKILLS[*]}] from $DEST"
      continue
    fi
    for s in "${SKILLS[@]}"; do
      skill_dest="$DEST/$s"
      [ -d "$skill_dest" ] || continue
      manifest="$skill_dest/.roast-manifest"
      if [ -f "$manifest" ]; then
        while IFS= read -r rel || [ -n "$rel" ]; do
          validate_manifest_entry "$skill_dest" "$rel" || continue
          rm -f "$skill_dest/$rel"
        done < "$manifest"
        rm -f "$manifest"
      fi
      find "$skill_dest" -depth -type d -empty -exec rmdir {} + 2>/dev/null || true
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
    skill_dest="$DEST/$s"
    manifest="$skill_dest/.roast-manifest"
    if [ -d "$skill_dest" ] && [ "$FORCE" -eq 0 ]; then
      if [ ! -f "$manifest" ]; then
        echo "error: conflict in $skill_dest (missing .roast-manifest; use --force to overwrite)" >&2
        exit 1
      fi
      while IFS= read -r rel; do
        if ! validate_manifest_entry "$skill_dest" "$rel" || ! grep -Fxq "$rel" "$manifest"; then
          echo "error: conflict in $skill_dest (untracked file: $rel; use --force to overwrite)" >&2
          exit 1
        fi
      done < <(cd "$skill_dest" && find . -type f ! -name '.roast-manifest' | sed 's|^\./||')
    fi
  done

  for s in "${SKILLS[@]}"; do
    skill_dest="$DEST/$s"
    cp -r "$SRC/$s" "$DEST/"
    (cd "$SRC/$s" && find . -type f | sed 's|^\./||' | sort) > "$skill_dest/.roast-manifest"
  done
  echo "installed [${SKILLS[*]}] -> $DEST"
done

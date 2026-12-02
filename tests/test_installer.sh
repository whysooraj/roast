#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP_HOME="$(mktemp -d)"
trap 'rm -rf "$TMP_HOME"' EXIT

export HOME="$TMP_HOME"

assert_dir_missing() {
  if [ -d "$1" ]; then
    echo "FAIL: expected $1 to not exist" >&2
    exit 1
  fi
}

assert_file_exists() {
  if [ ! -f "$1" ]; then
    echo "FAIL: expected $1 to exist" >&2
    exit 1
  fi
}

assert_file_missing() {
  if [ -f "$1" ]; then
    echo "FAIL: expected $1 to not exist" >&2
    exit 1
  fi
}

echo "=== Testing install.sh ==="
out="$(bash "$REPO_ROOT/install.sh" --dry-run)"
echo "$out" | grep -q "\[dry-run\]"
assert_dir_missing "$TMP_HOME/.agents/skills/roast"

bash "$REPO_ROOT/install.sh"
assert_file_exists "$TMP_HOME/.agents/skills/roast/SKILL.md"
assert_file_exists "$TMP_HOME/.agents/skills/roast/.roast-manifest"

# Re-install without --force should succeed when no untracked files exist
bash "$REPO_ROOT/install.sh"

# Untracked file should trigger conflict without --force
echo "user data" > "$TMP_HOME/.agents/skills/roast/custom.txt"
if bash "$REPO_ROOT/install.sh" 2>/dev/null; then
  echo "FAIL: expected install.sh to fail on untracked file without --force" >&2
  exit 1
fi

# --force should overwrite despite untracked file
bash "$REPO_ROOT/install.sh" --force
assert_file_exists "$TMP_HOME/.agents/skills/roast/custom.txt"

# Safe --uninstall should remove tracked files & manifest, but preserve custom.txt
bash "$REPO_ROOT/install.sh" --uninstall
assert_file_missing "$TMP_HOME/.agents/skills/roast/SKILL.md"
assert_file_missing "$TMP_HOME/.agents/skills/roast/.roast-manifest"
assert_file_exists "$TMP_HOME/.agents/skills/roast/custom.txt"

# Clean up custom.txt and test missing .roast-manifest conflict
rm -f "$TMP_HOME/.agents/skills/roast/custom.txt"
rmdir "$TMP_HOME/.agents/skills/roast"
mkdir -p "$TMP_HOME/.agents/skills/roast"
if bash "$REPO_ROOT/install.sh" 2>/dev/null; then
  echo "FAIL: expected install.sh to fail when .roast-manifest is missing" >&2
  exit 1
fi
bash "$REPO_ROOT/install.sh" --force
assert_file_exists "$TMP_HOME/.agents/skills/roast/.roast-manifest"

status_out="$(bash "$REPO_ROOT/install.sh" --status)"
echo "$status_out" | grep -q "installed=\[.*roast.*\]"

bash "$REPO_ROOT/install.sh" --uninstall
assert_dir_missing "$TMP_HOME/.agents/skills/roast"

echo "=== Testing bin/roast.js ==="
out="$(node "$REPO_ROOT/bin/roast.js" --dry-run)"
echo "$out" | grep -q "\[dry-run\]"
assert_dir_missing "$TMP_HOME/.agents/skills/roast"

node "$REPO_ROOT/bin/roast.js"
assert_file_exists "$TMP_HOME/.agents/skills/roast/SKILL.md"
assert_file_exists "$TMP_HOME/.agents/skills/roast/.roast-manifest"

# Untracked file should trigger conflict without --force
echo "user data" > "$TMP_HOME/.agents/skills/roast/custom.txt"
if node "$REPO_ROOT/bin/roast.js" 2>/dev/null; then
  echo "FAIL: expected bin/roast.js to fail on untracked file without --force" >&2
  exit 1
fi

# --force should overwrite despite untracked file
node "$REPO_ROOT/bin/roast.js" --force
assert_file_exists "$TMP_HOME/.agents/skills/roast/custom.txt"

# Safe --uninstall should remove tracked files & manifest, but preserve custom.txt
node "$REPO_ROOT/bin/roast.js" --uninstall
assert_file_missing "$TMP_HOME/.agents/skills/roast/SKILL.md"
assert_file_missing "$TMP_HOME/.agents/skills/roast/.roast-manifest"
assert_file_exists "$TMP_HOME/.agents/skills/roast/custom.txt"

rm -f "$TMP_HOME/.agents/skills/roast/custom.txt"
rmdir "$TMP_HOME/.agents/skills/roast"

# Missing .roast-manifest should trigger conflict without --force
mkdir -p "$TMP_HOME/.agents/skills/roast"
if node "$REPO_ROOT/bin/roast.js" 2>/dev/null; then
  echo "FAIL: expected bin/roast.js to fail when .roast-manifest is missing" >&2
  exit 1
fi
node "$REPO_ROOT/bin/roast.js" --force
assert_file_exists "$TMP_HOME/.agents/skills/roast/.roast-manifest"

status_out="$(node "$REPO_ROOT/bin/roast.js" --status)"
echo "$status_out" | grep -q "installed=\[.*roast.*\]"

node "$REPO_ROOT/bin/roast.js" --uninstall
assert_dir_missing "$TMP_HOME/.agents/skills/roast"

echo "=== Testing malicious .roast-manifest ==="
OUTSIDE_REL="$TMP_HOME/.agents/skills/outside.txt"
OUTSIDE_ABS="$(mktemp /tmp/roast_outside.XXXXXX)"
SYM_TARGET="$(mktemp /tmp/roast_sym_target.XXXXXX)"
OUTSIDE_DIR="$(mktemp -d /tmp/roast_outside_dir.XXXXXX)"
VICTIM="$OUTSIDE_DIR/victim.txt"
trap 'rm -rf "$TMP_HOME" "$OUTSIDE_ABS" "$SYM_TARGET" "$OUTSIDE_DIR"' EXIT
echo "keep rel" > "$OUTSIDE_REL"
echo "keep abs" > "$OUTSIDE_ABS"
echo "keep sym" > "$SYM_TARGET"
echo "keep victim" > "$VICTIM"

for runner in "bash $REPO_ROOT/install.sh" "node $REPO_ROOT/bin/roast.js"; do
  $runner
  ln -s "$SYM_TARGET" "$TMP_HOME/.agents/skills/roast/sym_link"
  ln -s "$OUTSIDE_DIR" "$TMP_HOME/.agents/skills/roast/linked_dir"
  printf '../outside.txt\n%s\nsym_link\nlinked_dir/victim.txt\n' "$OUTSIDE_ABS" >> "$TMP_HOME/.agents/skills/roast/.roast-manifest"
  $runner --uninstall
  assert_file_exists "$OUTSIDE_REL"
  assert_file_exists "$OUTSIDE_ABS"
  assert_file_exists "$SYM_TARGET"
  assert_file_exists "$VICTIM"
  rm -rf "$TMP_HOME/.agents/skills/roast"
done

echo "PASS: all installer tests passed"

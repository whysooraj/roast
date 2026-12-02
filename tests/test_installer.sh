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

echo "=== Testing install.sh ==="
out="$(bash "$REPO_ROOT/install.sh" --dry-run)"
echo "$out" | grep -q "\[dry-run\]"
assert_dir_missing "$TMP_HOME/.agents/skills/roast"

bash "$REPO_ROOT/install.sh"
assert_file_exists "$TMP_HOME/.agents/skills/roast/SKILL.md"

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

status_out="$(node "$REPO_ROOT/bin/roast.js" --status)"
echo "$status_out" | grep -q "installed=\[.*roast.*\]"

node "$REPO_ROOT/bin/roast.js" --uninstall
assert_dir_missing "$TMP_HOME/.agents/skills/roast"

echo "PASS: all installer tests passed"

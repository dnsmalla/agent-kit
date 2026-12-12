#!/usr/bin/env bash
# Behavioural test for scripts/sync-agent-tools.sh deletion parity (issue #4).
#
# The script replaces the target with agent-tools/ on two paths: rsync
# (rsync -a --delete) and a fallback used when rsync is absent. Both must
# remove the same files, dotfiles and app-local files included. The test runs
# the real script on a scratch target that holds an app-local file and a
# dotfile, then asserts the target is identical to agent-tools/.
#
# Run: bash tests/sync_agent_tools.sh   (from the kit root or tests/)
set -uo pipefail

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$KIT_ROOT" || exit 1
SCRIPT="$KIT_ROOT/scripts/sync-agent-tools.sh"
SRC="$KIT_ROOT/agent-tools"

fails=0
fail() { echo "  ✗ $1"; fails=$((fails + 1)); }

TMP="$(mktemp -d "${TMPDIR:-/tmp}/sync-tools-test.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

# seed <dir>: a target holding an app-local file and a dotfile.
seed() {
  mkdir -p "$1"
  echo "# app-local" > "$1/app-local.md"
  echo "hidden" > "$1/.hidden"
}

# check <label> <target>: the target must equal agent-tools/ exactly.
check() {
  if [ -e "$2/app-local.md" ] || [ -e "$2/.hidden" ]; then
    fail "$1: app-local.md or .hidden survived the sync"
  fi
  if diff -r "$SRC" "$2" >/dev/null 2>&1; then
    echo "  ✓ $1: target matches agent-tools/ exactly"
  else
    fail "$1: target differs from agent-tools/ (diff -r)"
  fi
}

# --- fallback path: PATH holds the tools the script uses, but not rsync -------
BIN="$TMP/bin-no-rsync"; mkdir -p "$BIN"
for t in bash dirname mkdir rm cp ls wc tr find; do
  p="$(command -v "$t")" || { fail "setup: $t not found"; continue; }
  ln -s "$p" "$BIN/$t"
done
F="$TMP/fallback"; seed "$F"
env PATH="$BIN" "$BIN/bash" "$SCRIPT" "$F" >/dev/null 2>&1 || fail "fallback: script exited non-zero"
check "fallback (no rsync)" "$F"

# --- rsync path: runs only when rsync is installed on this machine -------------
if command -v rsync >/dev/null 2>&1; then
  R="$TMP/rsync"; seed "$R"
  bash "$SCRIPT" "$R" >/dev/null 2>&1 || fail "rsync: script exited non-zero"
  check "rsync" "$R"
else
  echo "  ⚠ rsync not installed — rsync path not exercised"
fi

echo
if [ "$fails" -eq 0 ]; then echo "✓ sync-agent-tools deletion parity holds"; exit 0
else echo "✗ $fails sync-agent-tools test failure(s)"; exit 1; fi

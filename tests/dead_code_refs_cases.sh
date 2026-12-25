#!/usr/bin/env bash
# Behaviour of tests/dead_code_refs.sh on throwaway repos: a REMOVED path that
# still exists fails, a basename named by another file fails, and a removed item
# that only CHANGELOG.md, .factory/ or .git/ names passes.
#
# Each case copies the check into a fake repo with its REMOVED array replaced.
# Run: bash tests/dead_code_refs_cases.sh
set -u

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$KIT_ROOT/tests/dead_code_refs.sh"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/dead-code-refs.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

fail=0
err() { printf 'FAIL: %s\n' "$*" >&2; fail=1; }

# repo <name> [path...]: create $WORK/<name>/tests/dead_code_refs.sh, a copy of
# the check whose REMOVED array holds the given paths.
repo() {
  local dir="$WORK/$1" list="" p
  shift
  for p in "$@"; do list="$list $p"; done
  mkdir -p "$dir/tests"
  awk -v list="$list" '
    /^REMOVED=\(/ { skip = 1; print "REMOVED=(" list " )"; next }
    skip { if (/^\)/) skip = 0; next }
    { print }' "$SRC" >"$dir/tests/dead_code_refs.sh"
}

# mk <repo-dir> <relpath> <text>: write one fixture file.
mk() { mkdir -p "$(dirname "$1/$2")" && printf '%s\n' "$3" >"$1/$2"; }

# check <repo-dir>: run the copied check there; sets out and status.
check() { out="$(bash "$1/tests/dead_code_refs.sh" 2>&1)"; status=$?; }

# 1. A removed path that still exists fails and is named.
repo still-there scripts/old_tool.sh
mk "$WORK/still-there" scripts/old_tool.sh 'echo old'
check "$WORK/still-there"
[ "$status" -eq 1 ] || err "existing removed path: exit $status, want 1"
case "$out" in *'✗ scripts/old_tool.sh: still exists'*) ;; *) err "existing path not named: $out" ;; esac

# 2. An empty REMOVED list passes and reports zero items.
repo empty
check "$WORK/empty"
[ "$status" -eq 0 ] || err "empty REMOVED: exit $status, want 0: $out"
case "$out" in *'✓ 0 removed items gone and unreferenced'*) ;; *) err "empty REMOVED not reported: $out" ;; esac

# 3. A removed path that is gone but still named by another file fails and names that file.
repo named scripts/old_tool.sh
mk "$WORK/named" docs/notes.md 'see old_tool.sh for the old run'
check "$WORK/named"
[ "$status" -eq 1 ] || err "referenced removed path: exit $status, want 1"
case "$out" in *'✗ scripts/old_tool.sh: still named by ./docs/notes.md'*) ;; *) err "referencing file not named: $out" ;; esac

# 4. A removed path named only by CHANGELOG.md, .factory/ or .git/ passes.
repo quiet scripts/old_tool.sh
mk "$WORK/quiet" CHANGELOG.md '- Unused scripts removed: old_tool.sh. No file in this repo referenced them.'
mk "$WORK/quiet" .factory/PLAN.md 'old_tool.sh'
mk "$WORK/quiet" .git/config 'old_tool.sh'
check "$WORK/quiet"
[ "$status" -eq 0 ] || err "ignored locations counted: exit $status: $out"
case "$out" in *'✓ 1 removed items gone and unreferenced'*) ;; *) err "clean removal not reported: $out" ;; esac

[ "$fail" -eq 0 ] && echo "dead-code check cases: all passed"
exit "$fail"

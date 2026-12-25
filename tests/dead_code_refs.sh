#!/usr/bin/env bash
# Dead-code removal check: every path in REMOVED must be gone, and no file in the
# repo may still name its basename. CHANGELOG.md, this script and the loop's
# .factory/ run state are not repo content, so they are not checked.
# Run: bash tests/dead_code_refs.sh
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1

# Repo-relative paths removed as dead code.
REMOVED=(
  scripts/render.sh
)

fail=0
n=0
# ${arr[@]+...} keeps an empty array safe under set -u on bash 3.2 (macOS).
for p in ${REMOVED[@]+"${REMOVED[@]}"}; do
  n=$((n + 1))
  if [ -e "$p" ] || [ -L "$p" ]; then
    printf '✗ %s: still exists\n' "$p"
    fail=1
    continue
  fi
  base="$(basename "$p")"
  refs="$(grep -rIlF --exclude-dir=.git --exclude-dir=.factory --exclude=dead_code_refs.sh \
    -- "$base" . | grep -vx -e './CHANGELOG.md' || true)"
  if [ -n "$refs" ]; then
    while IFS= read -r f; do
      printf '✗ %s: still named by %s\n' "$p" "$f"
    done <<<"$refs"
    fail=1
  fi
done

if [ "$fail" -ne 0 ]; then
  exit 1
fi
printf '✓ %s removed items gone and unreferenced\n' "$n"

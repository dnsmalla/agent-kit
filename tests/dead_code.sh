#!/usr/bin/env bash
# Guard for issue #9: every path in REMOVED must stay deleted and unreferenced.
# A path fails if it still exists, if its basename or stem appears in a tracked
# file other than CHANGELOG.md, this script, or the path itself, or if CHANGELOG.md
# does not list it in exactly one bullet.
# Run: bash tests/dead_code.sh
set -u

cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
fails=0
count=0
err() { printf 'FAIL: %s\n' "$*" >&2; fails=$((fails + 1)); }

REMOVED=(
  "skills/lp-compare/references/lp-format.md"
  "skills/math-olympiad/references/attempt_agent.md"
  "skills/math-olympiad/references/known_constructions.md"
)

for p in ${REMOVED[@]+"${REMOVED[@]}"}; do
  count=$((count + 1))
  if [ -e "$p" ]; then
    err "$p still exists"
  fi
  listed="$(grep -c -F -- "- \`$p\`" CHANGELOG.md 2>/dev/null)"
  if [ "$listed" -ne 1 ]; then
    err "$p is listed $listed time(s) in CHANGELOG.md, expected 1"
  fi
  base="$(basename "$p")"
  stem="${base%.*}"
  for name in "$base" "$stem"; do
    hits="$(git grep -l -F -- "$name" -- ':!CHANGELOG.md' ':!tests/dead_code.sh' ":!$p" 2>/dev/null)"
    if [ -n "$hits" ]; then
      err "$p is still referenced by '$name' in: $(printf '%s' "$hits" | tr '\n' ' ')"
    fi
  done
done

echo
if [ "$fails" -eq 0 ]; then
  echo "OK: $count dead paths removed and unreferenced"
  exit 0
else
  echo "✗ $fails dead-code failure(s)"
  exit 1
fi

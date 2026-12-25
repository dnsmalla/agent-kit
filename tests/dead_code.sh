#!/usr/bin/env bash
# Regression test for dead-code removal (issue #9).
#
# Check 1: the removed findings doc must not exist.
# Check 2: no tracked file names it, except CHANGELOG.md (which keeps history)
#          and this script (which has to spell the name to look for it).
#
# Run: bash tests/dead_code.sh   (from the kit root or tests/)
set -uo pipefail

cd "$(dirname "$0")/.." || exit 1

DEAD="docs/visualization-system-findings.md"
NAME="visualization-system-findings"

fails=0
fail() { echo "FAIL: $1"; fails=$((fails + 1)); }

# Check 1: the dead file is gone.
if [ -e "$DEAD" ]; then
  fail "docs/visualization-system-findings.md still exists"
else
  echo "  ✓ $DEAD is absent"
fi

# Check 2: no tracked file other than the exclusions names it.
hits="$(git grep -l -F "$NAME" -- . ':!CHANGELOG.md' ':!tests/dead_code.sh' 2>/dev/null)"
rc=$?
if [ "$rc" -gt 1 ]; then
  fail "git grep failed (exit $rc); run this inside the repository"
elif [ -n "$hits" ]; then
  fail "reference to $NAME in: ${hits//$'\n'/ }"
else
  echo "  ✓ no tracked file references $NAME"
fi

echo
if [ "$fails" -eq 0 ]; then echo "✓ dead-code checks hold"; exit 0
else echo "✗ $fails dead-code check failure(s)"; exit 1; fi

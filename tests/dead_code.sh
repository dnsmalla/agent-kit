#!/usr/bin/env bash
# Guard for issue #9: fails while code that nothing in the repo references is still present.
#
# Each entry is one audit finding (a Python module, or a Python function/class under
# skills/*/src/ or render/, whose name appears in no tracked file other than its own
# definition and its own tests). Once removed, the entry stays here so the removal cannot
# be quietly undone. CHANGELOG.md is excluded because it records the removal by name.
#
# Run: bash tests/dead_code.sh   (from the kit root or tests/)
set -euo pipefail

cd "$(git rev-parse --show-toplevel)" || exit 1

# Repo-relative files that must not exist.
DEAD_PATHS=(
  "skills/iis-summarization/src/iis_summarization/license_resolver.py"
  "skills/iis-summarization/tests/test_license_resolver.py"
)

# Names that must not appear in any tracked file (except this script and CHANGELOG.md).
DEAD_SYMBOLS=(
  "resolve_license"
  "LicenseInfo"
  "trace_iis"
)

fails=0

for path in "${DEAD_PATHS[@]}"; do
  if [ -e "$path" ]; then
    echo "✗ dead file still present: $path"
    fails=$((fails + 1))
  fi
done

for sym in "${DEAD_SYMBOLS[@]}"; do
  hits="$(git grep -l -w -- "$sym" -- . ':!tests/dead_code.sh' ':!CHANGELOG.md' || true)"
  if [ -n "$hits" ]; then
    files="$(printf '%s' "$hits" | paste -sd' ' -)"
    echo "✗ dead symbol '$sym' still referenced in: $files"
    fails=$((fails + 1))
  fi
done

if [ "$fails" -gt 0 ]; then
  exit 1
fi
echo "✓ no dead code"

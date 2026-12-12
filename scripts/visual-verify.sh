#!/usr/bin/env bash
# visual-verify — capture a screenshot of a running page so UI changes are
# SEEN (by the agent via image-read, or the user) before anything ships.
#
# Usage:
#   visual-verify.sh <url> [out.png] [--full]
#
# Examples:
#   visual-verify.sh http://localhost:3000/merchant /tmp/merchant.png --full
#   visual-verify.sh https://example.com/ shot.png
#
# `--full` may appear anywhere in the arguments. Unknown flags and extra positional
# arguments exit 2 before npx runs. The output defaults to visual-verify.png.
#
# Uses Playwright via npx (no permanent dependency), pinned to PLAYWRIGHT_VERSION.
# First run downloads a chromium build (~100MB, one-time). The script runs
# `npx playwright@<version> install chromium` itself; if that fails it prints a
# warning and the captured install output, then still attempts the screenshot.
set -euo pipefail

# Pinned so the npx download is reproducible. Change it deliberately, then rerun
# tests/visual_verify.sh.
PLAYWRIGHT_VERSION="1.49.1"

URL=""
OUT=""
FULL=""
for arg in "$@"; do
  case "$arg" in
    --full) FULL="--full-page" ;;
    --*) echo "visual-verify: unknown flag: $arg" >&2; exit 2 ;;
    *)
      if [ -z "$URL" ]; then URL="$arg"
      elif [ -z "$OUT" ]; then OUT="$arg"
      else echo "visual-verify: too many arguments: $arg" >&2; exit 2
      fi ;;
  esac
done
[ -n "$URL" ] || { echo "usage: visual-verify.sh <url> [out.png] [--full]" >&2; exit 2; }
OUT="${OUT:-visual-verify.png}"

# Ensure chromium is present (no-op when already installed). A failure is shown,
# not hidden; the screenshot step still runs and reports its own error.
install_log="$(npx --yes "playwright@${PLAYWRIGHT_VERSION}" install chromium 2>&1)" || {
  rc=$?
  echo "warning: chromium install failed (exit $rc); screenshot may fail" >&2
  printf '%s\n' "$install_log" >&2
}

npx --yes "playwright@${PLAYWRIGHT_VERSION}" screenshot \
    --browser chromium \
    --viewport-size "1440,900" \
    --wait-for-timeout 2500 \
    ${FULL} \
    "$URL" "$OUT"

echo "screenshot: $OUT"

#!/usr/bin/env bash
# visual-verify — capture a screenshot of a running page so UI changes are
# SEEN (by the agent via image-read, or the user) before anything ships.
#
# Usage:
#   visual-verify.sh <url> [out.png] [--full]
#
# Arguments: flags may appear in any position. The first non-flag argument is
# the URL, the second is the output path (default visual-verify.png), and any
# further positional arguments are ignored. --full adds --full-page. An unknown
# --* flag, or a missing URL, prints usage and exits 2 before npx runs.
#
# Examples:
#   visual-verify.sh http://localhost:3000/merchant /tmp/merchant.png --full
#   visual-verify.sh https://example.com/ shot.png
#
# Uses Playwright via npx (no permanent dependency). First run downloads a
# chromium build (~100MB, one-time) with `npx --yes playwright@<version> install chromium`.
# The version is pinned to 1.49.1. Set PLAYWRIGHT_VERSION to override the pin.
# If the chromium install fails, the last 20 lines of its output are printed to
# stderr as a warning and the script continues; the screenshot step then
# reports the real error.
set -euo pipefail

FULL=""
POS=()
# Flags may appear anywhere. The first non-flag argument is the URL and the
# next one is the output path. ${@+"$@"} keeps an empty list safe under set -u on bash 3.2.
for arg in ${@+"$@"}; do
  case "$arg" in
    --full) FULL="--full-page" ;;
    --*) echo "visual-verify: unknown flag: $arg" >&2
         echo "usage: visual-verify.sh <url> [out.png] [--full]" >&2
         exit 2 ;;
    *) POS+=("$arg") ;;
  esac
done
URL="${POS[0]:-}"
if [ -z "$URL" ]; then
  echo "usage: visual-verify.sh <url> [out.png] [--full]" >&2
  exit 2
fi
OUT="${POS[1]:-visual-verify.png}"

# Playwright is pinned so the npx call never fetches an unreviewed "latest".
# Bump deliberately, after checking the release on npm.
PLAYWRIGHT_VERSION="${PLAYWRIGHT_VERSION:-1.49.1}"
PLAYWRIGHT="playwright@${PLAYWRIGHT_VERSION}"

# Ensure chromium is present (no-op when already installed). A failure is
# reported, not hidden; the screenshot step below then gives the real error.
if ! install_out="$(npx --yes "$PLAYWRIGHT" install chromium 2>&1)"; then
  echo "visual-verify: chromium install failed (continuing; screenshot may fail):" >&2
  printf '%s\n' "$install_out" | tail -n 20 >&2
fi

npx --yes "$PLAYWRIGHT" screenshot \
    --browser chromium \
    --viewport-size "1440,900" \
    --wait-for-timeout 2500 \
    ${FULL} \
    "$URL" "$OUT"

echo "screenshot: $OUT"

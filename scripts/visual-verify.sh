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
# Uses Playwright via npx (no permanent dependency). First run downloads a
# chromium build (~100MB, one-time): `npx playwright install chromium`.
set -euo pipefail

URL="${1:?usage: visual-verify.sh <url> [out.png] [--full]}"
OUT="${2:-visual-verify.png}"
FULL=""
for arg in "$@"; do [ "$arg" = "--full" ] && FULL="--full-page"; done

# Ensure chromium is present (no-op when already installed).
npx --yes playwright install chromium >/dev/null 2>&1 || true

npx --yes playwright screenshot \
    --browser chromium \
    --viewport-size "1440,900" \
    --wait-for-timeout 2500 \
    ${FULL} \
    "$URL" "$OUT"

echo "screenshot: $OUT"

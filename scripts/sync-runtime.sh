#!/usr/bin/env bash
# Sync the app-runtime prompt-skills (runtime/) from this central repo into a
# consuming Swift app's bundled skills directory. Run from a checkout of this
# repo, OR let the app vendor a copy of this script that points back here.
#
# Usage:
#   scripts/sync-runtime.sh <target-skills-dir>
#
# Example (from InfiniteBrain):
#   ~/Desktop/skills/scripts/sync-runtime.sh \
#       ~/Desktop/InfiniteBrain/Sources/InfiniteBrainCore/Resources/skills
#
# The target dir is REPLACED with the central runtime/ contents, so the app's
# copy is always a faithful mirror of central — author here, sync there.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)/runtime"
[ -d "$SRC" ] || { echo "error: $SRC not found" >&2; exit 1; }

TARGET="${1:?usage: sync-runtime.sh <target-skills-dir>}"
mkdir -p "$TARGET"

# Replace target contents with central runtime/ (rsync --delete keeps it exact).
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete "$SRC"/ "$TARGET"/
else
  rm -rf "${TARGET:?}"/*
  cp -R "$SRC"/. "$TARGET"/
fi
echo "synced $(ls "$SRC" | wc -l | tr -d ' ') runtime skills → $TARGET"

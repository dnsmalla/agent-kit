#!/usr/bin/env bash
# Sync the agent-loop domain tool definitions (agent-tools/) from this central
# repo into a consuming TS agent-loop app's internal skills directory. Run from
# a checkout of this repo, OR let the app vendor a copy of this script that
# points back here.
#
# Usage:
#   scripts/sync-agent-tools.sh <target-skills-dir>
#
# Example (from the meet-notes/llm-ide extension):
#   ~/skills/scripts/sync-agent-tools.sh \
#       ~/Desktop/meet-notes/extension/llm_agent/internal/skills
#
# The target dir is REPLACED with the central agent-tools/ contents, so the
# app's copy is always a faithful mirror of central — author here, sync there.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)/agent-tools"
[ -d "$SRC" ] || { echo "error: $SRC not found" >&2; exit 1; }

TARGET="${1:?usage: sync-agent-tools.sh <target-skills-dir>}"
mkdir -p "$TARGET"

# Replace target contents with central agent-tools/. Both paths delete the same
# set (dotfiles and app-local files included), so the result never depends on
# whether rsync is installed.
if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete "$SRC"/ "$TARGET"/
else
  find "${TARGET:?}" -mindepth 1 -delete
  cp -R "$SRC"/. "$TARGET"/
fi
echo "synced $(ls "$SRC" | wc -l | tr -d ' ') agent-tool definitions → $TARGET"

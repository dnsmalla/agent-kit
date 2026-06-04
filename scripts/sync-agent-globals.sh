#!/usr/bin/env bash
# Sync the always-on agent-loop GLOBAL tool definitions (agent-globals/) from
# this central repo into a consuming agent-loop app's "global" skills dir.
#
# Unlike sync-agent-tools.sh (which mirrors a whole dir with --delete), this
# copies ONLY the central .md tool definitions, leaving app-local files in the
# target untouched — a consuming app keeps its own prompt.md / compose-prompt
# helpers alongside the synced definitions.
#
# Usage:
#   scripts/sync-agent-globals.sh <target-global-skills-dir>
#
# Example (from the meet-notes/llm-ide extension):
#   ~/Desktop/skills/scripts/sync-agent-globals.sh \
#       ~/Desktop/meet-notes/extension/llm_agent/global
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)/agent-globals"
[ -d "$SRC" ] || { echo "error: $SRC not found" >&2; exit 1; }

TARGET="${1:?usage: sync-agent-globals.sh <target-global-skills-dir>}"
mkdir -p "$TARGET"

n=0
for f in "$SRC"/*.md; do
  [ -e "$f" ] || continue
  cp "$f" "$TARGET/$(basename "$f")"
  n=$((n + 1))
done
echo "synced $n agent-global tool definitions → $TARGET (app-local files preserved)"

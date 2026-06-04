#!/usr/bin/env bash
# Sync the always-on agent-loop GLOBAL tool definitions (agent-globals/) from
# this central repo into a consuming agent-loop app's "global" skills dir.
#
# Unlike sync-agent-tools.sh (which mirrors a whole dir with --delete), this
# copies ONLY the central .md tool definitions, leaving app-local files in the
# target untouched — a consuming app keeps its own prompt.md / compose-prompt
# helpers alongside the synced definitions.
#
# A sidecar manifest (.synced-agent-globals) records which files this script
# manages, so a def removed from central is pruned from the target on the next
# sync — app-local files (never in the manifest) are never touched.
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
MANIFEST="$TARGET/.synced-agent-globals"

# Prune defs that were synced previously but no longer exist in central.
if [ -f "$MANIFEST" ]; then
  while IFS= read -r old; do
    [ -n "$old" ] || continue
    if [ ! -e "$SRC/$old" ] && [ -e "$TARGET/$old" ]; then
      rm -f "$TARGET/$old"
      echo "pruned stale agent-global: $old"
    fi
  done < "$MANIFEST"
fi

# Copy current central defs and record the manifest (managed files only).
: > "$MANIFEST"
n=0
for f in "$SRC"/*.md; do
  [ -e "$f" ] || continue
  b="$(basename "$f")"
  cp "$f" "$TARGET/$b"
  echo "$b" >> "$MANIFEST"
  n=$((n + 1))
done
echo "synced $n agent-global tool definitions → $TARGET (app-local files preserved)"

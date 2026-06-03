#!/usr/bin/env bash
# Link the central skills into a target project's tool directories.
#
# For Claude Code, prefer the plugin marketplace (see README). Use this script
# for tools that don't read the marketplace (Codex, Cursor, .agents), or when
# you want every tool pointed at the SAME central clone with zero copies.
#
# Each <tool>/skills/<name> becomes a RELATIVE symlink into this repo's skills/,
# so there is exactly one physical copy (this clone) and nothing drifts.
#
# Usage:
#   scripts/link-skills.sh <target-project-dir> [tool ...]
#   # tools default to: claude codex cursor agents
#
# Examples:
#   scripts/link-skills.sh ~/Desktop/InfiniteBrain
#   scripts/link-skills.sh ~/Desktop/meet-notes claude codex
set -euo pipefail

SKILLS_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)/skills"
[ -d "$SKILLS_ROOT" ] || { echo "error: $SKILLS_ROOT not found" >&2; exit 1; }

TARGET="${1:?usage: link-skills.sh <target-project-dir> [tool ...]}"
shift || true
TARGET="$(cd "$TARGET" && pwd -P)"
TOOLS=("$@"); [ ${#TOOLS[@]} -eq 0 ] && TOOLS=(claude codex cursor agents)

declare -A DIR=( [claude]=".claude/skills" [codex]=".codex/skills" \
                 [cursor]=".cursor/skills" [agents]=".agents/skills" )

for tool in "${TOOLS[@]}"; do
  sub="${DIR[$tool]:-}"
  [ -n "$sub" ] || { echo "skip unknown tool: $tool" >&2; continue; }
  dest="$TARGET/$sub"
  mkdir -p "$dest"
  linked=0
  for skill in "$SKILLS_ROOT"/*/; do
    name="$(basename "$skill")"
    rel="$(python3 -c 'import os,sys; print(os.path.relpath(sys.argv[1], sys.argv[2]))' "$skill" "$dest")"
    ln -sfn "$rel" "$dest/$name"
    linked=$((linked+1))
  done
  echo "linked $linked skills → $sub"
done
echo "done. Target now points at the central skills clone — remove any old copied skill folders there."

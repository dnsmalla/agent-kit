#!/usr/bin/env bash
# Unified front-door for the app-embedded skill families.
#
# These families (runtime/ Swift prompt-skills, agent-tools/ + agent-globals/ TS
# tool defs) are BUNDLED into the consuming app, so they're synced as committed
# copies — unlike the Claude Code `skills/` family, which is symlinked via
# install.sh / served by the plugin marketplace. See docs/CONSUMERS_PLAN.md.
#
# Usage:
#   scripts/sync.sh <family> <target-dir>
#     family ∈ runtime | agent-tools | agent-globals
#
# Examples:
#   scripts/sync.sh runtime       ~/Desktop/InfiniteBrain/Sources/InfiniteBrainCore/Resources/skills
#   scripts/sync.sh agent-tools   ~/Desktop/meet-notes/extension/llm_agent/internal/skills
#   scripts/sync.sh agent-globals ~/Desktop/meet-notes/extension/llm_agent/global
#
# Pinning: this script syncs whatever is checked out in THIS repo. Consumers that
# want reproducible builds resolve a pinned ref before calling it (see each
# consumer's sync-skills.sh `SKILLS_REF` support) and record the synced SHA in a
# `.skills-lock` next to the target.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"

family="${1:-}"
target="${2:-}"
if [ -z "$family" ] || [ -z "$target" ]; then
  sed -n '2,21p' "$0"; exit 2
fi

case "$family" in
  runtime)       script="$HERE/sync-runtime.sh" ;;
  agent-tools)   script="$HERE/sync-agent-tools.sh" ;;
  agent-globals) script="$HERE/sync-agent-globals.sh" ;;
  *) echo "error: unknown family '$family' (use runtime|agent-tools|agent-globals)" >&2; exit 2 ;;
esac
[ -x "$script" ] || [ -f "$script" ] || { echo "error: $script not found" >&2; exit 1; }

bash "$script" "$target"
echo "synced '$family' (central @ $(git -C "$HERE/.." rev-parse --short HEAD 2>/dev/null || echo '?'))"

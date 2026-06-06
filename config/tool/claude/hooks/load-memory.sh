#!/usr/bin/env bash
# SessionStart hook — surface auto-system project memory into the session.
#
# Post env_setting→kit cutover, project memory is owned by auto-system under
# .auto_system/memory/ (authoritative snapshot in facts.md), with the code/text
# index living in graph-kit (.graphkit/blueprint.json). This hook replaces the
# retired .env_setting/modules/claude_code/hooks/load-memory.sh by reading the
# same facts from their new home.
#
# Contract: print context to stdout; NEVER block a session. Always exit 0.
set -u

root="${CLAUDE_PROJECT_DIR:-$PWD}"
mem="$root/.auto_system/memory"

[ -d "$mem" ] || exit 0

emit() {
    local f="$1" label="$2"
    [ -f "$f" ] || return 0
    # Skip placeholder-only files (auto-system writes a stub before first refresh).
    grep -q '[^[:space:]]' "$f" 2>/dev/null || return 0
    printf '\n===== %s (%s) =====\n' "$label" "${f#$root/}"
    cat "$f"
}

echo "# Auto-system project memory (read first; see the use-memory protocol)"
emit "$mem/facts.md"       "Project facts"
emit "$mem/preferences.md" "Preferences"
emit "$mem/skill-affinity.md" "Skill affinity"
emit "$mem/activity.md"    "Recent activity"

exit 0

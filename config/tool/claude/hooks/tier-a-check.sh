#!/usr/bin/env bash
# PreToolUse(Write|Edit) hook — Tier-A reflex reminder.
#
# Replaces the retired .env_setting/modules/claude_code/hooks/tier-a-check.sh.
# When an edit targets scaffold / parity / multi-platform / blueprint paths,
# remind the agent to load Tier-A context first (per CLAUDE.md "Tier-A reflex"
# and orchestration_policy §0): AGENT_GUIDE.md → .auto_system/system.yaml →
# .cursor/rules/agent-routing.mdc → matching SKILL.md.
#
# Contract: warning-only by default — the reminder goes to stderr (which Claude
# Code surfaces) and the edit proceeds (exit 0). Set TIER_A_BLOCK=1 to enforce:
# a matching path then exits 2, which blocks the Write/Edit until Tier-A is read.
set -u

# PreToolUse delivers the tool call as JSON on stdin; pull out the target path.
payload="$(cat 2>/dev/null || true)"
file_path="$(
    printf '%s' "$payload" | python3 -c '
import json, sys
try:
    d = json.load(sys.stdin)
    print(d.get("tool_input", {}).get("file_path", ""))
except Exception:
    print("")
' 2>/dev/null
)"

[ -n "$file_path" ] || exit 0

# Tier-A applies to platform scaffolds, cross-platform parity, the blueprint,
# the controller entrypoint, and the generated guide.
case "$file_path" in
    apps/*|*/apps/*|services/*|*/services/*|*system.yaml|*AGENT_GUIDE.md|*sc.sh|*agent-routing.mdc)
        printf '%s\n' \
"⚠ Tier-A reflex: '$file_path' touches scaffold/parity/multi-platform/blueprint territory.
  Before editing, confirm you have read (in order): AGENT_GUIDE.md →
  .auto_system/system.yaml → .cursor/rules/agent-routing.mdc → the matching SKILL.md.
  State which active stacks and cascade phase apply, then proceed. (/tier-a loads this.)" >&2
        if [ "${TIER_A_BLOCK:-0}" = "1" ]; then
            # Acknowledgment path: after actually reading the Tier-A docs, touch
            # .auto_system/.tier-a-ack to unblock edits (valid 8 hours) so the
            # block is a read-the-docs gate, not an all-or-nothing freeze.
            ack="${CLAUDE_PROJECT_DIR:-.}/.auto_system/.tier-a-ack"
            if [ -f "$ack" ] && [ -n "$(find "$ack" -mmin -480 2>/dev/null)" ]; then
                exit 0
            fi
            exit 2
        fi
        ;;
esac

exit 0

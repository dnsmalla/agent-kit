#!/usr/bin/env bash
# rtk plugin hook contract: rewrite through rtk, never auto-approve.
#
# rtk's own hook answers `"permissionDecision":"allow"`, which would skip the
# user's permission prompts for every command it rewrites (`git push --force`
# included). The plugin's wrapper must keep the rewrite and drop that allow,
# fail safe (send nothing) on an answer it cannot clean, pass stricter
# decisions through, and stay silent without an rtk binary.
#
# Uses a fake `rtk` on PATH, so it needs no real rtk install.
# Run: bash tests/rtk_plugin.sh   (from the kit root or tests/)
set -u

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HOOK="$KIT_ROOT/plugins/rtk/hooks/rtk-rewrite.sh"
WORK="$(mktemp -d)" || exit 1   # an empty WORK would write the fake rtk to /bin
trap 'rm -rf "$WORK"' EXIT

fail=0
err() { printf 'FAIL: %s\n' "$*" >&2; fail=1; }

# fake_rtk <stdout> — an `rtk` that prints <stdout> for `rtk hook claude`.
fake_rtk() {
  mkdir -p "$WORK/bin"
  printf '#!/bin/sh\ncat >/dev/null\nprintf %%s %s\n' "$(printf '%s' "$1" | sed "s/'/'\\\\''/g; s/^/'/; s/\$/'/")" >"$WORK/bin/rtk"
  chmod +x "$WORK/bin/rtk"
}
run_hook() {   # isolated HOME so a real ~/.local/bin/rtk is never picked up
  printf '%s' '{"tool_name":"Bash","tool_input":{"command":"git status"}}' \
    | env -i HOME="$WORK/home" PATH="$WORK/bin:/usr/bin:/bin" /bin/sh "$HOOK"
}

# 1. rtk's real shape: the allow and its reason are removed, the rewrite kept.
fake_rtk '{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecisionReason":"RTK auto-rewrite","updatedInput":{"command":"rtk git status"},"permissionDecision":"allow"}}'
out=$(run_hook)
case "$out" in *permissionDecision*) err "allow survived: $out" ;; esac
case "$out" in *'"updatedInput":{"command":"rtk git status"}'*) ;; *) err "rewrite lost: $out" ;; esac
printf '%s' "$out" | python3 -c 'import json,sys; json.load(sys.stdin)' 2>/dev/null || err "not valid JSON: $out"

# 2. Decision first in the object: still clean, still valid.
fake_rtk '{"hookSpecificOutput":{"permissionDecision":"allow","hookEventName":"PreToolUse","updatedInput":{"command":"rtk ls"}}}'
out=$(run_hook)
case "$out" in *permissionDecision*) err "allow survived (decision first): $out" ;; esac
printf '%s' "$out" | python3 -c 'import json,sys; json.load(sys.stdin)' 2>/dev/null || err "not valid JSON (decision first): $out"

# 3. An allow it cannot remove cleanly (spaced JSON): send nothing at all.
fake_rtk '{"hookSpecificOutput": {"permissionDecision": "allow", "updatedInput": {"command": "rtk git push"}}}'
out=$(run_hook)
[ -z "$out" ] || err "unrecognised allow must yield no output, got: $out"

# 4. A stricter decision passes through unchanged.
deny='{"hookSpecificOutput":{"hookEventName":"PreToolUse","permissionDecision":"deny","permissionDecisionReason":"use rtk"}}'
fake_rtk "$deny"
out=$(run_hook)
[ "$out" = "$deny" ] || err "deny must pass through, got: $out"

# 5. No rtk anywhere: exit 0, no output — the command runs unchanged.
#    The hook also tries system install paths, so point those at WORK: a real
#    rtk on this machine must not answer.
rm -rf "${WORK:?}/bin"
sed "s#\"/opt/#\"$WORK/opt/#; s#\"/usr/local/#\"$WORK/usr/local/#" "$HOOK" >"$WORK/hook.sh"
HOOK="$WORK/hook.sh"
out=$(run_hook); status=$?
[ "$status" -eq 0 ] && [ -z "$out" ] || err "without rtk: status=$status out=$out"

# 6. The plugin is listed in the marketplace and its hook points at the wrapper.
python3 - "$KIT_ROOT" <<'PY' || err "manifest wiring"
import json, sys, pathlib
root = pathlib.Path(sys.argv[1])
mp = json.loads((root / ".claude-plugin/marketplace.json").read_text())
entry = next(p for p in mp["plugins"] if p["name"] == "rtk")
assert entry["source"] == "./plugins/rtk", entry
hooks = json.loads((root / "plugins/rtk/hooks/hooks.json").read_text())["hooks"]["PreToolUse"]
assert hooks[0]["matcher"] == "Bash"
# Through `sh`: a zip / upload / copy that drops the executable bit must not
# turn the hook into a silent "permission denied".
assert hooks[0]["hooks"][0]["command"] == 'sh "${CLAUDE_PLUGIN_ROOT}/hooks/rtk-rewrite.sh"'
assert json.loads((root / "plugins/rtk/.claude-plugin/plugin.json").read_text())["name"] == "rtk"
PY

[ "$fail" -eq 0 ] && echo "✓ rtk plugin hook contract holds"
exit "$fail"

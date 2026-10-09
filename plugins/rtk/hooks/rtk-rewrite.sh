#!/bin/sh
# PreToolUse hook for Bash: hand the tool call (JSON on stdin) to `rtk hook
# claude`, which answers with the rewritten command (`git status` ->
# `rtk git status`).
#
# rtk's answer also carries `"permissionDecision":"allow"`, which would
# auto-approve every command it rewrites — `git push --force` included — and
# skip Claude Code's permission prompts and LLM-IDE's approval cards. That
# decision is removed here: with `permissionDecision` omitted, the rewritten
# input still applies and goes through the normal permission flow. A stricter
# decision (ask / deny) passes through untouched. If the answer's shape is not
# the one this expects, no rewrite is sent at all — saving tokens is never
# worth approving a command by accident.
#
# Hooks often run with a minimal PATH (GUI apps, servers), so rtk's usual
# install locations are tried too. Without rtk: exit 0, no output, the
# command runs unchanged.
rtk_bin=""
for candidate in "$(command -v rtk 2>/dev/null)" \
                 "$HOME/.local/bin/rtk" "/opt/homebrew/bin/rtk" "/usr/local/bin/rtk" "$HOME/.cargo/bin/rtk"; do
  if [ -n "$candidate" ] && [ -x "$candidate" ]; then rtk_bin="$candidate"; break; fi
done
if [ -z "$rtk_bin" ]; then
  cat >/dev/null
  exit 0
fi

answer=$("$rtk_bin" hook claude 2>/dev/null) || exit 0
case "$answer" in
  *'"permissionDecision":"allow"'*)
    answer=$(printf '%s' "$answer" | sed -e 's/"permissionDecisionReason":"[^"]*",\{0,1\}//' \
                                          -e 's/,\{0,1\}"permissionDecision":"allow"//' \
                                          -e 's/{,/{/')
    ;;
esac
# Whatever the formatting, an allow that is still there is never sent.
if printf '%s' "$answer" | grep -Eq '"permissionDecision"[[:space:]]*:[[:space:]]*"allow"'; then
  exit 0
fi
printf '%s\n' "$answer"
exit 0

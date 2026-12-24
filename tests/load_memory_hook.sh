#!/usr/bin/env bash
# SessionStart memory hook contract: return at once, refresh the graph in the
# background behind a lock, print real memory and no template text.
#
# Uses a throwaway project with a fake graph CLI, run under /bin/bash (3.2 on
# macOS). Needs node. Run: bash tests/load_memory_hook.sh
set -u

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HOOK="${HOOK:-$KIT_ROOT/config/tool/claude/hooks/load-memory.sh}"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/load-memory.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT

fail=0
err() { printf 'FAIL: %s\n' "$*" >&2; fail=1; }

P="$WORK/project"; MEM="$P/.auto_system/memory"; GK="$P/.graphkit"
CLI="$P/.auto_system_engine/.graph-kit/typescript/dist/src/cli.js"
mkdir -p "$MEM" "$GK" "$(dirname "$CLI")"

# Fake refresh: logs its pid, waits FAKE_MS, then writes a valid graph.json.
cat >"$CLI" <<'JS'
const fs = require("fs"), path = require("path");
const out = process.argv[process.argv.indexOf("--out") + 1];
fs.appendFileSync(path.join(out, "started"), process.pid + "\n");
setTimeout(() => {
    fs.writeFileSync(path.join(out, "graph.json"), '{"nodes":[{"kind":"doc"}],"edges":[]}');
    fs.appendFileSync(path.join(out, "done"), "x\n");
}, Number(process.env.FAKE_MS || 0));
JS

# The store's templates, as `memory init` writes them.
cat >"$MEM/facts.md" <<'MD'
# Project facts

Derived snapshot, overwritten on every `master.sh memory refresh`. Do not hand-edit —
edits are lost on the next refresh.

_(run `./master.sh memory refresh` to populate)_
MD
cat >"$MEM/preferences.md" <<'MD'
# Preferences

Key/value settings for this project/user that don't belong in `system.yaml`. Read
by agents to avoid re-asking about stable conventions.

Common keys:
- `package-manager` — "npm" | "pnpm" | "yarn" | "bun"
- `deploy-target` — "fly" | "k8s" | "railway" | "render" | "ecs"
- `editor` — "cursor" | "claude-code" | "codex"
- `test-runner` — "vitest" | "jest" | "node-test"

MD
cat >"$MEM/skill-affinity.md" <<'MD'
# Skill affinity

Rank-ordered list of skills that have fired in this repo. Agents use this to bias
which skill descriptions they load first at session start (common skills → high
priority). Top 20 only.

MD
printf '# Activity journal\n\n' >"$MEM/activity.md"

# Command substitution waits for stdout to close, as Claude Code does.
run_hook() { CLAUDE_PROJECT_DIR="$P" /bin/bash "$HOOK" 2>&1; }
# wait_for <test expression...> — poll up to 15 s.
wait_for() { local i=0; while ! test "$@"; do i=$((i+1)); [ "$i" -gt 150 ] && return 1; sleep 0.1; done; }
reset_gk() { rm -rf "${GK:?}"; mkdir -p "$GK"; }

# 1. Placeholder-only files print nothing.
out=$(run_hook) || err "non-zero exit on stubs"
case "$out" in *'===== Project facts'*|*'===== Preferences'*|*'===== Skill'*|*'Common keys'*) err "stub printed: $out" ;; esac
wait_for -s "$GK/done" || err "first refresh never completed"
wait_for ! -e "$GK/.refresh.lock" || err "first lock not released"

# 2. A slow refresh does not delay the hook, completes, and releases the lock.
reset_gk
start=$SECONDS
FAKE_MS=6000 run_hook >/dev/null || err "non-zero exit"
[ $((SECONDS - start)) -lt 4 ] || err "hook waited for the refresh: $((SECONDS - start))s"
wait_for -s "$GK/done" || err "background refresh never completed"
wait_for ! -e "$GK/.refresh.lock" || err "lock not released"

# 3. A recent graph.json is not rebuilt.
rm -f "$GK/started"
run_hook >/dev/null; sleep 1
[ ! -e "$GK/started" ] || err "refreshed again although graph.json is fresh"

# 4. A fresh lock prevents a second run.
reset_gk; mkdir "$GK/.refresh.lock"
run_hook >/dev/null; sleep 1
[ ! -e "$GK/started" ] || err "ran despite a fresh lock"

# 5. A stale lock is cleared.
touch -t 200001010000 "$GK/.refresh.lock"
run_hook >/dev/null
wait_for -s "$GK/done" || err "stale lock not cleared"
wait_for ! -e "$GK/.refresh.lock" || err "lock not released after stale one"

# 6. The refresh has its own process group; killing it still releases the lock.
reset_gk
FAKE_MS=12000 run_hook >/dev/null
wait_for -s "$GK/started" || err "refresh did not start"
pid=$(head -n 1 "$GK/started")
pgid=$(ps -o pgid= -p "${pid:-0}" | tr -d ' ')
if [ -z "$pgid" ] || [ "$pgid" = "$(ps -o pgid= -p $$ | tr -d ' ')" ]; then
  err "refresh has no process group of its own"
  wait_for -s "$GK/done"
else
  kill -TERM -- "-$pgid"
  wait_for ! -e "$GK/.refresh.lock" || err "lock left after SIGTERM"
fi

# 7. A crashing refresh releases the lock.
reset_gk; cp "$CLI" "$WORK/cli.bak"
printf 'require("fs").writeFileSync(process.argv[process.argv.indexOf("--out")+1]+"/started","1");process.exit(1)\n' >"$CLI"
run_hook >/dev/null
wait_for -e "$GK/started" || err "crashing refresh did not start"
wait_for ! -e "$GK/.refresh.lock" || err "lock left after a crash"
cp "$WORK/cli.bak" "$CLI"

# 8. Real entries are printed, template help is not, repeats collapse.
reset_gk; mkdir "$GK/.refresh.lock"   # no refresh from here on
printf '\nLast refreshed: today\n## Project\n- name: demo\n' >>"$MEM/facts.md"
printf -- '- `editor` = "vim"\nhand-written note\n' >>"$MEM/preferences.md"
printf -- '- `code-review` — 3 fires\n' >>"$MEM/skill-affinity.md"
cat >>"$MEM/activity.md" <<'MD'
- [2026-01-01T00:00:00Z] **compliance: FAIL (2)** — a; b
- [2026-01-02T00:00:00Z] **compliance: PASS**
- [2026-01-03T00:00:00Z] **compliance: PASS**
- [2026-01-04T00:00:00Z] **compliance: PASS**
- [2026-01-05T00:00:00Z] **compliance: FAIL (2)** — a; b
- [2026-01-06T00:00:00Z] **compliance: FAIL (2)** — a; c
MD
out=$(run_hook)
for want in '- name: demo' 'Last refreshed: today' '- `editor` = "vim"' 'hand-written note' \
    '- `code-review` — 3 fires' '[2026-01-01T00:00:00Z] **compliance: FAIL (2)** — a; b' \
    '[2026-01-04T00:00:00Z] **compliance: PASS** (x3 in a row)' \
    '[2026-01-05T00:00:00Z] **compliance: FAIL (2)** — a; b' \
    '[2026-01-06T00:00:00Z] **compliance: FAIL (2)** — a; c'; do
  case "$out" in *"$want"*) ;; *) err "missing: $want" ;; esac
done
case "$out" in *'Common keys'*) err "template help printed beside real entries" ;; esac
case "$out" in *2026-01-02*) err "repeated lines not collapsed" ;; esac

# 9. index.md is advertised only when small.
echo '{"nodes":[],"edges":[]}' >"$GK/graph.json"
echo small >"$GK/index.md"
case "$(run_hook)" in *'Doc index'*) ;; *) err "small index.md not advertised" ;; esac
head -c 200000 /dev/zero >"$GK/index.md"
out=$(run_hook)
case "$out" in *'Doc index'*) err "big index.md advertised" ;; esac
case "$out" in *'memory graph show'*) ;; *) err "query commands lost" ;; esac

# 10. Corrupt graph.json: exit 0, memory still printed, no error text.
printf '{"nodes":[' >"$GK/graph.json"
out=$(run_hook); status=$?
[ "$status" -eq 0 ] || err "corrupt graph.json: exit $status"
case "$out" in *'- name: demo'*) ;; *) err "memory lost with corrupt graph.json" ;; esac
case "$out" in *Error*) err "error text printed: $out" ;; esac

[ "$fail" -eq 0 ] && echo "load-memory hook: all checks passed"
exit "$fail"

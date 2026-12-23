#!/usr/bin/env bash
# SessionStart hook — surface auto-system project memory into the session.
#
# Post env_setting→kit cutover, project memory is owned by auto-system under
# .auto_system/memory/ (authoritative snapshot in facts.md), with the code/text
# index living in graph-kit (.graphkit/). This hook:
#   1. prints facts/preferences/skill-affinity minus the store's template text
#      (nothing at all when that is all there is), and only the tail of the
#      rolling activity journal (the full 100-entry log dominated the payload)
#   2. prints a compact graph summary so agents query the graph on demand
#      (./master.sh memory graph …) instead of receiving everything up front
#   3. starts an incremental GraphKit refresh in the background for the next
#      session. It takes ~10s (the code scan re-runs), which is the hook's
#      timeout, and a timed-out hook loses the memory payload above too.
#
# Contract: print context to stdout; NEVER block a session. Always exit 0.
set -u

root="${CLAUDE_PROJECT_DIR:-$PWD}"
mem="$root/.auto_system/memory"
gk_cli=""
for _c in \
  "$root/.auto_system_engine/.graph-kit/typescript/dist/src/cli.js" \
  "$root/.system-controller/submodules/.auto_system_engine/.graph-kit/typescript/dist/src/cli.js" \
  "$root/.auto_system/.graph-kit/typescript/dist/src/cli.js"; do
  [ -f "$_c" ] && gk_cli="$_c" && break
done

[ -d "$mem" ] || exit 0

# The store's template lines (engine core/src/memory/store.ts), matched whole:
# they carry no information. Anything else is printed, so if a template changes
# upstream the worst case is that its boilerplate shows up again.
# (read, not $(cat <<EOF): bash 3.2 misparses quotes and backticks there.)
IFS= read -r -d '' stub <<'EOF' || true
# Project facts
Derived snapshot, overwritten on every `master.sh memory refresh`. Do not hand-edit —
edits are lost on the next refresh.
_(run `./master.sh memory refresh` to populate)_
<!-- refreshed by `master.sh memory refresh` — do not hand-edit -->
# Preferences
Key/value settings for this project/user that don't belong in `system.yaml`. Read
by agents to avoid re-asking about stable conventions.
Common keys:
- `package-manager` — "npm" | "pnpm" | "yarn" | "bun"
- `deploy-target` — "fly" | "k8s" | "railway" | "render" | "ecs"
- `editor` — "cursor" | "claude-code" | "codex"
- `test-runner` — "vitest" | "jest" | "node-test"
# Skill affinity
Rank-ordered list of skills that have fired in this repo. Agents use this to bias
which skill descriptions they load first at session start (common skills → high
priority). Top 20 only.
_no skills recorded yet — update by calling `memory record-skill <name>` on each fire._
EOF
stub="${stub%$'\n'}"

emit() {
    local f="$1" label="$2" body
    [ -f "$f" ] || return 0
    body="$(grep -vxF -e "$stub" "$f" | cat -s)"
    [[ "$body" =~ [^[:space:]] ]] || return 0
    printf '\n===== %s (%s) =====\n%s\n' "$label" "${f#"$root"/}" "$body"
}

emit_tail() {
    local f="$1" label="$2" n="$3"
    [ -f "$f" ] || return 0
    grep -q '^- ' "$f" 2>/dev/null || return 0
    local total
    total="$(grep -c '^- ' "$f")"
    [ "$total" -lt "$n" ] && n="$total"
    printf '\n===== %s (%s, last %s of %s entries) =====\n' \
        "$label" "${f#$root/}" "$n" "$total"
    # A run of entries differing only in timestamp prints once: latest + count.
    grep '^- ' "$f" | tail -n "$n" | awk '
        function out() { print line (c > 1 ? " (x" c " in a row)" : "") }
        { m = $0; sub(/^- \[[^]]*\] /, "", m) }
        NR > 1 && m != prev { out(); c = 0 }
        { prev = m; line = $0; c++ }
        END { if (NR) out() }'
}

echo "# Auto-system project memory (read first; see the use-memory protocol)"
emit "$mem/facts.md"       "Project facts"
emit "$mem/preferences.md" "Preferences"
emit "$mem/skill-affinity.md" "Skill affinity"
emit_tail "$mem/activity.md" "Recent activity" 12

# --- compact graph summary (the index itself stays on disk; query on demand).
#     Counts are from the previous refresh — at most one session stale. ---
if command -v node >/dev/null 2>&1 && { [ -f "$root/.graphkit/graph.json" ] || [ -f "$root/.graphkit/blueprint.json" ]; }; then
    node - "$root/.graphkit" <<'EOF' 2>/dev/null || true
const fs = require("fs"), path = require("path");
const dir = process.argv[2];
const count = (file) => {
    const doc = JSON.parse(fs.readFileSync(path.join(dir, file), "utf8"));
    const kinds = {};
    for (const n of doc.nodes) {
        const k = (n.metadata && n.metadata.blueprintType) || n.kind;
        kinds[k] = (kinds[k] || 0) + 1;
    }
    const top = Object.entries(kinds).sort((a, b) => b[1] - a[1])
        .map(([k, v]) => `${k}:${v}`).join(" ");
    return `${doc.nodes.length} nodes, ${doc.edges.length} edges — ${top}`;
};
console.log("\n===== GraphKit memory index (.graphkit/, local) =====");
try { console.log(`docs/skills/code graph: ${count("graph.json")}`); } catch {}
try { console.log(`blueprint graph:        ${count("blueprint.json")}`); } catch {}
console.log("Query instead of grepping prose: ./master.sh memory graph show | list <type> | edges <id> | related <id>");
// On a large repo the index runs to megabytes: only point at a readable one.
try { if (fs.statSync(path.join(dir, "index.md")).size < 100 * 1024) console.log("Doc index for skimming: .graphkit/index.md"); } catch {}
EOF
fi

# --- incremental graph refresh, detached (see header). Best-effort;
#     never build here — install/sync own the first build. ---
if command -v node >/dev/null 2>&1 && [ -f "$gk_cli" ] && [ -d "$root/.graphkit" ]; then
    gk_args=("$root" --out "$root/.graphkit" --code "$root")
    skills_dir=""
for _d in "$root/.skills/skills" "$root/.system-controller/submodules/.skills/skills"; do
  [ -d "$_d" ] && skills_dir="$_d" && break
done
    [ -d "$skills_dir" ] && gk_args+=(--skills "$skills_dir")
    lock="$root/.graphkit/.refresh.lock"
    # Refreshed under 5 minutes ago: not worth another scan.
    [ -n "$(find "$root/.graphkit/graph.json" -mmin -5 2>/dev/null)" ] && exit 0
    # The lock stops two sessions writing .graphkit at once. SIGKILL or a power
    # cut leaves it behind, so an old one is cleared or refreshes stop for good.
    find "$lock" -maxdepth 0 -mmin +30 -exec rmdir {} \; 2>/dev/null
    if mkdir "$lock" 2>/dev/null; then
        set -m  # own process group: a signal aimed at the hook's group misses it
        # Every stream redirected: Claude Code waits for the hook's stdout to close.
        # A signal trap waits for node to end, then EXIT releases the lock.
        ( trap 'rmdir "$lock"' EXIT; trap 'exit 1' HUP INT TERM
          node "$gk_cli" update "${gk_args[@]}" ) </dev/null >/dev/null 2>&1 &
    fi
fi

exit 0

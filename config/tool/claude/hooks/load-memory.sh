#!/usr/bin/env bash
# SessionStart hook — surface auto-system project memory into the session.
#
# Post env_setting→kit cutover, project memory is owned by auto-system under
# .auto_system/memory/ (authoritative snapshot in facts.md), with the code/text
# index living in graph-kit (.graphkit/). This hook:
#   1. prints facts/preferences/skill-affinity in full, but only the tail of the
#      rolling activity journal (the full 100-entry log dominated the payload)
#   2. prints a compact graph summary so agents query the graph on demand
#      (./master.sh memory graph …) instead of receiving everything up front
#   3. LAST, incrementally refreshes the GraphKit index for the next session
#      (docs are content-hash cached; the code scan re-runs, so this is the
#      step most likely to be slow — ordering it last means a hook timeout can
#      only cost graph freshness, never the memory payload above)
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

emit() {
    local f="$1" label="$2"
    [ -f "$f" ] || return 0
    # Skip placeholder-only files (auto-system writes a stub before first refresh).
    grep -q '[^[:space:]]' "$f" 2>/dev/null || return 0
    printf '\n===== %s (%s) =====\n' "$label" "${f#$root/}"
    cat "$f"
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
    grep '^- ' "$f" | tail -n "$n"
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
console.log("Doc index for skimming: .graphkit/index.md");
EOF
fi

# --- incremental graph refresh, last on purpose (see header). Best-effort;
#     never build here — install/sync own the first build. ---
if command -v node >/dev/null 2>&1 && [ -f "$gk_cli" ] && [ -d "$root/.graphkit" ]; then
    gk_args=("$root" --out "$root/.graphkit" --code "$root")
    skills_dir=""
for _d in "$root/.skills/skills" "$root/.system-controller/submodules/.skills/skills"; do
  [ -d "$_d" ] && skills_dir="$_d" && break
done
    [ -d "$skills_dir" ] && gk_args+=(--skills "$skills_dir")
    node "$gk_cli" update "${gk_args[@]}" >/dev/null 2>&1 || true
fi

exit 0

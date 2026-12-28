#!/usr/bin/env bash
# Validate every skill definition in this repo BEFORE it reaches a consuming
# app. Dependency-free (bash only) so it runs anywhere, including CI.
#
# Mirrors the consuming runtime's rules so a malformed skill is caught here
# instead of being silently dropped at load time in an app:
#   agent-tools/ + agent-globals/ (flat .md): frontmatter with `name`,
#       `kind` ∈ {read,write}, schema `type:` ∈ {string,number,boolean,string[],object},
#       and ≤ 32 KB.
#   skills/*/SKILL.md + runtime/*/SKILL.md: frontmatter with `name` + `description`.
#
# Usage:  scripts/validate.sh        (exits non-zero on any failure)
set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
ROOT="$PWD"
MAX_BYTES=32768
errors=0
checked=0

fail() { echo "  ✗ $1"; errors=$((errors + 1)); }

# Extract the YAML frontmatter block (lines between the first two `---`).
frontmatter() {
  awk 'NR==1 && $0=="---" {f=1; next} f && $0=="---" {exit} f {print}' "$1"
}

# True (exit 0) if frontmatter on stdin has a non-empty value for $1 — handles
# both inline (`key: value`) and YAML block scalars (`key:` then indented lines).
has_field() {
  awk -v key="$1" '
    $0 ~ "^" key ":" {
      v = $0; sub("^" key ":[[:space:]]*", "", v)
      if (v ~ /[^[:space:]]/) { ok = 1; exit }
      if ((getline nxt) > 0 && nxt ~ /^[[:space:]]+[^[:space:]]/) { ok = 1; exit }
    }
    END { exit ok ? 0 : 1 }
  '
}

# --- Agent-loop tool families: agent-tools/, agent-globals/ ----------------
for dir in agent-tools agent-globals; do
  [ -d "$ROOT/$dir" ] || continue
  for f in "$ROOT/$dir"/*.md; do
    [ -e "$f" ] || continue
    rel="${f#$ROOT/}"
    base="$(basename "$f")"
    checked=$((checked + 1))

    bytes=$(wc -c < "$f" | tr -d ' ')
    [ "$bytes" -le "$MAX_BYTES" ] || fail "$rel: $bytes bytes exceeds ${MAX_BYTES} cap"

    # _base.md is the fence preamble — pure prose, no frontmatter.
    [ "$base" = "_base.md" ] && continue

    fm="$(frontmatter "$f")"
    [ -n "$fm" ] || { fail "$rel: missing/empty frontmatter"; continue; }
    echo "$fm" | has_field name || fail "$rel: missing 'name'"
    kind="$(echo "$fm" | grep -E '^kind:' | head -1 | sed 's/^kind:[[:space:]]*//;s/[[:space:]]*$//')"
    case "$kind" in
      read|write) ;;
      *) fail "$rel: kind must be read|write (got '${kind:-<none>}')" ;;
    esac
    # Schema arg types (indented `type:` lines).
    while IFS= read -r t; do
      val="$(echo "$t" | sed 's/.*type:[[:space:]]*//;s/[[:space:]]*$//;s/"//g')"
      case "$val" in
        string|number|boolean|"string[]"|object) ;;
        "") ;;
        *) fail "$rel: unsupported schema type '$val'" ;;
      esac
    done < <(echo "$fm" | grep -E '^[[:space:]]+type:')
  done
done

# --- SKILL.md families: skills/, runtime/ ----------------------------------
for dir in skills runtime; do
  [ -d "$ROOT/$dir" ] || continue
  for d in "$ROOT/$dir"/*/; do
    [ -d "$d" ] || continue
    rel="${d#$ROOT/}"
    checked=$((checked + 1))
    skill="$d/SKILL.md"
    [ -f "$skill" ] || { fail "$rel: no SKILL.md"; continue; }
    fm="$(frontmatter "$skill")"
    [ -n "$fm" ] || { fail "${rel}SKILL.md: missing/empty frontmatter"; continue; }
    echo "$fm" | has_field name || fail "${rel}SKILL.md: missing 'name'"
    echo "$fm" | has_field description || fail "${rel}SKILL.md: missing 'description'"
  done
done

# --- Claude subagents ------------------------------------------------------
# Claude Code takes an agent file without `name` as documentation and skips one
# without `description`, silently. A command that dispatches a missing agent
# fails only when someone runs it.
agents="$ROOT/config/tool/claude/agents"
for f in "$agents"/*.md; do
  base="$(basename "$f" .md)"
  [ "$base" = "README" ] && continue
  checked=$((checked + 1))
  fm="$(frontmatter "$f")"
  echo "$fm" | grep -qx "name: $base" || fail "claude/agents/$base.md: 'name' must be '$base'"
  echo "$fm" | has_field description || fail "claude/agents/$base.md: missing 'description'"
  # The main session is the only orchestrator (orchestration_policy §4).
  if echo "$fm" | grep -q '^tools:'; then
    echo "$fm" | grep -qE '^tools:.*\bAgent\b' && fail "claude/agents/$base.md: a specialist must not have the Agent tool"
  else
    echo "$fm" | grep -qE '^disallowedTools:.*\bAgent\b' || fail "claude/agents/$base.md: needs 'disallowedTools: Agent'"
  fi
  # The contract (agents/README.md): model, turn limit, three sections, known verdicts.
  echo "$fm" | has_field model || fail "claude/agents/$base.md: missing 'model'"
  echo "$fm" | grep -qE '^maxTurns: [1-9][0-9]*$' || fail "claude/agents/$base.md: 'maxTurns' must be a number"
  for h in Input Rules Report; do
    grep -qx "## $h" "$f" || fail "claude/agents/$base.md: missing '## $h'"
  done
  verdicts="$(grep -oE '^- `Verdict: [^`]*`' "$f" | sed 's/^- `Verdict: //; s/`$//' | sort -u)"
  [ "$(echo "$verdicts" | grep -c .)" -ge 2 ] || fail "claude/agents/$base.md: the report needs at least two verdicts"
  bad="$(echo "$verdicts" | grep -vxE 'ready|approve|done|pass|needs-decision|changes|fail|blocked' | tr '\n' ' ')"
  [ -z "$bad" ] || fail "claude/agents/$base.md: unknown verdict: $bad"
done
for a in $(grep -rhoE '`Agent [a-z_-]+`' "$ROOT/config/tool/claude/commands" | tr -d '`' | awk '{print $2}' | sort -u); do
  [ -f "$agents/$a.md" ] || fail "a claude command dispatches 'Agent $a', which has no agents/$a.md"
done

# --- Codex agents: generated from the Claude agents -------------------------
if command -v python3 >/dev/null 2>&1; then
  bash "$ROOT/scripts/gen-codex-agents.sh" --check || errors=$((errors + 1))
else
  echo "  ⚠ python3 not found — skipped the Codex agents check"
fi

# --- registry.yaml <-> on-disk consistency ---------------------------------
# Every skills/* and app-family member must have exactly one registry entry,
# and every registry entry must point at an existing path. Keeps the single
# manifest honest. Uses python3 (already a repo dependency) but degrades to a
# warning if absent so the core checks above still gate.
if [ -f "$ROOT/registry.yaml" ]; then
  if command -v python3 >/dev/null 2>&1; then
    reg_out=$(ROOT="$ROOT" python3 - <<'PY'
import os
root = os.environ["ROOT"]
reg = os.path.join(root, "registry.yaml")

def parse_list(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
    return [v.strip('"').strip("'")] if v else []

records, cur, section = [], None, None
for raw in open(reg, encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    if not line.startswith(" "):
        if cur: records.append((section, cur)); cur = None
        key = line.split(":", 1)[0].strip()
        section = key if key in ("skills", "runtime", "agentTools", "agentGlobals") else None
        continue
    if section is None:
        continue
    s = line.strip()
    if s.startswith("- "):
        if cur: records.append((section, cur)); cur = None
        cur = {}
        s = s[2:].strip()
        if s.startswith("{") and s.endswith("}"):          # inline-map form
            for part in s[1:-1].split(","):
                if ":" in part:
                    k, _, v = part.partition(":"); cur[k.strip()] = v.strip()
            records.append((section, cur)); cur = None
            continue
    if cur is None or ":" not in s:
        continue
    k, _, v = s.partition(":")
    k = k.strip()
    cur[k] = parse_list(v) if k in ("tools", "stacks") else v.strip()
if cur: records.append((section, cur))

errs, ids = 0, {}
for section, r in records:
    rid, path = r.get("id"), r.get("path")
    if not rid or not path:
        print(f"  ✗ registry: entry missing id/path in {section}: {r}"); errs += 1; continue
    if rid in ids:
        print(f"  ✗ registry: duplicate id '{rid}' ({section} and {ids[rid]})"); errs += 1
    ids[rid] = section
    full = os.path.join(root, path)
    exists = os.path.isdir(full) if section in ("skills", "runtime") else os.path.isfile(full)
    if not exists:
        print(f"  ✗ registry: '{rid}' path not found: {path}"); errs += 1

reg_paths = {r.get("path") for _, r in records}
# Reverse check: every on-disk family member must have a registry entry, so the
# manifest is the authoritative contract for ALL four families (not just skills/).
for fam_dir, kind in (("skills", "dir"), ("runtime", "dir"),
                      ("agent-tools", "md"), ("agent-globals", "md")):
    d = os.path.join(root, fam_dir)
    if not os.path.isdir(d):
        continue
    for name in sorted(os.listdir(d)):
        if name.startswith("."):  # tool scratch (.claude/, .DS_Store), never a member
            continue
        full = os.path.join(d, name)
        if kind == "dir":
            if not os.path.isdir(full):
                continue
        else:  # flat .md families; _base.md is the fence preamble, not a tool
            if not name.endswith(".md") or name == "_base.md":
                continue
        if os.path.join(fam_dir, name) not in reg_paths:
            print(f"  ✗ registry: {fam_dir}/{name} has no registry entry"); errs += 1
print(errs)
PY
)
    reg_msg="$(echo "$reg_out" | sed '$d')"
    reg_n="$(echo "$reg_out" | tail -1)"
    [ -n "$reg_msg" ] && echo "$reg_msg"
    case "$reg_n" in (*[!0-9]*|"") reg_n=1;; esac
    errors=$((errors + reg_n))
    checked=$((checked + 1))
  else
    echo "  ⚠ python3 not found — skipped registry.yaml consistency check"
  fi
fi

# --- frontmatter must parse as YAML, not merely look like it ---------------
# The awk checks above are text matching: `description: contract-first: spec …`
# satisfies them. Every CONSUMER (llm-ide's skill catalog, the agent loader)
# parses the block with a real YAML parser, which rejects an unquoted plain
# scalar containing ": " and falls back to an EMPTY description — the skill
# then appears in catalogs with nothing describing it. Two skills shipped that
# way before this check existed. python3, warning-only if absent, like the
# registry check above.
if command -v python3 >/dev/null 2>&1; then
  fm_out=$(ROOT="$ROOT" python3 - <<'FMPY'
import os, pathlib, re, sys
try:
    import yaml
except ImportError:
    print("SKIP"); sys.exit(0)

root = pathlib.Path(os.environ["ROOT"])
problems = []
targets = []
for fam in ("skills", "runtime"):
    targets += sorted((root / fam).glob("*/SKILL.md"))
for fam in ("agent-tools", "agent-globals"):
    targets += sorted((root / fam).glob("*.md"))

for f in targets:
    if f.name == "_base.md":
        continue
    rel = f.relative_to(root)
    m = re.search(r"^---\n([\s\S]*?)\n---\s*$", f.read_text(), re.M)
    if not m:
        continue
    try:
        fm = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        first = str(e).strip().splitlines()[0]
        problems.append(str(rel) + ": frontmatter is not valid YAML (" + first
                        + ") — wrap the value in a >- block scalar")
        continue
    if not isinstance(fm, dict):
        problems.append(str(rel) + ": frontmatter did not parse to a mapping")
        continue
    for key in ("name", "description"):
        if key in fm and not str(fm.get(key) or "").strip():
            problems.append(str(rel) + ": '" + key + "' parses to an empty value")

for p in problems:
    print("  ✗ " + p)
print(len(problems))
FMPY
)
  fm_n="$(echo "$fm_out" | tail -1)"
  if [ "$fm_n" = "SKIP" ]; then
    echo "  ⚠ pyyaml not installed — skipped frontmatter YAML-parse check"
  else
    fm_msg="$(echo "$fm_out" | sed '$d')"
    [ -n "$fm_msg" ] && echo "$fm_msg"
    case "$fm_n" in (*[!0-9]*|"") fm_n=1;; esac
    errors=$((errors + fm_n))
    checked=$((checked + 1))
  fi
else
  echo "  ⚠ python3 not found — skipped frontmatter YAML-parse check"
fi

# A committed symlink whose target is gone (a removed command) breaks every consumer that copies the tree.
echo "→ tracked symlinks"
while IFS= read -r link; do
  [ -e "$link" ] || fail "$link: symlink target missing"
done < <(git ls-files -s 2>/dev/null | awk '$1 == "120000" { sub(/^[^\t]*\t/, ""); print }')

echo
if [ "$errors" -eq 0 ]; then
  echo "✓ all $checked skill definitions valid"
  exit 0
else
  echo "✗ $errors problem(s) across $checked definitions"
  exit 1
fi

#!/usr/bin/env bash
# Behavioural test for the critical path: scripts/install.sh.
#
# install.sh is what every System Controller host + Cursor/Codex/.agents project
# runs to wire skills. A regression here silently mis-wires consumers, so this
# guards its selection + symlink semantics. Asserts STABLE INVARIANTS against the
# real registry (not brittle counts that change as skills are added):
#   1. tool filter   — an installed skill always lists that tool in registry.tools
#   2. stack gate    — a stack-gated skill installs only when its stack is active
#   3. no dangling   — every installed link resolves
#   4. symlink-dir   — a legacy single dir-symlink target is replaced by a real dir
#   5. prune         — deselecting a skill (stack change) removes its link
#   6. relative      — links are relative (survive a moved/renamed parent path)
#   7. exclude       — an --exclude'd skill is not linked, and --prune drops its old link
#   8. exclude file  — an --exclude'd command leaves its siblings linked one by one
#   9. un-exclude    — clearing the exclude restores the whole-dir link
#  10. kinds         — excluding a command never drops the same-named skill
#  11. user dir      — a user's own commands/ dir is never written into
#  12. codex agent   — an --exclude'd agent has no .toml in .codex/agents
#
# Dependency-light: bash + python3 (already required by install.sh). Run from CI.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.." || exit 1
REPO="$PWD"
fails=0
note() { echo "  $1"; }
fail() { echo "  ✗ $1"; fails=$((fails + 1)); }

TMP="$(mktemp -d "${TMPDIR:-/tmp}/skills-test.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

# --- 1+2+3+6: install for all tools, python active; cross-check vs registry ----
H1="$TMP/h1"; mkdir -p "$H1"
bash "$REPO/scripts/install.sh" "$H1" \
  --tool claude --tool codex --tool cursor --tool agents --tool gemini \
  --stacks "python,typescript" >/dev/null 2>&1 || fail "install.sh (h1) exited non-zero"

REPO="$REPO" H1="$H1" python3 - <<'PY' || fails=$((fails + 1))
import os, sys
repo, h1 = os.environ["REPO"], os.environ["H1"]
active = {"python", "typescript"}
TOOL_DIR = {"claude": ".claude/skills", "codex": ".codex/skills", "cursor": ".cursor/skills",
            "agents": ".agents/skills", "gemini": ".gemini/skills"}

# parse registry skills: id -> (tools set, stacks set)
def parse_list(v):
    v = v.strip()
    return [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()] if v.startswith("[") else ([v] if v else [])
skills, cur, ins = {}, None, False
for raw in open(os.path.join(repo, "registry.yaml"), encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line.strip() or line.lstrip().startswith("#"): continue
    if not line.startswith(" "):
        if cur: skills[cur["id"]] = cur
        cur, ins = None, line.strip() == "skills:"; continue
    if not ins: continue
    s = line.strip()
    if s.startswith("- "):
        if cur: skills[cur["id"]] = cur
        cur = {}; s = s[2:].strip()
    if cur is None or ":" not in s: continue
    k, _, v = s.partition(":"); k = k.strip()
    cur[k] = set(parse_list(v)) if k in ("tools", "stacks") else v.strip()
if cur: skills[cur["id"]] = cur

bad = 0
for tool, sub in TOOL_DIR.items():
    d = os.path.join(h1, sub)
    if not os.path.isdir(d): continue
    for name in os.listdir(d):
        link = os.path.join(d, name)
        # invariant 3: resolves
        if not os.path.exists(link):
            print(f"  ✗ dangling: {sub}/{name}"); bad += 1; continue
        # invariant 6: relative symlink
        if os.path.islink(link) and os.path.isabs(os.readlink(link)):
            print(f"  ✗ absolute symlink: {sub}/{name}"); bad += 1
        sk = skills.get(name)
        if not sk:
            print(f"  ✗ installed skill not in registry: {name}"); bad += 1; continue
        # invariant 1: tool filter
        if tool not in sk.get("tools", set()):
            print(f"  ✗ {name} installed for {tool} but tools={sk.get('tools')}"); bad += 1
        # invariant 2: stack gate
        st = sk.get("stacks", set())
        if st and not (st & active):
            print(f"  ✗ {name} installed but stacks={st} ∉ active={active}"); bad += 1
print("  ✓ tool-filter + stack-gate + no-dangling + relative-links hold" if not bad
      else f"  {bad} invariant violation(s)")
sys.exit(1 if bad else 0)
PY

# --- 4: legacy single dir-symlink is replaced by a real dir --------------------
H2="$TMP/h2"; mkdir -p "$H2/.cursor"
ln -s "../legacy-deleted-source" "$H2/.cursor/skills"
bash "$REPO/scripts/install.sh" "$H2" --tool cursor >/dev/null 2>&1
if [ -L "$H2/.cursor/skills" ]; then fail "symlink-dir NOT replaced (still a symlink)"
elif [ -d "$H2/.cursor/skills" ] && [ "$(ls "$H2/.cursor/skills" | wc -l | tr -d ' ')" -gt 0 ]; then
  note "✓ legacy dir-symlink replaced by a real per-skill dir"
else fail "symlink-dir replacement produced no skills"; fi

# --- 5: prune removes a deselected (stack-gated) skill -------------------------
H3="$TMP/h3"; mkdir -p "$H3"
bash "$REPO/scripts/install.sh" "$H3" --tool claude --stacks "python" >/dev/null 2>&1
# shellcheck disable=SC2010  # skill dir names are controlled (no exotic chars)
py_before=$(ls "$H3/.claude/skills" 2>/dev/null | grep -c 'iis-summarization\|lp-compare\|gurobi' || true)
bash "$REPO/scripts/install.sh" "$H3" --tool claude --prune >/dev/null 2>&1   # no python stack now
# shellcheck disable=SC2010
py_after=$(ls "$H3/.claude/skills" 2>/dev/null | grep -c 'iis-summarization\|lp-compare\|gurobi' || true)
if [ "$py_before" -gt 0 ] && [ "$py_after" -eq 0 ]; then
  note "✓ --prune removed deselected (python-gated) skills ($py_before → 0)"
else fail "--prune did not drop python-gated skills ($py_before → $py_after)"; fi

# --- 7: --exclude drops a skill (and --prune removes its earlier link) --------
H4="$TMP/h4"; mkdir -p "$H4"
bash "$REPO/scripts/install.sh" "$H4" --tool claude >/dev/null 2>&1
[ -L "$H4/.claude/skills/brainstorming" ] || fail "setup: brainstorming not linked before exclude"
bash "$REPO/scripts/install.sh" "$H4" --tool claude --prune --exclude "skill:brainstorming,skill:grilling" >/dev/null 2>&1
if [ ! -e "$H4/.claude/skills/brainstorming" ] && [ ! -e "$H4/.claude/skills/grilling" ] \
   && [ -L "$H4/.claude/skills/writing-plans" ]; then
  note "✓ --exclude dropped the named skills and kept the rest"
else fail "--exclude did not drop brainstorming/grilling (or dropped writing-plans)"; fi

# --- 8: --exclude on a command file links the dir per file ---------------------
cmds="$REPO/config/tool/claude/commands"
if [ -e "$cmds/html-slides.md" ]; then
  bash "$REPO/scripts/install.sh" "$H4" --tool claude --prune --exclude "command:html-slides" >/dev/null 2>&1
  if [ ! -L "$H4/.claude/commands" ] && [ -d "$H4/.claude/commands" ] \
     && [ ! -e "$H4/.claude/commands/html-slides.md" ] && [ -e "$H4/.claude/commands/plan.md" ]; then
    note "✓ an excluded command is absent while its siblings stay linked"
  else fail "excluding the html-slides command did not produce a per-file commands dir without it"; fi

  # --- 9: clearing the exclude restores the single whole-dir link --------------
  bash "$REPO/scripts/install.sh" "$H4" --tool claude --prune >/dev/null 2>&1
  if [ -L "$H4/.claude/commands" ] && [ -e "$H4/.claude/commands/html-slides.md" ]; then
    note "✓ clearing --exclude restored the whole-dir commands link"
  else fail "clearing --exclude did not restore the whole-dir commands link"; fi
else fail "fixture: $cmds/html-slides.md missing"; fi

# --- 10: kinds are separate — a command exclude keeps the same-named skill -----
if [ -e "$cmds/app-forge.md" ] && [ -d "$REPO/skills/app-forge" ]; then
  bash "$REPO/scripts/install.sh" "$H4" --tool claude --prune --exclude "command:app-forge" >/dev/null 2>&1
  if [ -L "$H4/.claude/skills/app-forge" ] && [ ! -e "$H4/.claude/commands/app-forge.md" ]; then
    note "✓ excluding the app-forge command kept the app-forge skill"
  else fail "command:app-forge also dropped the skill (or kept the command)"; fi
else fail "fixture: app-forge skill/command missing"; fi

# --- 11: a user's own commands/ dir is left alone ------------------------------
H5="$TMP/h5"; mkdir -p "$H5/.claude/commands"
echo "# mine" > "$H5/.claude/commands/mine.md"
bash "$REPO/scripts/install.sh" "$H5" --tool claude --exclude "command:html-slides" >/dev/null 2>&1
bash "$REPO/scripts/install.sh" "$H5" --tool claude >/dev/null 2>&1
# shellcheck disable=SC2012  # plain file names, count only
n5=$(ls -A "$H5/.claude/commands" | wc -l | tr -d ' ')
if [ "$n5" = "1" ] && [ -f "$H5/.claude/commands/mine.md" ]; then
  note "✓ a user's own commands/ dir was not written into"
else fail "user's commands/ dir now holds $n5 entries (expected only mine.md)"; fi

# --- 12: an excluded agent is gone from Codex too (its agents are .toml) --------
H6="$TMP/h6"; mkdir -p "$H6"
bash "$REPO/scripts/install.sh" "$H6" --tool codex --exclude "agent:planner" >/dev/null 2>&1
if [ ! -e "$H6/.codex/agents/planner.toml" ] && [ -e "$H6/.codex/agents/architect.toml" ]; then
  note "✓ an excluded agent is absent from .codex/agents while its siblings stay linked"
else fail "agent:planner is still in .codex/agents (or its siblings are gone)"; fi

echo
if [ "$fails" -eq 0 ]; then echo "✓ install.sh behavioural tests passed"; exit 0
else echo "✗ $fails install.sh test failure(s)"; exit 1; fi

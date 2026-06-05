#!/usr/bin/env bash
# Manifest-driven installer — the one "plug-in anywhere" entry point.
#
# Reads registry.yaml and installs the matching `skills:` into a target
# project's tool directories as RELATIVE symlinks (one physical copy: this
# clone, zero drift). Selection is declarative: a skill is installed for a
# tool when the tool is in the skill's `tools:` AND the skill is stack-agnostic
# (`stacks: []`) or its stacks intersect the host's active stacks.
#
# For ad-hoc Claude Code use you can instead use the plugin marketplace (see
# README). Use this for System Controller hosts, Cursor, Codex, .agents, or any
# repo that wants version-pinned, manifest-filtered skills across every tool.
#
# Usage:
#   scripts/install.sh <target-project-dir> [options]
#
# Options:
#   --tool <name>      Repeatable. Default: claude codex cursor agents
#   --stacks "a,b,c"   Active stacks for gating (e.g. "python,typescript"). Default: none
#   --force            Replace a pre-existing real file/dir at a link path (default: skip it)
#   --prune            Remove managed symlinks under each tool dir that are no longer selected
#   --dry-run          Print what would happen; change nothing
#
# Examples:
#   scripts/install.sh ~/Desktop/meet-notes --tool claude --tool codex
#   scripts/install.sh "$HOST" --stacks "python,typescript" --prune
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
REGISTRY="$REPO/registry.yaml"
[ -f "$REGISTRY" ] || { echo "error: $REGISTRY not found" >&2; exit 1; }

TARGET=""
TOOLS=()
STACKS=""
FORCE=0
PRUNE=0
DRYRUN=0
while [ $# -gt 0 ]; do
  case "$1" in
    --tool)    TOOLS+=("$2"); shift 2 ;;
    --stacks)  STACKS="$2"; shift 2 ;;
    --force)   FORCE=1; shift ;;
    --prune)   PRUNE=1; shift ;;
    --dry-run) DRYRUN=1; shift ;;
    -h|--help) sed -n '2,30p' "$0"; exit 0 ;;
    -*)        echo "unknown option: $1" >&2; exit 2 ;;
    *)         [ -z "$TARGET" ] && TARGET="$1" || { echo "unexpected arg: $1" >&2; exit 2; }; shift ;;
  esac
done
[ -n "$TARGET" ] || { echo "usage: install.sh <target-project-dir> [options]" >&2; exit 2; }
TARGET="$(cd "$TARGET" && pwd -P)"
[ ${#TOOLS[@]} -eq 0 ] && TOOLS=(claude codex cursor agents)

REPO="$REPO" REGISTRY="$REGISTRY" TARGET="$TARGET" STACKS="$STACKS" \
FORCE="$FORCE" PRUNE="$PRUNE" DRYRUN="$DRYRUN" TOOLS="${TOOLS[*]}" \
python3 - <<'PY'
import os, sys

repo     = os.environ["REPO"]
registry = os.environ["REGISTRY"]
target   = os.environ["TARGET"]
stacks   = {s.strip() for s in os.environ["STACKS"].split(",") if s.strip()}
force    = os.environ["FORCE"] == "1"
prune    = os.environ["PRUNE"] == "1"
dry      = os.environ["DRYRUN"] == "1"
tools    = os.environ["TOOLS"].split()

TOOL_DIR = {"claude": ".claude/skills", "codex": ".codex/skills",
            "cursor": ".cursor/skills", "agents": ".agents/skills",
            "gemini": ".gemini/skills"}

def parse_list(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
    return [v.strip('"').strip("'")] if v else []

# Line-based parse of the `skills:` block (controlled, uniform format).
skills, cur, in_skills = [], None, False
for raw in open(registry, encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    if not line.startswith(" "):                      # top-level key
        in_skills = (line.strip() == "skills:")
        if cur: skills.append(cur); cur = None
        continue
    if not in_skills:
        continue
    s = line.strip()
    if s.startswith("- "):                            # new record
        if cur: skills.append(cur)
        cur = {}
        s = s[2:].strip()
    if cur is None or ":" not in s:
        continue
    k, _, v = s.partition(":")
    k, v = k.strip(), v.strip()
    if k in ("tools", "stacks"):
        cur[k] = parse_list(v)
    else:
        cur[k] = v
if cur: skills.append(cur)
skills = [s for s in skills if s.get("id")]

def eligible(s, tool):
    if tool not in s.get("tools", []):
        return False
    st = s.get("stacks", [])
    return (not st) or bool(set(st) & stacks)

total_links = 0
for tool in tools:
    sub = TOOL_DIR.get(tool)
    if not sub:
        print(f"skip unknown tool: {tool}", file=sys.stderr); continue
    dest = os.path.join(target, sub)
    selected = [s for s in skills if eligible(s, tool)]
    want = {s["id"] for s in selected}
    if not dry:
        # A consumer may have the whole tool dir as a single dir-symlink (legacy
        # wiring). Replace it with a real directory of per-skill links.
        if os.path.islink(dest):
            os.remove(dest)
        os.makedirs(dest, exist_ok=True)
    n = 0
    for s in selected:
        src = os.path.join(repo, s["path"])
        if not os.path.isdir(src):
            print(f"  ! missing source dir for {s['id']}: {s['path']}", file=sys.stderr); continue
        link = os.path.join(dest, s["id"])
        rel = os.path.relpath(src, dest)
        is_real = os.path.lexists(link) and not os.path.islink(link)
        if is_real and not force:
            print(f"  skip {tool}/{s['id']} (real file/dir present; use --force)", file=sys.stderr); continue
        if dry:
            print(f"  [dry] {sub}/{s['id']} -> {rel}")
        else:
            if os.path.islink(link) or os.path.isfile(link):
                os.remove(link)
            elif os.path.isdir(link):
                import shutil; shutil.rmtree(link)
            os.symlink(rel, link)
        n += 1
    # Prune symlinks that point back into this repo but are no longer selected.
    pruned = 0
    if prune and os.path.isdir(dest):
        for name in os.listdir(dest):
            p = os.path.join(dest, name)
            if name in want or not os.path.islink(p):
                continue
            if os.path.realpath(p).startswith(repo + os.sep):
                if dry:
                    print(f"  [dry] prune {sub}/{name}")
                else:
                    os.remove(p)
                pruned += 1
    extra = f", pruned {pruned}" if prune else ""
    print(f"{tool}: linked {n} skills -> {sub}{extra}")
    total_links += n

print(f"done. {total_links} skill link(s) across {len(tools)} tool(s) from {os.path.basename(repo)}/")
PY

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
#   --exclude "k:n,…"  Items to leave out, each <kind>:<name> — skill:<id>, or
#                      command:<stem> / agent:<stem> for a file under
#                      config/tool/<tool>/{commands,agents}. A bare name means
#                      skill:<name>. With --prune, their old links go.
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
EXCLUDE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --tool)    TOOLS+=("$2"); shift 2 ;;
    --stacks)  STACKS="$2"; shift 2 ;;
    --force)   FORCE=1; shift ;;
    --prune)   PRUNE=1; shift ;;
    --dry-run) DRYRUN=1; shift ;;
    --exclude) EXCLUDE="$2"; shift 2 ;;
    -h|--help) sed -n '2,30p' "$0"; exit 0 ;;
    -*)        echo "unknown option: $1" >&2; exit 2 ;;
    *)         [ -z "$TARGET" ] && TARGET="$1" || { echo "unexpected arg: $1" >&2; exit 2; }; shift ;;
  esac
done
[ -n "$TARGET" ] || { echo "usage: install.sh <target-project-dir> [options]" >&2; exit 2; }
TARGET="$(cd "$TARGET" && pwd -P)"
[ ${#TOOLS[@]} -eq 0 ] && TOOLS=(claude codex cursor agents)

REPO="$REPO" REGISTRY="$REGISTRY" TARGET="$TARGET" STACKS="$STACKS" \
FORCE="$FORCE" PRUNE="$PRUNE" DRYRUN="$DRYRUN" TOOLS="${TOOLS[*]}" EXCLUDE="$EXCLUDE" \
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
# Items the host asked to leave out (a consuming app's per-item selection),
# per kind — a skill and a command may share a name (app-forge, code-review),
# and unchecking one must not drop the other. A bare name is a skill.
# Anything path-like is ignored rather than trusted.
exclude  = {"skill": set(), "command": set(), "agent": set()}
for _x in os.environ.get("EXCLUDE", "").split(","):
    _x = _x.strip()
    _kind, _sep, _name = _x.partition(":")
    if not _sep:
        _kind, _name = "skill", _x
    if _kind in exclude and _name and "/" not in _name and not _name.startswith("."):
        exclude[_kind].add(_name)

TOOL_DIR = {"claude": ".claude/skills", "codex": ".codex/skills",
            "cursor": ".cursor/skills", "agents": ".agents/skills",
            "gemini": ".gemini/skills"}
# Per-tool base for config families (rules/commands/agents live under the base,
# not under skills/). `agents` (open Agent Skills standard) is skills-only.
TOOL_BASE = {"claude": ".claude", "codex": ".codex",
             "cursor": ".cursor", "gemini": ".gemini"}
# config family -> subdir under the tool base (files linked by basename).
CONFIG_FAMILY_DIR = {"rule": "rules"}

def parse_list(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        return [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()]
    return [v.strip('"').strip("'")] if v else []

# Line-based parse of the `skills:` and `config:` blocks (controlled format).
skills, config_items, cur, section = [], [], None, None
def _flush():
    global cur
    if cur and cur.get("id"):
        (skills if section == "skills" else config_items).append(cur)
    cur = None
for raw in open(registry, encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line.strip() or line.lstrip().startswith("#"):
        continue
    if not line.startswith(" "):                      # top-level key
        _flush()
        key = line.split(":", 1)[0].strip()
        section = key if key in ("skills", "config") else None
        continue
    if section not in ("skills", "config"):
        continue
    s = line.strip()
    if s.startswith("- "):                            # new record
        _flush()
        cur = {}
        s = s[2:].strip()
    if cur is None or ":" not in s:
        continue
    k, _, v = s.partition(":")
    k, v = k.strip(), v.strip()
    cur[k] = parse_list(v) if k in ("tools", "stacks") else v
_flush()

def eligible(s, tool):
    if tool not in s.get("tools", []):
        return False
    if s.get("id") in exclude["skill"]:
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

# --- config families (rules/…) → per-tool subdirs (file links, same filter) -
for tool in tools:
    base = TOOL_BASE.get(tool)
    if not base:
        continue
    for fam, subdir in CONFIG_FAMILY_DIR.items():
        items = [c for c in config_items if c.get("family") == fam and eligible(c, tool)]
        destdir = os.path.join(target, base, subdir)
        wantnames = {os.path.basename(c["path"]) for c in items}
        if not dry and items:
            if os.path.islink(destdir):
                os.remove(destdir)
            os.makedirs(destdir, exist_ok=True)
        cn = 0
        for c in items:
            src = os.path.join(repo, c["path"])
            base_name = os.path.basename(c["path"])
            if not os.path.isfile(src):
                print(f"  ! missing config source: {c['path']}", file=sys.stderr); continue
            link = os.path.join(destdir, base_name)
            rel = os.path.relpath(src, destdir)
            if os.path.lexists(link) and not os.path.islink(link) and not force:
                print(f"  skip {base}/{subdir}/{base_name} (real file present; use --force)", file=sys.stderr); continue
            if dry:
                print(f"  [dry] {base}/{subdir}/{base_name} -> {rel}")
            else:
                if os.path.islink(link) or os.path.isfile(link):
                    os.remove(link)
                os.symlink(rel, link)
            cn += 1
        if prune and os.path.isdir(destdir):
            for name in os.listdir(destdir):
                p = os.path.join(destdir, name)
                if name in wantnames or not os.path.islink(p):
                    continue
                if os.path.realpath(p).startswith(repo + os.sep):
                    if not dry:
                        os.remove(p)
        if items:
            print(f"{tool}: linked {cn} {fam}(s) -> {base}/{subdir}")
            total_links += cn

# --- per-tool config: whole-dir commands/agents + settings file -------------
# config/tool/<tool>/{commands,agents,prompts,hooks} are linked as a single dir
# each (not stack-filtered, matching env_setting); settings.json is a file link.
# settings.json hook commands reference the HOST tool dir (e.g.
# ${CLAUDE_PROJECT_DIR}/.claude/hooks/...), so they resolve in any install
# layout — root kit, system-controller bundle, or llm-ide project install.
def _relink(src, link):
    rel = os.path.relpath(src, os.path.dirname(link))
    if os.path.lexists(link) and not os.path.islink(link) and not force:
        print(f"  skip {link} (real path present; use --force)", file=sys.stderr); return False
    if dry:
        print(f"  [dry] {link} -> {rel}"); return True
    if os.path.islink(link) or os.path.isfile(link):
        os.remove(link)
    elif os.path.isdir(link):
        import shutil; shutil.rmtree(link)
    os.symlink(rel, link)
    return True

def _stem(name):
    root, ext = os.path.splitext(name)
    return root if ext in (".md", ".toml") else name  # Codex agents are .toml

def _kit_managed_dir(path):
    # A real directory holding nothing but links back into this kit — i.e.
    # one this installer built in per-file mode. Safe to replace; anything
    # else in it means a human put it there.
    if not os.path.isdir(path) or os.path.islink(path):
        return False
    for name in os.listdir(path):
        p = os.path.join(path, name)
        if not os.path.islink(p) or not os.path.realpath(p).startswith(repo + os.sep):
            return False
    return True

def _link_per_file(src, dest, skip):
    # commands/ or agents/ with some entries excluded: a real dir of per-entry
    # links instead of one dir link, so the excluded ones are simply absent.
    if os.path.islink(dest):
        if not dry:
            os.remove(dest)
    elif os.path.lexists(dest) and not os.path.isdir(dest):
        print(f"  skip {dest} (real file present)", file=sys.stderr); return None
    if not dry:
        os.makedirs(dest, exist_ok=True)
    n = 0
    names = sorted(os.listdir(src))
    for name in names:
        link = os.path.join(dest, name)
        if _stem(name) in skip:
            if os.path.islink(link) and not dry:
                os.remove(link)
            continue
        if _relink(os.path.join(src, name), link):
            n += 1
    # Drop kit links for entries the kit no longer ships.
    if not dry and os.path.isdir(dest):
        for name in os.listdir(dest):
            p = os.path.join(dest, name)
            if name not in names and os.path.islink(p) and os.path.realpath(p).startswith(repo + os.sep):
                os.remove(p)
    return n

for tool in tools:
    base = TOOL_BASE.get(tool)
    if not base:
        continue
    tdir = os.path.join(repo, "config", "tool", tool)
    if not os.path.isdir(tdir):
        continue
    destbase = os.path.join(target, base)
    if not dry:
        os.makedirs(destbase, exist_ok=True)
    for item in ("commands", "agents", "prompts", "hooks"):  # whole-dir symlinks
        src = os.path.join(tdir, item)
        if not os.path.isdir(src):
            continue
        dest = os.path.join(destbase, item)
        kind = {"commands": "command", "agents": "agent"}.get(item)
        skip = {_stem(n) for n in os.listdir(src)} & exclude[kind] if kind else set()
        # A user's own real dir is never written into (the pre-exclude rule):
        # per-file mode would fill it with kit links it can never take back.
        if skip and os.path.isdir(dest) and not os.path.islink(dest) \
           and not _kit_managed_dir(dest) and not force:
            print(f"  skip {dest} (real path present; use --force)", file=sys.stderr)
            continue
        if skip:
            n = _link_per_file(src, dest, skip)
            if n is not None:
                total_links += n
                print(f"{tool}: linked {n} {item} file(s) -> {base}/{item} (excluded {len(skip)})")
            continue
        # Back to a single dir link: a dir this installer built per file is
        # replaced; a human-made one is still protected by _relink.
        if _kit_managed_dir(dest) and not dry:
            import shutil; shutil.rmtree(dest)
        if _relink(src, dest):
            total_links += 1
            print(f"{tool}: linked {item}/ ({len(os.listdir(src))} entries) -> {base}/{item}")
    sj = os.path.join(tdir, "settings.json")     # file symlink
    if os.path.isfile(sj) and _relink(sj, os.path.join(destbase, "settings.json")):
        total_links += 1
        print(f"{tool}: linked settings.json -> {base}/settings.json")

# --- migration sweep: drop stale links into the retired .env_setting ---------
# A host migrating off env_setting keeps symlinks pointing into the now-removed
# submodule (e.g. .codex/config.yaml, old .cursor/rules/*). They're broken and
# --prune above only removes kit-pointing links, so sweep them here.
swept = 0
for tool in tools:
    base = TOOL_BASE.get(tool)
    if not base:
        continue
    bdir = os.path.join(target, base)
    if not os.path.isdir(bdir):
        continue
    for root, dirs, files in os.walk(bdir):
        for name in list(dirs) + files:
            p = os.path.join(root, name)
            if os.path.islink(p) and not os.path.exists(p) \
               and ".env_setting" in os.readlink(p):
                if not dry:
                    os.remove(p)
                swept += 1
if swept:
    print(f"swept {swept} stale .env_setting link(s)")

print(f"done. {total_links} link(s) across {len(tools)} tool(s) from {os.path.basename(repo)}/")
PY

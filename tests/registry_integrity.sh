#!/usr/bin/env bash
# Registry integrity test — the kit's structural invariants.
#
# Catches the drift class the system-review flagged (skills added without
# registration, registry entries pointing at deleted dirs, skills missing
# frontmatter). Pure bash + python3 (yaml via stdlib-free line parse is too
# fragile; registry is simple enough for a targeted parse).
#
# Run: bash tests/registry_integrity.sh   (from the kit root or tests/)
set -u

KIT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$KIT_ROOT" || exit 1

fail=0
note() { printf '%s\n' "$*"; }
err() { printf 'FAIL: %s\n' "$*" >&2; fail=1; }

# --- collect registered paths from registry.yaml ---------------------------
# Entries look like:  `    path: skills/<name>`
registered_paths="$(grep -E '^\s+path:\s+skills/' registry.yaml | awk '{print $2}' | sort -u)"
[ -n "$registered_paths" ] || { err "no skill paths parsed from registry.yaml"; exit 1; }

# 1. Every registered path exists and carries a SKILL.md.
while IFS= read -r p; do
    [ -d "$p" ] || { err "registry path missing on disk: $p"; continue; }
    [ -f "$p/SKILL.md" ] || err "registered skill lacks SKILL.md: $p"
done <<< "$registered_paths"

# 2. Every skills/ dir is registered (no orphan skills).
for d in skills/*/; do
    d="${d%/}"
    printf '%s\n' "$registered_paths" | grep -qx "$d" || err "skill dir not in registry.yaml: $d"
done

# 3. Every SKILL.md has frontmatter with name + description.
for f in skills/*/SKILL.md; do
    head -1 "$f" | grep -q '^---$' || { err "missing frontmatter delimiter: $f"; continue; }
    frontmatter="$(awk '/^---$/{n++; next} n==1{print} n>=2{exit}' "$f")"
    printf '%s\n' "$frontmatter" | grep -q '^name:' || err "frontmatter missing name: $f"
    printf '%s\n' "$frontmatter" | grep -q '^description:' || err "frontmatter missing description: $f"
done

# 4. Frontmatter name matches the directory name (install symlinks rely on it).
#    YAML quoting is stripped before comparing. Underscore/hyphen variance is
#    normalized — a historical naming variance the installer tolerates
#    (iis-summarization_score); renaming either side would break consumers.
for f in skills/*/SKILL.md; do
    dir_name="$(basename "$(dirname "$f")")"
    fm_name="$(awk '/^---$/{n++; next} n==1 && /^name:/{sub(/^name:[[:space:]]*/, ""); gsub(/^["'"'"']|["'"'"']$/, ""); print; exit}' "$f")"
    norm_fm="$(printf '%s' "$fm_name" | tr '_' '-')"
    norm_dir="$(printf '%s' "$dir_name" | tr '_' '-')"
    [ "$norm_fm" = "$norm_dir" ] || err "frontmatter name '$fm_name' != dir '$dir_name' ($f)"
done

# 5. Tool-config sanity: claude settings.json parses as JSON.
python3 -c "import json,sys; json.load(open('config/tool/claude/settings.json'))" 2>/dev/null \
    || err "config/tool/claude/settings.json is not valid JSON"

count="$(printf '%s\n' "$registered_paths" | wc -l | tr -d ' ')"
if [ "$fail" -eq 0 ]; then
    note "OK: $count registered skills; registry <-> disk <-> frontmatter consistent; settings.json valid."
else
    note "registry integrity FAILED (see errors above)"
fi
exit "$fail"

#!/usr/bin/env bash
# Validate every skill definition in this repo BEFORE it reaches a consuming
# app. Dependency-free (bash only) so it runs anywhere, including CI.
#
# Mirrors the consuming runtime's rules so a malformed skill is caught here
# instead of being silently dropped at load time in an app:
#   agent-tools/ + agent-globals/ (flat .md): frontmatter with `name`,
#       `kind` ∈ {read,write}, schema `type:` ∈ {string,number,boolean,string[]},
#       and ≤ 32 KB.
#   skills/*/SKILL.md + runtime/*/SKILL.md: frontmatter with `name` + `description`.
#
# Usage:  scripts/validate.sh        (exits non-zero on any failure)
set -uo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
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
        string|number|boolean|"string[]") ;;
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

echo
if [ "$errors" -eq 0 ]; then
  echo "✓ all $checked skill definitions valid"
  exit 0
else
  echo "✗ $errors problem(s) across $checked definitions"
  exit 1
fi

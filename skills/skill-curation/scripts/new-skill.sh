#!/usr/bin/env bash
# Scaffold a kit skill folder. Does NOT edit registry.yaml or CATALOG.md.
#
# Usage: scripts/new-skill.sh <id> [family]
#   id      kebab-case, unique under skills/
#   family  process (default) | domain | review | scaffold
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd -P)"
id="${1:-}"
family="${2:-process}"

if [ -z "$id" ]; then
  echo "usage: $0 <id> [process|domain|review|scaffold]" >&2
  exit 2
fi
if ! printf '%s' "$id" | grep -Eq '^[a-z0-9][a-z0-9-]*$'; then
  echo "error: id must be kebab-case (letters, digits, hyphens; no leading hyphen)" >&2
  exit 2
fi
case "$family" in
  process|domain|review|scaffold) ;;
  *) echo "error: family must be process, domain, review or scaffold" >&2; exit 2 ;;
esac

DIR="$ROOT/skills/$id"
if [ -e "$DIR" ]; then
  echo "error: skills/$id already exists" >&2
  exit 1
fi
if grep -q "id: $id$" "$ROOT/registry.yaml" 2>/dev/null; then
  echo "error: registry.yaml already has an entry for $id" >&2
  exit 1
fi

mkdir -p "$DIR"
cat > "$DIR/SKILL.md" <<EOF
---
name: $id
description: Use when <trigger conditions only; no workflow summary>
---

# ${id//-/ }

## Overview

<One paragraph: what this skill protects or produces, and the core rule.>

**Announce at start:** "I'm using the $id skill to <purpose>."

## When to use

- <symptom or situation>
- <symptom or situation>

**Not for:** <nearby task that belongs to another skill>.

## Rules

1. <the rule that prevents the known failure>
2. <evidence, gate, or boundary>
3. <what never to do>

## Procedure

1. <read the contract / locate the source of truth>
2. <make the smallest change>
3. <verify with a command or check>
4. <report the result and the residual risk>

## Common mistakes

- <failure mode and the fix>

## Reference

- \`references/<name>.md\` — <what it holds>.
EOF

echo "created $DIR/SKILL.md"
echo
echo "next: add this under skills: in registry.yaml (alphabetical), then"
echo "  bash scripts/validate.sh && bash scripts/test-install.sh && bash scripts/gen-catalog.sh"
echo
cat <<EOF
  - id: $id
    family: $family
    path: skills/$id
    tools: [claude, cursor, codex, agents, gemini]
    stacks: []
    version: 1.0.0
EOF

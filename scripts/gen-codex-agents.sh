#!/usr/bin/env bash
# Write config/tool/codex/agents/*.toml from the Claude agents, the one source.
# Codex loads only .toml files. Run after changing an agent:
#   scripts/gen-codex-agents.sh            # write
#   scripts/gen-codex-agents.sh --check    # change nothing, fail when a file is out of date
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 - "${1:-}" <<'PY'
import json, pathlib, re, sys

check = sys.argv[1] == "--check"
source = pathlib.Path("config/tool/claude/agents")
target = pathlib.Path("config/tool/codex/agents")
problems, wanted = [], set()

for f in sorted(source.glob("*.md")):
    if f.name == "README.md":
        continue
    m = re.match(r"---\n(.*?)\n---\n+(.*)\Z", f.read_text(encoding="utf-8"), re.S)
    # One plain line only: a quoted or folded description would need a YAML parser.
    d = m and re.search(r"^description: ([^\"'>|].*)$", m.group(1), re.M)
    if not d:
        problems.append(f"{f}: needs frontmatter with a one-line, unquoted 'description'")
        continue
    description, body = d.group(1).strip(), m.group(2).strip()
    escaped = body.replace("\\", "\\\\").replace('"""', '\\"\\"\\"')
    # A JSON string is also a TOML string.
    text = (f"# Generated from {f} by scripts/gen-codex-agents.sh. Do not edit.\n"
            f"name = {json.dumps(f.stem)}\n"
            f"description = {json.dumps(description, ensure_ascii=False)}\n"
            f'developer_instructions = """\n{escaped}\n"""\n')
    try:
        import tomllib  # Python 3.11+, so CI has it
        assert tomllib.loads(text) == {"name": f.stem, "description": description, "developer_instructions": body + "\n"}, f
    except ImportError:
        pass
    out = target / f"{f.stem}.toml"
    wanted.add(out)
    if check:
        if not out.exists() or out.read_text(encoding="utf-8") != text:
            problems.append(f"{out} is out of date: run scripts/gen-codex-agents.sh")
    else:
        out.write_text(text, encoding="utf-8")

for extra in sorted(set(target.glob("*")) - wanted - {target / "README.md"}):
    problems.append(f"{extra} does not come from a file in {source}/: write the agent there, or delete this file")

for p in problems:
    print(f"  ✗ {p}")
sys.exit(1 if problems else 0)
PY

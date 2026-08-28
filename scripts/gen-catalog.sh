#!/usr/bin/env bash
# Generate CATALOG.md — a browsable table of every skill from registry.yaml +
# each SKILL.md's description. Run after adding/removing a skill:
#   scripts/gen-catalog.sh
# Keeps a human-readable index in sync with the manifest (the source of truth).
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."

python3 - <<'PY' > CATALOG.md
import os, re
root = "."

def parse_list(v):
    v = v.strip()
    return [x.strip().strip('"').strip("'") for x in v[1:-1].split(",") if x.strip()] if v.startswith("[") else ([v] if v else [])

# registry skills (ordered)
skills, cur, ins = [], None, False
for raw in open("registry.yaml", encoding="utf-8"):
    line = raw.rstrip("\n")
    if not line.strip() or line.lstrip().startswith("#"): continue
    if not line.startswith(" "):
        if cur: skills.append(cur)
        cur, ins = None, line.strip() == "skills:"; continue
    if not ins: continue
    s = line.strip()
    if s.startswith("- "):
        if cur: skills.append(cur)
        cur = {}; s = s[2:].strip()
    if cur is None or ":" not in s: continue
    k, _, v = s.partition(":"); k = k.strip()
    cur[k] = parse_list(v) if k in ("tools", "stacks") else v.strip()
if cur: skills.append(cur)

def desc(path):
    f = os.path.join(root, path, "SKILL.md")
    if not os.path.isfile(f): return ""
    fm, lines = [], open(f, encoding="utf-8").read().splitlines()
    if not lines or lines[0].strip() != "---": return ""
    body, started = [], False
    for ln in lines[1:]:
        if ln.strip() == "---": break
        body.append(ln)
    # find description: value (inline or block scalar)
    # A block-scalar header is `|`/`>` plus optional chomping (-/+) and indent
    # digit. lstrip("|>") alone left the `-` of `>-` behind, and "-" is truthy,
    # so every folded description was read as the literal inline value "-" and
    # its indented lines were never visited.
    out, grab = "", False
    for i, ln in enumerate(body):
        st = ln.strip()
        if st.startswith("description:"):
            raw = st.split(":", 1)[1].strip()
            v = "" if re.fullmatch(r"[|>][-+]?\d*", raw) else raw.strip('"').strip("'")
            if v: out = v
            else:  # block scalar — take following indented lines
                for nxt in body[i+1:]:
                    if nxt.strip() and (nxt.startswith("  ") or nxt.startswith("\t")):
                        out += (" " if out else "") + nxt.strip()
                    elif nxt.strip(): break
            break
    out = " ".join(out.split())
    return (out[:140] + "…") if len(out) > 140 else out

print("# Skill catalog\n")
print("> Auto-generated from `registry.yaml` + each `SKILL.md` by `scripts/gen-catalog.sh`. Do not hand-edit.\n")
print(f"**{len(skills)} skills.** `tools` = which consumers get it via `install.sh`; `[]` stacks = always eligible.\n")
by_fam = {}
for s in skills: by_fam.setdefault(s.get("family", "other"), []).append(s)
for fam in sorted(by_fam):
    print(f"## {fam}\n")
    print("| skill | tools | stacks | description |")
    print("|---|---|---|---|")
    for s in sorted(by_fam[fam], key=lambda x: x.get("id", "")):
        tools = ", ".join(s.get("tools", [])) or "—"
        stacks = ", ".join(s.get("stacks", [])) or "all"
        d = desc(s.get("path", "")).replace("|", "\\|")
        print(f"| `{s.get('id','')}` | {tools} | {stacks} | {d} |")
    print()
PY
echo "wrote CATALOG.md ($(grep -c '^| `' CATALOG.md) skills)"

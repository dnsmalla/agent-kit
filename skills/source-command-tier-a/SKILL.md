---
name: "source-command-tier-a"
description: "Load auto-system Tier-A context (AGENT_GUIDE.md, blueprint, agent-routing rule) before scaffold/parity/multi-platform work"
---

# source-command-tier-a

Use this skill when the user asks to run the migrated source command `tier-a`.

## Command Template

You are about to do work that touches scaffold, parity, multi-platform structure, blueprint, sync, mirror, the System Controller, `sc.sh`, or `AGENT_GUIDE`. The orchestration policy requires Tier-A reading before that.

Read the following files in this order, then summarise in 3 lines what they imply for the user's pending request:

1. `AGENT_GUIDE.md` — auto-generated blueprint summary at repo root
2. `.auto_system/system.yaml` — the canonical project blueprint (platforms, build strategy, design tokens, security level, compliance gates)
3. `.cursor/rules/agent-routing.mdc` — routing rule that tells you which scaffolding skill applies
4. The relevant `SKILL.md` once routing identifies it (host `.agents/skills/<name>/SKILL.md` or submodule `.system-controller/submodules/.auto_system_engine/agents/skills/<name>/SKILL.md`)

After reading, state explicitly:
- Which active stacks the request touches (from `system.yaml`'s `platforms`)
- Which cascade phase applies (e.g. Web → iOS → Android — see AGENT_GUIDE §1)
- Which skill, if any, is binding
- Anything in the blueprint that *narrows* the scope of the request

Only then proceed to plan / implement.

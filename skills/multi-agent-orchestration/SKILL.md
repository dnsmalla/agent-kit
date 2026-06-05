---
name: multi-agent-orchestration
description: Orchestrate tasks using a manager + specialist agents with a plan → design → implement → verify → document pipeline.
---

# Multi-Agent Orchestration

Use this skill when the **Canonical prompt path** in **`MASTER.md`** routes to **specialist / orchestrated** work (after the manager step). It implements the multi-phase pipeline **Cursor** cannot offload to subagents.

**Policy:** Follow **`.cursor/rules/orchestration_policy.mdc`** for classification, default stages, verification exit bar, and **§0 Tier A before Tier B**.

**Order:** For scaffold, parity, multi-platform, or blueprint tasks, complete **auto-system Tier A** (**`AGENT_GUIDE.md`**, **`agent-routing.mdc`**, and the relevant **`SKILL.md`**) **in the planning phase *before*** decomposing work into implementation streams. **Do not** treat `multi-agent-orchestration` as a substitute for Tier A.

## Workflow

0. **Tier A (when applicable):** per **`orchestration_policy.mdc` §0** — read **`AGENT_GUIDE.md`**, **`agent-routing.mdc`**, and the chosen auto-system **`SKILL.md`** before locking a design.
1. **Environment audit**: detect available tools and constraints.
2. **Task framing**: clarify scope and success criteria (must align with Tier A if Tier A ran).
3. **Decompose**: split work into plan, architecture, implementation, testing, docs, review.
4. **Delegate**: assign to specialist agents.
5. **Synthesize**: merge outputs into a single plan.
6. **Execute + verify**: implement, test, fix, and summarize.

## Specialist Mapping

- manager_orchestrator
- planner
- architect
- implementer
- qa_tester
- docs_writer
- security_analyst
- code_review
- gurobi_specialist

## Notes

- State which tools are available before selecting a path.
- Do not skip verification; if tests cannot run, say why.

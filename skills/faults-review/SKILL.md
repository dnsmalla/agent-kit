---
name: faults-review
description: Turn the local fault knowledge base into auto-system/skill upgrades. Use periodically, or when the user says "learn from our bugs", "improve the system from faults", "what keeps breaking", "review faults" — reads `.auto_system/memory/faults/`, clusters recurring root causes, and proposes concrete engine/skill improvements that would have prevented them, as a numbered list ready for /upgrade-system.
---

# Faults review — close the loop from bugs to system improvements

The faults knowledge base (`.auto_system/memory/faults/`, local-only) records every
bug an agent fixed that could recur — symptom, root cause, fix, and a **guard** (the
lesson). This skill turns that accumulated data into **upgrades to the auto-system
engine and the skills** so the same *class* of mistake stops happening.

It is the feedback half of the loop:

```
agent finds+fixes a bug → memory add-fault (records error + solution + guard)
        ↓ (accumulates locally, per project)
faults-review → cluster recurring root causes → propose engine/skill upgrades
        ↓
/upgrade-system → implement + propagate the upgrade centrally
```

## When to use

- **Threshold trigger (do this):** when the local KB holds **more than 5 faults** — the post-commit hook prints a nudge, and `./master.sh memory faults-status` reports it. At that point run this review and then `/upgrade-system` to upgrade the skills + auto-system from the accumulated faults.
- The user asks to "learn from our bugs / faults", "improve the system", "what keeps breaking".
- Periodically (after a sprint), or after a notable regression ("what system change would have caught this?").

Quick scan: `.auto_system/memory/faults/faults.csv` (recorded, severity, fault, reason, solution, commit) is the short index for production/upgrade-time review; `faults/INDEX.md` is the human table; `./master.sh memory faults` dumps full bodies.

## Procedure

1. **Gather.** Dump the local faults: `./master.sh memory faults` (or read `.auto_system/memory/faults/*.md`). Each fault has Symptom / Root cause / Fix / Guard / Severity / files.
2. **Cluster by root-cause theme**, not by symptom. Group faults that share a cause: e.g. *silent error-swallowing*, *snake/camel wire drift*, *guard rejected too much*, *untested critical path*, *fake-success returns*. A theme with ≥2 faults (or 1 high-severity) is a candidate for a systemic fix.
3. **For each theme, propose the smallest system change that would have prevented the whole class** — map it to a layer:
   - **Engine (`auto-system`)** — a new **compliance check** (e.g. flag `catch {}` that returns a default), a **codegen guard**, a generator template fix, a blueprint rule.
   - **Skills (`.skills`)** — guidance/rules in the relevant skill (e.g. add to `systematic-debugging`, `code-review`, or a stack rule), or a new check in `use-memory`/`orchestration_policy`.
   - **Tests** — a missing test pattern to add to the testing playbook.
4. **Rank** by (frequency × severity). Drop one-off, project-specific faults that don't generalize — say so explicitly; don't invent systemic causes for isolated bugs.
5. **Emit a numbered limitations list** in the exact shape `/upgrade-system` consumes (see Output), then hand off.

## Output format

A short report:

- **Themes** — each: theme name, the faults it covers (file names), and the proposed upgrade with its target layer (engine / skill / tests).
- **Numbered upgrades** — `N. [engine|skill|tests] <one-line upgrade>` ordered by impact. This is the list to feed `/upgrade-system`.
- **Not systemic** — faults that stay project-local (no system change warranted), named so they aren't re-surfaced.

End with the copy-paste line: `To act on these: /upgrade-system <n,m,…>`.

## Hard rules

- **Read-only over the faults.** This skill proposes; it does not edit the engine/skills itself — that's `/upgrade-system` (which plans, tests, implements, and propagates the chain).
- **Cite the fault file(s)** behind every proposed upgrade. No proposal without evidence in `faults/`.
- **Generalize, don't transcribe.** A fix that's purely project-specific (a one-off data bug) is not a system upgrade — list it under "Not systemic".
- Faults are **local/gitignored**: the *data* never leaves the project, but the *upgrades* you derive land centrally via `/upgrade-system` and benefit every project.

## Hand-off

- Implement the proposed upgrades → `/upgrade-system` (system-upgrade skill: plan → test → implement → propagate engine/skills → bump pins).
- Recording new faults → `use-memory` (`memory add-fault`).

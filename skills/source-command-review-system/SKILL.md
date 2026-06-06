---
name: "source-command-review-system"
description: "Review the System Controller stack architecture for chain alignment, capability gaps, test coverage, and improvement opportunities — produces a numbered limitations list ready for /upgrade-system"
---

# source-command-review-system

Use this skill when the user asks to run the migrated source command `review-system`.

## Command Template

The user wants a **system architecture review** — not a code-level review of a PR. Invoke the `system-review` skill and follow its methodology end-to-end.

This is the **read** half of the review-then-upgrade loop. The **write** half is `/upgrade-system`.

## Argument shape

```
/review-system [--quick]
```

- (no args) — full review across all six phases
- `--quick` — skip phase 4 (recent activity) and phase 5 (capability gaps); useful when the user wants a fast chain-alignment check before propagating

## Procedure

1. Read the `system-review` skill at `agents/skills/system-review/SKILL.md` and follow its phases in order. The skill defines the methodology; this command is the trigger.

2. **Always run live commands** to gather data — do not summarise from session memory or the prior conversation. The system has changed since memory was written, even within this session.

3. Use Bash for chain-state collection (`git rev-parse`, `git ls-tree`, `git rev-list --left-right --count`), the live tree for capability inventory (Bash `ls` / `find` or Glob), and `pytest` for test outcomes.

4. For the host project's installed surfaces, also walk `.claude/`, `.codex/`, `.cursor/` and compare against what the `.skills` kit would install given the project's active stacks. A drift here is **Critical**.

5. Categorise findings using the four severities defined in the skill (Critical / High / Medium / Low). Reserve Critical for actually-broken things.

6. Produce the report in the exact shape specified by the skill: chain state table → what changed → strengths → numbered limitations → single recommendation.

7. End with a one-liner the user can copy-paste to act on it: e.g.

   ```
   To act on these: /upgrade-system 1,3,5
   ```

   (or whatever subset they care about). Suggest doing **Critical** first if any are present.

## Hard rules

- Never claim a limitation without citing the file, the count, or the command output that proves it.
- Never propose an implementation in this command — that belongs to `/upgrade-system`. The review's job is to surface, not solve.
- Don't grade chain misalignment as Low or Medium. Misaligned pointers are at minimum **High** because they confuse other consumers of the submodules.
- If you find that everything is genuinely fine (no findings above Low), say so plainly. Inventing limitations to fill a quota is worse than reporting none.

## Token budget

Aim for 30–60 lines of report output. The chain table + 3–5 limitations + recommendation is enough for the user to act. If a phase produces verbose output, summarise — don't paste raw `git log` blocks.

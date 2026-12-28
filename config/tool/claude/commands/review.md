---
description: "Canonical review pipeline — project orchestration + vendored superpowers. No-arg = branch diff vs main; with PR# = GitHub PR mode."
---

# /review — Canonical review pipeline

This is the **single canonical entry-point** for code review on this repo.
`/code-review` is an alias of this file. The built-in `/review` is shadowed by this one.

The pipeline is: **our system orchestrates, vendored superpowers supply the *how*.**

---

## Argument handling

| Invocation | Target |
|---|---|
| `/review` (no arg) | Current branch diff vs `main` (uncommitted changes included) |
| `/review <PR#>` | GitHub PR (use `gh pr view <PR#>` + `gh pr diff <PR#>`) |
| `/review <ref>..<ref>` | Arbitrary git range |

If `gh` is not installed and a PR# is given, fall back to fetching the branch and diffing locally; tell the user.

---

## Pipeline (execute in order)

### Step 0 — Tier-A check (auto-system *what* before review *how*)

Run [/tier-a](.claude/commands/tier-a.md) — it loads `.auto_system/memory/facts.md`, and if the diff touches scaffold / parity / multi-platform / blueprint / `sc.sh` / `AGENT_GUIDE` paths, also `AGENT_GUIDE.md` and `.cursor/rules/agent-routing.mdc`. Per [orchestration_policy.md §0](.system-controller/submodules/.skills/config/rules/orchestration_policy.md), this is mandatory before scaffold/parity work.

### Step 1 — Frame the review

Invoke the **`superpowers:requesting-code-review`** skill via the Skill tool. This establishes the review discipline (what to look for, how to phrase findings, how to verify).

### Step 2 — Dispatch reviewers in parallel

In a **single message with multiple Agent tool calls** (per [superpowers:dispatching-parallel-agents](.system-controller/submodules/.skills/skills/dispatching-parallel-agents/SKILL.md)), dispatch:

1. **`Agent code_review`** (project subagent — GRID standards focus)
   - Context: target diff, list of changed files, Tier-A notes if any
   - Brief: "Review against GRID standards per [.claude/agents/code_review.md](.claude/agents/code_review.md). Report Critical/Major/Minor with file:line."
   - **Dispatch only when the diff contains at least one `.py` file.** Tell the agent to limit findings to those `.py` hunks (other files in the diff are noise to a Python-specific checklist). For pure-non-Python diffs (markdown, JSON, bash, TypeScript, etc.), substitute `Agent code-reviewer` only.

2. **`Agent code-reviewer`** (project subagent — general-purpose review)
   - Context: same diff + files
   - Brief: "Independent review per [.claude/agents/code-reviewer.md](.claude/agents/code-reviewer.md). Report bugs, regressions, missing tests, security issues."

If the diff touches auth / secrets / inputs / file-or-network access, also dispatch **`Agent security_analyst`** in the same parallel batch.

Each of these is a valid `subagent_type` and cannot edit files. Each ends with `Verdict: approve`, `Verdict: changes` or `Verdict: blocked`. `blocked`, or no verdict line, means that there was no complete review: give it what is missing or resume it, and never count it as an approval. If a dispatch fails, surface the error — do **not** silently substitute `general-purpose`.

### Step 3 — Merge findings

Deduplicate overlapping findings (both reviewers will catch some of the same issues). Preserve attribution: tag each finding `[GRID]`, `[General]`, or `[Both]`.

### Step 4 — Verify before reporting

Per [superpowers:verification-before-completion](.system-controller/submodules/.skills/skills/verification-before-completion/SKILL.md): before claiming an issue is real, confirm it by reading the actual file at the cited line. Reviewer agents can hallucinate locations — verify.

### Step 5 — Output

Produce the report in this structure:

```markdown
# Review — <target>

## Summary
- Files changed: X
- Total findings: N (Critical: X, Major: X, Minor: X)
- Reviewers: code_review (GRID), code-reviewer (general)[, security_analyst]
- Verdict: approve | changes (changes when a Critical or Major finding is left after Step 4)

## Critical (must fix)
1. **[GRID]** <issue>
   - `path/to/file.ts:42`
   - Why: <reason>
   - Fix: <suggestion>

## Major (should fix)
...

## Minor (consider)
...

## Strengths
- ...

## Notes
- Reviewers did not run tests. Suggested verification: <commands>
```

---

## What this command guarantees

- **Single canonical pipeline.** `/review` and `/code-review` produce identical structure. Change this file → both update.
- **One orchestrator: this session.** It dispatches the reviewers (`code_review`, `code-reviewer`, `security_analyst`, all from `.claude/agents/`), merges and verifies.
- **Superpowers supply discipline.** The `requesting-code-review` and `verification-before-completion` skills set the *how*.
- **No silent fallbacks.** If a step fails (e.g. `gh` missing, agent unavailable), say so in the report — don't fake success.

---

## Anti-patterns (do not do)

- ❌ Skipping Tier-A when the diff touches scaffold/parity files
- ❌ Reporting findings without reading the cited line first (verification step)
- ❌ Running only one reviewer because "it's a small diff" — parallel dispatch is cheap
- ❌ Silently dropping findings when reviewers disagree — surface the disagreement

---

## Related

- Alias: [/code-review](.claude/commands/code-review.md)
- Project subagent: [.claude/agents/code_review.md](.claude/agents/code_review.md)
- Project subagent: [.claude/agents/code-reviewer.md](.claude/agents/code-reviewer.md)
- Skill: `superpowers:requesting-code-review`
- Skill: `superpowers:verification-before-completion`
- For PR-cloud reviews: `/ultrareview` (user-triggered, billed)
- For security-only: `/security-review` (built-in)

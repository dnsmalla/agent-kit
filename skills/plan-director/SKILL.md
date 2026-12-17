---
name: plan-director
description: Use when plans have piled up unlinked in the plans directory, when a collected plan needs consolidating into the master plan, or when a project needs a first master plan derived from code alone. Maintains one hierarchical, line-limited master plan with stable task IDs.
---

# Plan Director

Keep one master plan that joins every plan in the input folder. With no plans yet, derive a first one from the code.

Find the roots, `Input:` and `Write output to:` by the "Locating the roots" section of `plan-structure-index`; the default output is `PLAN.md` beside the plans.

## Read only what is needed

- The index (default `INDEX.md` beside the plans). When it is missing or its `commit` is not HEAD, refresh it first with `plan-structure-index`.
- Plans with no Plan Registry row, or changed since the index's `updated`.
- Code only for files whose tasks you write or change.

## Master plan

Frontmatter: `updated` (ISO date), `commit` (short HEAD). Then:

```markdown
# Plan Director

## Goals
- G1 <goal>

## Areas
### A1 <area>  (goal: G1 · status: n/m tasks done)
Source plans: [<file>](<file>), …
<2 to 4 lines: what it achieves and why>

#### A1.F1 <relative/file/path>
<one line: what changes and why>
- [ ] A1.F1.1 `functionName()` — <the change>. Done when: <a check someone can see>.
```

## Criteria

- Every task names a real function, its file, the change and a `Done when:`. No "TBD" and no "handle errors".
- IDs never change: new items are appended, done ones keep their `[x]` row. The checkboxes decide what is done; `n/m` follows them.
- Two plans on the same code: one task list, the newer intent wins, and the older plan becomes `superseded` in the registry. When neither can win, add a `⚠ CONFLICT` line for the person.
- The plan and each area file stay within 250 lines. Detail over about 40 lines moves to `areas/<area-id>-<slug>.md`, with the heading, summary and a link left behind.
- Keep the person's edits and ticks. Never change or delete a source plan.
- Then update only the index cells `Plans`, `Plan task`, `Status` and `Consolidated into` for the tasks you touched.

## No plans yet

Use the index's `⚠ refactor candidate` and `proposed` rows and a Grep for `TODO|FIXME|HACK`. Write the top 15 at most, one area per theme, each with `status: proposed` in its heading until the person accepts it. Read a file fully only when you write its tasks.

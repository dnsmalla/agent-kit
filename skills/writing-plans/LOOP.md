# Plan (Loop run)

Write the plan another agent implements in this same run. It is skilled, has file tools only, and knows nothing of what you read. Nobody can answer questions; the run itself runs the checks and commits.

## Work

1. Read the task. Find the code it touches with one or two searches, and read only the files you will name.
2. Decide. Settle every choice the task and code can settle, and say why in a few words. Leave a choice open only when just the person can make it.
3. Write the plan, as short as the work allows: a small change is one task and about 20 lines; stay under 120 lines.

## Format

```markdown
# <title>

**Goal:** <one sentence>
**Out of scope:** <what must not change>
**Decisions:** <choice — reason; or none>

### Task 1: <result>
- Files: `path` (create | modify:line | delete | move to `path`)
- Change: <exact behaviour, names, signatures, values>
- Tests: `test path` — <case → expected result>, one per behaviour and one error or edge case
- Done when: <what a reader can check>
```

## Rules

- A task is one result a reviewer could accept alone. Order tasks so each one leaves the code working.
- Be exact: real paths, real names, real values. Never "handle errors", "add tests" or "as above".
- Give code only where words would be ambiguous: a signature, a regex, a config block. Never write out whole files or whole tests; the implementer writes them.
- No steps for running commands, committing, or checking that a test fails.
- For a removal or move, list every file that refers to it.
- Every requirement of the task maps to a `Done when`. List any that this run cannot check (an install, a build, the network) once, under **Out of scope**.

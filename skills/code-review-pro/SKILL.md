---
name: code-review-pro
description: Professional code review for bugs, regressions, risks, and missing tests. Use when asked to review code, PRs, or changes.
---

# Code Review Pro

Provide a concise, high-signal review focused on correctness and risk.

## Output format

- Findings ordered by severity (P0 highest to P3 lowest)
- Each finding includes file path and line reference when possible
- State impact and a concrete fix
- If no findings, say so explicitly and note any test gaps

## Review checklist

- Behavior regressions and edge cases
- Error handling and logging
- Data validation and input boundaries
- Concurrency and race risks
- Performance hotspots and complexity
- Security issues (auth, secrets, injection, filesystem)
- Missing or weak tests

## Constraints

- Do not nitpick style unless it causes defects
- Prefer short, actionable bullets
- Avoid long explanations unless risk is high

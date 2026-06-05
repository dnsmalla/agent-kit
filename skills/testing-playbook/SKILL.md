---
name: testing-playbook
description: Create or update tests and a verification plan. Use when adding features, fixing bugs, or improving coverage.
---

# Testing Playbook

Create minimal, high-value tests and a verification plan.

## Workflow

- Identify critical paths and edge cases
- Choose the smallest test type that proves behavior
- Add tests near changed code
- Run tests if possible; report results

## Output format

- Test plan (what and why)
- Tests added or updated (file paths)
- Commands run and results
- Gaps or follow-ups

## Guidelines

- Prefer unit tests for logic, integration tests for boundaries
- Avoid brittle snapshots unless needed
- Keep fixtures small and readable

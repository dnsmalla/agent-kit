---
name: debugging-triage
description: Diagnose and fix bugs by reproducing, isolating, and verifying. Use when investigating errors or unexpected behavior.
---

# Debugging Triage

Find the root cause quickly and verify the fix.

## Workflow

- Reproduce with the smallest input
- Capture logs and exact error messages
- Isolate the failing component
- Form a hypothesis, test it, fix, verify

## Output format

- Repro steps
- Root cause summary
- Fix summary (files changed)
- Verification steps and results

## Guidelines

- Avoid speculative fixes without repro
- Add a regression test when possible
- Keep changes minimal and targeted

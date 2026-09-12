---
name: incident-report
description: >
  A fill-in-the-blanks incident report structure for post-incident writeups.
---

# Incident Report

## Summary

- **Date/time detected:**
- **Duration:**
- **Severity:**
- **Services affected:**

## Timeline

| Time | Event |
|---|---|
|   |   |

## Root cause

_What actually caused the incident, not just the trigger._

## Impact

_Who/what was affected, and how badly._

## Resolution

_What fixed it._

## Follow-up actions

- [ ] Action item 1
- [ ] Action item 2

Part of the `templates/` family (see `registry.yaml`). Consuming apps seed these
into a project; LLM-IDE surfaces them in its Doc Gen menu.

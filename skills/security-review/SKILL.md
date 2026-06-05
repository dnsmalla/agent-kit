---
name: security-review
description: Security risk review and mitigation guidance. Use when changes touch auth, secrets, inputs, or file/network access.
---

# Security Review

Identify risks and propose safe defaults.

## Checklist

- Auth and authorization checks
- Input validation and injection risks
- Secrets handling and logging
- File system access and path traversal
- Network calls and SSRF risks
- Dependency and supply chain risks

## Output format

- Risk summary (ordered by severity)
- Findings with fixes
- Residual risks and follow-ups

## Guidelines

- Prefer allowlists and explicit validation
- Avoid logging secrets or PII

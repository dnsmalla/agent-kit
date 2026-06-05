---
name: db-migrations
description: Plan and execute safe database schema migrations. Use when changing tables, indexes, or data models.
---

# Database Migrations

Make safe, reversible schema changes with minimal downtime.

## Output format

- Migration goals
- Schema changes (up/down)
- Data backfill strategy
- Rollout plan and rollback
- Verification queries

## Guidelines

- Prefer backward-compatible steps
- Add indexes before switching reads
- Avoid long locks; use batching

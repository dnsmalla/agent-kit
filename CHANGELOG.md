# Changelog

All notable changes to this repo are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/); versioning follows
[Semantic Versioning](https://semver.org/):

- **MAJOR** — breaking changes for consumers: skill deletions/renames,
  registry schema changes, install/sync contract changes.
- **MINOR** — new skills, new families, new tooling options.
- **PATCH** — fixes to skill content, docs, or scripts.

Consumers pin this repo via `.skills-lock` (full commit SHA). To upgrade:
re-run your sync script against the new ref, run your test suite, then
commit the updated lock. Check this file first for `BREAKING` entries.

## [Unreleased]

### Added
- `plan-structure-index` and `plan-director` (process) — maintain a plan
  structure index (folder/file/function indexes + plan registry) and
  consolidate collected plans into one hierarchical, line-limited master
  plan; both bootstrap from code when no plans exist yet. Built for
  LLM-IDE's Plan default loop, usable standalone.
- `verify-conclusion` (review) and `viz-artifact` (design) skills, absorbed
  from the visualization-system findings.

### Removed
- **BREAKING:** deleted `iis-summarization-score` — the scored IIS variant
  was a near-duplicate of `iis-summarization` (same pipeline, numeric
  remediation ranking). Use `iis-summarization` for IIS diagnosis.

## [3.0.0] — 2026-06-12

### Removed
- **BREAKING:** deleted 19 stub skills that carried no real content:
  api-design-versioning, architecture-decisions, ci-cd-pipelines,
  code-review-pro, data-etl, db-migrations, debugging-triage,
  dependency-upgrades, devops-infra, docs-concise, environment-audit,
  frontend-ux, incident-response, observability-logging, performance-opt,
  refactor-safe, release-management, security-review, testing-playbook.
  Replacements: `/security-review` (built-in command),
  `test-driven-development`, `web-design`, `code-review`,
  `performance-budget`, `systematic-debugging`.

### Changed
- **BREAKING:** renamed underscore skill ids/dirs to kebab-case:
  `error_handling`→`error-handling`, `excel_io`→`excel-io`,
  `gurobi_params`→`gurobi-params`, `type_hints`→`type-hints`,
  `iis-summarization_score`→`iis-summarization-score`.
- Trimmed 12 over-long frontmatter descriptions (~25% lower per-session
  token cost) without removing any trigger phrases.
- Reclassified color-selection, design-pass, web-design into a new
  `design` family; retired the `engineering` family.

### Added
- `result-explanation` registered in registry.yaml (was missing).
- This changelog and the semver policy above.

## [2.0.0] — 2026-06-05

### Added
- Centralized `registry.yaml` manifest governing all skill families.
- Manifest-driven `scripts/install.sh` (tool + stack filtering, relative
  symlinks, prune).
- `scripts/sync.sh <family> <target>` front-door for app consumers;
  consumer version pinning via `.skills-lock`.
- CI: `scripts/validate.sh` + `scripts/test-install.sh` on every push/PR.

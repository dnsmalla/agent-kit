---
name: test-structure-setup
description: >-
  Use when a repo has no test folder or no runnable test command — reads the Loop's TEST-STRUCTURE.md (status: missing) and creates the smallest working test layout for the languages present, one package per run. Never writes application code.
---

# Test Structure Setup

Create a working, conventional test layout where TEST-STRUCTURE.md reports `status: missing`. One package per run; stop when the Input reports `status: ok`.

**Announce at start:** "I'm using the test-structure-setup skill to create a test folder and runner."

## Locating the paths
1. Supplied paths win: `Input:` is `llm-doc/loop/test/TEST-STRUCTURE.md`; `Write output to:` is the repo root the layout is created under.
2. Resolve relative paths against the repo root first, then the project root (the directory holding `system/project.json`).

## Procedure
1. Read the Input. If `status: ok`, change nothing and say "Structure already present."
2. Pick ONE package from `## Notes` (the first note names it). By language:
   - **Swift package** (`Package.swift` without `.testTarget`): add `.testTarget(name: "<LibraryTarget>Tests", dependencies: ["<LibraryTarget>"])` to `targets:` and create `Tests/<LibraryTarget>Tests/<LibraryTarget>Tests.swift` with one real test of an existing public symbol (import with `@testable import <LibraryTarget>`).
   - **Node package** (`package.json` without a runnable `scripts.test`): set `"test": "node --test tests/"` and create `tests/<firstModule>.test.mjs` with `import { test } from 'node:test'; import assert from 'node:assert/strict';` and one real assertion on an exported function. Do not add dependencies.
   - **Python** (`.py` files, no pytest config): use the layered layout. Create `pytest.ini` with `[pytest]\ntestpaths = tests/unit tests/integration\naddopts = --import-mode=importlib` and ONE test under `tests/unit/` mirroring the source package (`logic/domain/x.py` → `tests/unit/domain/test_x.py`) with one real assertion. Create `tests/integration/` or `tests/performance/` only when a real test goes in it.
   - **Go** (`go.mod`): create `<pkg>/<first>_test.go` with one real `func TestX(t *testing.T)`.
3. The one test must exercise real behaviour of an existing function (read it first); never `assert true`.
4. Finish with one line `Created: <testDir> (<command>)`.

## Rules
- Only manifests, runner config and the new test file(s). Never edit application source.
- Never create empty folders or placeholder files: every file you create holds real content.
- Never add a dependency or a network step. Never commit.
- A later Test Structure stage re-detects; if detection still says missing, say what else it needs in your reply.

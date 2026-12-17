---
name: test-structure-setup
description: >-
  Use when a repo has no test folder or no runnable test command — reads the Loop's TEST-STRUCTURE.md (status: missing) and creates the smallest working test layout for the languages present, one package per run. Never writes application code.
---

# Test Structure Setup

Create the smallest working test layout for one package. `Input:` is `llm-doc/loop/test/TEST-STRUCTURE.md`; `Write output to:` is the repo root.

1. On `status: ok`, change nothing and say "Structure already present."
2. Take the package the first line of `## Notes` names, read one existing function in it, and add one test that checks its real behaviour:
   - **Swift** (`Package.swift` without `.testTarget`): add `.testTarget(name: "<Lib>Tests", dependencies: ["<Lib>"])` and `Tests/<Lib>Tests/<Lib>Tests.swift`, with `@testable import <Lib>`.
   - **Node** (no runnable `scripts.test`): set `"test": "node --test tests/"` and add `tests/<module>.test.mjs` with `node:test` and `node:assert/strict`.
   - **Python** (no pytest config): `pytest.ini` with `[pytest]`, `testpaths = tests/unit tests/integration` and `addopts = --import-mode=importlib`, and one test under `tests/unit/` that mirrors the source path (`logic/domain/x.py` → `tests/unit/domain/test_x.py`).
   - **Go**: `<pkg>/<first>_test.go`.
3. End with `Created: <testDir> (<command>)`, and say what else detection may need.

Only manifests, runner config and the new test. No application code, dependency, network step, empty folder, placeholder or commit.

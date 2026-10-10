---
name: test-gap-writer
description: Use when a Test loop stage should add real tests for the untested functions of ONE source file — reads TEST-MAP.md (ranked by code-graph fan-in) and TEST-STRUCTURE.md (where tests go, how they are named), writes behaviour tests, never edits the source. One source file per run.
---

# Test Gap Writer

Add tests for the untested functions of exactly **one** source file per run, chosen from the code-graph ranking. Writes test files only; never edits the source under test, build config or existing tests.

**Announce at start:** "I'm using the test-gap-writer skill to add tests for one untested file."

## Locating the paths
1. Supplied paths win: `Input:` is `llm-doc/loop/test/TEST-MAP.md`; `Write output to:` is the repo root. Read `llm-doc/loop/test/TEST-STRUCTURE.md` next to the Input for placement and naming.
2. Resolve relative paths against the repo root first, then the project root.

## Procedure
1. Read both files. Under "Untested functions", take the first entry whose file is a plain code module — skip SwiftUI `View` files, entry points (`main.swift`, `server.mjs`, `App.tsx`), generated files, anything under `Resources/`. Collect EVERY untested function of that file (the map lists them; fan-in order). Say which file and why.
2. Read the file fully, and one existing test file from the matching test root (TEST-STRUCTURE.md "Where a new test goes") to copy its imports, naming and helpers.
3. Create the test file at exactly the path TEST-STRUCTURE.md gives for that source (`<testDir>/<name from the naming rule>`). If that file already exists, add a NEW file `<stem>GapTests.<ext>` (Swift) / `<stem>.gap.test.<ext>` (JS) / `test_<stem>_gap.py` (Python) instead; never modify an existing file.
4. Write one or more tests per untested function (3–8 total): assert outputs and state transitions; no mocks of the unit itself; no `XCTAssertTrue(true)`; each test must fail if the function body were replaced by a stub. For an async or throwing function, cover the success path and one error path.
5. Do not run the suite (the next stage does). Leave the tree building: a missing helper goes inside the new test file.
6. Finish with one line `Covered: <source path> (<function names>)`, or `Covered: none — <reason>` when every candidate is unsuitable.

## Rules
- One source file per run. Only NEW files under the test root — the Loop reverts anything else and fails the stage.
- Construction-only or constant-only tests do not count; test behaviour.
- Never commit.

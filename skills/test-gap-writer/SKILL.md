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

## Batch mode

When the Input is `llm-doc/loop/refactor/NEXT-BATCH.md` (one refactor batch), cover EVERY source file listed under `- Tests: missing` in that batch. Several files per run are expected in this mode; the one-file rule applies only to map mode above.

1. Read the Input and collect the source files listed under `- Tests: missing`. If the batch says `- Tests: present` or lists none, finish with `Covered: none — batch has no missing tests`.
2. Read `llm-doc/loop/test/TEST-MAP.md` (untested functions per file) and `llm-doc/loop/test/TEST-STRUCTURE.md` (where a new test goes, how it is named) from the repo's Loop folder.
3. For each listed file, in turn:
   - Read the source file fully and read its untested functions from TEST-MAP.md.
   - Read one existing test file from the matching test root to copy its imports, naming and helpers.
   - Create the test file at the path TEST-STRUCTURE.md gives for that source. If it already exists, use the GapTests naming from step 3 of map mode instead; never modify an existing file.
   - Write characterisation tests: for each untested function, pin its current outputs and state transitions (3–8 tests per file), so a refactor that changes behaviour fails. Cover one error path for async or throwing functions.
4. Do not run the suite. Leave the tree building: a missing helper goes inside the new test file.
5. Finish with one `Covered:` line per file, in the form `Covered: <source path> (<function names>)`.

## Rules
- One source file per run in map mode (see Batch mode for refactor batches). Only NEW files under the test root — the Loop reverts anything else and fails the stage.
- Construction-only or constant-only tests do not count; test behaviour.
- Never commit.

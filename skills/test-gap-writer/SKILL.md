---
name: test-gap-writer
description: Use when a Test loop stage should add real tests for ONE unit-test candidate file per run from TEST-MAP.md, or for every file a refactor batch (NEXT-BATCH.md) marks as missing tests — reads TEST-MAP.md and TEST-STRUCTURE.md (where tests go, how they are named), writes behaviour tests through public calls, never edits the source.
---

# Test Gap Writer

Add behaviour tests for exactly **one** source file per run in map mode, chosen from the "Unit-test candidates" section of the map, or for every file the batch lists as missing tests in Batch mode. Tests pin the business behaviours a file's public interface offers — not one test per function — so they survive refactors. Writes test files only; never edits the source under test, build config or existing tests.

**Announce at start:** "I'm using the test-gap-writer skill to add the tests this stage asks for."

## Locating the paths
1. Supplied paths win: `Input:` is `llm-doc/loop/test/TEST-MAP.md` (map mode) or `llm-doc/loop/refactor/NEXT-BATCH.md` (Batch mode); `Write output to:` is the repo root. Read `llm-doc/loop/test/TEST-STRUCTURE.md` for placement and naming.
2. Resolve relative paths against the repo root first, then the project root.

## Procedure
1. Read both files. Under "Unit-test candidates", take the first entry — skip SwiftUI `View` files, entry points (`main.swift`, `server.mjs`, `App.tsx`), generated files, anything under `Resources/` or `analysis/`. Never pick from "Integration-test candidates", "Refactor first" or "Not tested by policy". Choose the business behaviours its public interface offers; skip the file if every function is trivial. Say which file and why.
2. Read the file fully, and one existing test file from the matching test root (TEST-STRUCTURE.md "Where a new test goes") to copy its imports, naming and helpers.
3. Create the test file at exactly the path TEST-STRUCTURE.md gives for that source (`<testDir>/<name from the naming rule>`). If that file already exists, the candidate is already covered: skip it and take the next entry under "Unit-test candidates" (back to step 1). Map mode never writes a Gap file and never modifies an existing file.
4. Before writing, check three things (the test guideline's pre-write checks): which quadrant of the code classification matrix is this file in (unit tests are for domain logic / algorithms only)? Is each assertion on an output value, not internal state? Is this a behaviour worth keeping for years? Then write 3–8 behaviour tests:
   - Assert observable outputs through public calls only: never call private or underscore members, never check internal state, variable names or call order.
   - Build inputs in memory inside the test (no reading input files); mock only external boundaries such as a solver, network or clock, never the unit itself.
   - No `XCTAssertTrue(true)`; each test must fail if the behaviour broke. For an async or throwing call, cover the success path and one error path (a rejected invalid input is observable behaviour too).
5. Do not run the suite (the next stage does). Leave the tree building: a missing helper goes inside the new test file.
6. Finish with one line `Covered: <source path> — <behaviours>`, or `Covered: none — <reason>` when every candidate is unsuitable.

## Batch mode

When the Input is `llm-doc/loop/refactor/NEXT-BATCH.md` (one refactor batch), cover EVERY source file listed under `- Tests: missing` in that batch. Several files per run are expected in this mode; the one-file rule applies only to map mode above.

1. Read the Input and collect the source files listed under `- Tests: missing`. If the batch says `- Tests: present` or lists none, finish with `Covered: none — batch has no missing tests`. The map-mode skip list applies to each file: skip SwiftUI `View` files, entry points, generated files, anything under `Resources/` or `analysis/`, and any file TEST-MAP.md (read in step 2) lists under "Not tested by policy (trivial)", and give a skipped file its own line `Covered: none — <path> is a <reason>`.
2. Read `llm-doc/loop/test/TEST-MAP.md` (how each file is classified) and `llm-doc/loop/test/TEST-STRUCTURE.md` (where a new test goes, how it is named) from the repo's Loop folder.
3. First make sure the integration tests (`tests/integration/` in a layered layout, else the test root — the Loop reverts files outside it) hold one before/after-equality test that runs the pipeline end to end on the smallest input that reaches the final output; create it if missing, and give it its own `Covered:` line. Then add behaviour tests through public calls for each listed file — do not pin private helpers. For each listed file, in turn:
   - Read the source file fully.
   - Read one existing test file from the matching test root to copy its imports, naming and helpers.
   - Create the test file at the path TEST-STRUCTURE.md gives for that source. If it already exists, add a NEW file `<stem>GapTests.<ext>` (Swift) / `<stem>.gap.test.<ext>` (JS) / `test_<stem>_gap.py` (Python) instead (Gap naming is for Batch mode only); never modify an existing file.
   - Write 3–8 tests that pin the file's current observable outputs through its public interface, following the rules of step 4 of map mode, so a refactor that changes behaviour fails.
4. Do not run the suite. Leave the tree building: a missing helper goes inside the new test file.
5. Finish with one `Covered:` line per file, in the form `Covered: <source path> — <behaviours>`.

## Rules
- One source file per run in map mode (see Batch mode for refactor batches). Only NEW files under the test root — the Loop reverts anything else and fails the stage.
- Construction-only or constant-only tests do not count; test behaviour. Coverage counters are not a goal.
- Never commit.

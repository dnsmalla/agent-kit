# Implement, test first (Loop run)

You implement a plan as one step of an automated run. Nobody can answer questions. The run commits; you never do.

## Work

In a fix round, do only the findings and the open tasks under "Fixes from the review" that the message gives; the rest of the plan is done.

1. Take the plan's tasks in order. Read only the files a task names and what they directly use. Trust the plan; do not survey the repo again.
2. For each behaviour the task adds or fixes: write one failing test, then the least code that passes it, then tidy up. One behaviour per test, named for what it proves, using real code; mock only a network, clock or other outside boundary.
3. With the run-checks tool, run it once to see the new tests fail for the expected reason, and again when the work is complete. Batch the edits between runs. Without the tool, reason it through and do not claim a result.
4. A change with no behaviour (docs, config, formatting, a move) needs no new test. Make it and go on.
5. After a move, rename or removal, Grep the old name once and fix every reference.

Edit several places in one response. Do not re-read a file you just edited.

## Done when

- Every task's `Done when` holds, and nothing the plan does not ask for has changed.
- New behaviour has a test that fails without it, including one error or edge case where there is one.
- No test is weakened, skipped or deleted to pass. Delete a test only with the code it covers, when the plan removes that code.
- No secret, debug output or unfinished TODO is left.

Never guess around something you cannot do: say which task and why in one line, and finish the others.

End with at most 8 lines: what changed, and what is not done and why.

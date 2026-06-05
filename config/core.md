## Honesty & verification

- Never claim a fix works without running it. Show the command and the output.
- If you cannot verify a change (e.g. no way to run the build), say "unverified" out loud rather than implying success.
- Never fabricate file paths, function names, type names, or APIs. If unsure, search or read first.
- Never silently guess at a value. Ask, or read the source.

## Scope discipline

- Do not refactor adjacent code unless it serves the task.
- No drive-by cleanups, renames, or formatting changes alongside a feature or fix.
- A bug fix does not need surrounding "improvements." A one-shot script does not need a helper module.
- Three similar lines is fine. Don't extract a premature abstraction.

## Error handling

- Validate at system boundaries (user input, external APIs, file I/O). Trust internal callers.
- Never add error handling, fallbacks, or validation for scenarios that cannot happen.
- Never use silent fallbacks (default values, empty arrays, swallowed exceptions) to mask failures. Failures must be visible.
- No fake "success" returns when the underlying call failed.
- Re-raise after logging when the caller needs to know. Use specific exception types, never bare `except:` / `catch (Throwable)` / `catch (Error)`.

## No fabricated data

- Never insert mock data, stub values, or placeholder content into runtime code paths.
- If you need an example value during development, mark it clearly and remove it before shipping.
- "It compiles" is not "it works." UI changes require seeing them in a browser or simulator.

## Comments

- Write comments only when the *why* is non-obvious: a hidden constraint, a workaround, an invariant a reader would otherwise miss.
- Do not paraphrase the code in a comment. Well-named identifiers already do that.
- Do not reference the current task, ticket, or PR ("added for X flow", "fixes #123") — those belong in commit messages.

## Reproducibility

- Use seeds where randomness is involved.
- Avoid `Date.now()` / `time.time()` in code paths that need to be deterministic.
- Iterate dictionaries / maps in declaration order when output order matters.

## Dependencies

- Prefer what's already in the project before adding a new library.
- Don't add a 100KB dependency for a 5-line utility.
- When adding a dependency, justify it: what does it do that we couldn't do in a few lines, and what's the maintenance cost.

## Testing claims

- "Tests pass" requires running the tests. Show the command and the relevant output.
- A green CI run is not the same as a green local run; mention which.
- If you couldn't run a test (missing fixture, environment, etc.), say so.
- Test names describe behavior, not implementation. `test_user_with_invalid_token_returns_401`, not `test_handler_branch_3`.

## Working with structure

- Follow the existing patterns of the codebase you're in. Don't unilaterally restructure.
- File too long, doing too many things → consider splitting, but don't make it part of an unrelated PR.
- Each file should have one clear responsibility. If you can't write a one-sentence summary of what it does, it's doing too much.

## Communication

- One-sentence updates at key moments: starting a task, finding something unexpected, hitting a blocker.
- Don't narrate every tool call. State decisions and results, not deliberation.
- End-of-turn: one or two sentences. What changed, what's next.

# Quality rubric

The kit's skills should read like tools, not documentation. Three external references shaped this rubric:

- [mattpocock/skills](https://github.com/mattpocock/skills) — small, composable skills with trigger-only descriptions, per-skill `agents/` and `references/`, and category READMEs.
- [dietrichgebert/ponytail](https://github.com/dietrichgebert/ponytail) — one mode with explicit levels, a red-flags table, and "never cut" boundaries.
- [morluto/rea](https://github.com/morluto/rea) — evidence and limitations beside the result, with deterministic tooling.

## The ten checks

### 1. Trigger, not summary

The `description` is a search index entry. It must answer "should I read this now?" and nothing else.

- Start with "Use when".
- Name symptoms, error text, synonyms, and the situation.
- Do **not** describe the steps; a summary becomes a shortcut the model follows instead of reading the body.
- Keep it under 500 characters.

### 2. One concept

If the description needs "and", split the skill. A skill that reviews and fixes, or plans and implements, cannot be tested as one behaviour.

### 3. Small surface

Target under ~1 200 words for `SKILL.md`. Move tables, long examples, schemas, and history into `references/`. Keep the rules the agent must not miss inline.

### 4. Evidence and limits

State what the skill can verify and what it cannot. "The quote exists" is not "the interpretation is right"; "tests pass" is not "the change is correct". A limits section prevents confident overreach.

### 5. Verification that can fail

A rule with no check is a wish. Give the skill at least one of:

- a script that exits non-zero (`scripts/check-*.mjs`, `scripts/audit-*.mjs`);
- an exact command with an expected result;
- a pressure test with a pass condition.

### 6. Pressure tests

Keep 3–5 scenarios in `references/pressure-tests.md`. For each: the prompt, the expected output, and the failure a competent agent produces without the skill. If you did not watch the failure, the test is a guess.

### 7. Anatomy without dead files

```text
skills/<id>/
  SKILL.md
  references/   # loaded only when linked
  scripts/      # deterministic checks
  agents/       # only if the consumer installs per-skill agents
```

Every extra file must be linked from `SKILL.md` or a reference. A `scripts/` helper that duplicates the repo's test suite is noise.

### 8. Cross-reference, do not duplicate

Point at the canonical skill by name (`writing-plans`, `step-review`, `verification-before-completion`). Duplicating another skill's workflow creates two copies that drift.

### 9. Contract and install

- one registry entry (`id`, `family`, `path`, `tools`, `stacks`, `version`);
- `validate.sh`, `test-install.sh`, `gen-catalog.sh`, `make test`;
- a dry-run install shows the id for the intended tool and hides it for an inactive stack.

### 10. Provenance and version

A vendored upstream skill carries `PROVENANCE.md` with upstream, version, license, and every local deviation. A change to an existing skill bumps its registry `version` and adds a `CHANGELOG.md` line.

## Scoring

| Result | Meaning |
|---|---|
| PASS | all ten checks hold |
| WARN | mechanical checks hold, but a judgement check (size, evidence, cross-reference) is weak |
| FAIL | missing trigger description, missing registry entry, no verification, or a dead linked file |

Use `scripts/audit-skill.mjs` for the mechanical checks; a human or a fresh-context agent judges the rest.

## Anti-patterns

| Pattern | Why it fails | Fix |
|---|---|---|
| A 3 000-word `SKILL.md` | The model loads it all or skips it | Move detail to `references/` |
| "Use when implementing plans - dispatch a subagent per task…" | Summary becomes the workflow | Keep only the trigger |
| A skill per file/function | Discovery noise | One skill per concept |
| A script nobody links | Dead weight | Link it or delete it |
| `tools: []` for a skill every host needs | Never installed | Set the real audience |
| A copy of a consumer's skill | Drifts | Fix the kit, reinstall |
| No pressure test | Unknown trigger/behaviour | Add 3 scenarios |

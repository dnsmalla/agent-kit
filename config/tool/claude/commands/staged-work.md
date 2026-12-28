# Staged Work

Run a professional, staged workflow for any task.

## Instructions

1. **Plan**: Clarify scope and acceptance criteria.
2. **Implement**: Make minimal, correct changes.
3. **Test**: Run or propose tests.
4. **Docs**: Update documentation if behavior or usage changed.

## Agent routing

- Large tasks: this session stays the orchestrator and dispatches the specialists (orchestration policy §4).
- Small tasks: use relevant skills only.

## Example

```
/staged-work
"Add a new endpoint for report exports"
```

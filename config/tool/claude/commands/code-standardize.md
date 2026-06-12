# Code Standardize Command

Apply GRID coding standards to the current code.

## Description
This command ensures code follows GRID project standards including:
- Line length: 100 characters
- Formatter: Black
- Linter: Ruff
- Type hints required
- Docstrings required
- UTF-8 encoding

## Instructions
1. Review the selected code or current file
2. Apply GRID coding standards:
   - Format with Black (line-length=100)
   - Fix Ruff linting issues
   - Add missing type hints
   - Add missing docstrings (Google style)
   - Ensure UTF-8 encoding for file I/O
3. Report what was changed and why
4. If Gurobi code, ensure proper model disposal and error handling

## Example Usage
```
/code-standardize
```

Then select code or specify a file to standardize.

## Related Files
- See `CLAUDE.md` or `AGENTS.md` for full GRID standards
- Skills: `type-hints.md`, `docstrings.md`, `error-handling.md`


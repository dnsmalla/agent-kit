# Lint Fix Command

Fix all linting issues in the current file or selection.

## Description
Automatically fix Python linting issues using Ruff and Black.

## Instructions
1. Identify all linting issues in the target code
2. Apply automatic fixes:
   - Run Black formatter (line-length=100)
   - Fix Ruff auto-fixable issues
   - Report non-auto-fixable issues with suggestions
3. Preserve code functionality
4. Show summary of fixes applied

## Example Usage
```
/lint-fix
```

## Linting Tools
- **Black**: Code formatter (line-length=100)
- **Ruff**: Fast Python linter
- **MyPy**: Type checking (if configured)

## What Gets Fixed
- Import sorting
- Unused imports/variables
- Whitespace issues
- Line length violations
- Trailing commas
- Quote consistency


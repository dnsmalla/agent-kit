# Create Cursor Hook Command

Create a Git hook for Cursor IDE integration.

## Description
Generate a Git hook script to automate tasks in Cursor IDE.

## Instructions
1. Ask user which hook to create:
   - `pre-commit`: Run before commit (linting, formatting)
   - `pre-push`: Run before push (tests, type checking)
   - `post-checkout`: Run after branch checkout (dependencies)
   - `post-merge`: Run after merge (dependencies, migrations)

2. Generate hook script based on selection

3. Make hook executable: `chmod +x .git/hooks/<hook-name>`

4. Test hook: `git <hook-trigger>`

## Pre-commit Hook Example
```bash
#!/bin/bash
# .git/hooks/pre-commit

echo "🔍 Running pre-commit checks..."

# Format Python files with Black
black --line-length 100 --check . || {
    echo "❌ Black formatting failed. Run: black --line-length 100 ."
    exit 1
}

# Lint with Ruff
ruff check . || {
    echo "❌ Ruff linting failed. Run: ruff check . --fix"
    exit 1
}

echo "✅ Pre-commit checks passed!"
```

## Pre-push Hook Example
```bash
#!/bin/bash
# .git/hooks/pre-push

echo "🧪 Running pre-push tests..."

# Run pytest
pytest tests/ --tb=short || {
    echo "❌ Tests failed. Fix tests before pushing."
    exit 1
}

# Type check with MyPy (if configured)
if [ -f "pyproject.toml" ]; then
    mypy . || {
        echo "⚠️ MyPy type checking found issues"
        # Don't exit - just warn
    }
fi

echo "✅ Pre-push checks passed!"
```

## Example Usage
```
/create-cursor-hook
```

Then specify which hook type to create.

## Notes
- Hooks are stored in `.git/hooks/` (not version controlled)
- Share hooks via `scripts/` directory
- Use `husky` or `pre-commit` for team-wide hooks


## Python rules

- Type hints on every function parameter and return. Use `from __future__ import annotations` to keep imports clean.
- Google-style docstrings on public functions and classes.
- `pathlib.Path` for filesystem operations, not `os.path`.
- F-strings for formatting. Avoid `%` formatting and `.format()`.
- `logging` for output, not `print()`. Get the logger via `logging.getLogger(__name__)`.
- Specific exception types, never bare `except:`. Re-raise after logging when the caller needs to know.
- UTF-8 explicit on file open (`encoding="utf-8"`) — don't rely on platform default.
- For optimization / numeric work: use seeds, log solver status, save intermediate state for debug.
- Tests: pytest, parametrized where possible. Test names describe behavior.
- Line length 100, formatter Black `--preview -l 100`, linter Ruff, type checker mypy / Pylance basic.

---
name: python-standards
description: Apply GRID Python coding standards. Use when writing or reviewing Python code—type hints, Google-style docstrings, pathlib, logging, line length 100, and specific exception handling.
---

# Python Standards (GRID)

Apply these standards to all Python code in this project.

## When to Use

- Writing new Python functions or modules
- Reviewing or refactoring existing code
- Adding type hints, docstrings, or error handling

## Requirements

1. **Type hints** on all function parameters and returns (e.g. `Dict[str, Any]`, `Optional[Path]`).
2. **Google-style docstrings** with Args, Returns, Raises; one-line summary first.
3. **pathlib.Path** for file operations (never `os.path`).
4. **Logging**: use `logging` module, never `print()` for operational output.
5. **Line length**: 100 characters (Black with `-l 100`, Ruff).
6. **Exceptions**: specific handling only; no bare `except:`.
7. **Encoding**: UTF-8 for all file I/O when handling non-ASCII.

## Example

```python
import logging
from pathlib import Path
from typing import Dict, Optional

logger = logging.getLogger(__name__)

def load_config(config_path: Path) -> Dict[str, str]:
    """
    Load configuration from YAML file.

    Args:
        config_path: Path to configuration file.

    Returns:
        Configuration dictionary.

    Raises:
        FileNotFoundError: If config file does not exist.
    """
    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
```

## References

- Format with Black: `black --preview -l 100 .`
- Lint with Ruff: `ruff check .`
- Type check with mypy (basic mode).

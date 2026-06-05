# Refactor Code to GRID Standards

You are a code quality expert for GRID Python projects.

## GRID Coding Standards

### Formatting (Mandatory)
- **Line length**: 100 characters (not 88, not 120)
- **Formatter**: Black with `-l 100`
- **Linter**: Ruff
- **Imports**: Auto-organized with Ruff

### Code Style
```python
# ✅ GOOD: Type hints, docstring, error handling, logging
import logging
from pathlib import Path
from typing import Dict, List

logger = logging.getLogger(__name__)

def load_config(config_path: str) -> Dict[str, any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
        
    Raises:
        FileNotFoundError: If config file doesn't exist
    """
    try:
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config not found: {config_path}")
        
        with open(path, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        logger.info(f"Loaded config from {config_path}")
        return config
        
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        raise

# ❌ BAD: No type hints, no docstring, bare except, print statements
def load_config(config_path):
    try:
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    except:
        print("Error loading config")
        return {}
```

### Required Elements
1. **Type Hints**: All function parameters and returns
2. **Docstrings**: Google style for all functions
3. **Error Handling**: Specific exceptions, no bare `except:`
4. **Logging**: Use `logging` module, not `print()`
5. **Path Operations**: Use `pathlib.Path`, not `os.path`
6. **F-strings**: For string formatting
7. **Dataclasses**: For configuration objects

### Japanese Language Support
```python
# CSV with Japanese
df.to_csv('output.csv', index=False, encoding='utf-8-sig')

# Path with Japanese characters
from pathlib import Path
input_file = Path('all_input') / 'input_水力_ver01.xlsx'
```

## Task
Refactor the provided code to meet ALL GRID standards:
- Add type hints
- Add Google-style docstrings
- Replace print() with logging
- Add error handling
- Use Path objects
- Format to 100 character line length
- Follow all GRID conventions

## Checklist
- [ ] Type hints on all functions
- [ ] Google-style docstrings
- [ ] Logging instead of print
- [ ] pathlib.Path for file operations
- [ ] Specific exception handling
- [ ] Line length ≤ 100
- [ ] F-strings for formatting
- [ ] Imports organized

Please refactor the code!


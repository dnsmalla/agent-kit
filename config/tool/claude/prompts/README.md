# Claude Code Custom Prompts

This directory contains pre-configured prompts for common GRID development tasks.

## Available Prompts

### 🚀 `optimize_gurobi.md`
**Use when**: Gurobi model has performance issues (slow solve time, large MIP gap)

**What it does**:
- Analyzes model formulation
- Suggests optimal solver parameters
- Identifies performance bottlenecks
- Provides code improvements

**Usage**: Reference this prompt when working on Gurobi optimization issues

---

### 📊 `debug_excel_io.md`
**Use when**: Excel file reading/writing issues

**What it does**:
- Debugs pandas Excel operations
- Handles Japanese character encoding
- Fixes large file performance issues
- Provides error handling templates

**Common issues covered**:
- FileNotFoundError
- Japanese character problems
- Large file handling
- Timestamp in filenames

---

### 🔧 `refactor_grid_code.md`
**Use when**: Code needs to meet GRID standards

**What it does**:
- Adds type hints
- Adds Google-style docstrings
- Replaces print() with logging
- Fixes line length (100 chars)
- Improves error handling

**Standards applied**:
- Black formatter (line length: 100)
- Ruff linter
- Type hints (mypy)
- pathlib.Path for file operations
- Comprehensive error handling

---

## How to Use

### Method 1: Reference in Chat
```
"Help me optimize this Gurobi model. 
Follow the guidelines in prompts/optimize_gurobi.md"
```

### Method 2: Copy Template
Open the prompt file and use it as a template for your specific issue.

### Method 3: Create New Prompts
Add your own custom prompts following the same structure:

```markdown
# Prompt Title

Brief description

## Context
- Relevant background

## Task
- What to do

## Expected Output
- What format

## Example
- Code examples
```

---

## Creating Custom Prompts

### Template Structure
```markdown
# [Prompt Name]

[One sentence description]

## Context
- Project type
- Technologies used
- Standards to follow

## Common Issues
- Issue 1
- Issue 2

## Task
Help with X by:
1. Step 1
2. Step 2

## Expected Output
- Output format
- Code examples
- Explanations

## Example Template
\`\`\`python
# Code example
\`\`\`
```

### Best Practices
1. **Be Specific**: Clearly define the task
2. **Provide Context**: Mention GRID standards, technologies
3. **Include Examples**: Show good vs bad code
4. **Add Checklists**: Help verify completeness
5. **Keep Updated**: Update as standards evolve

---

## Prompt Categories

### Code Quality
- `refactor_grid_code.md` - Meet GRID standards
- `add_type_hints.md` - Add type hints
- `add_logging.md` - Add comprehensive logging

### Optimization
- `optimize_gurobi.md` - Gurobi performance
- `optimize_pandas.md` - Pandas performance
- `memory_optimization.md` - Reduce memory usage

### Debugging
- `debug_excel_io.md` - Excel file issues
- `debug_gurobi.md` - Gurobi model issues
- `debug_encoding.md` - Japanese encoding issues

### Documentation
- `write_docstrings.md` - Add docstrings
- `write_readme.md` - Create README
- `api_documentation.md` - API docs

---

## GRID Standards Reference

### Quick Checklist
```python
# ✅ All functions must have:
def function_name(param: str) -> Dict[str, any]:
    """
    One-line summary.
    
    Args:
        param: Description
        
    Returns:
        Description
        
    Raises:
        ExceptionType: When
    """
    logger.info(f"Starting {function_name}")
    # Implementation
```

### Formatting
- Line length: **100** (not 88, not 120)
- Formatter: Black with `-l 100`
- Linter: Ruff
- Type checker: mypy

### Required
- ✅ Type hints on all functions
- ✅ Google-style docstrings
- ✅ Logging (not print)
- ✅ pathlib.Path (not os.path)
- ✅ Specific exceptions (not bare except)
- ✅ F-strings (not %)
- ✅ UTF-8 encoding for Japanese

---

## Contributing

Add new prompts that would be useful for GRID projects!

1. Create new `.md` file in `prompts/`
2. Follow the template structure
3. Test with Claude Code
4. Add to this README
5. Submit merge request

---

**Last Updated**: October 2025  
**For**: Claude Code with GRID Projects


# Add Tests Command

Generate comprehensive unit tests for the selected code.

## Description
Create pytest-based unit tests following GRID standards.

## Instructions
1. Analyze the selected function/class/module
2. Generate test cases covering:
   - Happy path (normal operation)
   - Edge cases (boundary conditions)
   - Error cases (exception handling)
   - Gurobi-specific: infeasible/unbounded models
3. Use pytest fixtures where appropriate
4. Follow GRID naming: `test_<function_name>_<scenario>`
5. Add docstrings to test functions
6. Aim for >80% code coverage

## Test Structure
```python
import pytest
from pathlib import Path
import pandas as pd

def test_function_name_happy_path():
    """Test normal operation with valid inputs."""
    # Arrange
    input_data = ...
    expected = ...
    
    # Act
    result = function_name(input_data)
    
    # Assert
    assert result == expected

def test_function_name_edge_case():
    """Test edge case: empty input."""
    with pytest.raises(ValueError):
        function_name([])
```

## Example Usage
```
/add-tests
```

Then select the code to test.

## Related
- See `test_template.py` for full template
- Skills: `error_handling.md`


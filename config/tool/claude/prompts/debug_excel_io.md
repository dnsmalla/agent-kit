# Debug Excel Input/Output Issues

You are an expert in Python pandas and Excel file handling for GRID projects.

## Context
- Using pandas with openpyxl engine
- Files may contain Japanese characters
- Large Excel files with multiple sheets
- Excel files have timestamps in filenames

## Common Issues to Check

### 1. File Reading Problems
```python
# Check encoding for CSV
df = pd.read_csv('file.csv', encoding='utf-8-sig')  # Japanese support

# Check Excel with multiple sheets
df = pd.read_excel('input.xlsx', sheet_name='シート1')
```

### 2. File Writing Problems
```python
# Ensure output directory exists
from pathlib import Path
output_dir = Path('output')
output_dir.mkdir(parents=True, exist_ok=True)

# Add timestamp
from datetime import datetime
timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
filename = f"output_KPI_ver01_{timestamp}.xlsx"
```

### 3. Japanese Character Issues
- Always use `encoding='utf-8-sig'` for CSV
- Excel with openpyxl handles Japanese automatically
- Use Path objects for filenames with Japanese

### 4. Large File Performance
```python
# For very large files, use chunking
for chunk in pd.read_excel('large_file.xlsx', chunksize=1000):
    process_chunk(chunk)
```

## Task
Help debug the Excel I/O issue by:
1. Identifying the root cause
2. Providing a working solution
3. Adding proper error handling
4. Following GRID standards (type hints, docstrings, logging)

## Error Handling Template
```python
from pathlib import Path
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def load_excel(file_path: str, sheet_name: str = None) -> pd.DataFrame:
    """Load Excel file with error handling."""
    try:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        logger.info(f"Loaded {len(df)} rows from {file_path}")
        return df
        
    except Exception as e:
        logger.error(f"Failed to load {file_path}: {e}")
        raise
```

Please analyze the issue and provide a solution!


# Serena MCP Command

Explicitly use Serena MCP for code operations.

## Description
Invoke Serena MCP server for advanced code navigation, refactoring, and symbol-based operations.

## When to Use Serena
- **Find symbols**: Search for classes, functions, methods by name
- **Find references**: Find all usages of a symbol
- **Refactoring**: Rename symbols across entire codebase
- **Code navigation**: Get symbol hierarchy and relationships
- **Pattern search**: Search code with regex patterns
- **Insert/Replace**: Symbol-based code editing

## Instructions
1. Verify Serena MCP is connected (check MCP status)
2. Use Serena tools for the requested operation
3. Report results clearly

## Common Serena Operations

### Find Symbol
```
Find all classes named "OptimizationModel"
```
Uses: `find_symbol` tool

### Find References
```
Find all places where function "solve_model" is called
```
Uses: `find_referencing_symbols` tool

### Rename Symbol
```
Rename class "OldName" to "NewName" everywhere
```
Uses: `rename_symbol` tool (applies across entire codebase)

### Search Pattern
```
Find all functions that call Gurobi's model.optimize()
```
Uses: `search_for_pattern` tool

### Symbol-Based Editing
```
Replace the body of function "calculate_cost"
```
Uses: `replace_symbol_body` tool

## Example Usage
```
/serena find all optimization models in the project
/serena rename function "calc" to "calculate_total_cost"
/serena find references to class "DataLoader"
```

## Benefits of Serena
- ✅ **Context-efficient**: 80% reduction in context usage
- ✅ **LSP-based**: Understands code structure
- ✅ **Cross-file**: Operations span entire codebase
- ✅ **Safe refactoring**: Updates all references automatically

## Requirements
- Serena MCP server installed and configured
- See `docs/MCP_SETUP.md` for installation
- Requires `uv` package manager

## Related
- `modules/cursor/mcp_config.json` - Serena configuration
- `docs/MCP_SETUP.md` - Setup instructions


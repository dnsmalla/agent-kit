---
name: lp-compare
description: >
  Compare two LP (Linear Programming) files to find differences in objectives and constraints.
  Use this skill whenever the user wants to compare, diff, or check LP files against each other —
  including phrases like "compare these LP files", "diff the LP", "what changed between these .lp files",
  "check if these LP files match", "find differences in LP", or any mention of comparing optimization
  model formulations. Also trigger when the user mentions comparing debug vs correct LP outputs,
  verifying LP file correctness, or checking constraint/objective differences between solver runs.
  If the user says "compare LP" and provides two .lp file paths, use this skill immediately — no
  clarifying questions needed.
---

# LP File Comparator

Compare two LP (Linear Programming) files and produce a structured summary of every difference — in objectives, constraints (including SOS/piecewise), and variable presence.

## Quick path — the common case

Most of the time, the user just says something like "compare LP" and gives two file paths. When that happens, don't ask questions — just run the script immediately using the filenames as labels:

```bash
python <skill-path>/scripts/lp_comparator.py /path/to/first.lp /path/to/second.lp
```

The script automatically uses each file's name as its label in the output table. No `--label1`/`--label2` flags needed unless the user explicitly asks for custom labels.

## How it works

The bundled script at `scripts/lp_comparator.py`:

1. **Parses** each LP file into objective function and named constraints
2. **Normalizes** terms (coefficient formatting, variable naming, sort order) so cosmetic differences don't trigger false positives
3. **Compares** objectives term-by-term and constraints by name, with special handling for SOS2/piecewise constraints
4. **Outputs** a summary table of every difference, categorized by section (Objective / Constraints) and type (Different Value, In File 1 Only, In File 2 Only)

## CLI usage

```bash
# Basic — just two paths, filenames become labels automatically
python <skill-path>/scripts/lp_comparator.py file1.lp file2.lp

# Custom labels
python <skill-path>/scripts/lp_comparator.py file1.lp file2.lp --label1 "debug" --label2 "correct"

# JSON output instead of table
python <skill-path>/scripts/lp_comparator.py file1.lp file2.lp --json

# Custom CSV export path
python <skill-path>/scripts/lp_comparator.py file1.lp file2.lp --csv /path/to/output.csv
```

## Presenting results

- **Identical files**: report clearly in one line — no table needed.
- **Differences found**: show the output table directly. The most critical findings are constraints present in only one file — call those out.
- A CSV is auto-saved next to the first file as `lp_comparison_result.csv`.

## Interpreting common patterns

- **Missing constraints**: a constraint in one file but not the other usually means a modeling bug or feature toggle difference
- **SOS/piecewise differences**: coefficient or RHS changes in SOS2 constraints indicate different breakpoint configurations
- **Objective differences**: coefficient changes affect optimization direction; missing terms mean a variable isn't being optimized

## Edge cases

- Different objective senses (Minimize vs Maximize) are detected and reported
- SOS2 and piecewise constraints get special parsing — individual weight/breakpoint values are compared, not raw text
- Term normalization handles whitespace, underscore, and parenthesis formatting differences

## Dependencies

Python 3.8+ with `pandas`. Falls back to text/JSON summary if pandas is missing.

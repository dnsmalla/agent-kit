---
name: excel-diff-extractor
description: >
  Compare two Excel or CSV files (or folders of them) cell-by-cell and report
  a bilingual diff plus a highlighted diff workbook, via the
  excel-diff-extractor skill.
argument-hint: "<file/folder A> <file/folder B>"
disable-model-invocation: true
---

# /excel-diff-extractor

Invoke the **`excel-diff-extractor`** skill with the Skill tool, then follow
it.

`$ARGUMENTS`: the two files or folders to compare (`.xlsx`/`.xls`/`.xlsm`/
`.csv`/`.tsv`). If either is missing, ask for it rather than guessing which
two files in the project are meant.

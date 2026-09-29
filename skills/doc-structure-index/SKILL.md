---
name: doc-structure-index
description: Use when a generated documentation tree needs a current index — before writing docs, after the code layout changed, or when the doc directory has no INDEX.md yet. Maps codebase areas to doc pages and the key files and symbols each page must cover.
---

# Doc Structure Index

## Overview

Maintain the doc tree's `INDEX.md`: the plan of the generated docs. It lists each area of the codebase, the doc page that describes it, and the key files and symbols that page must cover. `doc-writer` writes pages from it.

**Announce at start:** "I'm using the doc-structure-index skill to refresh the doc index."

## When to use

- Before running or re-running `doc-writer`; when files or folders changed; when no INDEX.md exists.
- NOT for the plan index (`plan-structure-index`) and NOT for writing pages (`doc-writer`).

## Locating the paths

1. **Supplied paths win.** The task message carries `Input: <path>` and `Write output to: <path>` lines; they override every default. Always refer to them as "the Input" and "the Output path".
2. **Resolving a relative path**: resolve the Input and the Output path against the **repo (git) root only** — never the project root — and create the Output's directory there when it is missing. The docs must be inside the git tree so the code graph scans and links them; a doc tree outside the repo is never seen by the scanner.
3. **Input** = the repo (or subtree) to document. **Output path** = the index file. Defaults: whole repo, `llm-doc/docs/INDEX.md` (create the directory in the repo). Pages live beside the index.
4. Never index or document generated/vendored trees (`node_modules`, `.build`, `dist`, `.git`, `graphify-out/`, caches) or the doc tree itself.

## INDEX.md contract

Frontmatter: `updated` (ISO date), `commit` (short repo HEAD). Then:

```markdown
## Areas
### <area name> → `<page>.md`
<one line: what this area does>
Covers: `path/to/file.ext`, `path/to/other.ext:120`, `SymbolName`
```

- One area per cohesive part of the codebase (module, subsystem, layer); one page per area; page file names are stable slugs.
- **Citation format** (the graph reads it): code appears only as a backticked repo-relative path, path with line, or a backticked bare symbol name. Every cited path/symbol must exist — verify with grep or the find-code / check-citations tools when available.
- Include an overview page entry (architecture, entry points) first.

## Update rules

- **Diff-first**: run `git diff --name-status <frontmatter commit>..HEAD`; empty diff and existing index → change nothing (or only `updated`). Otherwise revise only affected areas; keep unaffected entries and page names verbatim.
- Removed code: drop its citations, but keep the area (marked `removed`) while its page still exists.
- Keep the index under 300 lines. Never write or edit pages from this skill.

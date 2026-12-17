---
name: doc-structure-index
description: Use when a generated documentation tree needs a current index — before writing docs, after the code layout changed, or when the doc directory has no INDEX.md yet. Maps codebase areas to doc pages and the key files and symbols each page must cover.
---

# Doc Structure Index

Keep the doc tree's `INDEX.md`: which page describes which part of the code. `doc-writer` writes the pages; never write one here.

Paths: `Input:` is the code to document (default the whole repo), `Write output to:` the index (default `llm-doc/docs/INDEX.md`). Both are from the repo root only, so the docs stay in the git tree. Leave out generated and vendored folders and the doc tree itself.

## Format

Frontmatter: `updated` (ISO date), `commit` (short HEAD). Then:

```markdown
## Areas
### <area> → `<page>.md`
<one line: what it does>
Covers: `path/file.ext`, `path/other.ext:120`, `SymbolName`
```

- One area per cohesive part of the code, one page per area, page names never change. An overview page (architecture, entry points) comes first.
- Cite only a backticked repo-relative path, a path with line, or a bare symbol. Each must exist: check it.
- Under 300 lines.

## Update

Use `git diff --name-status <commit>..HEAD` when you can, otherwise compare with the files. Nothing changed: leave the index. Otherwise revise only the affected areas and keep the rest word for word. For removed code drop its citations, and mark the area `removed` while its page exists.

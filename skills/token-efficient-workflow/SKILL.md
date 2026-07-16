---
name: token-efficient-workflow
description: >
  Minimize token usage while maintaining quality when working on a large codebase.
  Use when making multi-file changes, investigating unfamiliar code, implementing
  features that touch several subsystems, refactoring across files, or any work
  that would normally require reading 5+ files.
when_to_use: >
  Trigger when the user asks for multi-file work, bug investigation, refactoring,
  feature implementation across subsystems, or says "token-efficient", "use
  explore agent", or "minimize tokens".
user-invocable: true
---

# Token-Efficient Workflow

Use this workflow when working on a large codebase to minimize token usage while maintaining quality.

## Core Principles

1. **Subagents for Exploration** - Send agents to find information, return conclusions only
2. **Batch Operations** - Collect changes, implement once, verify once
3. **Reference Documentation** - Reuse existing docs instead of re-reading code
4. **Efficient Access** - Read only what you need, when you need it
5. **Single Verification** - Build and test once at the end

## When to Use This Skill

- Making multiple file changes across the codebase
- Investigating bugs or issues in unfamiliar code
- Implementing features that touch multiple subsystems
- Refactoring across several files
- Any work that would normally require reading 5+ files

## Process

### Phase 1: Quick Assessment (2-3 minutes)

**Goal:** Understand what needs to be done without reading files

1. Check project docs / session summaries for recent context
2. Check agent memory for project-specific guidance
3. Identify the subsystem from the user's request
4. Estimate: files involved, complexity, risks

**Output:** Brief assessment of what's needed

### Phase 2: Targeted Exploration (5-10 minutes)

**Goal:** Find exact information needed, nothing more

**Option A - Use Explore Agent (for broad searches):**
```
Explore agent: Find all uses of "pattern X" in subsystem Y
→ Returns: File list with line numbers and brief context
→ You get: 2k tokens instead of 20k tokens from reading files
```

**Option B - Direct Grep (for specific patterns):**
```
grep -r "specificFunction" --include="*.swift" subsystem/
→ Returns: Exact matches with line numbers
→ You get: 500 tokens instead of 10k tokens from reading files
```

**Option C - Targeted Read (for single files):**
```
Read file:offset:limit
→ Returns: Only the section you need
→ You get: 1k tokens instead of 20k tokens for full file
```

**Decision Guide:**
- Need to scan 10+ files? → Explore agent
- Need specific function/class? → grep
- Need exact file section? → targeted read
- Already documented? → reference docs

### Phase 3: Batch Implementation (10-15 minutes)

**Goal:** Make all changes efficiently

1. **Collect Changes:** List all files and exact changes needed
2. **Group by Type:** Put similar changes together (e.g., all warning fixes)
3. **Implement Sequentially:** Edit each file once
4. **Track Progress:** Simple checklist (✅ done, ⏳ pending)

**Batch Example:**
```
Changes to make:
- [ ] NoteService.swift:384 - fix enumeration
- [ ] InboxGenerationPipeline.swift:41 - fix enumeration
- [ ] AppShell.swift:799 - remove unused var
- [ ] AppShell.swift:911 - remove unused var

→ Implement all changes, then build once
→ NOT: change → build → change → build (wastes tokens)
```

### Phase 4: Single Verification (5 minutes)

**Goal:** Verify everything works once

```bash
# Single build / type-check for the touched surface
# Single test run for the affected suite
# Check for issues once
```

**Output:** Pass/fail for entire batch

## Decision Tree

```
Need to work on codebase
│
├─ Already done before?
│  ├─ Yes → Check docs / memory
│  └─ No → Continue
│
├─ Need to find where something is?
│  ├─ Specific pattern? → grep -rn "pattern" subsystem/
│  ├─ Multiple files? → Explore agent
│  └─ Single known file? → Read file:offset:limit
│
├─ Need to understand how something works?
│  ├─ Already documented? → Reference docs
│  ├─ Complex subsystem? → Explore agent for architecture
│  └─ Simple function? → Read function only
│
└─ Making changes?
   ├─ Multiple files? → Batch changes, verify once
   ├─ Similar changes? → Group by type, implement together
   └─ Single change? → Make it, move on
```

## When NOT to Use This Workflow

- **Single trivial change** (fix one typo, change one line) → Just do it
- **Emergency hotfix** → Speed over efficiency
- **User provides exact file/lines** → Implement directly
- **Well-documented task** → Follow existing docs

## Implementation

Start any complex task with:
> "Using token-efficient workflow to [task description]"

Then follow the process phases above.

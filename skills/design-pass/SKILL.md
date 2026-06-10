---
name: design-pass
description: Elevate a generated/structural screen to a distinctive, production-grade UI via the auto-system design-pass loop — brief, redesign with frontend-design, verify compliance. Use when a screen looks generic/flat, when the user asks to "polish", "make professional", or "improve the design" of a specific screen, or after generate:templates produced baseline pages.
---

# Design pass

Generated screens are a **compliant baseline, not a finished design** — the
auto-system generators are deterministic and emit token-driven, accessible, but
visually plain screens. This skill runs the opt-in design pass that elevates one
screen at a time without breaking the 10/10 compliance gate.

## The loop (run all three steps — the brief and the verify are not optional)

### 1. Generate the brief (NOT optional — it now carries the live context)

```sh
./master.sh design:brief <platform> <screen>
# e.g. ./master.sh design:brief web app/login/page.tsx
#      ./master.sh design:brief ios Sources/Views/Auth/LoginView.swift
```

The brief opens with a **mandatory baseline-screenshot step** (visual-verify) and
carries the app's **real stylesheet vocabulary** (every defined class + stylesheet
file list) — running it is strictly better than gathering context ad-hoc. It also
contains the screen's current code, the project's **real design tokens**
(extracted from the generated token file), the **shared primitives** to compose,
hard constraints, and brand/domain context from `system.yaml`. Read it fully
before editing.

### 2. Redesign with the frontend-design skill

Invoke the `frontend-design` skill (web) or apply its principles (iOS/Android),
honoring the brief's hard constraints:

- **Compose the listed primitives** — don't hand-roll raw styled elements.
- **Tokens only** — no raw hex colors, no raw `px` in screen files.
- **Preserve behavior** — same file path, default export, props, routes, data flow.
- **Real states** — hover/active/pressed, focus-visible, disabled, loading,
  empty and error states.
- **Accessibility** — labels, semantic roles, contrast, keyboard reachability.

### 3. Verify — compliance AND eyes on pixels

```sh
./master.sh compliance   # must stay green

# SEE the result before it ships (agents: Read the PNG afterwards):
bash .system-controller/submodules/.skills/scripts/visual-verify.sh \
  http://localhost:3000/<route> /tmp/<route>.png --full
```

Visual verification is **mandatory** for any UI diff — by the agent reading the
screenshot, the user viewing the dev server, or both. A stylesheet shipped
unseen once reached production and was reverted; never repeat that.

If compliance fails on raw hex/px, map the offending values to tokens (or extend
the theme in `system.yaml` + `./master.sh theme sync` if a genuinely new semantic
color is needed) — do not bypass with skips.

## Scope rules

- One screen per pass. Don't sweep the whole app in one edit — review each result.
- UI changes need visual verification: view the screen in a browser/simulator
  before claiming the pass is done.
- The deterministic generators are not modified by this skill; if the *baseline*
  itself is wrong (missing states, broken primitives), that's an engine fix, not
  a design pass.

## Pairs with

- `frontend-design` — the design engine for step 2 (web).
- `web-design` / `frontend-ux` — craft playbooks for layout/spacing/type decisions.
- `color-selection` — when the pass reveals the palette itself is the problem.

---
name: color-selection
description: Choose a professional, WCAG-accessible color palette and write it into system.yaml theme schemes, then safely regenerate cross-platform design tokens. Use when picking brand colors, building a palette, setting up dark mode, or fixing low-contrast UI.
---

# Color Selection

Turn a brand idea into a complete, accessible color system that drives the whole stack. The
output is the `theme:` block in `.auto_system/system.yaml`; `theme sync` regenerates
per-platform tokens (web `theme.css`, iOS `DesignSystem.swift`, Android `DesignTokens.kt`)
from it. Get the palette right here and every platform stays consistent.

**Announce at start:** "I'm using the color-selection skill to build the palette."

## The full scheme (what you must produce)

Each color scheme in `system.yaml` (`theme.schemes.light` and `theme.schemes.dark`) uses
these fields — produce a value for every one (`#RRGGBB`):

- **Brand:** `primary`
- **Surfaces:** `background`, `surface`, `border`, `overlay`
- **Semantic:** `danger`, `warning`, `success`
- **On-colors (foreground over a fill):** `onPrimary`, `onSurface`, `onBackground`
- **Text hierarchy:** `text.primary`, `text.secondary`, `text.tertiary`
- **Interaction:** `focus`, `disabled`

Dark scheme is a **partial override** — only specify what differs; omitted keys fall back to
light. At minimum override `background`, `surface`, `border`, the `text.*` set, and any
brand/semantic color that needs to brighten for a dark backdrop.

## Procedure

### 1. Choose the brand direction
- Pick a `primary` hue from the brand/domain/mood. Trust, finance, B2B → blues/indigos;
  growth/eco → greens; energy/commerce → warm. One brand color, not three.
- Pick a style preset to match (`editorial` | `minimal` | `glassmorphism` | `neumorphism`);
  it sets the overall feel and is recorded as `theme.style`.

### 2. Build neutrals and semantics
- Neutrals: `background` (page), `surface` (cards), `border` (hairlines). In light mode go
  near-white → light-gray; keep them slightly tinted toward the brand hue for cohesion.
- Semantics: `danger` (red), `warning` (amber), `success` (green) — distinct from `primary`
  and from each other; recognizable at a glance.

### 3. Derive text + on-colors
- `text.primary` ~ near-black (not pure #000), `text.secondary` a muted gray, `text.tertiary`
  lighter still — but all three must pass contrast (step 4).
- `onPrimary` is the text/icon color that sits on `primary` (usually white or near-black,
  whichever passes contrast). `onSurface`/`onBackground` likewise.

### 4. WCAG contrast gate (mandatory — do not skip)
Every foreground/background pair must meet **WCAG AA**:
- Normal text: **≥ 4.5:1**
- Large text (≥ 24px, or ≥ 19px bold) and UI/graphical boundaries: **≥ 3:1**

Compute the ratio for each pair below and fix any that fail (adjust lightness; keep the hue):

Pairs to check: `text.primary`/`background`, `text.secondary`/`background`,
`text.tertiary`/`background`, `text.primary`/`surface`, `onPrimary`/`primary`,
`onSurface`/`surface`, `onBackground`/`background`, `danger`·`warning`·`success` vs the
surface they appear on, and `focus` vs `background`.

**Formula** (self-contained — compute it, don't guess):
```
For each sRGB channel c in {R,G,B} normalized to [0,1]:
  c_lin = c/12.92                     if c <= 0.03928
        = ((c+0.055)/1.055) ** 2.4    otherwise
Relative luminance L = 0.2126*R_lin + 0.7152*G_lin + 0.0722*B_lin
Contrast ratio = (L_lighter + 0.05) / (L_darker + 0.05)
```
Report each pair's ratio and AA pass/fail. A failing palette is not done.

### 5. Dark scheme
Produce `theme.schemes.dark` as partial overrides: dark `background`/`surface`, lighter
`border`, inverted `text.*`, and brand/semantic colors lightened enough to pass step 4
against the dark surfaces. Re-run the contrast gate for the dark pairs.

### 6. Write `system.yaml`
Write the palette into `.auto_system/system.yaml` under `theme.schemes.light` and
`theme.schemes.dark` (and `theme.style`, optionally `theme.typography.fontFamily`). Preserve
existing unrelated theme keys (`layout`, `motion`, etc.) — edit, don't replace the block.

### 7. Guarded auto-sync (regenerate tokens)
`theme sync` **regenerates** the per-platform token files and can DELETE host-side
customizations. Before running it, run the guard:

**Halt and ask for explicit confirmation if ANY of these is true:**
1. The project is risk-flagged: `project.name` is `Alpasal`/affilite, or
   `advisor.securityLevel` is `high` and the app is shipping. (Memory note: `theme sync` is
   destructive on affilite — it deletes host extensions to the design tokens.)
2. `git status --short` / `git diff` shows uncommitted manual edits to any generated token
   file: `apps/web/styles/theme.css`, `apps/ios/**/Theme/DesignSystem.swift`,
   `apps/android/**/ui/theme/DesignTokens.kt`.
3. Those files contain a host-extension marker (a hand-added comment / section).

When halting: show exactly what `theme sync` would overwrite (diff the current token files
against a dry regeneration if available, or list the files at risk) and wait for a clear
"yes, sync" before proceeding.

**Otherwise (clean / greenfield):** run it automatically:
```bash
./master.sh theme sync
```

### 8. Verify
Confirm the regenerated artifacts exist and reflect the new palette: `apps/web/styles/
theme.css`, the iOS `DesignSystem.swift`, the Android `DesignTokens.kt`, and the master
`.auto_system/design-tokens.json`. Report the primary + a couple of key values so the user
can eyeball the result.

## Guidelines

- Never hardcode hex in component code — colors live in `system.yaml` → tokens. This skill's
  whole point is keeping one source of truth.
- Accessibility is not optional: a beautiful palette that fails AA is a failing palette.
- Restraint reads as professional: one brand color, a small neutral ramp, three semantics.
- Determinism: when choosing values, prefer round, repeatable lightness steps over arbitrary
  picks so re-runs are predictable.

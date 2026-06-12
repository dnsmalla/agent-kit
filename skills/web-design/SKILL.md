---
name: web-design
description: Professional web design playbook — layout, spacing rhythm, type hierarchy, component and state patterns, responsive and accessible UI. Use when designing or polishing web pages, components, or visual layouts.
---

# Web Design

Take a web UI from "functional" to "professional." This skill is a craft playbook: the
decisions that separate a shipped product from a generic template. For the actual color
palette use the `color-selection` skill; for consuming an existing design system, read the
generated `theme.css` tokens.

## Output format

When you produce or critique a design, cover, in order:

1. Layout & grid (structure, alignment, max-width)
2. Spacing rhythm (the scale, applied consistently)
3. Type hierarchy (scale, weight, contrast)
4. Component patterns (the specific elements on the page)
5. States (every interactive element's full state set)
6. Responsive behavior (breakpoints, reflow)
7. Accessibility (semantics, focus, contrast, motion)
8. Polish checklist (the final pass)

## 1. Layout & grid

- Anchor on a **base unit** (4px or 8px). Every margin, padding, and gap is a multiple of it.
- Constrain reading content to a **max-width** (~640–760px for prose, ~1200px for app
  shells). Full-bleed is a deliberate choice, not a default.
- Use a real grid (CSS Grid / flexbox) with consistent gutters. Align everything to columns;
  ragged edges read as unfinished.
- Establish a clear visual center of gravity per screen — one primary action, not five.

## 2. Spacing rhythm

- Use a fixed spacing scale (e.g. 4, 8, 12, 16, 24, 32, 48, 64). Never freehand pixel values.
- **Group with proximity:** related elements close, unrelated elements far. Whitespace is the
  cheapest way to look expensive.
- Vertical rhythm: consistent space between sections beats decorative dividers.

## 3. Type hierarchy

- A small scale beats many sizes: h1 / h2 / h3 / body / small / caption is enough.
- Differentiate levels by **size + weight + color**, not size alone.
- Line length 45–80 characters; line-height ~1.5 for body, tighter for headings.
- One typeface (plus an optional mono) carries most professional UIs. Pair fonts only with
  intent.

## 4. Component patterns

- **Buttons:** clear primary/secondary/tertiary hierarchy; one primary per view; consistent
  height and horizontal padding; never ambiguous about what's clickable.
- **Forms:** labels above inputs; visible focus; inline validation with specific messages;
  group related fields; disable submit only with a reason the user can see.
- **Cards / lists:** consistent padding and radius; align content to a grid; avoid nesting
  shadows on shadows.
- **Navigation:** show current location; keep primary nav stable; make tap/click targets
  ≥ 44px.
- **Tables:** right-align numbers, left-align text; zebra or row-hover, not both; sticky
  headers for long tables.

## 5. States — the ones teams forget

Every interactive element needs: **default, hover, focus, active, disabled, loading**. Every
data view needs: **loading, empty, error, populated**. Design the empty and error states
explicitly — they are where products feel unfinished. No spinner without a layout to land in.

## 6. Responsive

- Mobile-first: design the narrow layout, then enhance.
- Reflow, don't shrink: stack columns, move nav to a drawer, never just scale type down.
- Test at real breakpoints (~360, 768, 1024, 1440). Content decides breakpoints, not devices.
- Touch targets ≥ 44px; hover-only affordances need a tap equivalent.

## 7. Accessibility (non-negotiable)

- Semantic HTML first (`button`, `nav`, `main`, `label`); ARIA only to fill gaps.
- Visible focus ring on every focusable element — never `outline: none` without a replacement.
- Text contrast ≥ WCAG AA (4.5:1 body, 3:1 large/UI). Verify with `color-selection`.
- Respect `prefers-reduced-motion`; never convey meaning by color alone.

## 8. Data-visualization rules

Born from real review comments on shipped dashboards; treat as hard rules:

- **Highlight by fading everything else** (drop non-selected to low opacity /
  desaturation), not by adding a new color to the selection — the palette
  keeps its meaning.
- **Icons are inline SVG using `currentColor`**, never emoji — emoji break
  theming and render differently per platform.
- **The legend must use the exact symbol, color, and line style the rendering
  uses.** A legend that approximates is a legend that lies.
- **Clipped text is a defect, not a style issue.** Verify rendered labels fit
  their boxes (long names, Japanese text, narrow widths); fail the pass
  rather than ship truncated labels.

Meta-pattern: when a design review comment recurs, convert it into a rule in
this list (or an automated check) — review feedback should become machinery,
not folklore.

## 9. Professional-polish checklist

Run this last pass before calling a screen done:

- [ ] All spacing is on the scale (no stray 13px / 7px)
- [ ] One clear primary action per view
- [ ] Optical alignment looks right, not just mathematically equal
- [ ] Every interactive element has hover + focus + disabled
- [ ] Empty / loading / error states exist and are designed
- [ ] Type scale is consistent; no one-off font sizes
- [ ] Contrast passes AA; focus rings visible
- [ ] Works at 360px wide without horizontal scroll
- [ ] No raw default browser styles leaking through (selects, scrollbars, focus)

## Guidelines

- Consistency over novelty. A predictable interface feels professional; a surprising one
  feels risky.
- Reduce before you add. Most "looks unprofessional" problems are too many sizes, weights,
  colors, and shadows — not too few.
- Derive colors from the project's design tokens (`color-selection` → `system.yaml` →
  `theme.css`), not hardcoded hex values, so the whole stack stays consistent.

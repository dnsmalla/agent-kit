---
name: app-council
description: >
  Use when an app idea has research and needs a feature set and design decided —
  runs a persona council (PM, Architect, UX, Security, QA, Skeptic, simulated
  users, Moderator) that argues from the research graph and writes .forge/council.md.
---

# App Council

MiroFish predicts by letting agents with different goals and memories react to
the same seed. This skill gets the same effect inside one context: personas
take **strict turns**, each argues from its own goal and bias, and each must
ground its claims in `.forge/research.md`. The output, `.forge/council.md`, is
the decision record the spec is written from.

**Inputs:** `.forge/seed.md`, `.forge/research.md`, and the `app-stack-menu`
skill (load it now — `load-skill` with id `skills/app-stack-menu` in LLM-IDE,
the Skill tool in Claude Code — the Architect picks from it).

## The one rule that makes this work

Personas collapse into one agreeable voice unless you prevent it. So:

1. **Turn-taking.** Write one persona's section at a time, under its own
   heading. When writing a persona, use only the seed, the research, and the
   sections **above** it. Don't pre-empt a later persona.
2. **Disagree where it's real.** Each persona states at least one thing it
   would do differently from the persona before it, or says explicitly
   "no objection to <persona>" with a reason. Manufactured conflict is as bad
   as none — tie every objection to a goal in the role card.
3. **Cite or tag.** Every claim cites a research id (`[U1]`, `C2`, `G1`, …)
   or a simulated user by name. Anything uncited is tagged `[opinion]`.
4. **The Moderator cannot add features.** It chooses among what personas
   proposed, and records why.
5. **Unanimity is failure.** The council needs at least one conflict where a
   persona's concrete proposal was **rejected** (not merely refined). If there
   is none after the first pass, the council is invalid: re-run the Skeptic with a sharper brief ("find the
   feature most likely to make this project fail or never ship") before
   synthesis.

## Roster — role cards

**Product Manager**
- Goal: the smallest thing worth shipping that closes a `G` gap.
- Bias: cuts scope; distrusts "platform" ideas.
- Must raise: which gap, for which segment; what "v1 done" means.
- Output: problem statement (≤ 3 lines); features as **must / should / won't**.

**Architect**
- Goal: a design that is simple and buildable with the tools present.
- Bias: fewest moving parts; boring technology.
- Must raise: stack pick (a key from `skills/app-stack-menu`, with the
  tie-breaker that decided it); where state lives; what's hard.
- Output: stack key; components (≤ 7, one line each); data model (entities + key fields); external APIs from `L*`.

**UX Designer**
- Goal: the core flow is obvious on first use.
- Bias: fewer screens, fewer settings.
- Must raise: the one flow users repeat daily; empty states; first-run.
- Output: screen or command list; primary flow in 5–7 numbered steps.

**Security/Privacy**
- Goal: no avoidable harm to users' data.
- Bias: least data collected, least privilege.
- Must raise: secrets handling, auth need, PII from `R*` risks.
- Output: threat list — each with a mitigation or an explicit "out of scope for v1 because …".

**QA**
- Goal: every must-have can be proven to work.
- Bias: untestable features get cut or reshaped.
- Must raise: how each must-have is verified automatically.
- Output: acceptance criteria per must-have (Given/When/Then, one line each); test strategy (unit / integration / launch check).

**Skeptic**
- Goal: the project fails early on paper, not late in code.
- Bias: assumes the riskiest assumption is false.
- Must raise: the feature most likely to blow the build; the assumption with the least evidence.
- Output: top-3 cuts or risks, each with the reason and the evidence (or its absence).

**Simulated users (3–5)** — see below.

**Moderator**
- Goal: convergence the user can approve.
- Bias: none; chooses, never invents.
- Output: the *Decisions*, *Resolved conflicts*, and *Open questions* sections.

## Simulated users

Generate 3–5 users from the research graph's `U*` segments — at least one per
segment, one of them a skeptical or low-skill user. Each gets:

- **Name, context, skill level, goal** (one line each), grounded in a `U` entity.
- **Reaction** to the combined concept (after the five positions): what they'd
  try first, in their own voice (2–4 lines).
- **First missing feature** — what they'd look for and not find.
- **Drop-off point** — the moment they'd give up, and why.

Users react to the concept, not to each other. Their drop-off points are the
council's best evidence — the Moderator must answer each one (fix, accept, or
declare out of scope).

## Procedure — one round

1. **Positions.** Product Manager → Architect → UX Designer → Security/Privacy → QA,
   each writing its role-card output. Then each simulated user reacts to the
   combined concept.
2. **Challenge.** The Skeptic attacks the positions and the users' drop-off
   points. Then each of the five roles replies with **one rebuttal or
   concession, ≤ 3 lines**.
3. **Synthesis.** The Moderator writes Decisions, Resolved conflicts, and Open questions.

**Rounds:** 1 by default; the seed may request 2 (**max 2** — more rounds of
single-context role-play add length, not insight). A second round repeats
Challenge and Synthesis only, starting from the first round's open questions.

## Output: `.forge/council.md`

```markdown
# Council — <app name>
Rounds: 1 · Research: verified | UNVERIFIED

## Positions
### Product Manager
...
### Architect
Stack: `fastapi` — tie-breaker: fewest moving parts; K1 (src: S2)
...
### UX Designer
### Security/Privacy
### QA

## Simulated users
### Mika — freelance illustrator, low-tech, wants invoices in 2 clicks [U1]
Reaction: ...
First missing feature: ...
Drop-off point: ...

## Challenge
### Skeptic
1. ...
### Replies
- PM: concede — move recurring invoices to *won't* ...
- Architect: rebut — ...

## Decisions
- Stack: `fastapi` + `vite-react` UI in `web/`
- Must: ... · Should: ... · Won't (v1): ...
- Screens/commands: ...
- Data model: ...
- Acceptance criteria: ... (from QA, as amended)
- Threats and mitigations: ...

## Resolved conflicts
- Recurring invoices: PM (cut) vs UX (keep) → cut; Skeptic's risk 2 + Mika's drop-off is unrelated. [U1, C1]

## Open questions
- (for the user at Gate 1) Should invoices be emailed from the app or exported as PDF only?
```

## Done when

- [ ] All eight roles present; 3–5 simulated users, each tied to a `U` entity
- [ ] Every claim cites a research id or user, or is tagged `[opinion]`
- [ ] At least one **resolved conflict** with its reason — zero means the council failed (rule 5)
- [ ] Every user drop-off point answered in Decisions or Resolved conflicts
- [ ] Stack is a menu key, or marked off-menu with the reason
- [ ] Open questions are real decisions for the user, each with the council's recommended answer

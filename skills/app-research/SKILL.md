---
name: app-research
description: >
  Use when an app idea needs grounding before design — researches users,
  competitors, libraries, stack fit, and risks on the web within a fixed budget
  and writes a citable research graph (.forge/research.md) for app-forge's council.
---

# App Research

Turn `.forge/seed.md` into `.forge/research.md`: a small knowledge graph of the
idea's world, where **every entity cites a source**. This is the grounding the
council argues from — MiroFish's "graph building" stage, written as Markdown so
one context can read it.

The council will cite these ids. A claim that isn't in the graph becomes an
`[opinion]` there, so a thin graph makes a weak council.

## Tools

Use whichever the host provides; check the tool list, don't guess.

| Host | Search | Read a page |
|---|---|---|
| LLM-IDE chat | `web-search` | `fetch-url` |
| Claude Code | `WebSearch` | `WebFetch` |

Neither available → see **No web access** below. Never invent a URL.

## Budget

**At most 8 searches and 6 fetches** for the whole stage (web tools only —
a package-registry lookup such as `npm view` or `pip index versions` is free,
but cite it as a source like any other). Count them as you
go. Stop early when every lane has what it needs; a budget is a ceiling, not a
target. Fetch only pages a search result suggests are substantive (a
competitor's pricing page, a library's README) — never fetch a search engine
results page.

## Query lanes

Work the lanes in order; a lane usually needs 1–2 searches.

1. **Users & jobs** — who has this problem and what they complain about.
   e.g. `"<problem>" reddit frustrating`, `best <category> app for <segment> review`
2. **Competitors** — 3–5 existing products: what each does well, what it lacks, price.
   e.g. `<category> app alternatives`, `<competitor> pricing`
3. **Building blocks** — libraries, APIs, SDKs covering the core features;
   note license and whether it's maintained (last release, stars trend).
   e.g. `<feature> library <language> 2026`, `<api> rate limits`
4. **Stack fit** — which `app-stack-menu` stacks suit the idea and any hard
   constraint (offline, realtime, mobile, desktop, heavy compute).
5. **Risks** — legal/licensing, API terms and limits, data/privacy (PII,
   payments, health data), platform review rules.

Use the seed's language for queries about local markets (a Japanese-market
idea gets Japanese queries too).

## Output: `.forge/research.md`

Exactly these four sections, in this order:

```markdown
# Research — <app name>

## Entities
- [U1] segment: freelance designers billing hourly (src: S3)
- [U2] segment: small agencies, 2–10 people (src: S3, S6)
- [C1] competitor: Toggl — strong timer, weak invoicing, $10/user/mo (src: S1, S4)
- [L1] library: Stripe Checkout — hosted payment UI, MIT SDK, active (src: S5)
- [K1] stack-fit: vite-react — no server needed if invoices stay local (src: S2)
- [R1] risk: storing client billing addresses is PII (src: S7)

## Relations
- U1 --needs--> invoice from tracked time
- C1 --lacks--> invoice from tracked time
- L1 --enables--> online payment of invoices
- R1 --constrains--> K1

## Gaps
- G1 invoice-from-timer for solo freelancers (U1, C1) — the opening this app targets

## Sources
- S1 https://… — Toggl pricing page (fetched 2026-09-25)
- S3 https://… — r/freelance thread on invoicing pain (search result)
```

Rules:
- **Id prefixes:** `U` user segment, `C` competitor, `L` library/API/SDK,
  `K` stack fit (use the menu key), `R` risk, `G` gap, `S` source. Numbered from 1.
- Every `U C L K R` entity cites **at least one** `S`. Every `G` names the
  entities it comes from.
- Aim for 2–4 `U`, 3–5 `C`, 2–6 `L`, 1–3 `K`, 2–5 `R`, 1–3 `G`.
- Sources say whether they were **fetched** or only seen as a **search result** —
  a snippet is weaker evidence than a read page.
- Facts only: a competitor's feature list is a fact; "users would love X" is
  not — that belongs to the council.
- Keep it under ~150 lines. The council reads the whole file every turn.

## No web access

If no search tool exists (or every call errors), write the same four sections
from model knowledge, with:

- the first line under the title: `> UNVERIFIED — model knowledge only; no web search was available.`
- every entity tagged `(model knowledge)` in place of `(src: …)`
- `## Sources` containing just `- none (no web access)`

Say so in your reply too. app-forge carries the banner into `spec.md` so the
user sees it at Gate 1.

## Done when

- [ ] All five lanes attempted; searches ≤ 8, fetches ≤ 6 (state the counts)
- [ ] Four sections present, ids well-formed, every entity cited
- [ ] At least one `G` gap, tied to `U` and `C` entities
- [ ] `.forge/state.json` updated by the orchestrator to stage 1 `done`

---
name: agent-runtime-operations
description: Use when operating or debugging an LLM-IDE agent turn, choosing a chat permission mode, diagnosing a stuck, BUSY, or 409 turn, an approval that parks, a session that will not resume, or spend and context that look wrong.
---

# Agent Runtime Operations

## Overview

An LLM-IDE chat turn is a server-owned, metered, resumable operation. The client streams it, but the server holds the turn slot, the per-chat lock, the SDK session, the approval and the ledger row. Most "the agent is stuck" reports are one of those five, not a model problem. Diagnose the layer before changing a prompt.

**Announce at start:** "I'm using the agent-runtime-operations skill to diagnose this turn."

## When to use

- A turn answers 429 BUSY, 409 TURN_IN_PROGRESS, 402 SESSION_TOKEN_LIMIT, or never starts.
- An approval card parks and the chat stays busy.
- A chat will not resume after a restart or answers SESSION_UNRESUMABLE.
- Context, token use, cost, or the monthly USD cap looks wrong.
- A tool ran without a card, or a card appeared for a read-only tool.

**Not for:** writing a prompt or persona (that is normal agent work), or authoring a Loop stage (that is `loop-authoring`).

## Triage levels

| Level | Use for | First move |
|---|---|---|
| `fast` | one chat, one symptom | read the HTTP code and the layer order; check the one likely layer |
| `deep` (default) | several chats, a hub, or “everything is stuck” | count held slots and parked approvals before changing anything |
| `postmortem` | after a restart or a lost turn | collect logs/ledger evidence, name what held the resource, then propose the fix |

## The turn, layer by layer

1. **Rate limit** — `agentTurn` bucket, 12 burst and 1 per 5 s per user. A runaway client is refused 429 before any work.
2. **Global slot** — one process-wide semaphore, `LLMIDE_MAX_TURNS` (default 8), queue capped at `max(16, 2×turns)`. A waiter that cannot get a slot in 30 s is refused 429 BUSY and writes no usage row.
3. **Per-chat lock** — one in-flight turn per chat. A second stream gets 409 TURN_IN_PROGRESS, which the client should retry, not treat as fatal.
4. **Session budget** — an optional per-chat token limit answers 402 SESSION_TOKEN_LIMIT before the model call.
5. **Route** — provider/model/pin from the session route; a route that cannot resolve answers 503 ROUTE_UNAVAILABLE.
6. **Engine** — the SDK session (or provider adapter), tools, approvals, and the 2 M-token per-turn budget.
7. **Metering** — the ledger row and the SDK session mapping are written on every exit path.

The slot and lock are released only in the turn's `finally`. A provider that accepts and then goes silent, or a wedged CLI/tool, can hold them until the process restarts. There is no per-turn wall-clock deadline by design; a **silence watchdog** is the missing safety net, not a shorter deadline on legitimate work.

## Permission modes

| Mode | Behaviour |
|---|---|
| `ask` (legacy `manual`) | Act tools park an approval; read-only tools auto-run |
| `accept-edits` | File edits are allowed; commands and network still follow the gate |
| `bypass` | Nothing that would park asks. In a host-approval build, the turn needs a host-signed approval and a per-chat grant first |

Rules:

- Bypass is a user decision with proof, not a client flag. The server refuses it without the host approval, and caps it to `ask` for a forbidden origin.
- An approval waits up to 15 minutes (`DEFAULT_TIMEOUT_MS`), and the turn keeps its global slot the whole time. On a hub, eight parked cards can starve every other turn.
- Read-only tools are pre-approved via `allowedTools` and never reach `canUseTool`; act tools are mounted but gated by `blocked` / `auto` / `prompt`.
- A user-configured MCP server's tools are pre-approved wholesale (`mcp__<id>`); only catalog-installed servers ask per call. Treat a third-party MCP server as a trust boundary.
- Plugins run in-process with full access; the installer validates shape, not runtime.

## Budgets and context

| Budget | Default | Where |
|---|---|---|
| Message chars | 120 000 | `turnBudgets().promptChars` |
| Whole turn (message + attachments) | 150 000 | `inputChars` |
| One tool result | 12 000 | `toolOutputChars` |
| Per-turn processed tokens | 2 000 000 | `LLMIDE_V2_TURN_TOKEN_BUDGET`, 0 = off |
| Agent rounds | 40 | `MAX_TURNS` in the engine |
| CLI subprocesses | 6 process-wide, 30 min hang breaker | `LLMIDE_MAX_CONCURRENT_CLI`, `CLI_TIMEOUT_MS` |

Scaling with the model's real window is **off** unless `LLMIDE_BUDGETS_FROM_MODEL=1`. The history block (up to 60 k chars), skills, memory, and task context are added outside the 150 k budget, so a CJK turn can exceed a 200 k window on the recovery path. Tool output is trimmed before the model sees it; a huge read is not retried automatically.

## Cost and metering

- `usage_ledger.cost_usd` is the monthly cap's input. A turn the engine reports with a cost stores it; a turn with tokens but no cost is estimated at write time.
- A model the provider does not price is normalised to `0`, and `recordUsage` treats `0` as reported, so the estimate is skipped. Unpriced gateway models therefore spend without moving the cap.
- A CLI-dispatched turn may store no cost at all; the cap under-counts it. The ledger comment says so.
- A cancelled, failed, or dropped turn still charges an estimate. Stop is not free.

## Failure playbook

`references/turn-lifecycle.md` has the per-symptom checks: BUSY, 409, never starts, a parked approval, unresumable, zero cost, and a context warning. Read the HTTP code first, then the layer.

## Where to look

- `extension/routes/agent-v2.mjs` — slots, locks, modes, stream, metering.
- `extension/llm_agent/sdk/engine.mjs` — budgets, `allowedTools`, `canUseTool`, usage.
- `extension/llm_agent/sdk/decisions.mjs` — the approval park and its timeout.
- `extension/kb/usage.mjs` — ledger, estimates, monthly cap.
- The chat's `turn_composition` rows and the agent history screen.

## Do not

- Add a wall-clock deadline to agent work to "fix" a stuck turn; add a silence watchdog or fix the provider.
- Treat `bypass` as a client preference; it needs host proof.
- Loosen a tool gate to make a turn pass.
- Delete a session mapping to clear a lock; stop the turn and let the `finally` release it.

## Limits

- You cannot see the provider's internal queue or the SDK's scheduling. You see frames, HTTP codes, the ledger, and the turn composition.
- Logs may redact prompts and secrets; a missing line is not proof that nothing happened.
- The global semaphore is FIFO with no per-user fairness. A hub shares one process, one slot pool, and one CLI pool.
- Metering is post-hoc for delegated in-process calls; a child turn's spend may appear only as ledger rows.
- A session mapping that is missing after a crash is a real data loss for that turn; it cannot be reconstructed from the UI.

## Handoff

For a deep incident, dispatch a read-only evidence collector:

> You are triaging an LLM-IDE agent incident. Given the server log lines, the agent-history rows, and the `turn_composition` rows for the affected chats (no prompts, no secrets), list: the layer (rate, slot, chat lock, session cap, route, engine, metering), the exact constant/error code, the evidence line, and the next check. One line per finding. Do not propose a restart, a wall-clock deadline, a gate change, or a bypass.

Apply the checks yourself; the collector must not write.

## Pressure tests

`references/pressure-tests.md` holds the four scenarios this skill must survive: the 429/409/parked-approval cluster, an unresumable session, a zero-cost turn, and “Stop is not free”.

## Reference

- `references/turn-lifecycle.md` — exact constants, error codes, and the session/mapping rules.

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
- A cancelled, failed, or dropped turn still charges an estimate from the usage it reported. Do not assume Stop means free.

## Failure playbook

| Symptom | Check |
|---|---|
| 429 BUSY | All 8 slots held? Parked approvals? A silent stream? Restart only after capturing the in-flight chats |
| 409 TURN_IN_PROGRESS | Another tab/stream owns the chat; wait or stop that turn, do not start a second |
| Never starts | Session token limit (402), route unavailable (503), feature disabled (404), rate limit |
| Approval never resolves | 15-min decision timeout; the host approval key; the chat's origin; a dropped stream |
| SESSION_UNRESUMABLE | The SDK session is gone; the client retries once with its own history, then starts a new session |
| Cost stays 0 | The model has no price row, or the turn is CLI-dispatched; check `usage_ledger` and the model catalog |
| Context warning | 150 k/120 k budgets; send less or enable model-scaled budgets deliberately |

## Where to look

- `extension/routes/agent-v2.mjs` — slots, locks, permission modes, stream, metering.
- `extension/llm_agent/sdk/engine.mjs` — budgets, allowedTools, `canUseTool`, usage.
- `extension/llm_agent/sdk/decisions.mjs` — the approval park and its timeout.
- `extension/kb/usage.mjs` — ledger, estimates, monthly cap.
- The chat's `turn_composition` rows and the agent history screen — per-turn context and tool events.

## Do not

- Add a wall-clock deadline to agent work to "fix" a stuck turn; add a silence watchdog or fix the provider.
- Treat `bypass` as a client preference; it needs host proof.
- Loosen a tool gate to make a turn pass.
- Delete a session mapping to clear a lock; stop the turn and let the `finally` release it.

## Reference

- `references/turn-lifecycle.md` — exact constants, error codes, and the session/mapping rules.

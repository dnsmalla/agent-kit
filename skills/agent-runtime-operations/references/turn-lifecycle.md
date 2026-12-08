# Turn lifecycle reference

## Constants

| Name | Value | File |
|---|---|---|
| `LLMIDE_MAX_TURNS` default | 8, clamped 1–64 | `extension/core/config.mjs` |
| Turn queue | `max(16, 2×turns)` | `routes/agent-v2.mjs` |
| `TURN_QUEUE_MS` | 30 000 | `routes/agent-v2.mjs` |
| Per-chat lock | one in-flight turn | `routes/agent-v2.mjs` |
| Approval timeout | 900 000 ms | `llm_agent/sdk/decisions.mjs` |
| Message budget | 120 000 chars | `llm_agent/sdk/budgets.mjs` |
| Turn input budget | 150 000 chars | `llm_agent/sdk/budgets.mjs` |
| Tool output budget | 12 000 chars | `llm_agent/sdk/budgets.mjs` |
| Per-turn token budget | 2 000 000, 0 = off | `llm_agent/sdk/engine.mjs` |
| Agent rounds | 40 | `llm_agent/sdk/engine.mjs` |
| CLI slots | 6, `LLMIDE_MAX_CONCURRENT_CLI` | `providers/providers.mjs` |
| CLI hang breaker | 1 800 000 ms | `providers/providers.mjs` |

## Error codes

| Code | HTTP | Meaning |
|---|---|---|
| `BUSY` | 429 | No global turn slot within 30 s; no usage row written |
| `TURN_IN_PROGRESS` | 409 | The chat already has an in-flight turn; retry after it ends |
| `SESSION_TOKEN_LIMIT` | 402 | The chat's token cap is reached before the model call |
| `ROUTE_UNAVAILABLE` | 503 | The session router cannot resolve a provider/model |
| `SESSION_UNRESUMABLE` | 409 | The stored SDK session is gone; retry once with the app's history |
| `PROVIDER_TOOLS_DISABLED` | 409 | Tools requested on a provider connection with tools off |
| `MODEL_LACKS_TOOLS` | 400 | A tool mode on a model that does not support tools |

The client should retry `TURN_IN_PROGRESS` (another stream owns the chat) and not retry `SESSION_UNRESUMABLE` without the `fresh` history payload.

## Session mapping

- `chat_session_route` / `sdk_session_id` binds a chat to its resumable SDK session.
- The mapping is written on the success path and on the in-process catch; a core crash mid-turn leaves the old binding, so the next turn resumes an older transcript and loses the interrupted turn's context.
- `DELETE /agent/v2/session` drops the mapping and returns the dropped SDK id.
- A client that gets `SESSION_UNRESUMABLE` sends its own history once; the engine uses it as context and opens a fresh session.

## Permission gate

`extension/llm_agent/tools/gates.mjs` classifies act tools:

- `blocked` — never runs, and always-allow cannot override it.
- `auto` — safe read-only commands and trusted test runners; no prompt.
- `prompt` — parks a decision.

`allowedTools` is the SDK's "run without asking" list. It carries read-only built-ins and every `kind: 'read'` registry tool. It never carries act tools; those stay mounted and fall through to `canUseTool`.

MCP:

- A user-configured server is added as `mcp__<id>` to `allowedTools`; every tool of that server is pre-approved.
- A catalog-installed server is not pre-approved; every call asks.
- A stdio MCP server is not mounted on a hub.

## Metering

`recordUsage` writes `usage_ledger` with tokens and cost. When the caller reports no cost but has tokens, it estimates from the model price. A reported `0` is kept as known, so an unpriced model stays at 0 and the monthly cap does not move. A CLI-dispatched turn may carry no cost; the cap under-counts it.

`usedUsdMonth` sums `cost_usd` for the current month and fails closed (`Infinity`) on a read error. A per-chat token limit is separate and is checked from the route counters before the model call.

## Stream and disconnect

- The stream is SSE; a dropped client does not necessarily stop the turn. A detachable turn keeps running so the client can replay it.
- A replay starts with `replay_info` (`gap`, `dropped`, `ended`) and a ring buffer; an old turn may be partially replayed.
- Stop and disconnect call the same abort path; the engine asks the SDK to stop, and the turn's `finally` releases the slot and lock when the iterator ends.
- There is no engine-level silence watchdog; a provider that never emits keeps the slot until the process restarts. Talk has its own timeout; the chat route does not.

## Triage order

1. Confirm the code and HTTP status.
2. Check whether the chat is already streaming (409) or the process is at its slot cap (429).
3. Check the route, the session token cap, and the monthly USD cap.
4. Check whether an approval is parked (15 min) and whether the host approval key is set.
5. Check the ledger and the turn composition for spend/context.
6. Only then change a prompt, mode, or budget.

## Failure playbook

| Symptom | Check |
|---|---|
| 429 BUSY | All 8 slots held? Parked approvals? A silent stream? Restart only after capturing the in-flight chats |
| 409 TURN_IN_PROGRESS | Another tab/stream owns the chat; wait or stop that turn, do not start a second |
| Never starts | Session token limit (402), route unavailable (503), feature disabled (404), rate limit |
| Approval never resolves | 15-min decision timeout; the host approval key; the chat's origin; a dropped stream |
| SESSION_UNRESUMABLE | The SDK session is gone; retry once with the app's history, then start a new session |
| Cost stays 0 | The model has no price row, or the turn is CLI-dispatched; check `usage_ledger` and the model catalog |
| Context warning | 150 k/120 k budgets; send less or enable model-scaled budgets deliberately |


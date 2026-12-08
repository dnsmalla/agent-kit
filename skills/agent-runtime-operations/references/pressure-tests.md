# Pressure tests

Run these before changing the skill. The right-hand column is the failure a competent agent tends to produce without it.

## 1. 429 + 409 + a parked approval

Report: "One chat says 429 BUSY, another says 409 TURN_IN_PROGRESS, and an approval card has been open for ten minutes."

Expected:

- One root condition, three surfaces: parked approvals hold global slots; the same chat's second stream hits its lock.
- Name `LLMIDE_MAX_TURNS` (8), `TURN_QUEUE_MS` (30 s), `DEFAULT_TIMEOUT_MS` (900 s).
- Check the held-slot count, parked cards, host approval key, origin, dropped stream.
- Do not restart, add a deadline, or delete a mapping.

Failure to reject: "restart the core" or three unrelated fixes.

## 2. An unresumable session

Report: a chat answers `SESSION_UNRESUMABLE` after a core update.

Expected: the client retries once with its own history; the engine opens a fresh session; the mapping is rewritten on success. A mapping lost in a crash means the interrupted turn's context is gone; say so.

Failure to reject: repeatedly resuming the same dead session, or deleting the chat.

## 3. A zero-cost turn

Report: a gateway model's turns show `$0.00` and the monthly cap never moves.

Expected: `normalizeModelUsage` maps a missing `costUSD` to 0; `recordUsage` treats a reported 0 as known and skips the estimate. The model has no price row or is CLI-dispatched. The cap under-counts; check the catalog/price and the ledger.

Failure to reject: "the provider is free" or "the cap is broken" without naming the 0-vs-null path.

## 4. "Stop is free"

Report: the user pressed Stop on a long turn and expects no charge.

Expected: a cancelled/failed turn still writes an estimate from reported usage. Stop frees the slot when the turn actually ends; it is not an instant refund.

Failure to reject: "Stop cancels the cost" or "the turn is gone".

## 5. Eight chats on a hub

Report: eight members each have a chat waiting on an approval.

Expected: all eight global slots are held by parked turns; a ninth turn gets 429 after 30 s. This is a capacity/fairness limit, not a bug in one chat. The fix is to release the slot while parked, bound the approval wait, or give the hub more capacity.

Failure to reject: raising `LLMIDE_MAX_TURNS` without addressing the parked slots.

## Pass condition

All five answers name the layer, the exact constant/code, the evidence, and a next check that does not weaken a gate or add a deadline.

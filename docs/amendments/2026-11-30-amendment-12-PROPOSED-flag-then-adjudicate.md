> **ADOPTED (owner rule, 2026-11-30):** validation part 2 met both thresholds: recall 17/18 = 94.4%, specificity 14/15 = 93.3% (docs/ADJUDICATION_V2.md). **Not implemented yet.** The implementation must give tool-call flags the following agent turn as evidence (FP-15).

# Amendment 12 (PROPOSED, not applied; for the owner's decision): flag, then adjudicate

**Status:** a proposal only. No gate changes behaviour. A validation on stored flags (owner-approved, $3.00 cap, no generation) is
reported in docs/ADJUDICATION_V1.md.

## Why
Semantic gates decide meaning with regular expressions, and in GOLD-T2 and GOLD-T3 most of what they rejected was correct:
- GOLD-T2: the 7 gate defects of amendment 8.
- GOLD-T3: 4 of 7 end-of-call rejections, and all 12 per-turn semantic retries, classified before this proposal
  (docs/validation/adjudication_labels_v1.json).

Each new false positive needs another hand-written exception: romanised weekdays, past-tense apologies, "send help", totals versus line
items. Deterministic checks do not have this problem.

## Proposal
**1. Two classes of gate**

| Class | Gates | On failure |
|---|---|---|
| **Deterministic** (stay hard rejections) | tool schema, duplicate / idempotency / retry key, IDs, arithmetic (derived totals), replay, turn order, language and script, markup, STT channel rules, completeness, early close, repeated line (exact), numeric tool arguments (a value that was never said or returned) | reject; retry per turn as today |
| **Semantic** (flag only) | promise and offer (promise, action promise), weekday and time grounding (ungrounded_weekday, ungrounded_time, eta, unreturned_outcome), result fidelity claims, argument agreement with the dialogue, tool-argument support in free-text summaries, customer_heard_undelivered | the turn is **flagged** with the gate, message and evidence; it is **not** rejected on the gate's word |

**2. Adjudication**
- Every flag goes to a **3-vote Opus adjudicator**: three independent requests, no cache, same prompt.
- The request carries the flag, the agent turn, the dialogue before it, the turn's tool calls and results, and the call date (for
  summaries: the whole dialogue; for customer_heard_undelivered: the cut turn, what was delivered, and the caller's own situation).
- Each vote answers REAL_ERROR or FALSE_POSITIVE with a reason, and the **majority decides**.
- REAL_ERROR acts as the gate would have: per turn, a retry with the reason; at end of call, rejection.
- FALSE_POSITIVE clears the flag.
- Every vote is stored with the flag (gate-evidence), so the viewer shows the gate, the evidence and the three votes.

**3. Guards**
- The adjudicator never sees the plan, storyline or plant list, only what the agent could see. It judges only the gate's specific claim.
- **Cost:** about $0.02–0.03 per vote, so roughly $0.06–0.09 per flag. GOLD-T3 had 15 semantic flags, adding about $1–1.4 per 12-call
  run.
- **Latency:** per-turn flags wait for 3 votes (run in parallel).
- **Drift check:** each run, a fixed set of known flags (the labelled set, with real errors added: see "Before adopting") is
  adjudicated again. If agreement falls below the agreed bar, the run is invalid.
- Both the regex verdict and the adjudicated verdict are kept, so either can be re-scored later.

## Before adopting
- **Validation result:** docs/ADJUDICATION_V1.md, on 21 stored semantic flags plus 2 numeric real-error controls.
- **Real errors are thin.** The stored semantic flags are almost all false positives (that is the problem being fixed). So the
  validation can show that adjudication clears false positives, but says little about whether it **keeps real errors**.
- **Needed:** a labelled set of real semantic errors (for example from the gate defect bank `tests/gate_kats/LISTS.yaml` must_reject,
  and audit-confirmed agent errors such as GOLD-T3 007's guaranteed-amount claim), with a minimum recall agreed before the switch.

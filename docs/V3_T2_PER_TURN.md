# V3-T2: per-turn gating on zen-v3 (2026-11-29)

**Verdict: FAIL.** 0 of 12 calls are clean (the fail threshold is fewer than 4 clean). Under the fixed acceptance criteria, v3 is
**parked**, and **v2.5 oversample-and-filter becomes the production route**. This is a report only: nothing was tuned or re-run.

## Setup
- **Engine:** zen-v3/1 with per-turn-gates/1 (`ZEN_V3_PER_TURN=1`; `src/zen/engine/v3_turn_gates.py`). Commit `cebd473`.
- **Run:** same seed (2001) and plan arguments as V3-T1. The storylines come from the planner model, so they are not identical to V3-T1's.
- **Models:**
  - caller and blocking audit: Hydrogen (Vertex);
  - reference agent: Sonnet, effort low;
  - blind check: Neon and DeepSeek.
- **Gates checked after every turn, on the prefix so far:**
  - tool_schema, including duplicate, idempotency and retry-key checks;
  - arg_agreement;
  - claimed_success;
  - result_fidelity (fidelity, field, unavailability and outcome checks);
  - eta;
  - leaks and names;
  - script and language;
  - turn_order.
- **How a turn fails:** only on issues it introduced (a set difference against the prefix before it).
- **Reference limits** (agent_turn_function_reference_v1):
  - word cap of 38, the p90 of multi_part turns;
  - question-ending rate of 0.28, n-weighted, applied after 4 agent turns.
- **Caller drift check:** the car model and any IDs the caller names must be in its own view.
- **On a failed turn:**
  - roll back the runtime, sandbox and agent history;
  - regenerate the turn with the gate's reason in the generator's private context (at most 2 retries);
  - if it still fails, stop the call and count it as failed. It is never salvaged.
- **Loanword normaliser:** wired into the agent's turns.
- **End-of-call gates, Hydrogen audit and two-judge blind check:** unchanged.
- **Records:** every rejected attempt is stored in `calls/<plan>.json` under `side.turn_attempts`, with a distinct ID and its gate reasons. Generator identity and retry counts are in each trace's provenance notes.
- **Steering:** the reference agent is now regenerated with gate reasons, as this milestone specifies. It is therefore no longer "never steered".

## Results

| | V3-T2 |
|---|---|
| Fully clean calls (end-of-call gates, audit and blind check) | **0 / 12** |
| Calls stopped by the per-turn gates (2 retries exhausted) | 9 / 12 |
| Calls completed | 3 / 12 (002, 008, 009); every one fails an end-of-call gate |
| Spend, all-in (api_ledger.jsonl: calls, audit, false-positive check) | **$0.803** (about ₹80) of the $2.00 cap |
| Cost per clean call | undefined (0 clean); worse than ₹30 |
| Rejected turn attempts stored | 38 |
| Agent turns kept | 47 |
| Agent words per turn | median 20, p90 32 (reference p90 38) |
| Share of agent turns ending in a question | 0.574 (reference 0.28) |
| Planted beats realised | 6 / 14 |
| Blind check | 0 pairs, because there were no accepted calls |

**Retries by gate** (a turn that failed twice and then stopped the call counts 3 times):

| Gate | Retries |
|---|---|
| realism_rate (word cap or question rate) | 23 |
| caller_drift | 12 |
| result_fidelity | 3 |
| claimed_success | 2 |
| script | 1 |

**Gate that stopped each of the 9 stopped calls:**

| Gate | Calls |
|---|---|
| realism_rate (mostly the question-ending rate) | 5 |
| caller_drift | 4 |
| result_fidelity | 1 (alongside realism_rate in 000) |

**End-of-call gates that still fail:**
- completeness: 5. These are all calls cut short by the per-turn stop.
- realism (turn length): 4.
- stt_channel: 1.
- promise: 1.
- authority: 1.

**Checking the caller-drift stops by hand:**
- **2 were real:** in 001 and 006 the caller invented an ID that is not in its records.
- **2 were false positives of the new check:** in 003 and 004 the caller named its own car (Nexon, Creta). The car is in the records, but the model is missing from the caller-view text that `caller_drift` compares against.
- **Effect on the verdict:** none. The actual result is 0 of 12 clean. In the best case, where both falsely stopped calls had gone on to finish clean, the count would have been at most 2 of 12. That is still below the fail threshold of 4. *(Corrected 2026-11-29: the earlier wording read as if 2 of 12 were clean.)*

**Main finding:** the reference agent does not follow a private question-rate correction. After 2 regenerations it still ended the turn with a question. This alone stopped 5 calls. Per-turn regeneration did reduce long turns: p90 went from 47 words in V3-T1 to 32.

## Side by side

| | B3 (v2.5, Engine W) | V3-T1 (zen-v3, end-of-call gates) | V3-T2 (zen-v3, per-turn gates) |
|---|---|---|---|
| Clean calls | 4 / 12 after re-scoring (7 at run time) | 1 / 12 | 0 / 12 |
| Spend | $0.846 | $0.962 all-in, including pre-flight and attempt 1 | $0.803 |
| Cost per clean call | about ₹21 | about ₹96 | undefined |
| Agent p90 words | not measured on this basis | 47 | 32 |
| Question-ending share | not measured on this basis | 0.69 | 0.574 |
| Planted beats realised | not measured on this basis | 7 / 14 | 6 / 14 |
| Most common rejection | turn-level gates (re-score) | script (8), turn length (7) | per-turn stop: question rate (5), caller drift (4) |

## Integrity notes
- No production text was sent to any model, and no conversation text was printed.
- No turns were edited by hand.
- There is no human or native-speaker validation.
- The Vertex key is unrotated. The owner says it is admin-monitored.
- The call-log page is https://claude.ai/artifact/X9n2Em6f24jwRTQEc5TFQj. Run directory: `~/zen_experiments/v3-t2`.

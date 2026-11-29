# Why calls were rejected, and the fixes (2026-11-23)

## Root cause
Production Hindi recognition writes numbers as digits. Our own transcript formatter (`transcript-format/1`) rewrote every
digit into romanised words ("BK-2307" became "BK-do hazaar teen sau saat"). Our validators then misread those forms and
rejected calls whose agents had behaved correctly. In the Engine W ten-call run this caused 4 of the 5 rejections.

## Production measurements (private samples; aggregates only)

| Source | Customer turns | Latin script | Numeric turns written with digits only |
|---|---|---|---|
| Automotive sample (358 calls) | 2,157 | 99% | 94% (words only: 6%) |
| Good-call Hindi reference (128 calls) | 984 | 83% | 92% (words only: 5%; both: 3%) |

The `/1` premise, "digits in 2% of Hindi turns", does not hold: digits appear in 15–21% of all customer turns.

## Fixes (versioned; historical traces and manifests unchanged)
- **heard-values/1** (`spoken_numbers.heard_values`): visibility checks read hyphen-glued prefixes ("BK-do …") and digits
  spoken one at a time ("दो-तीन-शून्य-एक" → 2301).
  - Used only for what the agent received (leak, entity, grounding).
  - Agent claims and stt-numeric/2 are unchanged.
- **hour-words/2** (`grounding`): romanised hour words ("nau बजे", "saat baje") count, but only before a time marker.
- **transcript-format/2:** digits and identifiers are kept as the recogniser writes them; only punctuation is dropped.
  - The version is recorded on each trace, and discovery compares in the trace's own version.
  - Future runners (`engine_w_batch.py`, `final_batch.py`) default to `/2`; `ZEN_TRANSCRIPT_FORMAT=1` replays history.
- **agent-integrity/1:** a generation-only rule for the reference agent in both engines: never say something is
  noted, booked or done unless a tool did it. `unbacked_record_claim` is the largest remaining genuine rejection class
  (9 of 103 stored traces). The candidate-facing prompt is unchanged. `ZEN_AGENT_INTEGRITY=0` disables it.
- **author-register/2** (Engine W):
  - The spoken-register section now comes from the same production calibration as register-guidance (agent: 318
    good calls; customer: production turn shape, median 6 words, 39% are 3 words or fewer). Before, it was hand-written.
  - It adds the recognition convention above and agent-integrity/1.
  - The held-out automotive reference is not used.
  - `ZEN_AUTHOR_REGISTER=1` replays the pilot prompt.
- **package-readiness/1:** packages with pending catalogue rules are skipped before any synthesis spend.
  - Today 9 packages are ready.
  - 7 are blocked, all waiting on catalogue-rule approval: AUT-GRD-AUT-04-S11, -04-S8, -05-S4, -05-S5, C16, C17, C21.
- **engine-w-batch/1** (`scripts/engine_w_batch.py`):
  - the package-readiness check before synthesis;
  - the validator pre-gate before qualification;
  - the hard spend cap;
  - per-stage costs in `COSTS.json`.

## Effect on stored evidence (offline re-gate of 103 stored traces, before vs after)
- **Invalid traces:** 27 → 22.
- **Five verdicts changed, all from false positives:** four Engine W calls (SYN-3C66897A, SYN-B947BF5F, SYN-2140405A,
  SYN-2170CEAD) and one older Method C call. In that call the agent said "6 बजे की जगह 7 बजे" ("7 instead of 6") after
  the customer said "chhe baje" (6 o'clock).
- **No verdict became stricter**, and no genuine defect was cleared: SYN-47B3755F and SYN-ACD044E4 (unbacked record
  claims) are still rejected.
- **Engine W ten-call run, re-gated:** 7 of 8 authored calls are now eligible. The 4 newly eligible calls have not been
  qualified; that needs paid qualification and owner approval.

## Not yet shown
- The prompt changes (integrity, recognition convention, calibrated register) are tested offline only.
- Their effect on realism, eligibility and cost needs a small capped generation run.

Tests: 389 passed, 6 skipped.

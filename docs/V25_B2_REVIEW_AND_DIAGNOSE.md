# Phase B2 review fixes + self-improvement step 1 (owner, 2026-11-28)

Spend: **$0.0215** (gate false-positive check only; approved $0.20). Everything else free.

## B2 re-score (all review fixes; `scripts/v25_phaseb_rescore.py` via `zen.qa.score_call`)
**4 of 12 clean, audited and defect-free: P1501-001, -004, -005, -011.** Differences from the owner's reading (001, 005, 006, 011):
- **004 now passes** (fix 2a: the rejected line, not the last-named one, is the disputed line).
- **006 now fails `turn_order`**: the agent says the ID "is not in the system" before any lookup ran (the defect the owner's item 11
  cites for 006). It is on the owner's must_accept list, so the gate defect bank fails on it until the owner decides.
Rejections: completeness 3 (000, 008, 010), leaks 2 (003 WS-18, 007 child), promise 1 (002), arg_agreement 1 (003), turn_order 1 (006),
eta 1 (009), tool_schema 1 (009 placeholder key). Phase B under the same scorer: 1 of 15 (P1401-011).

## Root causes and fixes
| # | Finding | Cause | Fix |
|---|---|---|---|
| 1 | 000/008/010 end mid-flow | single-request author stopped at a tool turn (it waits for results it never gets); the skeleton said slots "may not be reached"; not the output limit (550-1,170 of 16k tokens, end_turn) | continuation rule in the prompt; completeness/1 hard gate (every tool result followed by an agent turn; the call ends on a closing agent turn) |
| 2a | 004 false rejection | line chosen = last named | line closest to a rejection cue |
| 2b | 002 "6 mani" | parser lacked romanised Tamil/English forms | mani / manikku / o'clock / romanised day parts |
| 2c | 007 expired/rupees | status word without its record form | expired grounded by active:false; rupees is a unit |
| 3a/8 | promise | Tamil "கூப்பிடறேன்" missing; negation ignored | forms added; negated clauses are not promises |
| 3b | 009 ETA | no check against the latest tool result | eta-latest/1 |
| 3c | 009 key "key" | no check | idempotency/1 |
| 4 | precomputed args forced over the dialogue (003) | single-mode check enforced every argument | only record IDs enforced |
| 5 | 007 child | author saw private facts unmarked | private-facts note in the author prompt (+ leak gate kept) |
| 6 | reused bill templates | batch-only dedupe | `data/world_signatures.json` across batches (seeded from all runs); stutter rate tracked by diagnose |
| 7 | saath -> 60 | number lexicon read every "saath" | number-homographs/1 (also sat, nau, das, bees, tees, sau) |
| 9 | 003 WS-18 | the author saw the clean id the caller had not said | id-masking/1 (caller-provided ids only) |
| 10 | temporal plants unrealisable | one dated lookup precomputed | 7 days precomputed |
| 11 | dead fault plants (schedule_callback, transfer_to_human); 006 order | faults planted on optional end-of-call tools | no fault plants on optional tools; turn-order/1 gate |

## Self-improvement step 1
- **Gate defect bank** `tests/gate_kats/` (owner-only `LISTS.yaml`; CI `tests/test_gate_kats.py`): 13 must_reject all rejected;
  must_accept 4 of 5 accepted, **P1501-006 rejected** (turn_order; see above) -> CI red on this case until the owner decides.
- **`src/zen/qa/diagnose.py`** runs after every batch (FP check only if $0.10 of the cap is left) and writes `DIAGNOSIS_REPORT.md`.
  On Phase B and B2 it lists every hand-found bug:
  | Hand-found bug | Detector | Found |
  |---|---|---|
  | parroting ("5 nahi nahi 6") | repeated n-grams | yes (Phase B, 33% of calls) |
  | saath -> 60 | unplanned STT changes | yes (B2 007, 009) |
  | negated promise (000) | FP check | yes |
  | "6 mani" time (002) | FP check | yes |
  | L-1/L-2 dispute (004) | FP check | yes |
  | expired / rupees (007) | FP check | yes |
  | dead tool-fault plants | plants < 30% | yes (B2: schedule_callback, transfer_to_human) |
  | truncation | endings | yes (B2 000, 008, 010) |
  Missed: none of the eight. **New finding:** P1401-004 `authority` is a false positive (the agent asked the caller to confirm
  9,800 vs 7,840; it did not present it as verified) — not fixed in this step.
- Stutter rate: Phase B 15/15, B2 8/12 calls (target < 20%): real self-corrections, far above target.

# correctness-1 attempt 2 (option 2): STOPPED by the pre-registered early stop after stage A (2026-12-03 09:28-09:50 UTC)
Run folder `~/zen_experiments/correctness-1/run` (monitor run `correctness-1`); verdict file `ATTEMPT2_C1_VERDICT.json`; reviewed labels `ATTEMPT2_LABEL_REVIEW.json`.
Stage A = plans 0-9: c1 10 calls, control 10 (1 reused + 9 new... 10 completed incl. the reused one). Spend $9.66 of the $19 cap (including $2.01 carried from attempt 1). Stage B not run.
**Early stop:** c1 spotless 6 of its first 10 plans (rule: stop at <= 6) -> run ended. Control on the SAME 10 plans: 8 of 10 spotless.
| criterion (c1 arm) | result |
|---|---|
| spotless >= 0.90 | 6/10 (0.60): not met (the run stopped; 27 of 30 needed) |
| world contradictions 0 | 0: pass |
| void calls 0 | 0: pass |
| hard-gate hits in accepted calls 0 (hard-gate-hit/2) | 0: pass |
| every non-spotless call labelled | 4 of 4 labelled (reviewed): pass |
| QUALITY_FLOOR/1 | application-verified plants 0.75 (< 0.889), core realism inside 0 (floor 1), on 10 calls: not met |
Failure labels (reviewed): c1 4 non-spotless = caller 1 (P2801-001), agent 3 (-006, -007, -008); gate_false_positive 0, world 0, pipeline 0. Control 2 non-spotless = agent 2 (-007 turn cap, -008 repeated lines). All four c1 failures are blocking-audit findings (Opus).

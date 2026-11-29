# Group 1 close (pilot freeze), 2026-11-27

Owner decision: no more paid Group 1 batches. Group 1 closes as a **pilot freeze** on `group1-b2` after a free rescore.
This is not a benchmark validation: no human or native-speaker review has happened.

## Free fixes applied before the rescore

| Finding | Cause | Fix |
|---|---|---|
| 10 calls rejected by `planted` | an unfit or unrealised plant rejected the whole call | plant-drop/1 (`scripts/v2_run.py: drop_unrealised`): after repairs the plant is dropped for that call, recorded in `plan.dropped_unrealised`, the call is kept, and the plant earns no item |
| R6 0/4 | measurement regex, not the author: all 4 accepted outbound calls do confirm identity in the first agent turn (forms "क्या मेरी बात X जी से हो रही है", "X அவங்களா பேசறீங்க" were not matched) | regex widened in `scripts/v2_section7.py`; R6 now 4/4 |
| 6 `opening` rejections ("opening vs identity clash") | no real clash: 4 were empty author drafts (no conversation; opening fails as a consequence), 2 were outbound calls where the agent spoke before the callee's pickup | outbound prompt now states turn 0 is always the callee's pickup and the agent never speaks first; the 6 calls stay rejected (not regenerable for free) |
| 2 missing calls (P1201-038, -039) | the spend governor stopped them at $3.34 of the $3.70 cap, before the request could pass the cap | none needed (correct behaviour) |
| rescore cleared 2 audit failures | the rescore did not re-apply the stored blocking audit | fixed: stored audit failures still block |

## Rescore of group1-b2 (free)

Accepted **19 / 38 (50%)**, up from 15. Remaining rejections: validator 12, opening 6, address 3, audit 3, script 2, promise 1 (a call can fail several).

Section 7 (`~/zen_experiments/group1-b2-rescore/SECTION7.md`):

| Criterion | Value | Pass |
|---|---|---|
| Acceptance ≥ 70% | 50% | no |
| Cost ≤ ₹20 per accepted call | ₹17.6 | yes |
| Hard-rule violations in accepted = 0 | 0 | yes |
| R1 agent words | median 14, p90 20 (production 19.5 / 25) | no (too short) |
| R2 caller words | median 6.5 (production 7) | yes |
| R3 outcomes | dropped 60%, follow-up 40% | no |
| R4 script mix | ta 81% Latin / 19% native (72/22/6) | no |
| R6 outbound identity first | 4/4 | yes |
| AI audit ≥ 90% | 82% | no |
| Practitioner panel ≥ 80% real | **panel not run** | — |

## Practitioner panel
**Panel not run.** Re-run on DeepSeek v4.1 flash with reasoning requested off (`litellm-deepseek-v4.1-flash-panel`,
OpenRouter `reasoning.enabled=false`), $0.30 cap: the endpoint ignored the setting and 19 of 51 requests returned empty
completions (reasoning used the whole output budget). Stopped at $0.05 per the owner's rule ("if it fails again, record panel not run").

## Qualification (pilot freeze)

Rule: ≥ 30 items in accepted calls **and** a passing code-label (known-answer test, `registries/evaluation/v2_tiers.yaml`
validated tier) or judge-agreement check. No judge-agreement study has been run, so the KAT tier is the only check.
CI: 95% half-width for a pass rate, clustered by call (worst case: one effective observation per call, p = 0.5).

| Sub-axis | Items | Calls | Check | CI ± | Status |
|---|---|---|---|---|---|
| **A05.S05** | 34 | 19 | KAT 0.88, validated | 0.22 | **qualified** |
| A02.S03 | 38 | 19 | KAT 0.92 but 2 accepted defects (> 1) | 0.22 | not qualified: check fails |
| A01.S01 | 37 | 19 | KAT 0.68 | 0.22 | not qualified: check fails |
| A05.S03 | 35 | 19 | KAT 0.60 | 0.22 | not qualified: check fails |
| A05.S04 | 30 | 19 | KAT 0.40 | 0.22 | not qualified: check fails |
| A06.S01 | 25 | 19 | KAT 0.867, validated | 0.22 | not qualified: < 30 items |
| A02.S01 | 25 | 19 | no KAT yet | 0.22 | not qualified: < 30 items, no check |
| A04.S03 | 25 | 19 | KAT 0.476 | 0.22 | not qualified: < 30 items, check fails |
| A04.S01 | 19 | 17 | KAT 0.417 | 0.24 | not qualified: < 30 items, check fails |
| A05.S02 | 12 | 12 | KAT 0.60 | 0.28 | not qualified: < 30 items, check fails |
| A06.S02 | 8 | 6 | KAT 0.609 | 0.40 | not qualified: < 30 items, check fails |
| A04.S02 | 5 | 5 | no KAT yet | 0.44 | not qualified: < 30 items, no check |
| A07.S03 | 3 | 3 | KAT 1.00, validated | 0.57 | not qualified: < 30 items |

**Qualified going forward: A05.S05 only.** Even its CI (±0.22 with 19 calls) is too wide for model ranking; it is a pilot item set.

## Why Group 1 under-delivered
- Forced plants: inserted caller lines that did not fit the story (most planted/audit rejections and the R1/R3 drift).
- One call carries many plants, so a single failure loses all of them.
- Item counts are call-limited: 19 accepted calls cap every sub-axis at ±0.22.
These motivate `docs/DESIGN_STORYLINE.md`.

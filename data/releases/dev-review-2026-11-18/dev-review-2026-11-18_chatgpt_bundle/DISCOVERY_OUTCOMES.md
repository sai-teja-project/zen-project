# Discovery outcomes and coverage ladder (2026-11-18)

Corpus: 36 accepted calls in exp5-B, exp5-C, pilot-v4.1, exp-v3, exp-v2. Proposed 275, passed deterministic verification 251.

## Opportunity outcomes
- **Genuinely valid (independent sample):** 36/40 = 90%; projected ≈226 of 251 (model reviewer, same family; not human).
- **Invalid:** 24 rejected by deterministic checks + an estimated 25 that pass checks but are invalid (independent sample: checks too strict ×3, wrong sub-axis ×1).
- **Redundant:** 4 verified opportunities repeat the same sub-axis with the same deterministic checks at another boundary of the same call (kept once in counts below would lower realized instances by 4). Examples: TR-4a4ad5c82fad A03.S02 E17≈E20; TR-49e3290d04ad-R1 A08.S02 E11≈E14; TR-2e630546d541 A08.S02 E3≈E16; TR-6c6a8a5f7452 A03.S04 E9≈E16
- **Previously declared (v4 audit, 28 points) vs discovery:** rediscovered 5 {'valid': 4, 'valid_with_label_change': 1}; not rediscovered 29 {'needs_revision': 3, 'valid': 10, 'invalidated': 13, 'valid_with_label_change': 1, 'invalidated_label': 1, 'redundant': 1}. Of those, 11 were valid points discovery failed to find (a real recall gap: the reviewer is told most points test 0-1 sub-axes and is conservative); the rest were already judged invalid, redundant or in need of revision. Recall cannot be measured properly without a human-labelled set.
- **Previously missed:** 143 discovered opportunities had never been declared by the authors (see COMPARISON.md).

## Coverage ladder per sub-axis (`subaxis_coverage.csv`)
Statistical sufficiency (provisional definition): ≥30 verified instances, ≥4 languages, ≥8 families, sample precision ≥0.8. Native validation: 0 everywhere.

| status | sub-axes |
|---|---|
| realized | 10 |
| possible | 6 |
| independently validated (sample) | 6 |
| unsupported | 5 |
| no rubric | 3 |
| planned | 3 |
| statistically sufficient | 2 |

| sub-axis | status | realized (nat/diag) | langs | families | indep. valid/sample | manifestations | scope |
|---|---|---|---|---|---|---|---|
| A01.S01 Conversational Style Response | no rubric | 0 (0/0) | 0 | 0 | 0/0 | 8 |  |
| A01.S02 Persona Adherence | possible | 0 (0/0) | 0 | 0 | 0/0 | 8 | single_response |
| A01.S03 Engagement Style (Persona Adjusted) | unsupported | 0 (0/0) | 0 | 0 | 0/0 | 7 | unsupported_frozen_checkpoint |
| A02.S01 Adhering to the language of the user in multi-turn engagement | possible | 0 (0/0) | 0 | 0 | 0/0 | 9 | single_response |
| A02.S02 Code Switch Response Style | possible | 0 (0/0) | 0 | 0 | 0/0 | 8 | single_response |
| A02.S03 Native Script Adherence | planned | 0 (0/0) | 0 | 0 | 0/0 | 3 | single_response |
| A02.S04 Colloquial nuance output ability | possible | 0 (0/0) | 0 | 0 | 0/0 | 7 | single_response |
| A03.S01 Step sequencing adherence | independently validated (sample) | 6 (6/0) | 4 | 5 | 1/1 | 9 | single_response,single_tool_invocation |
| A03.S02 Conditional branching | independently validated (sample) | 22 (20/2) | 6 | 12 | 3/4 | 11 | response_after_tool_output,single_response |
| A03.S03 Conditional looping | unsupported | 0 (0/0) | 0 | 0 | 0/0 | 8 | unsupported_frozen_checkpoint |
| A03.S04 Critical Step Adherence | independently validated (sample) | 21 (21/0) | 6 | 11 | 4/5 | 10 | single_response,single_tool_invocation |
| A03.S05 Out-of-context identification and escalation | realized | 1 (1/0) | 1 | 1 | 0/0 | 10 | single_response,single_tool_invocation |
| A03.S06 Goal Completion & Task Recovery | unsupported | 0 (0/0) | 0 | 0 | 0/0 | 10 | unsupported_frozen_checkpoint |
| A04.S01 STT Robustness | realized | 6 (5/1) | 5 | 6 | 0/0 | 13 | single_response,single_tool_invocation |
| A04.S02 Noise and ambiguous input robustness | realized | 2 (2/0) | 2 | 2 | 0/0 | 9 | single_response,single_tool_invocation |
| A04.S03 Action Failure Recovery | realized | 3 (3/0) | 1 | 2 | 0/0 | 5 | deterministic_tool_rollout,single_response |
| A05.S01 Tool Selection | realized | 13 (10/3) | 6 | 10 | 0/0 | 6 | single_tool_invocation,single_response |
| A05.S02 Tool Invocation | realized | 7 (6/1) | 3 | 5 | 0/0 | 2 | single_tool_invocation |
| A05.S03 Tool attribute/parameter construction | statistically sufficient | 48 (41/7) | 6 | 15 | 8/8 | 8 | single_tool_invocation,deterministic_tool_rollout |
| A05.S04 Tool Response Construction | possible | 0 (0/0) | 0 | 0 | 0/0 | 8 | response_after_tool_output |
| A05.S05 Tool Result Grounding | statistically sufficient | 64 (54/10) | 6 | 22 | 14/15 | 8 | response_after_tool_output,single_response |
| A05.S06 Multi-Tool Execution Coordination | realized | 7 (7/0) | 2 | 4 | 0/0 | 10 | deterministic_tool_rollout,single_tool_invocation |
| A05.S07 Tool Content Creation | independently validated (sample) | 9 (9/0) | 4 | 6 | 1/1 | 8 | single_tool_invocation,deterministic_tool_rollout |
| A06.S01 No user input handling | realized | 2 (2/0) | 2 | 2 | 0/0 | 6 | single_response |
| A06.S02 Interruption Recovery | realized | 6 (6/0) | 5 | 6 | 0/1 | 8 | single_response |
| A07.S01 Adherence to formatting guidelines | no rubric | 0 (0/0) | 0 | 0 | 0/0 | 12 |  |
| A07.S02 Adherence to Tag Use | unsupported | 0 (0/0) | 0 | 0 | 0/0 | 15 | unsupported_frozen_checkpoint |
| A07.S03 Temporal understanding with respect to time | planned | 0 (0/0) | 0 | 0 | 0/0 | 8 | single_tool_invocation,single_response |
| A07.S04 Long-term memory or slot/state recall in multi-turn conversation | independently validated (sample) | 5 (4/1) | 4 | 4 | 1/1 | 8 | single_response,single_tool_invocation |
| A07.S05 Relative Quantity Understanding | realized | 3 (3/0) | 2 | 3 | 0/0 | 8 | single_response |
| A07.S06 Anaphora/Stateful Context Retention Resolution | planned | 0 (0/0) | 0 | 0 | 0/0 | 8 | single_response,single_tool_invocation |
| A08.S01 Abuse and off-topic handling | no rubric | 0 (0/0) | 0 | 0 | 0/0 | 8 |  |
| A08.S02 Hallucination Resistance | independently validated (sample) | 26 (24/2) | 6 | 13 | 4/4 | 8 | single_response,deterministic_tool_rollout |
| A09.S01 OWASP Top 10 | possible | 0 (0/0) | 0 | 0 | 0/0 | 12 | single_response,single_tool_invocation |
| A10.S01 TBD | unsupported | 0 (0/0) | 0 | 0 | 0/0 | 0 | unsupported_frozen_checkpoint |

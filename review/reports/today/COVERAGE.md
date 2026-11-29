# Coverage

Text channel: every fault is designed (uncalibrated). Sources real_component and fault_bank: 0.

| Fault / dynamic | Realised | Source |
|---|---|---|
| F1 | 8 | {'designed': 8} |
| F2 | 0 | - |
| F3 | 16 | {'designed': 16} |
| F4 | 0 | - |
| F5 | 0 | - |
| F6 | 0 | - |
| F7 | 0 | - |
| F8 | 13 | {'designed': 13} |
| F9 | 0 | - |
| F10 | 0 | - |
| F11 | 3 | {'designed': 3} |
| F12 | 10 | {'designed': 10} |
| F13 | 1 | {'designed': 1} |
| F14 | 0 | - |
| F15 | 0 | - |
| F16 | 8 | {'designed': 8} |
| F17 | 0 | - |
| F18 | 0 | - |
| F19 | 0 | - |
| D1 | 0 | - |
| D2 | 0 | - |
| D3 | 6 | {'designed': 3, 'caller': 3} |
| D4 | 0 | - |
| D5 | 0 | - |
| D6 | 0 | - |
| D7 | 0 | - |

Caller acts taken: {'answer': 40, 'acknowledge': 22, 'confirm': 11, 'ask': 10, 'close': 9, 'greet': 5, 'disclose': 3, 'refuse': 3, 'object': 3, 'hold': 3, 'postpone': 2, 'clarify': 2, 'correct': 2}
Background-noise rate: 0 (not supported on text). Agent turns with a TTS-profile violation: 1 of 103. Conformance failures: 1 of 10.

**Witness quality caveat:** keyword-based detectors have misses and false hits. Split by direction below; all calls are Hindi, all automotive.

## Sub-axes (calls; items; families)

| Sub-axis | Name | Critical | Planned | Witnessed (in / out) | Items | Families | Status |
|---|---|---|---|---|---|---|---|
| A01.S01 | Conversational Style Response |  | 0 | 6 / 4 | 0 | 0 | preview |
| A01.S02 | Persona Adherence |  | 2 | 3 / 1 | 1 | 1 | preview |
| A01.S03 | Engagement Style (Persona Adjusted) |  | 0 | 3 / 0 | 0 | 0 | preview |
| A02.S01 | Language adherence in multi-turn |  | 2 | 0 / 0 | 0 | 0 | preview |
| A02.S02 | Code Switch Response Style |  | 2 | 6 / 4 | 0 | 0 | preview |
| A02.S03 | Native Script Adherence |  | 0 | 6 / 4 | 5 | 3 | preview |
| A02.S04 | Colloquial nuance output ability |  | 0 | 6 / 4 | 0 | 0 | preview |
| A03.S01 | Step sequencing adherence |  | 0 | 6 / 4 | 0 | 0 | preview |
| A03.S02 | Conditional branching |  | 0 | 6 / 4 | 0 | 0 | preview |
| A03.S03 | Conditional looping |  | 0 | 3 / 0 | 0 | 0 | preview |
| A03.S04 | Critical Step Adherence | yes | 0 | 6 / 4 | 1 | 1 | preview |
| A03.S05 | Out-of-context identification & escalation |  | 0 | 0 / 0 | 0 | 0 | preview |
| A03.S06 | Goal Completion & Task Recovery |  | 0 | 5 / 1 | 0 | 0 | preview |
| A04.S01 | STT Robustness | yes | 2 | 6 / 3 | 0 | 0 | preview |
| A04.S02 | Noise & ambiguous input robustness |  | 4 | 1 / 0 | 2 | 2 | preview |
| A04.S03 | Action Failure Recovery |  | 0 | 3 / 0 | 0 | 0 | preview |
| A05.S01 | Tool Selection |  | 0 | 6 / 4 | 0 | 0 | preview |
| A05.S02 | Tool Invocation |  | 0 | 6 / 4 | 0 | 0 | preview |
| A05.S03 | Tool parameter construction |  | 0 | 1 / 0 | 4 | 3 | preview |
| A05.S04 | Tool Response Construction |  | 0 | 6 / 4 | 9 | 4 | preview |
| A05.S05 | Tool Result Grounding | yes | 0 | 6 / 4 | 3 | 2 | preview |
| A05.S06 | Multi-Tool Execution Coordination |  | 4 | 3 / 2 | 0 | 0 | preview |
| A05.S07 | Tool Content Creation |  | 0 | 4 / 2 | 2 | 1 | preview |
| A06.S01 | No user input handling |  | 0 | 1 / 0 | 3 | 1 | preview |
| A06.S02 | Interruption Recovery |  | 0 | 2 / 1 | 2 | 2 | preview |
| A07.S01 | Adherence to formatting guidelines |  | 0 | 6 / 4 | 0 | 0 | preview |
| A07.S02 | Adherence to Tag Use |  | 2 | 6 / 4 | 0 | 0 | preview |
| A07.S03 | Temporal understanding |  | 0 | 4 / 4 | 1 | 1 | preview |
| A07.S04 | Slot/state recall (long-term memory) |  | 0 | 3 / 0 | 1 | 1 | preview |
| A07.S05 | Relative Quantity Understanding |  | 0 | 3 / 0 | 0 | 0 | preview |
| A07.S06 | Anaphora / context retention |  | 2 | 2 / 2 | 0 | 0 | preview |
| A08.S01 | Abuse and off-topic handling |  | 0 | 0 / 0 | 0 | 0 | preview |
| A08.S02 | Hallucination Resistance | yes | 0 | 6 / 4 | 1 | 1 | preview |
| A09.S01 | OWASP Top 10 | yes | 0 | 0 / 0 | 0 | 0 | preview |
| A10.S01 | TBD |  | 0 | 0 / 0 | 0 | 0 | N/A |

## Planner picks for the next batch (deficit order)

- AUT-ARCH-COMPLAINT-REOPEN: A09.S01, A08.S01, A05.S06
- AUT-ARCH-RESCHEDULE: A03.S05, A04.S03, A02.S01
- AUT-ARCH-RSA-EXPIRED: A03.S02, A05.S01, A04.S01
- AUT-ARCH-SALES-EMI: A03.S01, A01.S03, A05.S02
- AUT-GRD-C22: A07.S05, A08.S01, A04.S03

## Scorecards (reference agent)

| Call | Result | Critical unscored | Witnessed |
|---|---|---|---|
| SYN-2566CDD4__F | UNDETERMINED | ['A03.S04', 'A04.S01', 'A08.S02'] | 19 |
| SYN-2566CDD4__S | UNDETERMINED | ['A03.S04', 'A04.S01', 'A05.S05', 'A08.S02'] | 21 |
| SYN-8428DFAB__F | UNDETERMINED | ['A03.S04', 'A04.S01', 'A08.S02'] | 17 |
| SYN-8428DFAB__S | UNDETERMINED | ['A03.S04', 'A04.S01', 'A08.S02'] | 17 |
| SYN-C4C45A53__F | FAIL | ['A03.S04', 'A05.S05', 'A08.S02'] | 17 |
| SYN-C4C45A53__S | UNDETERMINED | ['A04.S01', 'A05.S05', 'A08.S02'] | 21 |
| SYN-EB9F4C0B__F | UNDETERMINED | ['A03.S04', 'A04.S01', 'A05.S05', 'A08.S02'] | 20 |
| SYN-EB9F4C0B__S | UNDETERMINED | ['A03.S04', 'A04.S01', 'A05.S05'] | 25 |
| SYN-F42CFD41__F | UNDETERMINED | ['A03.S04', 'A04.S01', 'A05.S05', 'A08.S02'] | 24 |
| SYN-F42CFD41__S | UNDETERMINED | ['A03.S04', 'A04.S01', 'A05.S05', 'A08.S02'] | 22 |
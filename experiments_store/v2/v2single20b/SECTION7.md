# Section 7 report — v2single20b

Spend $0.85. Calls 11 (naturalistic 5, diagnostic 6).

| Criterion | Value | Pass |
|---|---|---|
| Acceptance after repair >= 70% | 36% | NO |
| Cost <= INR 20 per accepted call | INR 21.2 | NO |
| Hard-rule violations in accepted calls = 0 | 0 (gates enforce every section-2 rule) | yes |
| Target mix (section 3) | see input checks 4.3/4.4 | — |
| Fidelity R1 (naturalistic stratum) | {"agent_median_words": 17.5, "agent_p90_words": 23.400000000000002, "ref_median": 19.5, "ref_p90": 25, "multi_question_turn_share": 0.071428 | yes |
| Fidelity R2 (naturalistic stratum) | {"caller_median_words": 8.5, "caller_share_le3": 0.25, "ref_median": 7, "ref_share_le3": 0.286} | NO |
| Fidelity R3 (naturalistic stratum) | {"caller_turns_per_call_median": 6.0, "ref_caller_turns_per_call": 7, "outcomes": {"dropped_or_incomplete": 1.0}, "ref_outcomes": {"dropped_ | NO |
| Fidelity R4 (naturalistic stratum) | {"script_share": {"hi-IN": {"latin": 1.0}}, "ref": {"hi-IN": {"latin": 0.994, "native": 0.0, "mixed": 0.0}, "ta-IN": {"latin": 0.723, "nativ | yes |
| Fidelity R6 (naturalistic stratum) | {"outbound_calls": 2, "identity_confirmed_first": 2, "rate": 1.0} | yes |
| Fidelity R5 (naturalistic stratum) | {"no_input": 0.0, "barge_in": 0.5, "misrecognition": 0.0} | — |
| AI audit >= 90% pass | not run | — |
| Practitioner panel >= 80% real | not run | — |
| Discrimination pilot (diagnostic only, amendment 2.15) | see docs/PILOT1_DIAGNOSIS.md | — |

## Per stratum

- **all**: 4/11 accepted (36%), first draft clean 1, INR 21.2 per accepted call; rejections by gate {'validator': 5, 'leaks': 2, 'planted': 1, 'opening': 1}
- **naturalistic**: 2/5 accepted (40%), first draft clean 0, INR 19.3 per accepted call; rejections by gate {'validator': 3, 'opening': 1}
- **diagnostic**: 2/6 accepted (33%), first draft clean 1, INR 23.1 per accepted call; rejections by gate {'validator': 2, 'leaks': 2, 'planted': 1}

# Section 7 report — group1-b1

Spend $3.13. Calls 40 (naturalistic 12, diagnostic 28).

| Criterion | Value | Pass |
|---|---|---|
| Acceptance after repair >= 70% | 38% | NO |
| Cost <= INR 20 per accepted call | INR 20.8 | NO |
| Hard-rule violations in accepted calls = 0 | 0 (gates enforce every section-2 rule) | yes |
| Target mix (section 3) | see input checks 4.3/4.4 | — |
| Fidelity R1 (naturalistic stratum) | {"agent_median_words": 12, "agent_p90_words": 19.0, "ref_median": 19.5, "ref_p90": 25, "multi_question_turn_share": 0.04878048780487805, "re | NO |
| Fidelity R2 (naturalistic stratum) | {"caller_median_words": 7, "caller_share_le3": 0.20512820512820512, "ref_median": 7, "ref_share_le3": 0.286} | NO |
| Fidelity R3 (naturalistic stratum) | {"caller_turns_per_call_median": 6.5, "ref_caller_turns_per_call": 7, "outcomes": {"dropped_or_incomplete": 1.0}, "ref_outcomes": {"dropped_ | NO |
| Fidelity R4 (naturalistic stratum) | {"script_share": {"ta-IN": {"latin": 0.962, "native": 0.038}, "hi-IN": {"latin": 1.0}}, "ref": {"hi-IN": {"latin": 0.994, "native": 0.0, "mi | NO |
| Fidelity R6 (naturalistic stratum) | {"outbound_calls": 2, "identity_confirmed_first": 0, "rate": 0.0} | NO |
| Fidelity R5 (naturalistic stratum) | {"no_input": 0.0, "barge_in": 0.167, "misrecognition": 0.0} | — |
| AI audit >= 90% pass | 27% | NO |
| Practitioner panel >= 80% real | not run | — |
| Discrimination pilot (diagnostic only, amendment 2.15) | see docs/PILOT1_DIAGNOSIS.md | — |

## Per stratum

- **all**: 15/40 accepted (38%), first draft clean 3, INR 20.8 per accepted call; rejections by gate {'validator': 14, 'planted': 11, 'preconditions': 6, 'address': 4, 'script': 1, 'opening': 2}
- **naturalistic**: 6/12 accepted (50%), first draft clean 1, INR 15.6 per accepted call; rejections by gate {'address': 2, 'validator': 4, 'preconditions': 1, 'opening': 1}
- **diagnostic**: 9/28 accepted (32%), first draft clean 2, INR 24.3 per accepted call; rejections by gate {'validator': 10, 'planted': 11, 'preconditions': 5, 'address': 2, 'script': 1, 'opening': 1}

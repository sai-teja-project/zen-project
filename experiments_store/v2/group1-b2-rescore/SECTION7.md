# Section 7 report — group1-b2-rescore

Spend $3.34. Calls 38 (naturalistic 12, diagnostic 26).

| Criterion | Value | Pass |
|---|---|---|
| Acceptance after repair >= 70% | 50% | NO |
| Cost <= INR 20 per accepted call | INR 17.6 | yes |
| Hard-rule violations in accepted calls = 0 | 0 (gates enforce every section-2 rule) | yes |
| Target mix (section 3) | see input checks 4.3/4.4 | — |
| Fidelity R1 (naturalistic stratum) | {"agent_median_words": 14, "agent_p90_words": 20.2, "ref_median": 19.5, "ref_p90": 25, "multi_question_turn_share": 0.0, "ref_multi_question | NO |
| Fidelity R2 (naturalistic stratum) | {"caller_median_words": 6.5, "caller_share_le3": 0.26666666666666666, "ref_median": 7, "ref_share_le3": 0.286} | yes |
| Fidelity R3 (naturalistic stratum) | {"caller_turns_per_call_median": 6, "ref_caller_turns_per_call": 7, "outcomes": {"dropped_or_incomplete": 0.6, "follow_up_arranged": 0.4}, " | NO |
| Fidelity R4 (naturalistic stratum) | {"script_share": {"ta-IN": {"latin": 0.81, "native": 0.19}, "hi-IN": {"latin": 1.0}}, "ref": {"hi-IN": {"latin": 0.994, "native": 0.0, "mixe | NO |
| Fidelity R6 (naturalistic stratum) | {"outbound_calls": 4, "identity_confirmed_first": 4, "rate": 1.0} | yes |
| Fidelity R5 (naturalistic stratum) | {"no_input": 0.0, "barge_in": 0.2, "misrecognition": 0.0} | — |
| AI audit >= 90% pass | 82% | NO |
| Practitioner panel >= 80% real | not run | — |
| Discrimination pilot (diagnostic only, amendment 2.15) | see docs/PILOT1_DIAGNOSIS.md | — |

## Per stratum

- **all**: 19/38 accepted (50%), first draft clean 1, INR 17.6 per accepted call; rejections by gate {'opening': 6, 'validator': 12, 'address': 3, 'script': 2, 'audit': 3, 'promise': 1}
- **naturalistic**: 5/12 accepted (42%), first draft clean 1, INR 21.1 per accepted call; rejections by gate {'validator': 6, 'opening': 3, 'address': 1}
- **diagnostic**: 14/26 accepted (54%), first draft clean 0, INR 16.3 per accepted call; rejections by gate {'opening': 3, 'validator': 6, 'address': 2, 'script': 2, 'audit': 3, 'promise': 1}

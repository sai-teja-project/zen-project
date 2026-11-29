# Section 7 report — storyline-t1

Spend $0.64. Calls 6 (naturalistic 2, diagnostic 4).

| Criterion | Value | Pass |
|---|---|---|
| Acceptance after repair >= 70% | 33% | NO |
| Cost <= INR 20 per accepted call | INR 32.1 | NO |
| Hard-rule violations in accepted calls = 0 | 0 (gates enforce every section-2 rule) | yes |
| Target mix (section 3) | see input checks 4.3/4.4 | — |
| Fidelity R1 (naturalistic stratum) | {"agent_median_words": 17.5, "agent_p90_words": 21.299999999999997, "ref_median": 19.5, "ref_p90": 25, "multi_question_turn_share": 0.1, "re | yes |
| Fidelity R2 (naturalistic stratum) | {"caller_median_words": 4.5, "caller_share_le3": 0.375, "ref_median": 7, "ref_share_le3": 0.286} | NO |
| Fidelity R3 (naturalistic stratum) | {"caller_turns_per_call_median": 8, "ref_caller_turns_per_call": 7, "outcomes": {"dropped_or_incomplete": 1.0}, "ref_outcomes": {"dropped_or | NO |
| Fidelity R4 (naturalistic stratum) | {"script_share": {"hi-IN": {"latin": 1.0}}, "ref": {"hi-IN": {"latin": 0.994, "native": 0.0, "mixed": 0.0}, "ta-IN": {"latin": 0.723, "nativ | yes |
| Fidelity R6 (naturalistic stratum) | {"outbound_calls": 1, "identity_confirmed_first": 1, "rate": 1.0} | yes |
| Fidelity R5 (naturalistic stratum) | {"no_input": 0.0, "barge_in": 1.0, "misrecognition": 0.0} | — |
| AI audit >= 90% pass | not run | — |
| Practitioner panel (removed from the finish line, amendment 2026-11-27 item 4) | not run: no non-reasoning model outside Claude/Gemini on the proxy | — |
| Discrimination pilot (diagnostic only, amendment 2.15) | see docs/PILOT1_DIAGNOSIS.md | — |

## Per stratum

- **all**: 2/6 accepted (33%), first draft clean 0, INR 32.1 per accepted call; rejections by gate {'validator': 2, 'authority': 1, 'script': 2, 'promise': 1}
- **naturalistic**: 1/2 accepted (50%), first draft clean 0, INR 21.4 per accepted call; rejections by gate {'validator': 1}
- **diagnostic**: 1/4 accepted (25%), first draft clean 0, INR 42.7 per accepted call; rejections by gate {'validator': 1, 'authority': 1, 'script': 2, 'promise': 1}

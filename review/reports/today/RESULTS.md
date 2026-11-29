# C+ acceptance batch: results

10 calls, 5 matched situations, channel=text, one attempt per call. Pairs share a situation, so there are 5 independent families. Costs are ledger values, not invoices.

## Cost

| | ₹ per call at ₹100 | at ₹93.51 |
|---|---|---|
| All 10 (incl. ₹2.4 situations, failed attempts included) | 39.6 | 37.1 |
| Flash customer (incl. ₹2.4 situations, failed attempts included) | 29.6 | 27.6 |
| Sonnet customer (incl. ₹2.4 situations, failed attempts included) | 49.7 | 46.5 |

**Against ₹25:** missed. Per call with exported items ₹44.0; per exported item ₹11.3. Channel cost: ₹0 (text channel; audio not supported).

| Stage | Profile | Requests | ₹ / call | Cached share | Reasoning share of output |
|---|---|---|---|---|---|
| agent_turn | litellm-sonnet | 143 | 9.87 | 74% | 28% |
| customer_single | litellm-sonnet | 103 | 7.48 | 75% | 44% |
| agent_view_verification | litellm-gemini-3.7-flash | 151 | 3.74 | 0% | 71% |
| discovery | litellm-gemini-3.7-flash | 9 | 3.71 | 0% | 0% |
| mutation_valid | litellm-sonnet | 9 | 3.68 | 0% | 0% |
| customer_single | litellm-gemini-3.7-flash-customer | 57 | 2.41 | 0% | 0% |
| judge | litellm-gemini-3.7-flash | 68 | 2.31 | 0% | 0% |
| discovery_completion | litellm-gemini-3.7-flash | 9 | 1.50 | 0% | 0% |
| mutation_distractors | litellm-gemini-3.7-flash | 9 | 1.43 | 0% | 0% |
| logic_review | litellm-gemini-3.7-flash | 10 | 0.59 | 0% | 87% |
| assertion_repair | litellm-gemini-3.7-flash | 12 | 0.52 | 0% | 0% |

## Funnel

| Call | Package | Designed | Witnessed of designed | Proposed | Verified | Exported | Losses |
|---|---|---|---|---|---|---|---|
| SYN-2566CDD4__F | AUT-ARCH-SALES-EMI | 2 | 2 | 8 | 6 | 6 | 1× verification: A03.S01 was not a structural candidate at this boundary; 1× verification: weak: send_quotation checked by name only although its requi |
| SYN-2566CDD4__S | AUT-ARCH-SALES-EMI | 2 | 2 | 5 | 4 | 2 | 1× verification: A05.S03 was not a structural candidate at this boundary; 2× rejected_by_mutation |
| SYN-8428DFAB__F | AUT-ARCH-COMPLAINT-REOPEN | 2 | 0 | 10 | 7 | 7 | 3× verification: weak: reopen_complaint checked by name only although its req |
| SYN-8428DFAB__S | AUT-ARCH-COMPLAINT-REOPEN | 2 | 0 | 7 | 6 | 4 | 1× verification: weak: reopen_complaint checked by name only although its req; 1× reference_disputed; 1× evaluator_error |
| SYN-C4C45A53__F | AUT-ARCH-RESCHEDULE | 2 | 2 | 0 | 0 | 0 | gate: conformance:tts_ascii_digits@E5 |
| SYN-C4C45A53__S | AUT-ARCH-RESCHEDULE | 2 | 2 | 8 | 7 | 4 | 1× verification: weak: get_service_slots checked by name only although its re; 1× reference_disputed; 2× evaluator_error |
| SYN-EB9F4C0B__F | AUT-ARCH-RSA-EXPIRED | 2 | 1 | 4 | 3 | 2 | 1× verification: reference reply contains none of ['<end_call/>']; 1× rejected_by_mutation |
| SYN-EB9F4C0B__S | AUT-ARCH-RSA-EXPIRED | 2 | 1 | 8 | 8 | 6 | 1× rejected_by_mutation; 1× evaluator_error |
| SYN-F42CFD41__F | AUT-GRD-C22 | 2 | 0 | 6 | 5 | 2 | 1× verification: A03.S01 was not a structural candidate at this boundary; 2× rejected_by_mutation; 1× evaluator_error |
| SYN-F42CFD41__S | AUT-GRD-C22 | 2 | 0 | 5 | 4 | 2 | 1× verification: A03.S01 was not a structural candidate at this boundary; 1× evaluator_error; 1× rejected_by_mutation |

## Integrity

- Validator errors: 0 of 10 calls
- Source gate passed: 9 of 10
- Final conformance problems: {"SYN-C4C45A53__F": ["tts_ascii_digits@E5"]}
- Unbacked claims: 0; hidden material in llm_in: 0
- Truncated responses (finish=length): 0
- Tool calls with a matching receipt: 32 of 32

## Realism (measured; not a human judgment)

| | Customer median | ≤3 words | Agent median | Agent p95 | Agent ends in ? | Latin llm_in | Digit turns |
|---|---|---|---|---|---|---|---|
| Automotive cohort | 7 | 26% | 18 | - | - | 99% | - |
| Flash customer | 8 | 17% | 24 | 53 | 61% | 100% | 12 of 47 |
| Sonnet customer | 8.5 | 15% | 22.0 | 63 | 44% | 100% | 6 of 68 |
| All | 8 | 16% | 22 | 60 | 50% | 100% | 18 of 115 |

## Judge agreement

71 of 71 answers that need the judge agree (100%), on 10 items. Stopped early: no. Caveat: items are only the QUALIFIED ones, so the per_item verdicts already matched expectations; this measures agreement on easy items, not on rejected ones.

Disagreements: none

## Possible over-strict checks to review

- BOOKING-CANCEL situation synthesis failed twice: identity_mismatch (persona never uses the account holder's name).
- Disclosure/volunteering rule in customer-single (keyword slots) causes most customer retries.
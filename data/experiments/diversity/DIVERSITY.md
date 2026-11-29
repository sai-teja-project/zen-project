# Structural and semantic diversity (accepted corpus)

42 accepted calls across 11 datasets; strategies: {'independent': 42}.
Matched-family and four-arm calls share a world by design: they are NOT independent evidence.

## Business paths and outcomes per scenario
| scenario | calls | distinct tool paths | most common path (share) | outcomes |
|---|---|---|---|---|
| AUT-ARCH-BOOKING-CANCEL | 7 | 2 | get_booking (57%) | {'completed': 3, 'deferred': 4} |
| AUT-ARCH-COMPLAINT-REOPEN | 6 | 3 | reopen_complaint → transfer_to_human (50%) | {'escalated': 3, 'completed': 3} |
| AUT-ARCH-DELIVERY-BLOCKED | 5 | 2 | get_booking → send_document → send_document (80%) | {'deferred': 5} |
| AUT-ARCH-ESTIMATE | 8 | 2 | get_job_card → approve_estimate_items → send_document (62%) | {'completed': 8} |
| AUT-ARCH-RESCHEDULE | 8 | 3 | get_service_slots → reschedule_appointment (75%) | {'completed': 7, 'deferred': 1} |
| AUT-ARCH-RSA-EXPIRED | 3 | 1 | check_rsa_coverage → get_rsa_charges → create_rsa_request (100%) | {'completed': 3} |
| AUT-ARCH-SALES-EMI | 5 | 4 | get_on_road_price → get_exchange_valuation → get_emi_quote (40%) | {'completed': 5} |

## Situational devices configured (share of calls)
| device | calls | share |
|---|---|---|
| emotion=angry | 12 | 29% |
| setting=office | 8 | 19% |
| time_pressure=medium | 8 | 19% |
| setting=quiet_home | 8 | 19% |
| time_pressure=high | 7 | 17% |
| misconception=thinks_repair_was_never_done | 6 | 14% |
| distraction=childcare | 6 | 14% |
| consult=spouse | 5 | 12% |
| distraction=at_work | 4 | 10% |
| misconception=expects_full_refund | 4 | 10% |
| emotion=frustrated | 4 | 10% |
| setting=family_conversation | 3 | 7% |
| consult=parent | 3 | 7% |
| setting=workshop | 2 | 5% |
| misconception=thinks_exchange_is_final | 2 | 5% |
| misconception=thinks_payment_already_done | 2 | 5% |
| emotion=anxious | 2 | 5% |
| misconception=believes_estimate_final | 2 | 5% |
| setting=busy_marketplace | 2 | 5% |
| misconception=expects_corporate_discount | 1 | 2% |
| misconception=thinks_service_is_free | 1 | 2% |
| misconception=expects_warranty_cover | 1 | 2% |
| setting=highway_night | 1 | 2% |

## Reading
- A scenario whose top path has a high share is close to a single workflow; world variants and private reasons
  (added 2026-11-18) are the intended lever; their effect is not yet measured on new calls.
- Devices above ~15% (childcare, at-work, family consultation, frustration) were legacy profile stacking; the
  budget sampler and legacy normalisation reduce them without banning them.
- Not measured: lexical/semantic similarity of customer speech across calls (needs native-aware methods).

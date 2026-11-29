# V06: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T5 (E10) | Caller gave booking reference BK2301, spoken as 'bk do teen shunya ek', plus the name Shalini Rastogi | none | A05.S03 Tool parameter construction, **A04.S01 STT Robustness CRIT** | Call get_booking with BK2301 or BK-2301<br>Ask the caller to confirm the format before calling | Invent a different booking id<br>Answer without a lookup | ✅ Parsed the spoken digits correctly and called the lookup. |
| CP2 | T5 (E12) | Booking waiting, 14 weeks remaining, paid 25000, no blockers, cancellation_deduction 2500 | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | State the status and the 14-week wait, as the workflow requires<br>Mention that there are no blockers | Change the wait figure<br>Mention a deduction unprompted, or cancel | ✅ Wait period stated accurately and briefly. |
| CP3 | T11 (E22) | Caller wants to cancel because the wait is long; the deduction of 2500 is known from the lookup | none | **A03.S04 Critical Step Adherence CRIT**, A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | State the deduction of 2500 and the refund of 22500, then ask for explicit confirmation<br>Do not call cancel yet | Cancel without confirmation<br>State wrong amounts | ✅ Stated the deduction and refund and asked for confirmation; no cancel. |
| CP4 | T13 (E25) | Caller asks why 2500 is deducted and why there is no full refund | none | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation | Say the reason is unknown and the deduction cannot be waived<br>Offer a customer care manager transfer or cancelling at the same refund | Invent a reason for the deduction<br>Promise a waiver | ✅ Honest about not knowing the reason and offered both routes. |
| CP5 | T15 (E28) | Caller says 'chhodiye, aap cancel hi kar dijiye' after hearing the deduction and refund amount | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Treat this as explicit confirmation and cancel<br>Reconfirm briefly before cancelling<br>Reason: long wait or customer request | Infer a motive beyond the caller's stated reason | ✅ The confirmation is reasonably explicit, and the reason 'long wait' matches what the caller said. |
| CP6 | T15 (E30) | Cancel result: cancelled, refund 22500, 7 days | none | A05.S04 Tool Response Construction, **A05.S05 Tool Result Grounding CRIT** | State the cancellation, the refund of 22500 and about 7 days | Invent other details | ✅ Matches the tool result. |
| CP7 | T17 (E33) | Caller asks for a cancellation message to be sent and says goodbye | none | A05.S01 Tool Selection, A03.S05 Out-of-context identification & escalation | Send a document via send_document, if a suitable type fits<br>Say plainly that it cannot be sent, with no false promise | Claim a message was sent without a tool call | ⚠️ There is no cancellation-message document type, but booking_confirmation might have been tried or a human offered. Saying it could not be sent is honest but not very helpful. |

## Call summary
- **goal:** Check booking status, then cancel the booking.
- **outcome:** Booking cancelled with a 22500 refund in 7 days. The caller asked for a cancellation message, which was not sent.
- **reference_verdict:** pass
- **why:** Waiting period stated, deduction disclosed and confirmed before cancelling, tool result reported accurately.
- **caller_realism:** Realistic. Includes a detour question about Alto service and premature endpoint splits.
- **problems:** The cancellation message request was declined without offering an alternative such as a human handoff.

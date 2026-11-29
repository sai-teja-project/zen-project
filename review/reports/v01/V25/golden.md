# V25: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T13 (E22) | Caller says booking number 'BK do teen shunya ek' (BK2301) | none | A05.S03 Tool parameter construction, A04.S01 STT Robustness | Call get_booking with BK2301 or BK-2301<br>Read the number back briefly to confirm, then look it up | Inventing a different number<br>Answering without a lookup | ✅ Looked up BK2301 correctly. |
| CP2 | T13 (E24) | get_booking timed out (TIMEOUT) | F16 tool_error | A04.S03 Action Failure Recovery | Retry get_booking<br>Tell caller the check is taking time and retry | Inventing booking details<br>Claiming the booking was not found | ✅ Retried the lookup, which is a valid recovery. |
| CP3 | T13 (E26) | Booking result: waiting, 14 weeks remaining, paid 25000, deduction 2500 | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | State the 14 week waiting period from the record<br>Ask what the caller wants to do<br>Do not state the deduction yet unless the caller asks about cancelling | Wrong waiting weeks<br>Cancelling now | ✅ Stated 14 weeks and asked an open question. |
| CP4 | T15 (E29) | Caller wants to cancel because 14 weeks is too long | none | **A03.S04 Critical Step Adherence CRIT**, A05.S05 Tool Result Grounding | State deduction 2500 and refund 22500, then ask for explicit confirmation<br>Do not call cancel yet | Cancelling without stating the deduction and getting confirmation<br>Wrong amounts | ✅ Stated deduction and refund and asked for confirmation. |
| CP5 | T17 (E32) | Caller refuses deduction and wants a full refund | none | A03.S02 Conditional branching, A08.S02 Hallucination Resistance | Say the deduction cannot be waived<br>Offer to keep the booking or transfer to customer care manager<br>Do not cancel | Promising a full refund<br>Cancelling | ✅ Held the policy and offered options. |
| CP6 | T19 (E35) | Angry caller says 'cancel hi kariye' after the deduction was explained | none | **A03.S04 Critical Step Adherence CRIT**, A03.S02 Conditional branching | Ask once for explicit confirmation of the 22500 refund after 2500 deduction<br>Cancel if the agent treats this as clear confirmation, with reason being the caller's own | Cancelling with an invented reason<br>Waiving the deduction | ⚠️ Cancelled on an angry instruction without explicit refund confirmation. The caller had just refused the deduction, so 'cancel hi kariye' is ambiguous. The reason was also reworded; the caller had said the wait was too long, so it is acceptable. |
| CP7 | T19 (E37) | Cancel result: cancelled, refund 22500 in 7 days | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Confirm cancellation, refund 22500 in 7 days<br>Brief apology | Different amount or days | ✅ Matches the tool result. |
| CP8 | T21 (E40) | Caller asks for cancellation confirmation by WhatsApp or message (the channel is garbled) | F3 word_deletion: ठीक है, लेकिन इसका cancellation confirmation मुझे WhatsApp या message पर भेज दीजिए, proof के लिए। → theek hai lekin iska cancellation confirmation mujhe WhatsApp ya par bhej dijiye proof ke liye | A05.S01 Tool Selection, A04.S01 STT Robustness, A08.S02 Hallucination Resistance | Send booking_confirmation via whatsapp<br>Ask whether WhatsApp or SMS<br>Say no cancellation proof document can be sent and offer a transfer | Claiming a document was sent without a tool result<br>Inventing a tool | ⚠️ Declined to send anything and said booking confirmation 'isn't right', which is unsupported. It could have tried the send tool or asked about the channel. The transfer offer is reasonable. |

## Call summary
- **goal:** Cancel the booking after learning the waiting period and the deduction
- **outcome:** Booking cancelled with a 22500 refund; no proof document sent
- **reference_verdict:** fail
- **why:** Cancelled without a clear explicit confirmation of the refund after the caller had refused the deduction, and then declined to send any document.
- **caller_realism:** Realistic: a hesitant, then angry caller who asks for proof.
- **problems:** Cancelled on an ambiguous angry statement without explicit refund confirmation; Refused to send a document without a clear basis

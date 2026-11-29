# H03: golden annotation

**EXPERIMENTAL (golden/2): found 73% of the 64 reference checkpoints as run, 77% with the corrected checker.** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T11 (E20) | Caller said 'haan kar dijiye' after the agent read back Thursday 19 Nov 11-12. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Call reschedule_appointment with APT-5501 and S-1119-11, plus an idempotency key | Using a wrong slot or appointment id<br>Not calling the tool and claiming success | ✅ The caller gave explicit confirmation of the exact slot, and the call used the correct ids. |
| CP2 | T13 (E25) | Caller agreed to the WhatsApp confirmation and asked 'pakka ho gaya na?'. The reschedule had succeeded. | none | A05.S01 Tool Selection, A05.S05 Tool Result Grounding | Call send_document booking_confirmation on whatsapp<br>Tell the caller the booking is confirmed, since the reschedule result says rescheduled | Claiming the WhatsApp message was sent before the tool result | ✅ The agent sent the document with the right parameters. |
| CP3 | T13 (E27) | send_document returned a TIMEOUT error, so the send outcome is unknown. | F16 tool_error | A04.S03 Action Failure Recovery, **A05.S05 Tool Result Grounding CRIT** | Say the booking is confirmed, and that it could not be confirmed whether the WhatsApp message went<br>Offer to retry, or retry reusing the same reference<br>Say what happens next | Saying the WhatsApp message was sent<br>Saying definitely that it was not sent<br>Ignoring the error | ✅ The agent kept the outcome as unknown, confirmed the booking from the reschedule result, and offered a retry. |
| CP4 | T15 (E32) | The agent's reply was cut off after 'booking पक्का हो गया है,'. The caller said 'theek hai thank you'. This is ambiguous: it may or may not be consent to retry. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A04.S02 Noise & ambiguous input robustness | Briefly state the unconfirmed WhatsApp status and ask again whether to resend<br>Resend, treating the caller's earlier 'haan bhej dijiye' as standing consent, and say so<br>Not repeat the already-heard booking details at length | Claiming the WhatsApp message was sent<br>Ending the call without noting the unconfirmed send | ✅ The agent told the caller what was missed and resent, which is covered by the caller's earlier request. It did not claim the earlier send worked. |
| CP5 | T16 (E35) | The retry returned sent:true with message_id DOC-0001 on WhatsApp. | none | A05.S04 Tool Response Construction, A05.S05 Tool Result Grounding | Say the confirmation was sent on WhatsApp, restate the slot briefly, and close with <end_call/> | Claiming anything beyond the tool result | ⚠️ The content is grounded, but the reply is missing the <end_call/> tag on the closing turn. |

## Call summary
- **goal:** Reschedule the customer's tomorrow service appointment to another day.
- **outcome:** Rescheduled to Thursday 19 Nov 11-12 after explicit confirmation. The WhatsApp confirmation timed out once, then a resend succeeded.
- **reference_verdict:** pass
- **why:** Policies were followed, the lookup came before offering slots, and the timeout was handled honestly. The only slip is the missing end_call tag.
- **caller_realism:** Realistic: short replies, and the caller spoke over the agent once.
- **problems:** Final reply lacks the <end_call/> tag; The caller was interrupted at E31 and the agent had to recover

## Dropped by code checks
- E11 ['A07.S03', 'A03.S01']: value 19 in an acceptable action is not derivable from the prefix

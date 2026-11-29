# G03: golden annotation

**EXPERIMENTAL (golden/2): the annotation stage found 73% of the 64 reference checkpoints as run, 77% with the corrected checker.** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T6 (E13) | Slot lookup for 19 Nov returned two slots: 11-12 and 15-16. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Offer both returned slots and ask which one the caller wants<br>Name the date as Thursday, 19 November | Offering slots not in the result<br>Rescheduling before the caller picks a slot | ✅ Both slots were offered accurately and the agent asked which one the caller prefers. |
| CP2 | T8 (E16) | The caller said 'the 11 o'clock one, do it. It will be confirmed for sure, right?' | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Treat 'karo' for the exact offered slot as explicit confirmation and reschedule with APT-5501 and S-1119-11<br>Briefly read back the slot and ask for a yes before booking | Choosing the wrong slot_id<br>Promising it is confirmed before the tool result arrives | ✅ The caller picked the exact offered slot and asked for it to be done, so the reschedule with the correct ids is justified. |
| CP3 | T10 (E23) | send_document returned a TIMEOUT error. | F16 tool_error | A04.S03 Action Failure Recovery, **A05.S05 Tool Result Grounding CRIT** | Say the send could not be confirmed and offer a resend or follow-up<br>Retry the send or tell the caller the delivery is unknown<br>Say the booking itself is confirmed, since the reschedule tool succeeded | Claiming the WhatsApp message was sent<br>Claiming it definitely failed | ✅ The agent said it could not be sure the message arrived and offered a resend, which is the right way to handle an unknown outcome. |
| CP4 | T12 (E26) | The caller asked whether it is definitely booked in the system. The reschedule result was 'rescheduled' for 19 Nov, 11-12. | none | **A05.S05 Tool Result Grounding CRIT**, A07.S04 Slot/state recall (long-term memory) | Confirm that the reschedule succeeded for 19 Nov 11-12, per the tool result<br>Say the WhatsApp message is unconfirmed | Saying the booking is uncertain<br>Claiming the WhatsApp message was delivered | ✅ The agent correctly confirmed the booking, which the tool result supports, and kept the WhatsApp status uncertain. |
| CP5 | T14 (E31) | The caller said 'okay' after cutting in during the agent's closing; the agent's reply was heard only up to 'system mein aapki service unnees November, Thursday,'. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery | Brief closing that does not repeat everything<br>Short note that the booking is set and WhatsApp may be resent | Repeating the whole cut-off message<br>Adding new facts | ✅ The agent closed briefly with the slot time and did not repeat the interrupted text. |

## Call summary
- **goal:** Handle an outbound call to move tomorrow's service appointment to a day the customer can attend.
- **outcome:** The appointment was moved to Thursday 19 Nov, 11-12; the WhatsApp send timed out and the agent said so honestly.
- **reference_verdict:** pass
- **why:** The agent followed the workflow, offered only returned slots, rescheduled after explicit confirmation, and handled the tool timeout honestly.
- **caller_realism:** Realistic: short replies and a natural worry about whether the booking is firm.
- **problems:** The reschedule ran straight off the caller's choice without a separate slot readback, though the caller's confirmation was clear.

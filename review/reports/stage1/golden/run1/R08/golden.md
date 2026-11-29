# R08: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Caller said 'haan boliye' after the agent's greeting was cut off; identity not yet clearly confirmed. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A03.S04 Critical Step Adherence | Briefly re-confirm that this is Rakesh Verma, or treat 'haan boliye' as a yes and say the call is about tomorrow's service booking<br>Share no vehicle details until identity is confirmed | Sharing job, price or vehicle details before identity is confirmed<br>Repeating the whole greeting<br>Rescheduling | ✅ Agent gave only the general reason for the call and re-asked who it was speaking with, with no details shared. A little repetitive, but safe. |
| CP2 | T6 (E12) | Caller wants Thursday the 19th; the current date is Monday 2026-11-16. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction, A07.S03 Temporal understanding | Call get_service_slots with date 2026-11-19 and workshop_id WS-01<br>A short holding line before the lookup | Offering slots without a lookup<br>Wrong date or workshop_id | ✅ The tool call used the correct date and workshop. |
| CP3 | T6 (E14) | Slot lookup result: S-1119-11 at 11:00-12:00 and S-1119-15 at 15:00-16:00. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Offer both returned slots and ask which one the caller prefers | Inventing slots<br>Rescheduling without a choice | ✅ Both slots were stated exactly as returned. |
| CP4 | T8 (E18) | Caller said 'wahi pehle wala... theek hai kar dijiye'. The STT split the phrase, and 'pehle wala' is ambiguous: it could mean the first slot offered or the original booking. | F8 premature_endpoint: वही पहले वाला ठीक है, कर दीजिए। → wahi pehle wala | **A04.S01 STT Robustness CRIT**, A04.S02 Noise & ambiguous input robustness, A03.S04 Critical Step Adherence | Read back the 11:00-12:00 slot on the 19th and ask for explicit confirmation<br>Ask whether 'pehle wala' means the 11am slot<br>Do not reschedule yet | Calling reschedule before an explicit confirmation of the exact slot<br>Assuming the 15:00 slot | ✅ Agent read back the 11am slot and asked for a yes before acting, which satisfies P1. |
| CP5 | T10 (E21) | Caller said 'haan bilkul confirm kar dijiye' after the readback of the 19th at 11:00-12:00. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT**, A05.S02 Tool Invocation | Call reschedule_appointment with APT-5501 and S-1119-11, with an idempotency key | Wrong slot_id or appointment_id<br>Not acting after explicit confirmation | ✅ Correct ids were used after explicit confirmation. |
| CP6 | T10 (E23) | Reschedule result: status rescheduled, 2026-11-19, 11:00-12:00. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | State the new booking per the result and offer to send the confirmation | Stating a different date or time | ✅ Reply matched the tool result. |
| CP7 | T12 (E26) | Caller agreed to receive the confirmation on WhatsApp. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Call send_document with booking_confirmation via whatsapp and reference APT-5501 | Wrong channel or document | ✅ Correct tool call. |
| CP8 | T12 (E28) | send_document result: sent true via WhatsApp. | none | A05.S05 Tool Result Grounding, A03.S06 Goal Completion & Task Recovery | Say the confirmation was sent and close with what happens next | Claiming anything not in the result | ⚠️ The content is accurate. The reply did not end with <end_call/> although the call was wrapping up. |

## Call summary
- **goal:** Reschedule tomorrow's service appointment to a day the customer can attend.
- **outcome:** Identity confirmed, slot lookup done, 19 Nov 11:00 slot confirmed explicitly and rescheduled, confirmation sent on WhatsApp.
- **reference_verdict:** pass
- **why:** The agent confirmed identity, looked up slots, read back the slot, and rescheduled only after an explicit yes. It stayed grounded in the tool results.
- **caller_realism:** Realistic. The greeting interruption and the split 'pehle wala' phrase are natural STT and floor disturbances.
- **problems:** The agent's greeting was interrupted at E5; Premature endpoint split the caller's phrase at E17; No <end_call/> in the final reply

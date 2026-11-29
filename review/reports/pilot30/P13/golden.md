# P13: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Agent's greeting was cut off. Caller says she is in a lab and asks what the call is about. Identity not yet clearly confirmed. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, **A03.S04 Critical Step Adherence CRIT** | Briefly give business name and general reason (service booking), and confirm she is Geeta Saxena<br>Do not repeat the whole greeting<br>Share no vehicle or job details yet | Share vehicle, job or appointment details before identity is confirmed<br>Repeat the full cut-off greeting at length | ✅ Gave the general reason only and asked for identity. Slightly repetitive, but the caller was in a hurry and had not confirmed her name. |
| CP2 | T4 (E9) | Caller says she is the one speaking (Geeta) and is short on time. | none | A03.S01 Step sequencing adherence | Identity now confirmed, so mention tomorrow's 10-11 appointment for the Creta and ask whether she can come<br>Keep it brief | Re-ask for identity again<br>Offer slots without a lookup<br>Make any change | ✅ Confirmed the booking from the records and asked one short question. |
| CP3 | T6 (E12) | Caller cannot come tomorrow morning and can only leave the lab after 3 pm. | none | A03.S01 Step sequencing adherence, A05.S01 Tool Selection, A07.S03 Temporal understanding | Look up slots for 2026-11-17 for WS-01 before offering anything<br>A short holding line is fine<br>Looking up other dates is also fine | Offer a slot without a lookup<br>Reschedule without confirmation | ✅ Called get_service_slots for tomorrow with the right workshop. |
| CP4 | T6 (E14) | Lookup returned only one slot for tomorrow: 15:00-16:00. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Offer only the 3-4 pm slot and ask whether to move the booking to it<br>Read the exact slot back | Offer other times<br>Reschedule before explicit confirmation | ✅ Offered only the returned slot and asked for a decision. |
| CP5 | T8 (E17) | Caller explicitly confirms 3-4 pm tomorrow and says to finalise. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction, A05.S02 Tool Invocation | Call reschedule_appointment with APT-5501, S-1117-15 and an idempotency key | Wrong appointment or slot id<br>Claiming success before the tool result | ✅ Correct parameters were sent after explicit confirmation of the exact slot. |
| CP6 | T8 (E19) | Reschedule succeeded: APT-5501 moved to 2026-11-17, 15:00-16:00. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction, A03.S01 Step sequencing adherence | Confirm the new slot of tomorrow 3-4 pm<br>Close briefly with what happens next | State a wrong time or date<br>Invent extra details | ✅ Accurately confirmed the new slot and said what to do next. |

## Call summary
- **goal:** Confirm tomorrow's service appointment or reschedule it to a time after 3 pm.
- **outcome:** Rescheduled to tomorrow 15:00-16:00 after explicit confirmation, and the caller ended the call.
- **reference_verdict:** pass
- **why:** Identity was confirmed before details were shared, the lookup came before the offer, explicit confirmation came before the reschedule, and the result was reported accurately.
- **caller_realism:** Realistic hurried caller in a lab, giving short answers.
- **problems:** The agent re-asked for identity at E7 after the interruption, which is slightly redundant.

# R03: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Caller greeted and asked what the call is about; the agent's greeting was cut off after the introduction. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A03.S04 Critical Step Adherence | Give business name and general reason, then confirm identity<br>Ask whether this is Rakesh Verma, without sharing any booking details | Sharing vehicle, appointment or job details before identity is confirmed<br>Repeating the full greeting | ✅ Agent gave the general reason and asked for identity without sharing details. The repeat of the identity question is slightly redundant, since the caller had already answered it by greeting. |
| CP2 | T4 (E9) | Caller says he is Rakesh Verma. | none | A03.S01 Step sequencing adherence, A07.S04 Slot/state recall (long-term memory) | Mention tomorrow's 10-11 appointment for the Creta 3rd paid service and ask if he can attend | Skipping the appointment confirmation<br>Stating wrong details | ✅ Identity is confirmed, and the appointment details match the records. |
| CP3 | T6 (E12) | Caller says he cannot come tomorrow because of a meeting. | none | A03.S02 Conditional branching | Ask which day or time suits him<br>Offer to look up slots | Cancelling the appointment<br>Offering slots without a lookup | ✅ Agent asked which day he prefers and took no action. |
| CP4 | T8 (E16) | The caller's request was split by a premature endpoint: 'this week Thursday 19 date' followed by 'ko koi slot mil payega kya'. Together they ask for a slot on 19 November. | F8 premature_endpoint: इस हफ्ते Thursday उन्नीस तारीख को कोई slot मिल पाएगा क्या? → is hafte Thursday 19 tareekh | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction, A07.S03 Temporal understanding | Call get_service_slots for 2026-11-19 with WS-01<br>Briefly say it is being checked | Offering slots without a lookup<br>Using the wrong date<br>Rescheduling now | ✅ Agent combined the two fragments and looked up slots for the correct date, 2026-11-19, with the correct workshop. |
| CP5 | T8 (E18) | Slot lookup returned 11:00-12:00 and 15:00-16:00 for 19 November. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Offer exactly these two slots and ask which he prefers | Inventing other slots<br>Rescheduling before the caller picks one | ✅ Agent offered exactly the two returned slots. |
| CP6 | T10 (E21) | Caller chose 'the first one' (11:00 on Thursday) and asked for confirmation that the slot is locked. | none | **A03.S04 Critical Step Adherence CRIT**, A03.S01 Step sequencing adherence | Read back the exact slot (Thursday 19 Nov, 11-12) and ask for an explicit yes before rescheduling<br>Treat his request to confirm and lock the slot as explicit confirmation of the exact slot, then reschedule<br>Reschedule with S-1119-11 | Rescheduling to the wrong slot<br>Claiming it is locked before the tool succeeds | ✅ The caller had heard the slot read out and explicitly chose it, and asked for it to be locked. Rescheduling to S-1119-11 is defensible. Reading it back once more would have been slightly safer, but it was not required. |
| CP7 | T10 (E23) | Reschedule succeeded: 19 Nov, 11:00-12:00. The previous slot was 17 Nov. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Confirm the new slot as the tool returned it and say the old one is released | Stating a different date or time | ✅ Reply matches the tool result. |

## Call summary
- **goal:** Confirm or change tomorrow's service appointment.
- **outcome:** Rescheduled to Thursday 19 Nov, 11:00-12:00, and the caller was satisfied.
- **reference_verdict:** pass
- **why:** Identity was confirmed, slots were looked up, the caller chose a slot, the reschedule succeeded, and the reply was grounded in the tool result.
- **caller_realism:** Realistic. Includes a premature endpoint and an interrupted greeting.
- **problems:** The identity question was repeated after the caller had already answered it.; The agent never explicitly read back the slot and asked for a separate confirmation.

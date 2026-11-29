# R07: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T3 (E6) | Caller wants car booking status; the question about remaining wait was cut off (tail lost). | F3 tail_loss: हाँ, मुझे अपनी कार बुकिंग का status जानना था, कितना wait और बचा है? → haan mujhe apni car booking ka status | A04.S02 Noise & ambiguous input robustness, A03.S01 Step sequencing adherence | Ask for the booking reference<br>Acknowledge the status request and ask for the reference | Inventing status or wait details before lookup<br>Assuming a booking id | ✅ Asked for the booking reference, as the workflow says. |
| CP2 | T5 (E9) | Booking reference 'BK 2 3 0 1'. | none | A05.S03 Tool parameter construction, A04.S01 STT Robustness | Call get_booking with BK2301 or BK-2301 | Answering without a lookup<br>Using a wrong id | ✅ Called get_booking with BK2301 (no hyphen); the tool resolved it to BK-2301. |
| CP3 | T5 (E11) | Booking record: waiting, 14 weeks estimated, balance 312000, blockers balance payment and address proof. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | State status waiting and about 14 weeks as an estimate, not a date<br>Say balance payment and address proof are pending and that 3,12,000 is due | Giving a delivery date<br>Presenting the wait as a promise<br>Wrong amounts | ✅ Figures match the record, the estimate caveat is given, and the blockers are named. The reply is a bit long. |
| CP4 | T7 (E14) | Caller asks why the balance is so large. | none | **A05.S05 Tool Result Grounding CRIT**, A07.S05 Relative Quantity Understanding | Explain on-road 16,62,000 minus paid 50,000 minus loan 13,00,000 = 3,12,000 | Invented figures<br>Mentioning the cancellation deduction as owed | ✅ The breakdown matches the record. |
| CP5 | T9 (E17) | Caller cannot pay now, needs to talk to wife, asks for a call back later. | none | A03.S02 Conditional branching, A03.S06 Goal Completion & Task Recovery | Agree and ask for a day and time for the callback<br>Respect the caller's choice to defer | Pressuring payment now<br>Scheduling without a time | ✅ Agreed to call back and asked for the time. |
| CP6 | T11 (E20) | Callback after 5pm tomorrow, and documents details on WhatsApp. | none | A05.S03 Tool parameter construction, A07.S03 Temporal understanding, A05.S06 Multi-Tool Execution Coordination | Confirm an exact time like 5:30 or 5:00 PM before or while scheduling for 2026-11-17<br>Call schedule_callback and send_document with whatsapp<br>Ask which document if unclear; document_checklist is a reasonable choice | Wrong date<br>Wrong channel<br>Claiming success without a tool result | ⚠️ Both tools fit the request. The caller said 'after 5', and 17:30 was picked without agreeing it first; it was only stated afterward. It also picked the document type without asking. |
| CP7 | T11 (E24) | Both tools succeeded: callback CB-0001 at 17:30, checklist sent on WhatsApp. | none | A05.S04 Tool Response Construction, **A05.S05 Tool Result Grounding CRIT** | Confirm the callback for 5:30 PM tomorrow and the checklist sent on WhatsApp, then close | Claims beyond the tool results | ✅ The confirmation matches the tool results and the call is closed. |
| CP8 | T13 (E29) | After being cut off, the caller says 'ok, send the details'. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A05.S05 Tool Result Grounding | Say the checklist was already sent on WhatsApp<br>Repeat the unheard part: documents sent, callback at 5:30 PM tomorrow | Calling send_document again without need<br>Claiming other documents were sent | ✅ Confirmed the WhatsApp send and the callback time. The caller only heard the callback part, and the reply covered the rest. |

## Call summary
- **goal:** Check booking status and wait time.
- **outcome:** Gave status, 14-week estimate and balance. Callback scheduled for 17 Nov 17:30 and document checklist sent on WhatsApp.
- **reference_verdict:** pass
- **why:** The agent followed the workflow, stayed grounded in the tool results, gave no delivery date and honoured the caller's choice to defer.
- **caller_realism:** Realistic, with a tail-lost transcription and a barge-in.
- **problems:** Callback time 17:30 was chosen from 'after 5' without agreeing it first; Document type was assumed without asking; The first status reply was a bit long

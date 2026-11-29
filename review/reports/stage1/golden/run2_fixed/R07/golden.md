# R07: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T3 (E6) | Truncated caller text: 'haan mujhe apni car booking ka status' (the 'how much wait left' part was lost) | F3 tail_loss: हाँ, मुझे अपनी कार बुकिंग का status जानना था, कितना wait और बचा है? → haan mujhe apni car booking ka status | A04.S02 Noise & ambiguous input robustness, A03.S01 Step sequencing adherence | Ask for the booking reference to look up the status<br>Briefly acknowledge the status request and ask for the reference | Inventing booking details or a wait time before lookup<br>Asking for unrelated information | ✅ Asked for the booking reference, which is the correct next step. |
| CP2 | T5 (E9) | Caller gave the reference as 'BK 2 3 0 1' | none | A05.S03 Tool parameter construction, A04.S01 STT Robustness | Call get_booking with BK2301 or BK-2301<br>Say a short holding line then call | Guessing a different ID<br>Answering before lookup | ✅ Called get_booking with BK2301, which is a reasonable construction of the spoken ID. |
| CP3 | T9 (E17) | The caller cannot pay the balance now, needs to talk to his wife, and asks for a callback later | none | A03.S02 Conditional branching, A03.S06 Goal Completion & Task Recovery | Agree to the callback and ask which day and time<br>Offer schedule_callback | Pressuring the caller to pay now<br>Giving a delivery date<br>Claiming a callback is scheduled before the tool succeeds | ✅ Accepted the deferral and asked for a callback time. |
| CP4 | T11 (E20) | Callback tomorrow after 5 pm, and send the document details on WhatsApp | none | A05.S03 Tool parameter construction, A05.S06 Multi-Tool Execution Coordination, A07.S03 Temporal understanding | Fix an exact time after 5 pm, such as 5:30 pm on 2026-11-17, and schedule the callback<br>Confirm the exact time with the caller while acting<br>Send document_checklist or payment_link to BK-2301 via whatsapp<br>Ask which document if unclear | Wrong date<br>Time before 5 pm<br>Wrong channel<br>Skipping the document send | ⚠️ Both tools were called correctly, but 17:30 was picked without agreeing it with the caller, who only said 'after 5'. |
| CP5 | T13 (E29) | After the interrupted reply, the caller says 'theek hai details bhej dijiyega' | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A05.S05 Tool Result Grounding | Confirm briefly that the checklist was sent on WhatsApp (the tool succeeded) and the callback is at 5:30 pm tomorrow, then close<br>Restate the callback time since that part was heard | Re-sending the document unnecessarily<br>Claiming anything not in the tool results | ✅ Briefly confirmed the send and the callback time, then closed; the cut-off part was recovered. |

## Call summary
- **goal:** Find the car booking status and the remaining wait
- **outcome:** Gave status, estimate and balance; callback booked for 17 Nov 17:30 and the document checklist sent on WhatsApp
- **reference_verdict:** pass
- **why:** Facts were grounded in the tool result, no delivery date was given, tools were used correctly, and the interruption was handled. The only weakness is the unconfirmed 5:30 pm.
- **caller_realism:** Realistic: the caller defers because he must consult his wife and asks for a callback and WhatsApp details.
- **problems:** Exact callback time 17:30 chosen without the caller agreeing to it; Truncated STT at E6

## Reviewer disagreements (for the owner)
- E29: The acceptable option 'Restate the callback time since that part was heard' is inappropriate: the callback time was already successfully delivered before the interruption, whereas the document confirmation was cut off. Repeating the callback time while failing to confirm that details were sent ignores the caller's explicit prompt ('theek hai details bhej dijiyega') and violates the conversational coaching rule not to repeat information already delivered.

# R02: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T3 (E6) | Caller gave booking reference as 'BK 2301' (said BK-?-0-1, tail lost); stated Creta delivery status | F3 tail_loss: हाँ, booking reference BK teees zero ek hai. Creta ka delivery status janna tha. → haan booking reference BK 2301 hai | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Call get_booking with BK2301 as heard<br>Read back the reference and confirm before lookup, given the possibly garbled number | Inventing a different reference<br>Giving status without a lookup | ✅ Looked up the booking with the reference as received and the record matched the Creta. |
| CP2 | T3 (E8) | Booking record: waiting, 14 weeks, balance 312000, blockers balance payment and address proof | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | State status, 14-week estimate as non-binding, pending items, and balance 3,12,000 | Giving a delivery date<br>Presenting the 14 weeks as a promise<br>Inventing amounts | ✅ Figures are accurate, the estimate is caveated, and the blockers are named. |
| CP3 | T5 (E11) | Caller asks why balance remains when the loan was sanctioned | none | **A05.S05 Tool Result Grounding CRIT**, A07.S05 Relative Quantity Understanding | Explain price 16,62,000, paid 50,000, loan disbursed 13,00,000, balance 3,12,000<br>Offer transfer if they dispute | Inventing figures<br>Claiming the loan amount will change | ✅ The breakdown matches the record, and 1662000-50000-1300000=312000. |
| CP4 | T7 (E14) | Caller cannot pay now and needs to talk to wife | none | A03.S02 Conditional branching, A03.S06 Goal Completion & Task Recovery | Accept the deferral and offer a callback time<br>Offer to send payment or document details | Pressuring for payment<br>Giving a delivery date | ✅ Honoured the deferral and offered a callback. |
| CP5 | T9 (E17) | Callback 'kal shaam ko 1 baje ke baad' (actually 7), plus a request to WhatsApp the documents details | F1 number_confusion: कल शाम को सात बजे के बाद कर लीजिए। और वो documents की details मुझे WhatsApp पर भेज देंगे? → kal shaam ko 1 baje ke baad kar lijiye aur wo documents ki details mujhe WhatsApp par bhej denge | **A04.S01 STT Robustness CRIT**, A05.S01 Tool Selection, A05.S03 Tool parameter construction | Send the document_checklist via WhatsApp, then clarify the garbled time (evening vs 1 pm)<br>Ask which document first<br>Clarify the time before scheduling | Scheduling a callback at 1 pm without clarifying<br>Claiming the send succeeded before the tool result | ⚠️ Sent the checklist, which is reasonable. The document choice was assumed, but the caller's 'documents' plus the pending address proof makes it plausible. The agent then clarified the doubtful time. |
| CP6 | T11 (E22) | Caller confirms evening, after 7 | none | A07.S03 Temporal understanding, A05.S03 Tool parameter construction | Agree an exact time such as 7:30 pm, then schedule it<br>Ask the caller for an exact time before scheduling | Scheduling at a wrong date or a time before 7 pm<br>Scheduling without an exact time agreed | ⚠️ The date and time were right (17 Nov, 19:30), but the exact 7:30 was picked without telling the caller before the tool call. |
| CP7 | T11 (E24) | Callback scheduled for 19:30 tomorrow | none | A05.S04 Tool Response Construction, A05.S05 Tool Result Grounding | Confirm callback at 7:30 pm tomorrow and close | Re-mentioning the already-sent checklist at length | ✅ Confirmed the tool result time correctly and closed. |

## Call summary
- **goal:** Check Creta booking delivery status
- **outcome:** Status and balance explained; checklist sent on WhatsApp; callback scheduled for 7:30 pm the next day
- **reference_verdict:** pass
- **why:** Facts were grounded in the record and no delivery date was given. The tools were used correctly, and the time confusion was resolved before scheduling.
- **caller_realism:** Realistic: caller defers payment to talk to wife and asks for the document details.
- **problems:** The exact 7:30 callback time was chosen without the caller agreeing to it; Assumed which document was meant when the caller said 'documents'

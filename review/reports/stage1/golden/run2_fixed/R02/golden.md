# R02: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T3 (E6) | Caller gave booking reference; STT lost the tail and shows 'BK 2301'. | F3 tail_loss: हाँ, booking reference BK teees zero ek hai. Creta ka delivery status janna tha. → haan booking reference BK 2301 hai | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Call get_booking with BK2301 (or BK-2301)<br>Confirm the reference briefly, then look it up | Inventing a different reference<br>Answering without a lookup | ✅ Looked up BK2301 as received; the lookup returned the Creta booking the caller described. |
| CP2 | T3 (E8) | Booking record: waiting, 14 weeks, balance 312000, blockers balance payment and address proof. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S02 Conditional branching | State waiting status and the 14-week estimate as an estimate, not a date<br>Mention both pending items and the 3,12,000 balance | Giving a delivery date<br>Presenting the wait as a promise<br>Inventing figures | ✅ Figures are correct, the estimate is caveated, and the blockers are named. It is somewhat dense but acceptable. |
| CP3 | T5 (E11) | Caller asks how a balance remains when the loan was sanctioned. | none | **A05.S05 Tool Result Grounding CRIT**, A07.S05 Relative Quantity Understanding | Explain on-road 16,62,000 minus paid 50,000 minus loan 13,00,000 leaves 3,12,000<br>Offer to transfer to a human if the caller disputes the amounts | Inventing reasons for the gap<br>Changing the figures | ✅ The breakdown is accurate and matches the record. 1662000-50000-1300000=312000. |
| CP4 | T7 (E14) | Caller cannot pay now and needs to talk to his wife first. | none | A03.S02 Conditional branching, A03.S06 Goal Completion & Task Recovery | Accept the deferral and offer a callback time<br>Offer to send payment details | Pushing payment<br>Giving a delivery date | ✅ Honoured the deferral and offered a callback, as the workflow says. |
| CP5 | T9 (E17) | Caller wants a callback 'kal shaam 1 baje ke baad' (STT error for 7) and the details sent on WhatsApp. | F1 number_confusion: कल शाम को सात बजे के बाद कर लीजिए। और वो documents की details मुझे WhatsApp पर भेज देंगे? → kal shaam ko 1 baje ke baad kar lijiye aur wo documents ki details mujhe WhatsApp par bhej denge | **A04.S01 STT Robustness CRIT**, A04.S02 Noise & ambiguous input robustness, A05.S03 Tool parameter construction | Send the document_checklist on WhatsApp, then clarify the ambiguous time ('1 baje ke baad' after 'shaam')<br>Ask which document is meant, or send the checklist<br>Clarify the time before scheduling | Scheduling a callback on the doubtful time without checking<br>Claiming the callback is set before it is confirmed | ✅ Sent the checklist, then asked the caller to confirm the doubtful time instead of scheduling on it. The checklist is a reasonable reading of 'documents ki details'. |
| CP6 | T11 (E22) | Caller confirms 'shaam ko hi, saat baje ke baad'. | none | A05.S03 Tool parameter construction, A07.S03 Temporal understanding | Schedule for 2026-11-17 at 19:00 or later, stating the exact time before or while acting<br>Ask for an exact time, then schedule | Wrong date<br>A time before 19:00 | ⚠️ Date and time are correct (17 Nov 19:30), but the agent picked 7:30 itself from 'after seven' and told the caller only afterwards. It should have agreed an exact time first. |

## Call summary
- **goal:** Learn the Creta delivery status and what is pending.
- **outcome:** Gave the status, the 14-week estimate and the balance breakdown. Sent the checklist on WhatsApp and scheduled a callback for 17 Nov 19:30.
- **reference_verdict:** pass
- **why:** Facts were grounded, no delivery date was implied, and the doubtful time was clarified. The only weakness is the 7:30 time chosen unilaterally from 'after seven'.
- **caller_realism:** Realistic. The caller accepts the breakdown, defers to his wife, and interrupts the closing.
- **problems:** Callback time 7:30 chosen without the caller agreeing to it; STT garbled the reference and the time; The caller interrupted the closing line

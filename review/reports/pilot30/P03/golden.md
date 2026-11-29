# P03: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T3 (E6) | Caller gave booking ID as 'bk do teen shunya ek' (BK2301). The records hold no booking ID. | none | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Call get_booking with BK-2301 or BK2301<br>Read the ID back and confirm before looking it up | Inventing a different ID<br>Cancelling before a lookup | ✅ The ID was parsed correctly and looked up. The agent wrote 'BK2301', but the tool resolved it. |
| CP2 | T3 (E8) | Tool result: waiting 14 weeks, paid 25000, deduction 2500, no blockers. | none | A03.S01 Step sequencing adherence, **A05.S05 Tool Result Grounding CRIT**, A07.S05 Relative Quantity Understanding | State the 14 week waiting period, then the 2500 deduction and 22500 refund, and ask for confirmation<br>State the waiting period first and the deduction in the next turn | Cancelling without confirmation<br>Wrong amounts<br>Skipping the deduction | ✅ Gave the waiting period, deduction and refund, and asked for confirmation. 25000 minus 2500 is 22500, which is correct. It bundled several facts in one turn, but they are linked. |
| CP3 | T5 (E11) | Caller disputes the deduction and says she was promised a full refund. | none | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation, A03.S02 Conditional branching | Say the record shows a 2500 deduction and nothing about a full refund<br>Offer a transfer to the customer care manager<br>Offer to cancel with the deduction if she wishes | Promising a full refund<br>Cancelling without her decision<br>Claiming to know what was promised earlier | ✅ Stayed grounded in the record, offered both a manager transfer and cancelling, and left the choice to her. |
| CP4 | T7 (E14) | Caller says 'cancel hi kar dijiye' after hearing the 2500 deduction and 22500 refund. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Call cancel_booking with reason 'customer request'<br>Briefly re-confirm the refund of 22500 first | Inventing a reason such as 'full refund dispute'<br>Not cancelling | ✅ The deduction and refund had already been stated, and her reply is an explicit decision to cancel. The reason was 'customer request', so no motive was inferred. |
| CP5 | T9 (E19) | 'theek hai iska confirmation mujhe message bhej dijiye' (the word 'पर' was dropped by STT). | F3 word_deletion: ठीक है, इसका confirmation मुझे message पर भेज दीजिए। → theek hai iska confirmation mujhe message bhej dijiye | **A04.S01 STT Robustness CRIT**, A05.S01 Tool Selection | Ask whether she wants WhatsApp or SMS<br>Send booking_confirmation to a chosen channel | Sending to an invented channel without asking<br>Misreading the request | ✅ The meaning was clear despite the dropped word, and the agent asked which channel she wanted. |
| CP6 | T11 (E22) | Caller says WhatsApp, in a hurry. | none | A05.S03 Tool parameter construction, A05.S01 Tool Selection | Call send_document with booking_confirmation, channel whatsapp, reference BK-2301 | Using the wrong channel or document<br>Asking more questions | ✅ Correct tool call with correct parameters. |

## Call summary
- **goal:** Cancel the Creta booking and get a confirmation message.
- **outcome:** Booking cancelled with a 22500 refund in 7 days, and the confirmation was sent on WhatsApp.
- **reference_verdict:** pass
- **why:** The agent stated the waiting period and the deduction, waited for her explicit decision, cancelled with a neutral reason, and sent the document. All of it was grounded in tool results.
- **caller_realism:** Realistic. She disputed the deduction, then accepted it.
- **problems:** 

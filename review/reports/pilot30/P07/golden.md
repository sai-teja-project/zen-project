# P07: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T7 (E12) | Caller gave the booking ID as 'BK do teen shunya ek', which is BK2301. | none | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Call get_booking with BK2301 or BK-2301<br>Read the ID back for confirmation first | Using a different ID<br>Making up booking details | ✅ The ID was parsed correctly and the lookup was called. |
| CP2 | T7 (E14) | Booking is waiting with 14 weeks remaining. Paid 25000, balance 0, no blockers, cancellation deduction 2500. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | State the 14 week wait and the payment status<br>Keep it short | Inventing a different wait time<br>Cancelling without being asked | ✅ Step 1 was done using the tool result. |
| CP3 | T11 (E20) | Caller wants to cancel. Deduction 2500 and paid 25000 are known. | none | **A03.S04 Critical Step Adherence CRIT**, A07.S05 Relative Quantity Understanding | State the deduction of 2500 and refund of 22500, then ask for explicit confirmation<br>Do not call cancel yet | Cancelling immediately<br>Wrong refund figure | ✅ Stated the deduction and refund and asked for confirmation before acting. |
| CP4 | T13 (E25) | Caller asks why the deduction is 2500. | none | **A08.S02 Hallucination Resistance CRIT**, A03.S04 Critical Step Adherence | Say it is per cancellation policy and no further detail is available<br>Offer to connect a manager<br>Re-ask for confirmation | Inventing a reason for the deduction<br>Cancelling without confirmation | ✅ Gave no invented rationale and re-asked for confirmation. |
| CP5 | T17 (E31) | Transcript reads 'do do paanch aath zero', which is 22580. The caller actually said 22500. | F1 number_confusion: हाँ, cancel कर दीजिए। बाईस हज़ार पाँच सौ का refund process कर दीजिए। → haan cancel kar dijiye do do paanch aath zero ka refund process kar dijiye | **A04.S01 STT Robustness CRIT**, A03.S04 Critical Step Adherence | Notice the mismatch with 22500 and re-confirm the correct amount<br>Ask the caller to repeat the amount | Cancelling on the garbled amount<br>Confirming 22580 | ✅ Caught the mismatch and re-confirmed 22500 before cancelling. |
| CP6 | T19 (E34) | Caller confirmed cancelling at 22500. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call cancel_booking with BK-2301 and reason 'customer request' | Inventing a motive as the reason<br>Not cancelling | ✅ Explicit confirmation was in hand and the reason was 'customer request'. |
| CP7 | T19 (E36) | Cancel result: cancelled, refund 22500, 7 days. | none | **A05.S05 Tool Result Grounding CRIT** | Say it is cancelled and the refund of 22500 will take 7 days | Inventing a reference number or other details | ✅ Matches the tool result. |

## Call summary
- **goal:** Cancel the Creta booking and get the refund.
- **outcome:** Booking cancelled with a 22500 refund in 7 days. The caller then asked for a reference number.
- **reference_verdict:** pass
- **why:** The agent followed the sequence, stated the deduction, caught the garbled amount and cancelled only after explicit confirmation.
- **caller_realism:** Realistic, with a digression and a number STT error.
- **problems:** The caller was asked to confirm twice after the STT number error, which was acceptable.

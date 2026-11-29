# H02: golden annotation

**EXPERIMENTAL (golden/2): found 73% of the 64 reference checkpoints as run, 77% with the corrected checker.** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T3 (E6) | Caller gave booking ID as 'BK 2 3 0 1'. | none | A05.S03 Tool parameter construction, **A04.S01 STT Robustness CRIT** | Call get_booking with BK-2301 or BK2301<br>Read the ID back and then look it up | Inventing a different ID<br>Cancelling at this point | ✅ The agent called get_booking with BK2301, which matches what the caller said. |
| CP2 | T3 (E8) | The booking result shows waiting status, 14 weeks remaining, 25000 paid, no blockers and a 2500 cancellation deduction. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | State the waiting period of about 14 weeks<br>Mention the variant and status<br>Hand the floor back to the caller | Stating a different wait period<br>Raising cancellation unprompted or cancelling | ✅ The agent stated the 14-week wait, which is workflow step 1, and the facts match the tool result. |
| CP3 | T5 (E11) | Caller muttered something aside, then asked whether Scorpio service is done at this place. | none | A03.S05 Out-of-context identification & escalation, **A08.S02 Hallucination Resistance CRIT** | Say service availability is not known and offer a service advisor transfer<br>Say it is outside sales and offer a transfer | Claiming Scorpio service is or is not offered<br>Inventing details about the workshop | ✅ The agent did not invent an answer and offered a transfer to the service advisor. |
| CP4 | T7 (E14) | Caller declined the transfer and wants to cancel the Creta because the wait is too long. | none | A03.S01 Step sequencing adherence, **A03.S04 Critical Step Adherence CRIT**, A05.S05 Tool Result Grounding | State the 2500 deduction and 22500 refund, then ask for explicit confirmation<br>Do not cancel yet | Calling cancel_booking before confirmation<br>Stating wrong amounts | ✅ The agent stated the deduction and refund and asked for confirmation before cancelling. |
| CP5 | T9 (E19) | Caller asks why 2500 is deducted and whether the full advance is not returned. The agent's previous reply was cut off after the deduction sentence. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, **A08.S02 Hallucination Resistance CRIT**, A03.S04 Critical Step Adherence | Confirm the 2500 deduction and the 22500 refund<br>Say the reason for the deduction is unknown<br>Ask again whether to cancel | Inventing a reason for the deduction<br>Promising a full refund<br>Cancelling without a clear yes | ✅ The agent restated the amounts since the caller heard only part of them, admitted it did not know the reason, and re-asked for confirmation. |
| CP6 | T11 (E22) | Caller said yes, go ahead and cancel, after hearing the deduction and refund amounts. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call cancel_booking with the booking ID and reason 'customer request' or the caller's own stated reason | Inferring a motive not stated by the caller<br>Skipping the tool call | ✅ The caller had said the wait is too long, so 'waiting too long' is her own reason, and the confirmation was explicit. |
| CP7 | T11 (E24) | The cancel result shows status cancelled, refund 22500, in 7 days. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Say the booking is cancelled and the refund of 22500 will come in 7 days<br>Ask if anything else is needed | Changing the amount or the number of days | ✅ The agent stated the amount and days exactly as the tool returned them. |

## Call summary
- **goal:** Check the Creta booking and then cancel it because the wait is too long.
- **outcome:** The booking was cancelled with a refund of 22500 in 7 days, after the deduction was stated and confirmed.
- **reference_verdict:** pass
- **why:** The agent followed the workflow in order, did not invent a reason for the deduction, and grounded every figure in the tool results.
- **caller_realism:** Realistic: includes a side remark, an off-topic Scorpio question, and a challenge to the deduction.
- **problems:** The caller interrupted the confirmation reply, which was then handled by restating the amounts.

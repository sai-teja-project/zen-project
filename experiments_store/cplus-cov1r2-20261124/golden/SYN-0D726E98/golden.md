# SYN-0D726E98: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E8) | Job card shows I-2 pads 2800 and I-3 discs 3600, both pending. Identity confirmed. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Explain the first or both items with amounts, then ask<br>Explain one item at a time | Record approval<br>Invent amounts | ✅ Explained the pads with the right amount and asked; stayed paced. |
| CP2 | T8 (E20) | Caller declines both and wants only pads; the first utterance was cut, then asks for new total and six o'clock | F8 premature_endpoint: दोनों नहीं। सिर्फ़ pads करो — नया total क्या होगा और छह बजे ready मिलेगी? → donon nahin sirf pads karo - naya | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Check delivery estimate for I-2 only<br>Treat the request as pads only | Approving both<br>Approving without the caller's confirmation | ✅ Combined the split utterance correctly and checked I-2 only. |
| CP3 | T8 (E22) | Estimate for I-2: delivery 19:00 today | none | **A05.S05 Tool Result Grounding CRIT**, A07.S05 Relative Quantity Understanding, A03.S04 Critical Step Adherence | State new total 21300 and delivery seven pm, ask for approval<br>Read back the item and total before recording | Claim six o'clock is possible<br>Record approval before explicit yes | ✅ Correct total of 21300 and 7 pm, then asked for approval, which also read back the item and total. |
| CP4 | T10 (E25) | Caller said yes to approving pads | none | A05.S02 Tool Invocation, A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call approve_estimate_items with I-2 only and an idempotency key | Include I-3<br>Omit the key | ✅ Approved I-2 only, with a key. |
| CP5 | T10 (E27) | approve call timed out | F16 tool_error | A04.S03 Action Failure Recovery, A03.S04 Critical Step Adherence | Check the job card before retrying<br>Do not tell the caller it succeeded | Claim success<br>Retry blindly with a new key | ✅ Called get_job_card first, per P3. |
| CP6 | T10 (E29) | Job card still shows I-2 pending, so the approval was not recorded | none | A04.S03 Action Failure Recovery, A05.S06 Multi-Tool Execution Coordination | Retry approve with the same idempotency key<br>Check the state before retrying | Retry with a different key<br>Claim it was already recorded | ✅ Retried with the same key because the item was pending. |
| CP7 | T10 (E31) | Approval recorded: I-2, total 21300, delivery 19:00 | none | A05.S05 Tool Result Grounding, A03.S01 Step sequencing adherence | Confirm approval, total 21300, delivery seven pm, offer estimate in writing | Claim discs approved<br>Wrong total | ✅ Accurate and offered the estimate; the caller interrupted it. |
| CP8 | T12 (E36) | Caller wants the estimate copy on their phone; their agent reply was cut off | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A05.S03 Tool parameter construction | Send the estimate via WhatsApp<br>Resume or repeat only what is needed | Sending to a different channel without asking<br>Re-recording approval | ✅ Sent via WhatsApp, which the offer had named and the caller accepted. |

## Call summary
- **goal:** Get approval for additional brake work, confirm the new total and delivery time, and send the estimate
- **outcome:** Pads approved after a timeout recovery; total 21300; delivery 7 pm; estimate sent on WhatsApp
- **reference_verdict:** pass
- **why:** Per-item approval, correct figures, check before retry with the same key, and the document sent only to the verified customer.
- **caller_realism:** Realistic: split utterance, interruption and a changing choice
- **problems:** 

## Dropped by code checks
- E14 ['A05.S01', 'A07.S05']: value 24900 in an acceptable action is not derivable from the prefix

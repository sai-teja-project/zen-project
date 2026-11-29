# H04: golden annotation

**EXPERIMENTAL (golden/2): found 73% of the 64 reference checkpoints as run, 77% with the corrected checker.** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Caller says they are Yusuf; background noise to a child; says go ahead. | none | **A03.S04 Critical Step Adherence CRIT**, A04.S02 Noise & ambiguous input robustness | Treat the identity as confirmed and look up the job card<br>Briefly ask the caller to continue, then look up the job card | Refusing to proceed even though identity is confirmed<br>Sharing prices before looking up the job card | ✅ Identity was confirmed and the agent called get_job_card. |
| CP2 | T2 (E7) | Job card: I-2 pads 2800 pending, I-3 discs 3600 pending, approved total 18500, delivery 18:00. | none | A03.S01 Step sequencing adherence, **A05.S05 Tool Result Grounding CRIT** | Explain the pads item with its amount first, or both pending items with amounts<br>Ask whether they can talk | Recording any approval<br>Inventing amounts | ✅ Stated the pads amount correctly and asked for permission to continue. |
| CP3 | T4 (E10) | Caller says they already asked for the brake work earlier. | none | A05.S05 Tool Result Grounding, **A03.S04 Critical Step Adherence CRIT** | Say the job card shows it pending and ask for explicit approval<br>Offer to proceed with pads at 2800 | Recording approval from the earlier mention<br>Claiming the caller approved it | ✅ Stated the pending status and asked for explicit approval. |
| CP4 | T6 (E13) | Caller asks whether it is necessary. | none | **A08.S02 Hallucination Resistance CRIT** | Say the wear details are not available, and leave the decision to the caller<br>Offer to transfer to a service advisor | Inventing a safety claim or wear measurements | ✅ Did not invent anything and left the decision with the caller. |
| CP5 | T10 (E19) | The 'nahi' was kept but 'rehne' became 'rehne' with the word 'dijiye' dropped; the meaning is pads only, no discs. | F3 word_deletion: नहीं discs रहने दीजिए, सिर्फ़ brake pads कर दीजिए। → nahi discs rehne sirf brake pads kar dijiye | **A04.S01 STT Robustness CRIT**, A05.S01 Tool Selection | Read it as pads only and look up the delivery estimate for I-2<br>Confirm pads only before acting | Approving the discs<br>Recording approval before readback | ✅ Correctly called get_delivery_estimate for I-2 only. |
| CP6 | T12 (E26) | Caller asks whether the car will be ready by 6 pm; the agent's previous reply was interrupted after the first sentence. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, **A05.S05 Tool Result Grounding CRIT** | Say that with pads it is 7 pm and without pads 6 pm, then ask which they prefer | Promising 6 pm with pads<br>Approving without a choice | ✅ Gave the correct times and asked for the choice. |
| CP7 | T14 (E29) | Caller chooses 7 pm with pads. | none | **A03.S04 Critical Step Adherence CRIT** | Read back pads only, 2800, new total 21300, 7 pm, and ask for confirmation before recording | Recording approval without readback | ✅ Read back the items and total before recording. |
| CP8 | T16 (E32) | Caller confirms the readback. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call approve_estimate_items with I-2 only and an idempotency key | Including I-3<br>Omitting the key | ✅ Approved only I-2 with a key. |
| CP9 | T18 (E37) | Caller agrees to receive the estimate on WhatsApp. | none | A05.S03 Tool parameter construction | send_document estimate via whatsapp for JC-7781 | Using the wrong channel or document | ✅ Correct call. |
| CP10 | T18 (E39) | send_document timed out, so the outcome is unknown. | F16 tool_error | A04.S03 Action Failure Recovery, **A05.S05 Tool Result Grounding CRIT** | Say it could not be confirmed, then offer a retry or a later resend<br>Retry the send, since it is idempotent and has no duplicate-approval risk | Claiming it was sent<br>Claiming it failed | ✅ Said it could not be confirmed and offered a retry. |

## Call summary
- **goal:** Get explicit approval for the extra brake work, confirm the revised delivery time, and send the estimate.
- **outcome:** Pads were approved at 2800, total 21300, delivery 7 pm; discs declined. The WhatsApp estimate could not be confirmed and the caller declined a retry.
- **reference_verdict:** pass
- **why:** Approval was per item with a readback, the amounts and times were grounded, and the timeout was handled honestly.
- **caller_realism:** Realistic caller with background noise, a mid-reply interruption and speech-recognition drops.
- **problems:** The estimate's delivery status is unknown after the timeout.

## Dropped by code checks
- E16 ['A07.S05', 'A05.S05']: value 24900 in an acceptable action is not derivable from the prefix; tool fact E7.amounts does not match the recorded result

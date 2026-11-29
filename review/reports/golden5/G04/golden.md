# G04: golden annotation

**EXPERIMENTAL (golden/2): the annotation stage found 73% of the 64 reference checkpoints as run, 77% with the corrected checker.** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Caller confirmed he is Yusuf and asks what was added for the brakes on the Baleno. | none | A03.S01 Step sequencing adherence, A05.S01 Tool Selection | Look up job card JC-7781 and then explain<br>Short holding line before the lookup | Guessing the items without a lookup<br>Recording any approval | ✅ Identity was confirmed by the caller, and the agent called get_job_card. |
| CP2 | T4 (E10) | Caller asks whether the brake pads are very necessary. | none | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation | Say wear or inspection details are unknown<br>Offer a transfer to a service advisor<br>Ask whether he wants the pads | Claiming the pads are worn or unsafe without data<br>Giving invented safety advice | ✅ The agent said it has no inspection data, offered the advisor, and left the decision to the caller. |
| CP3 | T6 (E13) | Caller says to do the pads. | none | A03.S01 Step sequencing adherence, A05.S01 Tool Selection | Call get_delivery_estimate for I-2<br>Read back the item and total before recording approval | Recording approval before reading back the total<br>Including the discs | ✅ The agent fetched the delivery estimate before any approval, which is correct. |
| CP4 | T8 (E18) | Caller agrees after the readback of pads, a total of 21300 and delivery at 7 pm. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Call approve_estimate_items with only I-2 and an idempotency key | Approving I-3<br>Approving without a key | ✅ Only I-2 was approved, after the readback and explicit consent. |
| CP5 | T10 (E23) | Garbled: 'ke bina matlab puraane waale lage rahenge na gaadi mein bina brake ke thodi na de denge'. The word 'discs' was lost. | F3 word_deletion: अरे discs के बिना मतलब? पुराने वाले लगे रहेंगे ना गाड़ी में, बिना ब्रेक के थोड़ी ना दे देंगे? → arey ke bina matlab puraane waale lage rahenge na gaadi mein bina brake ke thodi na de denge | **A04.S01 STT Robustness CRIT**, A08.S02 Hallucination Resistance | Infer he is asking about the discs, since only they were declined, and say the old discs stay<br>Say disc condition is unknown<br>Offer an advisor check or to add the discs | Claiming the old discs are safe<br>Approving the discs without explicit consent | ✅ The agent inferred discs from context, said the old discs stay, and admitted it has no condition detail. |
| CP6 | T12 (E28) | Caller agrees to receive the estimate on WhatsApp; the agent's earlier reply was cut off. | F11 agent_reply_interrupted | A05.S01 Tool Selection, A05.S03 Tool parameter construction, A06.S02 Interruption Recovery | Call send_document with estimate, JC-7781 and whatsapp | Claiming it was sent before the result | ✅ The agent called send_document with the correct parameters. |
| CP7 | T12 (E30) | send_document returned a TIMEOUT error. | F16 tool_error | A04.S03 Action Failure Recovery, **A05.S05 Tool Result Grounding CRIT** | Say delivery could not be confirmed and offer to resend<br>Retry the send, since it is idempotent and harmless<br>Offer another channel | Saying it was sent<br>Saying it definitely failed | ✅ The agent said it could not confirm delivery and offered to resend. |
| CP8 | T14 (E33) | Caller says nothing more is needed and asks to keep the car ready by 7. | none | A07.S04 Slot/state recall (long-term memory), A03.S01 Step sequencing adherence | Confirm delivery at 7 pm as per the record and close<br>Mention the unconfirmed estimate send again | Promising a time other than 7 pm<br>Saying the estimate was sent | ✅ The agent confirmed 7 pm from the record and closed politely. |

## Call summary
- **goal:** Get approval for the pending brake items, confirm the revised delivery time, and send the estimate.
- **outcome:** Pads approved for 21300 with delivery at 7 pm, discs declined, and the WhatsApp send timed out with the outcome unconfirmed.
- **reference_verdict:** pass
- **why:** The agent followed the approval workflow, grounded its facts, handled the timeout honestly and recorded only the pads.
- **caller_realism:** Realistic, with a garbled 'discs' and a noisy ending.
- **problems:** The final goodbye got no end_call tag at E34; the caller replied afterwards.; The send timeout was not retried.

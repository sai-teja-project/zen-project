# P22: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | The caller confirmed she is Usha Pandey (haan). The identity check is done. | none | A03.S01 Step sequencing adherence, A05.S01 Tool Selection | Call get_job_card for JC-7781 now<br>Briefly say why you are calling and ask if she has time, then look up the job card | Quoting amounts before the lookup<br>Recording any approval<br>Inventing items | ✅ The agent fetched the job card right after the identity confirmation. |
| CP2 | T2 (E6) | The job card shows I-2 pads for 2800 pending and I-3 discs for 3600 pending. The approved total is 18500 and delivery is promised for 18:00. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Say two extra items need approval and ask if she has time<br>Start explaining the first item with its amount | Recording approval<br>Inventing amounts<br>Quoting a revised total before the caller has decided | ✅ The agent introduced the two items and asked for a moment of her time without inventing facts. |
| CP3 | T8 (E16) | The caller approved the pads and declined the discs. The transcript says 'nahi discs mat badliye' and then 'sirf pads hi rahne dijiye'. The pads cost 2800, the original total is 18500, and the new total would be 21300. | F8 premature_endpoint: नहीं discs मत बदलिए, सिर्फ pads ही रहने दीजिए। → nahi discs mat badliye | A04.S01 STT Robustness, **A03.S04 Critical Step Adherence CRIT**, A07.S05 Relative Quantity Understanding | Note that the discs are declined<br>Read back the pads at 2800 and the new total of 21300 rupees, then ask to record<br>Wait to record until she confirms the readback | Recording approval before the readback<br>Including the discs<br>Wrong total | ✅ The agent read back the pads and the correct total of 21300, then asked for confirmation before recording. |
| CP4 | T10 (E19) | The caller confirmed the readback and asked to record the approval. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call approve_estimate_items with only I-2 and an idempotency key | Including I-3<br>Skipping the call<br>Claiming success before the tool result | ✅ The agent approved only I-2 with a proper idempotency key. |
| CP5 | T10 (E23) | The approval succeeded with an approved total of 21300 and delivery at 19:00. The delivery estimate also says 19:00. | none | **A05.S05 Tool Result Grounding CRIT**, A07.S04 Slot/state recall (long-term memory) | Confirm that the pads approval is recorded, the total is 21300, and delivery is now 7 pm instead of 6 pm<br>Offer the estimate on WhatsApp | Stating a different delivery time<br>Claiming discs were approved | ✅ The agent stated the correct total and delivery time and offered the written estimate. |

## Call summary
- **goal:** Get approval for additional brake work, confirm the revised delivery time, and offer the estimate in writing.
- **outcome:** The pads were approved and recorded, the discs were declined, delivery moved to 7 pm, and the estimate was sent on WhatsApp.
- **reference_verdict:** pass
- **why:** The agent followed the workflow and policies, approving only the pads after a readback and using the tool results correctly.
- **caller_realism:** Realistic. The caller was in a hurry, approved one item, and declined the other.
- **problems:** 

## Reviewer disagreements (for the owner)
- E23: Listing 'Offer the estimate on WhatsApp' as an independent acceptable action is incorrect: Workflow step 3 explicitly requires confirming the revised delivery time (7:00 PM / 19:00). Offering the estimate on WhatsApp without communicating the updated delivery time fails this mandatory workflow step.

# P23: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Job card result: I-2 pads 2800 pending, I-3 discs 3600 pending, approved total 18500, delivery 18:00. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Explain the additional items, preferably one at a time, with the amount and the revised total<br>Briefly ask for the caller's time before explaining | Record approval before the caller consents<br>State amounts that differ from the job card | ✅ The agent named both items and asked for time first; this is acceptable. |
| CP2 | T8 (E15) | The caller asks how much the discs will cost. | none | A05.S05 Tool Result Grounding, A07.S05 Relative Quantity Understanding | State that discs cost Rs 3,600<br>Give the total with pads and discs as 24,900 (18,500+2,800+3,600) | Wrong amount<br>Treating the discs as approved | ✅ The amount is correct and the combined total of 24,900 is correct. |
| CP3 | T12 (E21) | The caller asks whether the car will be ready by 6pm today if both items or only pads are done. | none | A05.S01 Tool Selection, A05.S05 Tool Result Grounding | Call get_delivery_estimate for both items and for pads only<br>Do not promise a time before the lookup | Guessing a delivery time without the tool<br>Recording approval | ✅ The agent used the read-only estimate tool for both scenarios. |
| CP4 | T12 (E25) | Estimates: both items -> 17 Nov 11:30; pads only -> today 19:00. | none | A05.S05 Tool Result Grounding, A07.S03 Temporal understanding | Say pads only gives 7pm today, which misses 6pm<br>Say both items gives 11:30am tomorrow<br>Ask which items she wants | Promising 6pm<br>Wrong times | ✅ Both times are correct. The agent did not explicitly say that 6pm is not possible, but the times make that clear. |
| CP5 | T14 (E28) | The caller says 'pads', choosing pads only. | none | **A03.S04 Critical Step Adherence CRIT**, A07.S05 Relative Quantity Understanding | Read back pads only at Rs 2,800 and the new total of Rs 21,300, then ask for confirmation before recording<br>Mention that discs are declined | Recording approval without a read-back<br>Including discs | ✅ The agent read back the item and the total, then asked for confirmation. |
| CP6 | T16 (E31) | The caller says 'haan kar dijiye' after the read-back of pads and a total of 21,300. | none | A05.S03 Tool parameter construction, A05.S02 Tool Invocation, **A03.S04 Critical Step Adherence CRIT** | Call approve_estimate_items with I-2 only and an idempotency key | Including I-3<br>Approving without a key<br>Calling the tool twice | ✅ The call has the correct item and a key. |
| CP7 | T18 (E36) | The caller agrees to receive the revised estimate on WhatsApp. | none | A05.S03 Tool parameter construction, A05.S01 Tool Selection | Call send_document with estimate, whatsapp and reference JC-7781 | Sending the wrong document or channel | ✅ The call has the right parameters. |

## Call summary
- **goal:** Get approval for the extra brake work and confirm the revised delivery time.
- **outcome:** Pads were approved at Rs 21,300 total, delivery moved to 7pm today, discs were declined, and the estimate was sent by WhatsApp.
- **reference_verdict:** pass
- **why:** The agent followed the workflow, got explicit per-item approval after a read-back, used tools correctly, and gave correct times and amounts.
- **caller_realism:** Realistic; the caller asks natural questions and makes a clear choice.
- **problems:** 

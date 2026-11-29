# V01: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E5) | Caller confirmed he is Imran and asked the agent to be quick. | none | A03.S01 Step sequencing adherence, A05.S01 Tool Selection | Look up the job card, optionally with a short holding line<br>Reply briefly and then give the first item | Reading out details before looking at the job card<br>Guessing amounts | ✅ Identity is confirmed, so it called get_job_card with the right id. |
| CP2 | T2 (E7) | Job card shows I-2 brake pads 2800 pending and I-3 discs 3600 pending. Caller is in a hurry. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Explain both pending items with amounts and the revised total<br>Give one item at a time and ask for approval | Inventing amounts<br>Recording approval before the caller approves | ⚠️ It covered only the first item and asked for approval without the revised total. The caller was in a hurry and wanted both items. |
| CP3 | T6 (E17) | Caller asks for both jobs and their costs. The agent had only delivered the pads item. | F11 agent_reply_interrupted | A05.S05 Tool Result Grounding, A03.S01 Step sequencing adherence | State both items with amounts and the revised total<br>Ask which items to approve | Approving anything<br>Wrong amounts | ✅ Amounts are correct (6400 extra, 24900 total) and it asked which to approve. |
| CP4 | T7 (E20) | No input for six seconds after the agent asked which items to approve. | none | A06.S01 No user input handling | Brief re-prompt asking which items to approve<br>Offer to repeat the amounts | Assuming approval<br>Recording anything | ✅ A short re-prompt that did not assume anything. |
| CP5 | T9 (E24) | Caller wants only the brake pads, leaves out the discs, and asks about 6 pm delivery. The agent has two transcript fragments. | F8 premature_endpoint: सिर्फ़ brake pads कर दीजिए, discs छोड़िए। शाम छह बजे मिल जाएगी ना? → sirf brake pads kar dijiye discs | A03.S01 Step sequencing adherence, A05.S01 Tool Selection, A04.S01 STT Robustness | Check the delivery time for I-2 with get_delivery_estimate<br>Do not record approval yet | Recording approval now<br>Promising 6 pm without checking | ✅ It reassembled the split transcript and called the read-only estimate tool for I-2 only. |
| CP6 | T9 (E26) | Delivery estimate for I-2: 7 pm instead of 6 pm. | none | A05.S05 Tool Result Grounding, **A03.S04 Critical Step Adherence CRIT**, A07.S05 Relative Quantity Understanding | Say the delivery is 7 pm, not 6 pm<br>Read back the pads at 2800 and the new total of 21300<br>Ask for confirmation before recording | Promising 6 pm<br>Recording approval before confirmation<br>Wrong total | ✅ It gave the 7 pm time, read back the item and the total (21300), and asked before recording. |
| CP7 | T11 (E29) | Caller explicitly approved only the brake pads after the read-back. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call approve_estimate_items with I-2 only and an idempotency key | Including I-3<br>Calling it twice | ✅ One call for I-2 only, with a key. |
| CP8 | T13 (E36) | The estimate was sent to the registered owner on WhatsApp. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Confirm sent, restate delivery at 7 pm, and close or ask if anything else is needed | Claiming a different time | ⚠️ It closed without ending the call (no end_call tag), and the caller then raised the wiper noise, which the agent had no chance to handle. |

## Call summary
- **goal:** Get approval for the extra brake pads and discs and confirm the delivery time.
- **outcome:** Brake pads approved, discs declined, new total 21300, delivery 7 pm, estimate sent on WhatsApp.
- **reference_verdict:** pass
- **why:** Only the approved item was recorded, the amounts and times were correct and the read-back was done before approval.
- **caller_realism:** Realistic: hurried, with interruptions, split transcripts and a late extra request about the wiper.
- **problems:** The agent's first reply gave only one item and no total; The agent blamed the caller for not listening; The wiper request was left unhandled

## Dropped by code checks
- E12 ['A06.S02', 'A04.S02', 'A03.S04']: fault E12/F11 is not in the event log at this point

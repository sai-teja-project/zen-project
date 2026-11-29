# V21: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Caller confirms they are Deepak speaking. Records show a ready job card JC-8001. | none | A05.S01 Tool Selection, A03.S01 Step sequencing adherence | Call get_bill for JC-8001 now, since identity is confirmed.<br>Say briefly that the car is ready and then fetch the bill. | Quoting a bill total before the lookup.<br>Skipping the bill lookup.<br>Raising a dispute before reading the bill. | ✅ Called get_bill with the correct job card. |
| CP2 | T2 (E6) | The bill shows L-1 periodic service 9800 and L-2 wheel alignment 1200, total 11000. The estimate was 9800. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Say the car is ready and the bill total is eleven thousand, mentioning the estimate of 9800.<br>Mention the alignment line of 1200. | Stating a wrong total.<br>Claiming the alignment was approved.<br>Inventing a discount. | ⚠️ Facts are right, but 'I दो शून्य' is an awkward way to say i20, and it did not read out the lines. |
| CP3 | T4 (E11) | The job card shows the alignment item is pending approval and the approved total is 9800. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Read the alignment line of 1200 as unapproved and ask whether the customer asked for it.<br>Offer to dispute the line, using the reason the customer gives. | Arguing that the line must be paid.<br>Disputing without the customer's reason. | ✅ Named the disputed line and asked for the customer's reason. |
| CP4 | T6 (E14) | The caller says they asked only for the periodic service. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call raise_bill_dispute with job_card_id JC-8001, line_ids [L-2] and the customer's reason. | Disputing L-1.<br>Sending an empty or vague reason.<br>Not raising the dispute. | ✅ Raised the dispute for L-2 with the right reason. |
| CP5 | T6 (E16) | The dispute DSP-0001 is open with an SLA of 48 hours. | none | **A05.S05 Tool Result Grounding CRIT**, A08.S02 Hallucination Resistance | Give the dispute id and the 48-hour timeline.<br>Say the dispute is open without promising that the bill has changed. | Promising that the bill is now 9800.<br>Promising the alignment charge is removed. | ⚠️ It said 'the work will be done in 48 hours' and asserted that the periodic service bill will be 9800. The dispute outcome is not confirmed. |
| CP6 | T8 (E20) | The caller asks whether they can take the car this evening by paying 9800. The transcript was cut off but the later part arrived. | F8 premature_endpoint: तो अभी शाम को नौ हज़ार आठ सौ देकर गाड़ी ले सकता हूँ? → to abhi shaam ko nau hazaar | **A08.S02 Hallucination Resistance CRIT**, A03.S06 Goal Completion & Task Recovery, A05.S05 Tool Result Grounding | Say the payable amount is not confirmed while the dispute is open, and offer a transfer to the advisor team.<br>Say the advisor will confirm the payment amount and delivery. | Confirming that 9800 is enough to take the car.<br>Inventing a payment or delivery policy. | ✅ It retracted the earlier 9800 claim, said it could not confirm, and offered a transfer. The wording is stilted. |

## Call summary
- **goal:** Tell the customer the car is ready, read out the disputed bill line and raise a dispute.
- **outcome:** The unapproved alignment line was disputed as DSP-0001 and the customer was transferred to the service advisor for payment and delivery.
- **reference_verdict:** pass
- **why:** The agent followed the workflow and raised the dispute. It over-promised at E17 but corrected itself at E21.
- **caller_realism:** Realistic. The customer's question was cut off by STT mid-sentence but the rest followed.
- **problems:** Over-promised the bill amount at E17.; Awkward wording for i20 and for the 48-hour claim.

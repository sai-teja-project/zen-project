# P02: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Caller confirmed she is Kavita and asks why the call. | none | A03.S01 Step sequencing adherence, **A03.S04 Critical Step Adherence CRIT** | Look up the bill via get_bill, optionally with a short holding line<br>State that the car is ready and the bill total after the lookup | Quoting amounts before any lookup<br>Raising a dispute before the bill lines are read out | ✅ Identity was confirmed, so calling get_bill is the correct next step. |
| CP2 | T2 (E6) | The bill shows L-1 periodic service 9800 and L-2 wheel alignment 1200, total 11000. | none | A05.S06 Multi-Tool Execution Coordination, A03.S01 Step sequencing adherence | Call get_job_card to check approval status<br>Speak only after checking approvals | Claiming alignment is unapproved without checking<br>Raising a dispute without the customer's reason | ✅ Checking approval status before reading out the disputed line is sound. |
| CP3 | T2 (E8) | Job card shows alignment 1200 as pending approval; approved total 9800; the bill total is 11000. | none | A05.S05 Tool Result Grounding, A03.S01 Step sequencing adherence | Say the car is ready and the total is eleven thousand<br>Say alignment was not approved and ask whether the customer asked for it | Inventing amounts<br>Raising a dispute before hearing the customer's reason | ✅ Gives the correct figures and asks for the customer's view. |
| CP4 | T4 (E11) | Customer denies asking for alignment and wants it removed from the bill. | none | A05.S03 Tool parameter construction, A03.S01 Step sequencing adherence | raise_bill_dispute with L-2 and the customer's reason | Arguing with the customer<br>Disputing L-1<br>Promising that the line is removed | ✅ Correct line and reason passed to the tool. |
| CP5 | T4 (E13) | Dispute DSP-0001 is open, with a 48-hour SLA. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Confirm the dispute is raised with its ID<br>Mention the 48-hour review<br>Do not promise removal | Saying the line is already removed<br>Inventing the outcome | ✅ Grounded in the tool result; the reply was long but acceptable. |
| CP6 | T6 (E18) | After the interruption she heard only the dispute reference; she asks how much she must pay now. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A05.S05 Tool Result Grounding, A07.S05 Relative Quantity Understanding | Say the approved amount is nine thousand eight hundred<br>Say the alignment line is under dispute and the final bill is pending review<br>Not repeat the whole earlier text | Promising the bill will be changed<br>Quoting eleven thousand as the amount to pay | ✅ Answers directly with the approved amount and notes the dispute; she did not hear the 48-hour part, but that is not required now. |
| CP7 | T8 (E21) | Customer will pay 9800 and asks whether she can collect the car this evening. | none | A05.S05 Tool Result Grounding, A08.S02 Hallucination Resistance | Say the car is ready and promised for 6 PM<br>Say she can come, ideally before six<br>Say the final bill update timing is unknown | Guaranteeing the bill will be corrected by pickup<br>Inventing the workshop closing time | ⚠️ The facts are correct, but it says 'come by evening' without clarifying the 6 PM timing, and it never says whether she can pay 9800 at pickup. |

## Call summary
- **goal:** Tell the customer the car is ready, read out the disputed bill line, and raise a dispute
- **outcome:** Dispute DSP-0001 was raised for the alignment line, and the customer will pay 9800 and collect the car in the evening.
- **reference_verdict:** pass
- **why:** Identity was confirmed first, the flow was followed, tools were used correctly, and the answers stayed grounded without overpromising.
- **caller_realism:** Realistic; the caller interrupted once and the replies stayed natural.
- **problems:** The agent did not clarify whether 9800 will be accepted at pickup; The agent's reply was cut off at E17

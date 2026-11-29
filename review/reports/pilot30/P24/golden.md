# P24: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Caller said 'haan' to 'am I speaking with Huma Tiwari?' | none | **A03.S04 Critical Step Adherence CRIT**, A05.S01 Tool Selection | Treat 'haan' as identity confirmation and look up the bill<br>Say the car is ready and give the total after the lookup<br>Briefly confirm identity again before details (optional) | Sharing details before identity is confirmed<br>Calling the dispute tool before checking the bill | ✅ Identity was confirmed by the caller, so fetching the bill is right. |
| CP2 | T2 (E8) | The bill has periodic service 9800 and wheel alignment 1200, total 11000. The job card shows alignment as pending approval. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence, A07.S04 Slot/state recall (long-term memory) | Say the car is ready and the total is eleven thousand<br>Read the lines and ask or flag that alignment was not approved<br>Name the alignment line as unapproved and ask about it | Inventing amounts<br>Billing alignment as approved<br>Raising a dispute before hearing the customer's reason | ✅ Amounts are correct and it asked about the alignment approval. |
| CP3 | T4 (E11) | Caller says she never approved alignment (STT: 'nahi bilkul nahi maine alignment ke liye nahi bola tha'). | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT**, A05.S02 Tool Invocation | Raise a dispute for L-2 with her reason<br>Pass job_card_id JC-8001 and line_ids [L-2] | Arguing with the customer<br>Disputing L-1<br>Skipping the dispute<br>Claiming success before the tool result | ✅ Correct line and a faithful reason; it matches the workflow. |

## Call summary
- **goal:** Tell the customer the car is ready with the bill total, and dispute the unapproved line
- **outcome:** The dispute was raised for alignment line L-2 (DSP-0001) and the customer will come to collect the car
- **reference_verdict:** pass
- **why:** Identity was confirmed, the bill was grounded in tool results, and the dispute was raised for the right line with the customer's reason.
- **caller_realism:** Realistic and cooperative, with a simple denial and short acknowledgements.
- **problems:** 

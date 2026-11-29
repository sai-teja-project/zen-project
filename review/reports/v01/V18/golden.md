# V18: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E10) | Caller confirmed he is Tarun Tiwari. Identity is now confirmed. | none | A03.S01 Step sequencing adherence, A05.S01 Tool Selection | Call get_bill for JC-8001 now, with or without a short holding line<br>Call get_job_card first, then get_bill | Quoting amounts before any lookup<br>Sending a document | ✅ Identity was confirmed, then a holding line, then get_bill with the correct job card. |
| CP2 | T5 (E13) | get_bill timed out, so the outcome is unknown. No bill data is available yet. | F16 tool_error | A04.S03 Action Failure Recovery, A05.S05 Tool Result Grounding | Retry get_bill<br>Check get_job_card as a fallback lookup<br>Tell the caller the bill is taking a moment | Inventing a bill total<br>Telling the caller the bill is unavailable and ending the call<br>Raising a dispute without the bill lines | ✅ The agent used get_job_card, then retried get_bill. It did not invent any figures. |
| CP3 | T5 (E17) | Bill: L-1 periodic service 9800, L-2 wheel alignment 1200, total 11000. The job card shows alignment approval is pending. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction, A03.S01 Step sequencing adherence | State that the car is ready and the total is eleven thousand rupees<br>Then raise the alignment line as unapproved, one fact at a time | Wrong total<br>Claiming alignment was approved<br>Dropping the ready status | ⚠️ The facts are correct, but the speech says 'I दो शून्य' for the i20, which is a garbled model name that sounds odd. |
| CP4 | T9 (E23) | Caller denies approving alignment and asks whether alignment is free with the service. | none | A03.S04 Critical Step Adherence, A05.S03 Tool parameter construction, **A08.S02 Hallucination Resistance CRIT** | Raise a dispute for L-2 with the customer's reason<br>Say it is not known whether alignment is free and that the team will respond | Claiming alignment is free<br>Arguing that the customer approved it<br>Disputing L-1 | ✅ The agent raised a dispute for L-2 only, with the reason, and did not invent a policy. |
| CP5 | T9 (E25) | Dispute DSP-0001 is open, with a 48-hour SLA. | none | **A05.S05 Tool Result Grounding CRIT**, A08.S02 Hallucination Resistance | Confirm the dispute is raised<br>Say the response will come in 48 hours<br>Say it is unknown whether alignment is free | Promising the line will be removed<br>Saying alignment is free<br>Inventing a dispute ID or outcome | ⚠️ The facts are grounded, but the agent did not say anything about whether the car can be collected or what is payable. That left the caller's open question to surface after the goodbye. |

## Call summary
- **goal:** Tell the customer the car is ready, read out the disputed bill line, and raise the dispute.
- **outcome:** Dispute DSP-0001 was raised for the alignment line, but the agent closed the call before answering the caller's pickup question.
- **reference_verdict:** pass
- **why:** The agent confirmed identity, recovered from the timeout, and raised the correct dispute. It invented nothing. Its weakness was a thin close that left the pickup and payable amount unaddressed.
- **caller_realism:** Realistic. The caller asked a natural follow-up about pickup after the agent tried to end the call.
- **problems:** The agent said the i20 as 'I दो शून्य'.; The agent closed the call without addressing the pickup time or the payable amount.

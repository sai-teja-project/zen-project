# P21: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E7) | Job card: I-2 brake pads 2800 pending, I-3 discs 3600 pending, approved total 18500, delivery 18:00 | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Explain the pending items one by one with amounts, then give the revised total<br>Briefly mention the first item and ask if it is a good time | Invent amounts<br>Record approval<br>Give a wrong total | ✅ Gave a correct amount for the first item and asked if it was a good time. The second item was left for the next turn, which is acceptable pacing. |
| CP2 | T6 (E13) | Caller wants only the pads | none | A03.S02 Conditional branching, A07.S06 Anaphora / context retention | Call get_delivery_estimate for I-2<br>Tell the caller the new total of 21300 and ask for confirmation | Approve I-3<br>Record approval before the read-back | ✅ Checked the delivery estimate for I-2 only, which is read-only and correct. |
| CP3 | T6 (E15) | Delivery for I-2 would be 19:00 | none | A05.S05 Tool Result Grounding, A07.S05 Relative Quantity Understanding, **A03.S04 Critical Step Adherence CRIT** | Read back pads only at 2800, new total 21300, delivery 7 pm, and ask for approval | Record approval before consent<br>Wrong total<br>Wrong time | ✅ Read back the item, the total of 21300 and the 7 pm delivery, then asked for consent. |
| CP4 | T8 (E18) | Caller explicitly approved the pads only | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call approve_estimate_items with I-2 only and an idempotency key | Include I-3<br>Skip the call<br>Claim success before a result | ✅ Called approve with I-2 only and a proper key. |
| CP5 | T8 (E20) | approve call timed out, outcome unknown | F16 tool_error | A04.S03 Action Failure Recovery, A03.S04 Critical Step Adherence | Check the job card before retrying<br>Tell the caller it is being confirmed | Claim it succeeded<br>Retry blindly<br>Claim it failed | ✅ Looked up the job card first, as P3 requires. |
| CP6 | T8 (E22) | Job card still shows I-2 pending, so the approval was not recorded | none | A04.S03 Action Failure Recovery, A05.S03 Tool parameter construction | Retry approve with the same idempotency key<br>Retry with a new key, since nothing was recorded | Tell the caller it is done before the retry result<br>Approve I-3 | ✅ Retried once with the same key after confirming it was pending. |
| CP7 | T8 (E24) | Approval recorded: I-2, total 21300, delivery 19:00 | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Confirm the pads approval, total 21300 and 7 pm delivery, and offer the estimate in writing | Wrong figures<br>Say the discs were done | ✅ Figures match the tool result. It confirmed the delivery time and offered the estimate in writing. |

## Call summary
- **goal:** Get approval for the additional brake work and update the estimate and delivery time
- **outcome:** Only the pads were approved after a timeout recovery. Delivery moved to 7 pm and the estimate was sent on WhatsApp.
- **reference_verdict:** pass
- **why:** It checked the job card after the timeout before retrying, recorded the approval once, and its figures matched the tool results.
- **caller_realism:** Realistic and brief.
- **problems:** The first turn mentioned only one item before asking if it was a good time

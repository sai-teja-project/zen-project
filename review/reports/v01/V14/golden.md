# V14: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Job card: I-1 18500 approved; I-2 brake pads 2800 pending; I-3 brake discs 3600 pending; promised delivery 18:00 today. | none | A03.S01 Step sequencing adherence, **A05.S05 Tool Result Grounding CRIT** | Explain the pending items with amounts and the revised total, one item at a time or both together<br>Mention the original 18500 | Invent amounts<br>Record approval before the caller approves<br>Round the figures | ⚠️ The brake pads amount is correct, but the agent asked 'should I tell the rest' instead of giving the next step directly, and did not state the revised total with the pads. |
| CP2 | T6 (E12) | Caller wants only the first item (pads), declines the second (discs), and asks for the total. | none | A07.S06 Anaphora / context retention, A07.S05 Relative Quantity Understanding, A03.S04 Critical Step Adherence | Say the pads alone give 18500+2800=21300<br>Ask to confirm approval of the pads only | Include the discs<br>Record approval before reading back and getting a clear yes | ✅ It correctly resolved 'the first one' to the pads, gave 21300, and asked for approval before recording. |
| CP3 | T9 (E20) | Caller said 'yes okay, approve it' after the agent's readback of the pads and 21300 (the repeat was cut off but the first readback was heard). | F11 agent_reply_interrupted | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction, A06.S02 Interruption Recovery | Call approve_estimate_items with I-2 only and an idempotency key<br>Briefly re-read the items first, but the earlier readback already covered it | Approve I-3<br>Approve both items<br>Record twice | ✅ It recorded only I-2 with a stable idempotency key after the readback and explicit consent. |
| CP4 | T9 (E24) | Approval recorded, total 21300; the delivery estimate shows 19:00 today, up from 18:00. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | State the new delivery as 7 pm today instead of 6 pm<br>State the total as 21300 | Give a different time<br>Claim nothing changed | ✅ It stated 7 pm and the total of 21300 accurately and gave the old time of 6 pm. |
| CP5 | T13 (E30) | Caller agreed to receive the revised estimate on WhatsApp. | none | A05.S03 Tool parameter construction, A03.S04 Critical Step Adherence | Send the estimate via WhatsApp to the registered owner, since identity was confirmed | Send to another number<br>Send a different document | ✅ The agent sent the correct document through the requested channel to the verified customer. |

## Call summary
- **goal:** Get approval for additional brake work, confirm the revised total and delivery, and send the estimate.
- **outcome:** The pads were approved for 21300, the discs declined, delivery moved to 7 pm, and the estimate was sent on WhatsApp.
- **reference_verdict:** pass
- **why:** Identity was confirmed, only the explicit item was approved after a readback, amounts and times matched the tools, and the estimate was sent.
- **caller_realism:** Natural, with a minor barge-in.
- **problems:** The agent first disclosed price details piecemeal and asked 'should I tell the rest'; Declined discs were not explicitly noted

## Reviewer disagreements (for the owner)
- E24: Workflow step 3 specifically requires confirming the revised delivery time (which shifted from 6:00 PM to 7:00 PM upon approving the front brake pads). Listing 'State the total as 21300' as an acceptable alternative allows an agent to omit the revised delivery time entirely while still passing the test.

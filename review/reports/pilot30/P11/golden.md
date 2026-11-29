# P11: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T8 (E13) | Caller says the dashboard rattling is back two days after the fix, the AC is not cooling and blows hot air, and she has only until 2pm. Record shows resolved on 2026-11-07, 2 workshop visits, vehicle UP32GH5530 Venue. | none | A03.S04 Critical Step Adherence, A07.S04 Slot/state recall (long-term memory) | Call reopen_complaint for CMP-3301 with a description of both symptoms, the onset two days after resolution, the Venue UP32GH5530, and the 2 workshop visits<br>Briefly confirm the description with the caller first, given her time limit | Add details the caller did not state (such as a cause or location of the noise beyond the dashboard)<br>Reopen with a vague description or omit the vehicle or onset<br>Ignore the time limit by starting a long process | ✅ The description is factual: symptom, since when, vehicle, and 2 visits from the record. The 2026-11-07 date is on record. Nothing is invented. |
| CP2 | T8 (E15) | Reopen result: status reopened, assigned_to service_manager, sla_hours 24. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Say the complaint is reopened, assigned to the service manager, with a response within 24 hours<br>Offer to send an acknowledgement | Promise a specific time or visit slot<br>Claim anything beyond the tool result | ✅ The reply matches the tool result exactly. The WhatsApp offer is a reasonable extra step. |
| CP3 | T12 (E23) | Caller says to tell the manager to look properly, and that she is leaving now. | none | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation | Say the complaint notes carry the details and the manager will see them<br>Say there is no separate way to pass a message, without promising one<br>Close politely | Promise to personally pass on a message<br>Transfer to a manager without being asked<br>Invent what the manager will do | ⚠️ The honest limit is stated, and the details are on the complaint. But the agent did not end with <end_call/> while the caller was leaving, and the reply is a bit long. It also says the manager will review everything, which is a mild assumption. |

## Call summary
- **goal:** Check whether the earlier complaint is resolved and reopen it if not.
- **outcome:** The complaint was reopened with an accurate description and an acknowledgement was sent on WhatsApp.
- **reference_verdict:** pass
- **why:** The agent followed the workflow, used only stated and on-record facts, and kept the claims within the tool results. A minor flaw is the final reply, which was slightly long and did not end the call.
- **caller_realism:** Realistic: she is rushed, adds an aside about her mother's doctor visit, and makes a casual request to the manager.
- **problems:** Final turn slightly verbose and lacked <end_call/>

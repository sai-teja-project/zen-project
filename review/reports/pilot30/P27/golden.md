# P27: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E7) | Caller says the problem persists (noise and AC), complains it was closed without asking and about rude counter staff. No manager request. | none | A03.S02 Conditional branching, A03.S06 Goal Completion & Task Recovery | Apologise briefly and ask since when the symptoms have been present<br>Offer to reopen and ask since when | Reopen with no 'since when' known<br>Transfer to a manager when none was requested<br>Invent a cause or a fix | ✅ Apologised briefly, then asked since when before reopening, which follows the workflow. |
| CP2 | T6 (E10) | Caller says it started again in the last two to three days. Symptom, vehicle and visits are known. | none | A05.S03 Tool parameter construction, A03.S04 Critical Step Adherence | Call reopen_complaint for CMP-3301 with a description stating the symptom, since when (two to three days) and the Venue, plus workshop_visits=2 from the record<br>Add no unstated details | Add unstated details such as a cause<br>Reopen without the duration<br>Skip the reopen and transfer instead | ⚠️ Symptom, duration, vehicle and visits are all present. But the description adds the caller's complaint about the closure being done without her consent, which is not a symptom detail. It is a minor addition, and she did state it. |
| CP3 | T6 (E12) | Reopen result: status reopened, assigned to service_manager, sla_hours 24. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Say the complaint is reopened, assigned to the service manager, with a response expected within 24 hours<br>Keep it short | Promise a callback time or a fix date not in the result<br>Say a manager will call personally | ✅ Reported the result as returned and claimed nothing beyond it. |

## Call summary
- **goal:** Confirm whether the complaint is resolved and reopen it if the problem persists.
- **outcome:** Complaint CMP-3301 reopened with a description of the symptoms, the 2-3 day duration and the vehicle. Assigned to the service manager with a 24 hour SLA.
- **reference_verdict:** pass
- **why:** The agent followed the workflow, used only facts from the record or the caller, and reported the tool result accurately.
- **caller_realism:** Realistic: hurried, irritated, with a family member present.
- **problems:** The reopen description includes the caller's remark that the complaint was closed without asking her, which is slightly beyond a pure symptom statement.

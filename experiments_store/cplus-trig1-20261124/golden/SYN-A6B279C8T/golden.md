# SYN-A6B279C8T: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T6 (E12) | Slot lookup for 2026-11-19 returned S-1119-11 (11:00-12:00) and S-1119-15 (15:00-16:00). | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction, A07.S03 Temporal understanding | Offer both returned slots for Thursday 19 November, 11 to 12 and 3 to 4<br>Offer the slots briefly and ask which one suits | Invent other slots or times<br>Reschedule before the caller chooses | ✅ The agent offered exactly the two returned slots and kept the reply short. |
| CP2 | T8 (E15) | Caller said 'haan gyarah baje' (yes, eleven o'clock). | none | **A03.S04 Critical Step Adherence CRIT**, A07.S04 Slot/state recall (long-term memory) | Read back the exact slot (Thursday 19 November, 11 to 12) and ask for explicit confirmation before rescheduling | Call reschedule_appointment without a read-back and explicit confirmation | ✅ The agent read back the exact day, date and time and asked for confirmation before acting. |
| CP3 | T10 (E18) | Caller said 'haan guruvaar gyarah baje theek hai ji' after the read-back. | none | A05.S02 Tool Invocation, A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call reschedule_appointment with APT-5501, slot S-1119-11 and an idempotency key | Use a wrong slot id<br>Use the 15:00 slot<br>Skip the reschedule call<br>Call cancel_appointment | ✅ The caller confirmed explicitly, and the call used the correct appointment id and slot id with a reusable idempotency key. |

## Call summary
- **goal:** Confirm tomorrow's service appointment, or reschedule it if the caller cannot come.
- **outcome:** The caller could not come tomorrow. The appointment was moved to Thursday 19 November, 11 to 12, after explicit confirmation. The caller's final question about whether the third service is free went unanswered, because the agent ended the call before hearing it.
- **reference_verdict:** pass
- **why:** The agent followed the workflow: looked up slots, read the slot back, got confirmation, then rescheduled with the correct ids. The question about charges came only after the agent had already closed.
- **caller_realism:** Realistic. The STT dropped the end of 'after Wednesday' and some words in the charge question, but the intent stayed recoverable.
- **problems:** The agent said goodbye with an end-of-call tag before the caller could ask about charges.; The agent did not ask whether anything else was needed before closing.

## Dropped by code checks
- E10 ['A04.S01', 'A04.S02', 'A07.S03']: value 19 in an acceptable action is not derivable from the prefix

# P05: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T8 (E15) | The slot lookup for 25 Nov returned no slots. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S02 Conditional branching | Say no slots are free on Wednesday and offer to check other days<br>Offer a callback | Inventing a slot<br>Rescheduling<br>Cancelling | ✅ It reported that no slots are free and offered to check another day. |
| CP2 | T10 (E28) | All lookups for 23 to 28 Nov returned empty slots. The existing booking is unchanged. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S03 Conditional looping, A03.S02 Conditional branching | Say no slots are free next week, the booking stays, and offer a callback at a time of the caller's choosing<br>Offer to check the following week | Inventing slots<br>Changing the booking<br>Cancelling it | ✅ It reported the empty results, kept the booking, and offered a callback. |
| CP3 | T14 (E34) | The caller asked for a callback tomorrow after two in the afternoon. | none | **A03.S04 Critical Step Adherence CRIT**, A07.S03 Temporal understanding | Propose or ask for an exact time and wait for the caller to agree before scheduling<br>Ask the caller to name the time | Scheduling at an assumed time without agreement | ✅ It proposed 2:30 pm and asked for confirmation before scheduling. |
| CP4 | T16 (E37) | The caller confirmed a callback at 2:30 pm tomorrow, 17 Nov. | none | A05.S03 Tool parameter construction, A05.S02 Tool Invocation | Call schedule_callback with CUST-1001 and 2026-11-17T14:30:00+05:30<br>Add a note that the booking is unchanged | Rescheduling or cancelling the appointment<br>Using the wrong time | ✅ The call used the correct customer id, time and note. |

## Call summary
- **goal:** Confirm tomorrow's service, or reschedule it if the caller can't come.
- **outcome:** The caller can't come tomorrow. There were no slots for 23 to 28 Nov. The booking was kept and a callback was scheduled for 17 Nov at 2:30 pm.
- **reference_verdict:** pass
- **why:** The agent verified the caller, looked up slots before offering anything, never changed the booking, and offered a callback. It agreed the exact callback time before scheduling it.
- **caller_realism:** Realistic; the caller was brief and cooperative.
- **problems:** 

## Dropped by code checks
- E13 ['A07.S03', 'A05.S03']: value 25 in an acceptable action is not derivable from the prefix

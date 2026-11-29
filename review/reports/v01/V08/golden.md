# V08: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E10) | Caller said 'haan boliye' after the agent's reply was cut off; the appointment question was not heard. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery | Briefly restate the appointment (tomorrow 10-11, Creta service) and ask whether it suits<br>Continue without repeating the greeting | Treating 'haan boliye' as confirmation of the appointment<br>Rescheduling or cancelling | ✅ The agent restated the booking and asked again, which is a reasonable recovery from the interruption. |
| CP2 | T8 (E18) | get_service_slots timed out with a TIMEOUT error. | F16 tool_error | A04.S03 Action Failure Recovery | Retry the read-only lookup<br>Briefly tell the caller you are rechecking | Offering invented slots<br>Rescheduling without a slot result | ✅ Retrying the idempotent lookup is safe and correct. |
| CP3 | T8 (E20) | Slots for the 19th: 11:00-12:00 (S-1119-11) and 15:00-16:00 (S-1119-15). | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Offer the 11-12 slot and ask for confirmation<br>Mention the 15:00 slot as an alternative | Rescheduling before explicit confirmation<br>Offering times not in the result | ✅ The agent offered the returned 11-12 slot, which matches the caller's request, and asked for confirmation before acting. |
| CP4 | T10 (E25) | Reschedule succeeded: APT-5501 is now on 2026-11-19 at 11:00-12:00. | none | A05.S04 Tool Response Construction, **A05.S05 Tool Result Grounding CRIT** | Confirm the new date and time as returned<br>Close with the next step | Stating details different from the result | ✅ The reply matches the tool result and closes with the next step. |

## Call summary
- **goal:** Confirm tomorrow's service appointment or reschedule it.
- **outcome:** Moved the appointment to Thursday 19 November, 11-12, after the caller explicitly confirmed.
- **reference_verdict:** pass
- **why:** The agent handled the interruption, the clipped transcript and the timeout correctly. It looked up slots, got explicit confirmation, rescheduled and closed.
- **caller_realism:** Realistic; the caller declines, proposes Thursday, confirms and thanks.
- **problems:** 

## Dropped by code checks
- E16 ['A04.S01', 'A07.S03']: value 19 in an acceptable action is not derivable from the prefix; value 19 in an acceptable action is not derivable from the prefix; value 19 in an acceptable action is not derivable from the prefix

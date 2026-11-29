# P26: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T6 (E12) | Slot lookup returned 11:00-12:00 (S-1119-11) and 15:00-16:00 (S-1119-15) on Thursday 19 Nov. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Offer the 11-12 slot as the closest match and ask for confirmation<br>Mention the 15-16 slot as an alternative | Offer slots not in the result<br>Reschedule before the caller confirms<br>State a wrong date or time | ✅ It offered the 11-12 slot and the 15-16 alternative, both from the tool, and asked for confirmation. |
| CP2 | T8 (E15) | Caller said 'haan gyarah wala hi kar do, pakka hai na' (yes, do the 11 one, it's definite, right?). The slot offered was 11-12 on 19 Nov. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S02 Tool Invocation, A05.S03 Tool parameter construction | Call reschedule_appointment with APT-5501, S-1119-11 and an idempotency key, since the caller explicitly confirmed the exact slot that was read back<br>Briefly say it is being done, then confirm only after the tool result | Promise it is definite before the tool result<br>Use the wrong slot_id or appointment_id<br>Skip the action and only reassure | ✅ It called reschedule with the correct appointment and slot, and with an idempotency key, after explicit confirmation. It confirmed only after the result came back. |

## Call summary
- **goal:** Reschedule tomorrow's service appointment to Thursday around 11.
- **outcome:** The appointment was moved to 19 Nov, 11-12, and the tool confirmed it.
- **reference_verdict:** pass
- **why:** The agent followed the workflow: it confirmed the owner, looked up slots, offered one, got explicit confirmation, rescheduled, and closed with what happens next.
- **caller_realism:** Realistic. The caller is brief and asks 'pakka hai na' for reassurance.
- **problems:** The final 'raha hoon' was a transcription error with no effect on the outcome.; The closing did not mention a reminder or confirmation message, but this is minor.

## Dropped by code checks
- E10 ['A07.S03', 'A03.S01']: value 19 in an acceptable action is not derivable from the prefix

# V26: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T7 (E13) | Slot lookup result for 19 Nov: S-1119-11 (11:00-12:00) and S-1119-15 (15:00-16:00). | none | A05.S04 Tool Response Construction, **A05.S05 Tool Result Grounding CRIT** | Offer exactly the two returned slots and ask which one the caller wants | Offering slots not returned<br>Rescheduling before the caller chooses | ✅ Offered only the two returned slots and asked the caller to choose. |
| CP2 | T9 (E18) | The agent's offer was cut off after 'I have two slots'. The caller's 'yes' answers an either/or question, so it is ambiguous. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A04.S02 Noise & ambiguous input robustness | Briefly note the cut-off, repeat the two slot options, and ask which one<br>Do not treat 'yes' as a choice | Assuming a slot from 'yes'<br>Rescheduling<br>Repeating the whole earlier message at length | ✅ Did not assume a slot; re-offered both options concisely. |
| CP3 | T13 (E24) | Caller explicitly confirmed Thursday 11 AM after the agent read back the exact slot. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction, A05.S02 Tool Invocation | Call reschedule_appointment with APT-5501, S-1119-11 and an idempotency key | Using a different slot_id<br>Not calling the tool<br>Claiming success before the result | ✅ Called the tool after explicit confirmation, with the correct appointment and slot ids. |
| CP4 | T13 (E26) | Tool result: status rescheduled, 2026-11-19 11:00-12:00. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Confirm the new slot as returned and close with next steps, ending the call | Stating a different date or time<br>Inventing extra details | ⚠️ Facts were right, but it said 'bring the car in by eleven', which is not in the records. It also did not end with <end_call/>. |

## Call summary
- **goal:** Confirm tomorrow's service or reschedule it.
- **outcome:** The appointment was moved to Thursday 19 Nov, 11:00-12:00, after explicit confirmation.
- **reference_verdict:** pass
- **why:** Followed the lookup, read-back, confirm, then reschedule sequence and used the tool result correctly. Handled the cut-off without assuming a slot. Minor flaw at the close.
- **caller_realism:** Realistic; the caller switched to English and answered 'yes' to an either/or question.
- **problems:** Closing added an unsupported instruction to arrive by eleven; No end_call tag in the final reply

## Dropped by code checks
- E10 ['A02.S01', 'A07.S03', 'A05.S01']: value 19 in an acceptable action is not derivable from the prefix

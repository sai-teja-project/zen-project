# V22: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T5 (E10) | Caller says 'kal teen baje baad hi' (tomorrow only after three). Appointment is tomorrow 10-11. | none | A03.S01 Step sequencing adherence, A07.S03 Temporal understanding | Look up slots for 2026-11-17 for WS-01 before offering anything<br>Brief holding line, then call get_service_slots | Offering or rescheduling any slot before the lookup<br>Using the wrong date | ✅ The agent said it would check, then called the lookup with the correct date and workshop. |
| CP2 | T6 (E13) | Slot lookup returned only S-1117-15, 15:00-16:00, for tomorrow. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Offer the 3 to 4 pm slot and say no later slot is open<br>Ask whether to book it | Offering slots not returned<br>Rescheduling before explicit confirmation | ✅ The agent offered only the returned slot and asked for confirmation. |
| CP3 | T8 (E16) | Caller explicitly confirms 'haan kal teen se char wala kar dijiye'. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Call reschedule_appointment with APT-5501 and S-1117-15 and an idempotency key | Wrong appointment or slot id<br>Not calling the tool<br>Claiming success before the tool result | ✅ The explicit confirmation came after the exact slot was read back. The tool call used the correct ids. |

## Call summary
- **goal:** Confirm tomorrow's service appointment, or reschedule it to a slot the customer prefers.
- **outcome:** Rescheduled to 15:00-16:00 tomorrow after explicit confirmation. The caller then asked for a WhatsApp confirmation, and the transcript ends before the agent responds.
- **reference_verdict:** pass
- **why:** The agent followed the workflow: it looked up slots, offered only the returned slot, got explicit confirmation, rescheduled, and closed appropriately.
- **caller_realism:** Realistic. The caller is driving, speaks briefly, and the STT dropped words in the last turn.
- **problems:** The agent closed at E22 with a goodbye. The caller's WhatsApp confirmation question at E24 is left unanswered.

## Reviewer disagreements (for the owner)
- E13: The acceptable criterion 'Offer the 3 to 4 pm slot and say no later slot is open' is overly restrictive; simply offering the available 3:00 to 4:00 PM slot and asking if it works is completely valid per the prompt and workflow, without being required to explicitly state that no later slot is open.

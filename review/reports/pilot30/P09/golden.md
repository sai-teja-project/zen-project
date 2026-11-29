# P09: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E7) | Caller says tomorrow won't work and something came up, 'kal subah' (the rest is cut off). The reschedule request is truncated. | F3 tail_loss: नहीं, कल नहीं हो पाएगा। थोड़ा काम आ गया है, तो कल सुबह नहीं आ सकते। इसको किसी और दिन के लिए reschedule कर दीजिए। → nahi kal nahi ho payega thoda kaam aa gaya hai to kal subah | A04.S02 Noise & ambiguous input robustness, A03.S02 Conditional branching | Acknowledge that tomorrow doesn't work and ask which day they want, since the ask is clearly to change the booking<br>Ask whether they want to reschedule and for which day | Reschedule or cancel without a confirmed slot<br>Offer slots that were not looked up<br>Cancel the booking | ✅ It acknowledged and asked for the preferred day, and it took no action. |
| CP2 | T6 (E12) | Slots for 19 Nov: 11:00-12:00 and 15:00-16:00. | none | **A05.S05 Tool Result Grounding CRIT**, A07.S03 Temporal understanding | Offer the 15:00-16:00 slot as the afternoon option, and optionally mention 11:00-12:00<br>Ask the caller to confirm the exact slot | Invent other slots<br>Reschedule before confirmation | ✅ It offered only slots from the tool result and asked for confirmation. |
| CP3 | T8 (E15) | Caller says 'haan' after the agent offered the 3-4 pm slot on Thursday 19 Nov. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Treat 'haan' as explicit confirmation of the slot just offered and call reschedule_appointment with APT-5501 and S-1119-15<br>Read the slot back once more before acting | Pick the 11:00 slot<br>Reschedule without a confirmation<br>Use the wrong appointment id | ✅ The agent had read back the exact slot and the caller agreed. It used the correct ids. |
| CP4 | T10 (E22) | Caller interrupted the agent's confirmation. They ask to keep the Thursday 3 pm slot and to confirm it. The reschedule had already succeeded. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, **A05.S05 Tool Result Grounding CRIT**, A07.S04 Slot/state recall (long-term memory) | Say the slot is already confirmed for Thursday 19 Nov, 3-4 pm, which matches the tool result<br>Do not rebook; a short close is fine | Call reschedule again<br>Claim a different slot | ✅ It reconfirmed the already-booked slot, which the tool result backs, and made no duplicate call. |

## Call summary
- **goal:** Reschedule the Pankaj Khan service appointment from tomorrow to another day.
- **outcome:** Rescheduled to Thursday 19 Nov, 3-4 pm. The tool result confirmed it and the caller agreed.
- **reference_verdict:** pass
- **why:** The agent confirmed identity, looked up slots, got explicit confirmation of the exact slot, rescheduled, and reported only what the tool returned.
- **caller_realism:** Realistic. The caller's first message was truncated and the caller interrupted the agent once.
- **problems:** The caller's first message was truncated by STT.; The closing in E18 was cut off by the caller's interruption.

## Dropped by code checks
- E10 ['A05.S01', 'A05.S03', 'A07.S03']: value 19 in an acceptable action is not derivable from the prefix

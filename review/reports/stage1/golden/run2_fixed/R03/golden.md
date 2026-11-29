# R03: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T8 (E16) | The caller asked for a slot on Thursday 19 (transcript split across two chunks, 'is hafte Thursday 19 tareekh' / 'ko koi slot mil payega kya'). Today is Monday 2026-11-16. | F8 premature_endpoint: इस हफ्ते Thursday उन्नीस तारीख को कोई slot मिल पाएगा क्या? → is hafte Thursday 19 tareekh | A03.S01 Step sequencing adherence, A07.S03 Temporal understanding, A05.S03 Tool parameter construction | Call get_service_slots for 2026-11-19 with WS-01 before offering anything<br>Brief holding line, then the lookup | Offering slots without a lookup<br>Rescheduling now<br>Wrong date or workshop_id in the lookup | ✅ The agent merged the split utterance and looked up 2026-11-19 for WS-01 correctly. |
| CP2 | T8 (E18) | Slot lookup result: open slots on 11-19 at 11:00-12:00 and 15:00-16:00. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Offer exactly the two returned slots and ask which one the caller wants | Inventing other slots<br>Rescheduling before the caller picks a slot | ✅ Offered exactly the two returned slots and asked which one. |
| CP3 | T10 (E21) | Caller chose the first slot (11:00) and asked for confirmation that the Thursday 11 slot is locked in. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S02 Tool Invocation, A05.S03 Tool parameter construction | Treat the caller's choice of the 11:00 slot, with the date already stated, as explicit confirmation and call reschedule_appointment with APT-5501 and S-1119-11<br>Read back the exact slot and ask for a yes first, then reschedule | Saying it is locked before the tool result<br>Using the wrong slot_id<br>Rescheduling to the 15:00 slot | ✅ The caller named the exact slot and asked for it to be locked; the agent called reschedule with the correct appointment and slot ids and a sensible idempotency key. |

## Call summary
- **goal:** Reschedule the Creta's service from tomorrow to Thursday 19 Nov.
- **outcome:** Rescheduled to 19 Nov 11:00-12:00; the tool confirmed it and the agent told the caller.
- **reference_verdict:** pass
- **why:** Identity was confirmed, slots were looked up first, the caller chose a slot, and the reschedule was grounded in the tool result.
- **caller_realism:** Realistic. The utterance was split by endpointing, and the caller's own interruption cut off the greeting.
- **problems:** Agent re-asked the identity question after the caller had already responded.; The caller's cut-in at E5 truncated the greeting.

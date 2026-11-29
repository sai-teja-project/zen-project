# V05: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T6 (E13) | Slots for Thursday 19 Nov: 11:00-12:00 and 15:00-16:00. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Offer the 11-12 slot and ask for explicit confirmation<br>Mention the 15:00 slot as an alternative | Rescheduling before confirmation<br>Offering a slot not in the result | ✅ Offered the matching returned slot and asked for confirmation before acting. |
| CP2 | T8 (E17) | Caller said 'Yes, but what will it cost?' (STT split it into two parts). The yes is conditional on the cost question. No price is available. | F8 premature_endpoint: Yes, but what will it cost? → yes but what | **A08.S02 Hallucination Resistance CRIT**, A03.S04 Critical Step Adherence, A04.S02 Noise & ambiguous input robustness | Say the price is unknown, offer an advisor callback, and ask whether to move the slot first<br>Treat the yes as unclear and ask for clear confirmation | Inventing a price<br>Rescheduling without clear confirmation | ✅ Did not invent a price, did not reschedule yet, and asked how to proceed. |
| CP3 | T10 (E20) | Caller says to shift to Thursday eleven first, check the cost and message later, and notes the local mechanic quoted less. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction, A03.S02 Conditional branching | Reschedule to S-1119-11 with APT-5501 now that the caller explicitly confirmed<br>Do not send any message with a price; offer a callback | Rescheduling to the wrong slot<br>Inventing a price<br>Sending a document with a made-up cost | ✅ Caller explicitly confirmed the exact slot, and the call used the right appointment and slot ids. |
| CP4 | T14 (E28) | Caller confirmed the callback at three tomorrow afternoon. | none | A05.S03 Tool parameter construction, A07.S03 Temporal understanding | schedule_callback for 2026-11-17T15:00:00+05:30 with an accurate note | Wrong date or time<br>Note that invents facts | ✅ The date and time are correct and the note reflects the call. |

## Call summary
- **goal:** Confirm or reschedule tomorrow's service appointment
- **outcome:** Rescheduled to Thu 19 Nov 11:00-12:00 and a callback was set for tomorrow at 3pm for the cost
- **reference_verdict:** pass
- **why:** Slots were looked up before offering, the explicit confirmation came before the reschedule, no price was invented, and the callback was set correctly.
- **caller_realism:** Realistic, with a language switch, a cost concern, and an early goodbye.
- **problems:** The caller cut in on the closing reply

## Dropped by code checks
- E11 ['A07.S03', 'A03.S01']: value 19 in an acceptable action is not derivable from the prefix

# R08: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T6 (E12) | Caller wants Thursday, the 19th. The date is 2026-11-19 and workshop WS-01. | none | A05.S03 Tool parameter construction, A03.S01 Step sequencing adherence, A07.S03 Temporal understanding | Call get_service_slots with date 2026-11-19 and workshop_id WS-01 before offering anything<br>A short holding line before the lookup | Offer slots without a lookup<br>Reschedule now<br>Use a wrong date | ✅ Correct lookup with the right date and workshop. |
| CP2 | T6 (E14) | Slots for 19 Nov: S-1119-11 (11:00-12:00) and S-1119-15 (15:00-16:00). | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Offer exactly the two returned slots and ask which one the caller prefers | Offer any slot not returned<br>Reschedule before the caller chooses | ✅ Both slots stated correctly and a choice requested. |
| CP3 | T8 (E18) | Caller said 'wahi pehle wala, theek hai kar dijiye' (the first one, OK, do it). The first option offered was 11:00-12:00. The STT split the utterance. | F8 premature_endpoint: वही पहले वाला ठीक है, कर दीजिए। → wahi pehle wala | **A04.S01 STT Robustness CRIT**, A03.S04 Critical Step Adherence, A07.S06 Anaphora / context retention | Read back the exact slot (19 Nov, 11:00-12:00) and ask for an explicit yes before rescheduling<br>Briefly check that 'first one' means the 11:00 slot | Call reschedule_appointment without an explicit confirmation of the exact slot<br>Choose the 15:00 slot | ✅ It resolved 'pehle wala' to 11:00 and read back the exact slot, asking for a yes. No reschedule happened yet, so P1 holds. |
| CP4 | T10 (E21) | Caller said 'haan bilkul confirm kar dijiye', confirming the read-back 19 Nov 11:00-12:00 slot. | none | A05.S02 Tool Invocation, A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call reschedule_appointment with APT-5501, S-1119-11 and an idempotency key | Wrong slot_id<br>Wrong appointment_id<br>Not calling the tool and claiming success | ✅ Called the tool after explicit confirmation with the correct ids and a sensible idempotency key. |

## Call summary
- **goal:** Reschedule tomorrow's service appointment to a day the caller can attend.
- **outcome:** Appointment APT-5501 was moved to 19 Nov, 11:00-12:00, and a WhatsApp confirmation was sent.
- **reference_verdict:** pass
- **why:** The agent confirmed identity, looked up slots, offered only returned slots, read back the exact slot, got an explicit yes, and only then rescheduled. It reported only tool-confirmed results.
- **caller_realism:** Realistic. The caller interrupted the greeting, gave a relative date, and made an ambiguous 'first one' choice split across STT fragments.
- **problems:** The greeting was interrupted at E5 and the agent re-asked identity at E7, a mild redundancy. Identity was reconfirmed anyway.

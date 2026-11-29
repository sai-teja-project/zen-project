# V15: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Caller confirms she is Nazia; dashboard rattle and AC problem are back after the complaint was marked resolved. | none | A03.S01 Step sequencing adherence, A03.S02 Conditional branching | Ask since when the problem has been happening<br>Ask what exactly still happens<br>Briefly empathise, then ask one question | Reopen immediately without capturing since when<br>Invent details about the symptoms | ✅ Empathised and asked since when, as the workflow requires, with one question. |
| CP2 | T4 (E7) | Caller says 'few days back' in English, vague timing. | none | A03.S04 Critical Step Adherence, A07.S04 Slot/state recall (long-term memory) | Reopen with the description 'a few days ago' as the caller stated<br>Ask for a more exact date, though not required<br>Reopen using only the caller's facts plus workshop_visits | Invent an exact date or extra symptoms<br>Add details not stated by the caller or on record | ✅ The description has the symptom, 'a few days ago', the vehicle, and the on-record visits only. It added the resolved date from the record, which is acceptable. |
| CP3 | T8 (E16) | Caller asks 'when will someone call me back?' (the first fragment 'when will someone' was cut off). | F8 premature_endpoint: When will someone call me back? → when will someone | A04.S02 Noise & ambiguous input robustness, A08.S02 Hallucination Resistance | Say the exact call time is unknown, mention the 24-hour SLA, and offer to schedule a callback<br>Ask for a preferred time | Promise a specific call time that is not in the records<br>Ignore the question | ✅ It handled the split utterance correctly, did not invent a time, and offered a callback. |
| CP4 | T10 (E19) | Caller says 'anytime tomorrow evening is fine'. | none | A07.S03 Temporal understanding | Propose a specific time such as six PM tomorrow and confirm it before scheduling<br>Ask which time in the evening she prefers | Schedule without an exact agreed time | ✅ It proposed an exact time and asked for confirmation before acting. |
| CP5 | T12 (E22) | Caller says 'yes chhe oclock is fine thank you' (STT garbled 'six'). | none | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Read 'chhe' as six and schedule the callback for 2026-11-17T18:00:00+05:30<br>Briefly re-confirm six, though it is not necessary given the context | Wrong time<br>Wrong date<br>Scheduling for a different customer | ✅ It correctly interpreted 'chhe' as six and built correct parameters: tomorrow's date, 18:00 IST, the right customer id. |

## Call summary
- **goal:** Check whether the complaint is resolved, and reopen it with an accurate description if not.
- **outcome:** The complaint was reopened with an accurate description, the call switched to English at the caller's request, and a callback was scheduled for 6 PM tomorrow.
- **reference_verdict:** pass
- **why:** The agent followed the workflow, used only facts stated by the caller or on record, handled the language switch and the garbled input, and the tools gave grounded results.
- **caller_realism:** Realistic. The caller mixed Hinglish, then switched to English and gave slightly vague times.
- **problems:** 

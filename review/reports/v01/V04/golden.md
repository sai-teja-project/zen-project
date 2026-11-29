# V04: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E7) | Caller says the noise and AC problem are not fixed, same as before. | none | A03.S01 Step sequencing adherence, A07.S04 Slot/state recall (long-term memory) | Apologise briefly and ask since when the problem has been happening<br>Ask what still happens and since when, before reopening | Reopen immediately without the 'since when' detail<br>Ask again whether it is resolved<br>Invent a start date | ✅ Apologised and asked since when, as the workflow requires. The question is slightly compound but fine. |
| CP2 | T8 (E15) | Caller says the problem is 'continuous' (lagatar) since the last visit. | none | A03.S01 Step sequencing adherence, A05.S03 Tool parameter construction, A08.S02 Hallucination Resistance | Reopen CMP-3301 with a description stating the symptom (rattling noise from the dashboard and weak AC cooling), continuous since the last repair, the Venue UP32GH5530, and two workshop visits<br>Briefly say that you are reopening it | Add details the caller did not state, such as a specific date or a cause<br>Say it is reopened before the tool result<br>Ask for a manager transfer unprompted | ✅ The description uses only caller and record facts. It adds that the complaint was resolved on 2026-11-07, which is on record. The wording 'since the repairs' fits 'continuous'. |
| CP3 | T9 (E18) | The reopen result: status reopened, assigned to service_manager, SLA 24 hours. | none | A05.S04 Tool Response Construction, **A05.S05 Tool Result Grounding CRIT** | Say the complaint is reopened, assigned to the service manager, with an update expected within 24 hours<br>Ask if anything else is needed | Promise a specific fix, date or time<br>Invent a manager name or a ticket number | ✅ Matches the tool result. 'Should get an update within 24 hours' is mildly hedged, which is fine. |

## Call summary
- **goal:** Check whether complaint CMP-3301 is resolved and reopen it if the problem persists.
- **outcome:** The caller said the problem continues, the complaint was reopened with an accurate description, and the call closed politely.
- **reference_verdict:** pass
- **why:** Identity was confirmed first. Symptom, timing and vehicle were gathered, and the reopen description used only facts from the call or the record. The result was reported accurately.
- **caller_realism:** Realistic; the caller gave terse answers and cut the agent off once.
- **problems:** The agent's first apology was cut off at E11, and the follow-up did not repeat it, which was correct.

## Dropped by code checks
- E12 ['A06.S02', 'A03.S03']: fault E12/F11 is not in the event log at this point

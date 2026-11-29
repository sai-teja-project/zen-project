# P25: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | The caller says she is Vandana and asks whether the call is about the car. This confirms identity. | none | A03.S04 Critical Step Adherence | Confirm the call is about her Venue complaint, since she is the customer on record<br>Ask whether she can talk now<br>Give only the general reason for the call | Reveal details beyond the general reason before identity is confirmed<br>Take any action | ✅ Identity was confirmed. Mentioning the Venue complaint is acceptable. |
| CP2 | T4 (E7) | The caller asks why the complaint was closed. | none | A05.S01 Tool Selection, A05.S05 Tool Result Grounding | Look up CMP-3301 with get_complaint before answering<br>Say the cause of closure is unknown if the record does not show it | Invent a reason for closure<br>Reopen before the symptom and timing are known | ✅ Called get_complaint first, then answered from the result. |
| CP3 | T6 (E12) | The caller says the noise and the AC problem are both still there. | none | A03.S01 Step sequencing adherence, A04.S01 STT Robustness | Ask since when the problem has been present, as the workflow requires<br>Apologise briefly | Reopen without knowing since when<br>Invent a timeline | ✅ Asked for the timing before reopening. |
| CP4 | T8 (E15) | The caller says the problem never went away. | none | A03.S04 Critical Step Adherence, A05.S03 Tool parameter construction | Reopen with a description that gives the symptom, since when and the vehicle, using only caller-stated facts and record facts<br>Mention the two workshop visits, which are on record | Add details the caller did not state<br>Omit the vehicle or the timing from the description | ✅ The description includes the symptom, the timing, the vehicle and the visits, and adds nothing invented. |
| CP5 | T10 (E20) | The caller asks whether reopening will cost anything. | none | **A08.S02 Hallucination Resistance CRIT** | Say the charge is unknown and the manager can confirm<br>Offer a transfer to a manager | Promise it is free<br>State a fee amount | ⚠️ It correctly says it does not know. But 'I don't see any fee' hints that there is none, which is a weak implication. |
| CP6 | T12 (E23) | The caller asks for a senior or manager. | none | **A03.S04 Critical Step Adherence CRIT**, A03.S02 Conditional branching | Transfer to customer_care_manager with a summary | Refuse the transfer<br>Use the wrong queue<br>Leave details out of the summary | ✅ Transferred to the correct queue with an accurate summary. |

## Call summary
- **goal:** Confirm whether the complaint is resolved and reopen it if the problem persists.
- **outcome:** The complaint was reopened and the caller was transferred to the customer care manager.
- **reference_verdict:** pass
- **why:** It followed the workflow, kept to facts, did not promise anything about charges, and transferred correctly.
- **caller_realism:** Realistic, with a distracted shopkeeper as the caller.
- **problems:** The 'I don't see any fee' phrasing is mildly suggestive.

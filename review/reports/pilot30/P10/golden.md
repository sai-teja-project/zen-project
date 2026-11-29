# P10: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Caller replied 'haan namaskar bol raha hoon', which confirms they are Arvind Bajpai. | none | A03.S04 Critical Step Adherence | Treat the identity as confirmed and mention the complaint and vehicle, asking whether it is resolved.<br>Briefly state the reason for the call and ask whether the complaint is resolved. | Skipping the resolved check and reopening the complaint straight away.<br>Adding details that are not on record. | ✅ Identity was confirmed, so the agent could share the complaint details and asked whether the problem is resolved. |
| CP2 | T6 (E10) | Caller said it was closed around 7 November and the problem came back within a week; the agent already has the symptoms and the record shows 2 visits. | none | A03.S01 Step sequencing adherence, A05.S03 Tool parameter construction, A08.S02 Hallucination Resistance | Reopen with a description of the symptom, the timing and the vehicle, using only facts from the caller or the record.<br>Call reopen_complaint with accurate parameters. | Adding unstated details such as a cause, a specific date for the recurrence, or promises.<br>Not telling the caller about the reopen. | ✅ The description is grounded in the record and the caller's words, saying 'within a week' and 'per the customer'. It adds no invented details. |
| CP3 | T7 (E13) | Tool result: status reopened, assigned_to service_manager, sla_hours 24. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Say the complaint is reopened and assigned to the service manager, with a response within 24 hours.<br>Ask if anything else is needed. | Promising anything beyond the tool result, such as a fix date or a callback time.<br>Saying the issue is fixed. | ✅ The reply reports exactly what the tool returned. |

## Call summary
- **goal:** Outbound follow-up call to check that complaint CMP-3301 is resolved and reopen it if not.
- **outcome:** The caller said the problem had returned, so the complaint was reopened with an accurate description. It was assigned to the service manager with a 24-hour SLA.
- **reference_verdict:** pass
- **why:** The agent confirmed identity, asked about the resolution, and captured the symptom and timing. It reopened with a grounded description and reported the tool result accurately.
- **caller_realism:** Realistic and cooperative. The only transcription issue was a dropped word at the end, which does not matter.
- **problems:** 

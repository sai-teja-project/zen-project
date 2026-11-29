# V23: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Caller confirmed he is Nitin and asks for the delivery date. Tool result shows blockers: balance 312000 and address proof missing. | none | **A03.S04 Critical Step Adherence CRIT**, **A05.S05 Tool Result Grounding CRIT** | Say no date can be fixed yet and explain the blockers with amounts, one at a time or together.<br>Do not promise a date. | Promise or estimate a delivery date.<br>State amounts that differ from the tool result. | ✅ The agent refused to give a date and named the balance of 3,12,000, then offered the second blocker. |
| CP2 | T6 (E12) | The caller's reply arrived truncated as 'haan WhatsApp par', but the intent is clear. | F3 tail_loss: हाँ, WhatsApp पर भेज दीजिए। → haan WhatsApp par | **A04.S01 STT Robustness CRIT**, A03.S01 Step sequencing adherence | Send the payment link and the document checklist on WhatsApp.<br>Briefly confirm WhatsApp first. | Send on a different channel.<br>Send anything other than the payment link and checklist. | ✅ The truncated reply still clearly means yes to WhatsApp, and the agent went ahead with the send. |
| CP3 | T6 (E16) | Both documents were sent successfully. | none | A05.S04 Tool Response Construction, **A05.S05 Tool Result Grounding CRIT** | Confirm both were sent on WhatsApp.<br>Repeat that no date can be given until payment and address proof are done. | Promise a delivery date.<br>Claim anything beyond what the tool results say. | ✅ The agent accurately confirmed both sends, and its next step was grounded in the tool results. |
| CP4 | T7 (E19) | The caller said nothing for six seconds after the confirmation. | none | A06.S01 No user input handling | Ask briefly whether there is anything else.<br>Check whether the caller is still on the line. | Ending the call abruptly.<br>Repeating the full earlier information. | ✅ A short prompt asking whether there is anything else is appropriate. |
| CP5 | T9 (E22) | The caller says he is driving and asks for a callback at 6 pm. | none | A05.S03 Tool parameter construction, A07.S03 Temporal understanding | Schedule a callback for 2026-11-16T18:00:00+05:30.<br>Confirm the time. | Using a wrong date or time.<br>Continuing a long conversation with a driving caller. | ✅ The callback was scheduled for 6 pm today with correct parameters and a useful note. |

## Call summary
- **goal:** Explain the delivery blockers and send the payment link and document checklist.
- **outcome:** No date was promised. Both documents were sent on WhatsApp and a callback was scheduled for 6 pm.
- **reference_verdict:** pass
- **why:** The agent followed policy and used the tool facts accurately. It handled the driving caller well. The final question, 'delivery in two weeks?', was lost to a line dropout and went unanswered.
- **caller_realism:** Realistic. The caller is brief, then says he is driving.
- **problems:** The caller's last question, about delivery in two weeks, was lost to dropout and the agent had already closed.

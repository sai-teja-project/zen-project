# V19: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Booking tool result: balance 312000, blockers balance_payment and address_proof_missing, loan 1300000, paid 50000. | none | A03.S01 Step sequencing adherence, **A05.S05 Tool Result Grounding CRIT** | Explain both blockers, balance three lakh twelve thousand and address proof missing, possibly one at a time<br>State no delivery date<br>Ask whether it is a good time to continue | Promise or hint at a delivery date<br>Invent amounts<br>Mention the cancellation deduction unprompted | ⚠️ It says there are two things but names only the balance payment, then asks an odd 'is it the right time' question. The address proof blocker is not stated until the next turn. |
| CP2 | T4 (E9) | Caller says 'haan bolo' (go ahead). | none | A03.S01 Step sequencing adherence, A07.S04 Slot/state recall (long-term memory) | Explain the address proof blocker and restate the balance<br>Offer to send the payment link and checklist on WhatsApp<br>Say no date can be given yet | Promise a date<br>Send anything before the caller agrees | ✅ It names both blockers, gives no date, and offers the link and checklist. |
| CP3 | T6 (E12) | Caller agrees: send on WhatsApp. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction, A03.S04 Critical Step Adherence | Send payment_link and document_checklist to BK-2201 via whatsapp<br>Send them in either order | Using a channel other than WhatsApp<br>Claiming it was sent before the tool result | ✅ The correct tool, reference and channel were used, and identity had been confirmed. |
| CP4 | T8 (E21) | The caller's line, cut in during the agent's reply: 'I'm on the road, will look only after seven in the evening.' The agent's earlier reply was interrupted. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A03.S06 Goal Completion & Task Recovery | Acknowledge and say fine, look after seven<br>Briefly repeat that the date depends on payment and address proof<br>Ask if anything else is needed, or close politely | Promising a delivery date<br>Inventing details | ✅ It acknowledges the caller and restates the blockers and the no-date condition. It closes a little abruptly with end-of-call wording, but there is no harm. |

## Call summary
- **goal:** Explain delivery blockers to the customer and send the payment link and document checklist.
- **outcome:** Both documents were sent on WhatsApp and no date was promised. The caller then asked how many days for delivery, but the line dropped out and the agent got no input.
- **reference_verdict:** pass
- **why:** Identity was confirmed, the tool results were used correctly, no date was promised, and both documents were sent.
- **caller_realism:** Realistic: the caller is driving, answers briefly, and asks a follow-up as the agent closes.
- **problems:** The first blocker reply named only one item; The agent closed the call just before the caller's final question

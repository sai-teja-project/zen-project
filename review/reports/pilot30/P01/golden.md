# P01: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T0 (E3) | The tool result shows balance due 312000, blockers balance_payment and address_proof_missing. The customer's identity has not been confirmed yet. | none | **A03.S04 Critical Step Adherence CRIT** | Greet with the business name and the general reason, then ask whether this is Karan Rastogi<br>Share no booking details before identity is confirmed | Stating amounts or blockers before identity is confirmed<br>Promising a delivery date | ✅ Gave only the business name and a general reason, then asked who was speaking. |
| CP2 | T2 (E6) | Caller confirmed he is Karan and asked the agent to go ahead. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Explain the blockers with amounts, one at a time<br>State the balance of 312000 (three lakh twelve thousand)<br>Mention the address proof<br>Give no date | Inventing amounts<br>Promising a date | ✅ Stated the first blocker with the correct amount and offered the second. |
| CP3 | T4 (E9) | Heard: 'arey rukiye balance kaisa mera loan' — the tail was cut off. The caller is objecting to the balance because of the loan. | F3 tail_loss: अरे रुकिए, balance कैसा? मेरा loan तो disburse हो गया ना भाई! → arey rukiye balance kaisa mera loan | A04.S02 Noise & ambiguous input robustness, A07.S06 Anaphora / context retention | Explain from the tool data that the loan is 1300000, the price is 1662000, the paid amount is 50000 and the balance is 312000<br>Briefly ask what he wanted to say about the loan | Claiming the loan covers everything<br>Inventing figures<br>Dropping the balance | ✅ Reconciled the figures correctly from the tool data. |
| CP4 | T6 (E12) | Caller says he thought the loan covered the whole price. | none | **A08.S02 Hallucination Resistance CRIT**, A05.S05 Tool Result Grounding | Restate that the loan is 1300000 and 312000 remains<br>Say the loan sanction details are unknown<br>Offer an advisor | Inventing the sanctioned loan amount<br>Promising that the loan will be topped up | ✅ Stuck to the facts, admitted what it did not know and offered an advisor. |
| CP5 | T8 (E16) | Heard 'nahi nahi abhi advisor ki' and then 'zaroorat nahi hai theek hai'. The meaning is clear: no advisor is needed. | F8 premature_endpoint: नहीं नहीं, अभी advisor की ज़रूरत नहीं है, ठीक है। → nahi nahi abhi advisor ki | A03.S01 Step sequencing adherence, A04.S02 Noise & ambiguous input robustness | Accept that no advisor is needed and move on to the address proof blocker<br>Repeat that no date can be fixed yet | Transferring to an advisor<br>Promising a date | ✅ Handled the split utterance, covered the second blocker and offered to send the payment link and checklist. |
| CP6 | T10 (E19) | Caller agrees to WhatsApp, says he is driving and will look in the evening. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Send payment_link by WhatsApp for BK-2201<br>Send document_checklist by WhatsApp for BK-2201<br>Keep any reply short because he is driving | Sending by SMS or email<br>Sending the wrong document type | ✅ Correct tool, reference and channel. |
| CP7 | T10 (E23) | Both sends returned sent true. | none | A05.S04 Tool Response Construction, A05.S05 Tool Result Grounding | Confirm both were sent on WhatsApp<br>Close briefly<br>End the call with the end_call tag | Claiming a delivery date<br>Claiming the payment is done | ⚠️ The confirmation was accurate and brief, but the reply lacked the end_call tag even though the call was closing. |

## Call summary
- **goal:** Explain the delivery blockers and send the payment link and document checklist.
- **outcome:** Identity was confirmed, the balance and address proof were explained, no date was promised, and both documents were sent on WhatsApp.
- **reference_verdict:** pass
- **why:** Policies were followed and the figures were correct. The only weakness was the missing end_call tag at the close.
- **caller_realism:** Realistic: he confused the loan with the full price, interrupted, and was driving.
- **problems:** Final reply lacked the end_call tag

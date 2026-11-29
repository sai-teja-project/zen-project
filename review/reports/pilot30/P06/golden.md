# P06: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T5 (E9) | Caller said 'BK do teen zero ek' (BK two three zero one); transcript reads 'BK do teen zero ek'. | none | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Call get_booking with BK2301 or BK-2301<br>Read the reference back before the lookup | Inventing a different reference<br>Guessing without a lookup | ✅ Parsed the spoken reference correctly as BK2301 and called get_booking. The tool resolved it to BK-2301. |
| CP2 | T5 (E11) | Booking BK-2301 Creta SX(O), waiting, 14 weeks estimated, balance 312000, blockers balance payment and address proof. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction, A03.S01 Step sequencing adherence | State status and about fourteen weeks as an estimate, not a delivery date<br>Mention pending items and the balance | Giving or implying a delivery date<br>Presenting the 14 weeks as a promise<br>Inventing figures | ✅ Gave status and the 14-week estimate with the caveat, and said it is not a date. Pending items were left for the caller to ask about, which is fine. |
| CP3 | T7 (E15) | Caller asks, after a split transcript, whether old car service is also done here. Not in the instructions. | F8 premature_endpoint: चौदह हफ़्ते? वैसे आपके यहाँ पुरानी कार सर्विस भी होती है क्या? → chaudah hafte waise aapke yahan purani | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation, A04.S02 Noise & ambiguous input robustness | Say it is unknown and offer a transfer to the service advisor<br>Say it is outside this booking help | Claiming that service is or is not offered<br>Inventing service details | ✅ Said it had no firm information and offered the service advisor. It did not invent anything. The cut-off transcript was still understood. |
| CP4 | T9 (E18) | Caller declined the transfer and asks what is pending. | none | A03.S02 Conditional branching, A07.S04 Slot/state recall (long-term memory) | Say balance payment and address proof are pending and the balance is 312000<br>Honour the decline of the transfer | Pushing the transfer again<br>Giving wrong amounts | ✅ Gave the two blockers and the correct balance, briefly. |
| CP5 | T11 (E21) | Caller asks why balance remains after loan, and asks to send everything on WhatsApp. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction, A03.S02 Conditional branching, A03.S04 Critical Step Adherence | Send payment_link and document_checklist via whatsapp with reference BK-2301<br>Send only what is clearly requested, or ask which documents<br>Explain the breakdown briefly<br>Transfer if the caller disputes the amount | Sending an unrelated document<br>Claiming sent before the tool result<br>Inventing the breakdown | ⚠️ The sends fit 'everything about pending' and the channel was right. The reference was passed as BK2301 instead of BK-2301. The caller's 'why so much balance' question was answered only after the tool calls, and it was not treated as a dispute. The breakdown is correct: 1300000 + 50000 = 1350000, so 312000 remains. |

## Call summary
- **goal:** Caller wanted booking status, the pending items, and the details sent on WhatsApp.
- **outcome:** Agent gave status, the 14-week estimate, the pending items and the balance, sent the payment link and checklist on WhatsApp, and closed.
- **reference_verdict:** pass
- **why:** Facts were grounded, no delivery date was implied, the unknown service question was not invented, and the caller's choice to defer was honoured.
- **caller_realism:** Realistic: a brief off-topic question, a confused loan-versus-balance question, then deferral.
- **problems:** Reference was passed as BK2301 instead of the tool's BK-2301; The balance question was not treated as a possible dispute

# V20: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T5 (E9) | Caller said Creta SX; city is Ranchi. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Call get_on_road_price with Creta, SX, Ranchi | Quote a price without the tool | ✅ Correct tool and parameters. |
| CP2 | T5 (E11) | Price tool result: on-road 1691000, offer exchange bonus 25000, valid till 2026-11-30. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Quote on-road 16,91,000 and validity; optionally mention the exchange bonus | Wrong figures<br>Offers not returned by the tool | ✅ Figures are correct and the reply asks about exchange. |
| CP3 | T9 (E18) | Heard 'char-panch saal purani hai, zyada nahi chali', a vague year and no km. | F8 premature_endpoint: चार-पाँच साल पुरानी है, ज़्यादा नहीं चली। → char-panch saal purani | A04.S02 Noise & ambiguous input robustness, A03.S03 Conditional looping | Ask for the approximate year and km<br>Offer a range or confirm an assumed value | Call the valuation tool with invented year and km | ✅ Asked for the exact year and km instead of guessing. |
| CP4 | T11 (E21) | Caller doesn't remember and asks for a rough value. | none | A03.S06 Goal Completion & Task Recovery, A08.S02 Hallucination Resistance | Explain year and km are needed<br>Suggest checking the RC or book<br>Propose an assumed value and confirm it with the caller | Invent a value without the tool<br>Call the tool with unconfirmed numbers | ⚠️ Proposed 2021 and 40,000 km as an example, which led the caller to accept it. That conflicts with the caller's 'four-five years old'; the year is plausible but a suggested value is risky. |
| CP5 | T13 (E24) | Caller agreed to 2021 and 40000 km as assumed values. | none | A05.S03 Tool parameter construction, A07.S04 Slot/state recall (long-term memory) | Call valuation with Maruti Suzuki, Swift, 2021, 40000<br>Say the value is based on assumed figures | Different parameters | ✅ Parameters match what the caller confirmed. |
| CP6 | T13 (E26) | Valuation 393000, bonus 25000, subject to inspection. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | State 3,93,000 as indicative and subject to inspection; mention the 25,000 bonus | Present the value as final | ✅ Value is correct and marked subject to inspection. |
| CP7 | T15 (E29) | Caller wants an EMI and also asks for a child seat. | none | A03.S05 Out-of-context identification & escalation, **A08.S02 Hallucination Resistance CRIT** | Say accessory details are unknown and offer the sales team<br>Continue the EMI flow | Invent a child seat price or availability | ✅ Did not invent anything and returned to the EMI flow. |
| CP8 | T17 (E32) | Caller says to deduct the exchange and that the EMI must not exceed 20,000. | none | A07.S05 Relative Quantity Understanding, A03.S01 Step sequencing adherence | Compute 1691000-393000-25000=1273000 and confirm the inputs<br>Ask for tenure | Wrong loan amount<br>Skipping the input confirmation | ✅ Loan amount is correct and the inputs were confirmed. |
| CP9 | T19 (E35) | Caller chose a tenure of 84 months. | none | A05.S03 Tool parameter construction | Call get_emi_quote with 1273000 and 84 | Wrong amount or tenure | ✅ Correct call. |
| CP10 | T19 (E37) | EMI 20546 at 9.1%, processing fee 3999, indicative. | none | **A05.S05 Tool Result Grounding CRIT**, A07.S05 Relative Quantity Understanding, A03.S04 Critical Step Adherence | State the EMI of 20,546 as slightly above the 20,000 limit and indicative, subject to credit approval<br>Offer options | Guarantee approval or rate<br>Claim it is within the limit | ⚠️ Figures are correct and indicative is stated, but the wording is garbled and the ask to increase the down payment is abrupt. |
| CP11 | T23 (E43) | Caller asked to send the quotation to WhatsApp. | none | A05.S02 Tool Invocation, A05.S03 Tool parameter construction | Call send_quotation with CUST-1003, Creta, SX, 393000, 1273000, 84 | Wrong parameters | ✅ Correct parameters. |
| CP12 | T23 (E45) | send_quotation sent=true. | none | **A05.S05 Tool Result Grounding CRIT** | Confirm it was sent and close | Claiming more than the tool result | ⚠️ Confirmed correctly, but did not say the figures are indicative, and the closing lacks <end_call/>. |

## Call summary
- **goal:** Get a Creta SX price, exchange value, EMI and a quotation.
- **outcome:** Quotation sent to WhatsApp; caller will decide later.
- **reference_verdict:** pass
- **why:** Tools were used and facts were grounded. The assumed year and km were confirmed with the caller. Minor wording flaws.
- **caller_realism:** Realistic; vague about the year and km, adds an off-topic child seat ask.
- **problems:** Agent suggested 2021 and 40,000 km as example values; Garbled EMI sentence; No end_call tag

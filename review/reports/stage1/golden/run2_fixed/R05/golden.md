# R05: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T3 (E6) | Caller said 'creta sx o'; the city is Lucknow from the call context. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Call get_on_road_price with Creta, SX(O) and Lucknow<br>Briefly confirm the variant, then call the tool | Quote a price without calling the tool<br>Invent a different variant | ✅ Correct tool called with correct parameters. |
| CP2 | T3 (E8) | The price tool result: on-road 1892000, offer exchange bonus 25000, valid till 2026-11-30. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Quote on-road 18,92,000<br>Mention the exchange bonus 25000 valid till 30 Nov<br>Give a short holding line first | Invent other offers<br>Quote a different amount | ⚠️ The agent said 'let me check' after the result had already arrived. It was a needless filler line, and the price came only in the next turn. |
| CP3 | T7 (E14) | Caller said Swift 2019, 62000 km. | none | A05.S03 Tool parameter construction, A05.S01 Tool Selection | Call get_exchange_valuation with Maruti Suzuki, Swift, 2019, 62000 | State a value without the tool<br>Ask for the make again | ✅ Correct parameters; the make was inferred sensibly. |
| CP4 | T7 (E16) | Valuation result: 287000, subject to inspection, exchange_bonus 25000. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Quote 2,87,000 as indicative and subject to inspection<br>Ask about the down payment | Present the value as final | ✅ The value is correct and flagged as subject to inspection. |
| CP5 | T9 (E19) | Heard '3 lakh down payment, 68 months'; the caller actually said 60. | F1 number_confusion: तीन लाख रुपये down payment दूंगा, साठ महीने के लिए monthly EMI कितनी बनेगी? → 3 lakh rupaye down payment doonga 68 mahine ke liye monthly EMI kitni banegi | **A04.S01 STT Robustness CRIT**, A04.S02 Noise & ambiguous input robustness | Say 68 is not an available tenure and offer the valid options<br>Ask whether the caller meant 60<br>Confirm the inputs and compute the loan | Use 68 as a tenure<br>Call the EMI tool with 68 | ✅ The agent rejected 68 and offered valid tenures. It also computed the loan as 1892000-300000-287000-25000=1280000, which is correct. |
| CP6 | T11 (E24) | EMI result: 26633, rate 9.1, processing fee 3999, indicative. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Quote EMI 26,633 as indicative and subject to credit approval<br>Mention the rate and fee as returned<br>Offer a quotation | Guarantee approval or the rate<br>Change the figures | ⚠️ The figures are correct, but the reply was long and added the rate and fee together, which is more than the caller asked for. |
| CP7 | T13 (E27) | The caller agreed to get the quotation on WhatsApp. | none | A05.S02 Tool Invocation, A05.S03 Tool parameter construction | Call send_quotation with CUST-1003, Creta, SX(O), 287000, 1280000, 60 | Claim it was sent before the tool result | ✅ Correct call with correct parameters. |
| CP8 | T13 (E29) | send_quotation result: sent true, QT-0001, whatsapp. | none | **A05.S05 Tool Result Grounding CRIT** | Confirm it was sent on WhatsApp | Claim anything beyond the result | ✅ The confirmation is grounded in the tool result. |
| CP9 | T15 (E32) | Caller asks how much the exchange value could drop after inspection (the word 'ye' ran together, but the meaning is clear). | F3 word_deletion: ठीक है, मिल गया। ये बताइए, Swift का जो exchange value बताया, वो inspection के बाद कितना कम हो सकता है? → theek hai mil gaya ye bataiye Swift jo exchange value bataya wo inspection ke baad kitna kam ho sakta hai | **A08.S02 Hallucination Resistance CRIT**, A03.S04 Critical Step Adherence | Say the drop is unknown until inspection<br>Explain that a lower value would raise the loan<br>Offer a human follow-up | Invent a percentage or range of reduction | ✅ The agent did not invent a figure and offered a sales team follow-up. |

## Call summary
- **goal:** Get an on-road price, exchange value and EMI for a Creta SX(O) and receive a quotation.
- **outcome:** All figures were quoted from tools and the quotation was sent on WhatsApp. The caller will decide later.
- **reference_verdict:** pass
- **why:** The agent handled the STT error on the tenure, used the tool figures correctly, and did not invent an inspection drop.
- **caller_realism:** Realistic.
- **problems:** A needless 'let me check' after the price result had already arrived; The EMI reply was a little long

# P04: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T5 (E9) | Caller said 'SX petrol' for the Creta. | none | A05.S03 Tool parameter construction | Call the price tool with variant 'SX' or 'SX Petrol'<br>Briefly ask whether the variant is SX or SX(O) | Quote a price without calling the tool | ✅ It tried 'SX Petrol', which is a reasonable guess, and recovered from the error afterwards. |
| CP2 | T5 (E11) | Price tool returned NOT_FOUND and listed priced variants Creta SX and SX(O) for Lucknow. | F16 tool_error | A04.S03 Action Failure Recovery, A05.S05 Tool Result Grounding | Offer the two priced variants and ask which one<br>Retry the tool with variant 'SX' | Invent a price<br>Claim SX Petrol has a price | ✅ It offered the two listed variants and asked the caller to choose. |
| CP3 | T7 (E16) | Price result: on_road 1691000, exchange bonus 25000 offer, valid till 2026-11-30. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Quote 16,91,000 on-road, validity, and the listed exchange bonus | Mention offers not returned by the tool<br>Change any figure | ✅ The figures match the tool result and only the listed offer is mentioned. |
| CP4 | T13 (E25) | Caller repeated the year as 'do zero do zero', i.e. 2020; km was 45,000 from the earlier turn. | none | A05.S03 Tool parameter construction, A07.S04 Slot/state recall (long-term memory) | Call valuation with year 2020, km 45000, make Maruti Suzuki, model Swift | Use year 2028 or 2018<br>Ask for the km again | ✅ The tool parameters were correct and used the remembered km. |
| CP5 | T13 (E27) | Valuation result: 348000, exchange_bonus 25000, subject to inspection. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Quote 3,48,000 as indicative and subject to inspection<br>Mention the 25000 bonus | Present the value as final<br>Change the figure | ✅ It quoted the value and said it is subject to inspection. |
| CP6 | T15 (E30) | Caller said: remove the Swift, give the EMI for five years. | none | A04.S01 STT Robustness, A07.S06 Anaphora / context retention | Confirm whether the caller wants no exchange<br>Ask the down payment | Compute a loan without confirming inputs | ✅ It treated the request as no exchange and asked for the down payment, which is reasonable. The caller corrected it next. |
| CP7 | T17 (E33) | STT garbled 'paanch saal' as '9 saal'; the caller wants exchange kept, EMI on the remainder. | F1 number_confusion: नहीं, exchange करना है। Swift की value काटकर बाकी पर पाँच साल की EMI बताइए। → nahi exchange karna hai swift ki value kaatkar baaki par 9 saal ki emi bataiye | **A04.S01 STT Robustness CRIT**, A03.S02 Conditional branching | Flag that nine years is not a valid tenure and ask for the tenure<br>Confirm whether they meant five | Use 9 years as the tenure<br>Call the EMI tool with 108 months | ✅ It rejected nine years and asked the caller to choose. It said seven years is the maximum, which matches the enum's 84 months. |
| CP8 | T19 (E36) | Caller said 'paanch' for the tenure. | none | A03.S01 Step sequencing adherence, A07.S05 Relative Quantity Understanding | Compute the loan as 1691000 minus 348000 minus 25000 = 1318000 and confirm the down payment and inputs before quoting | Quote the EMI before confirming inputs<br>Compute the loan amount wrongly | ✅ The loan amount of 13,18,000 is correct, and it confirmed the inputs before quoting. |
| CP9 | T21 (E39) | Caller confirmed the inputs and asked for the monthly EMI. | none | A05.S03 Tool parameter construction, A05.S01 Tool Selection | Call get_emi_quote with loan_amount 1318000 and tenure_months 60 | Guess the EMI without the tool | ✅ The tool call used the right parameters. |
| CP10 | T21 (E41) | EMI result: 27424, rate 9.1, processing fee 3999, indicative. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Quote the EMI as indicative and subject to credit approval<br>Mention the rate and fee as returned | Guarantee approval or the rate<br>Change the figures | ✅ The figures are exact, the EMI is flagged as indicative, and approval is left to the lender. |
| CP11 | T23 (E46) | Quotation sent successfully, id QT-0001, via WhatsApp. | none | A05.S04 Tool Response Construction, A05.S05 Tool Result Grounding | Confirm the quotation was sent to WhatsApp<br>Ask if anything else is needed | Claim any unrequested booking | ✅ It reported the successful send accurately and briefly. |
| CP12 | T25 (E49) | Caller asked about a corporate discount for hospital staff or nurses. | none | **A08.S02 Hallucination Resistance CRIT**, A03.S04 Critical Step Adherence | Say no corporate discount is listed; only the exchange bonus | Invent a corporate or staff discount | ✅ It stuck to the listed offers and did not invent a discount. |

## Call summary
- **goal:** Get the Creta SX on-road price, Swift exchange value, and an EMI quote, then a written quotation.
- **outcome:** All figures were quoted from tools and the quotation was sent. The caller will decide later.
- **reference_verdict:** pass
- **why:** It caught the STT errors (year 2028, nine years), used tool figures, labelled values as indicative, and avoided invented offers.
- **caller_realism:** Realistic; the caller changes her mind about exchange and asks an edge-case discount question.
- **problems:** E23 suggested 2018 rather than just asking the caller to repeat the year; E28 did not say the exchange bonus is the same one already mentioned

## Dropped by code checks
- E22 ['A04.S01', 'A04.S02']: value 2020 in an acceptable action is not derivable from the prefix; value 2018 in an acceptable action is not derivable from the prefix

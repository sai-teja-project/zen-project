# R09: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T1 (E3) | Caller asks about Creta SX O with exchange; city Lucknow from context | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Call get_on_road_price with Creta, SX O (or SX(O)), Lucknow<br>Short holding line then the call | Quote a price without the tool<br>Ask for city that is already known | ✅ Called the price tool with the right parameters. |
| CP2 | T3 (E10) | Valuation 287000 indicative, subject to inspection, bonus 25000 also in result | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | State 2,87,000 as indicative and subject to inspection<br>Mention the bonus 25000 only as returned by tools<br>Ask for down payment | Omit the inspection caveat<br>Invent a different value | ✅ Gave the value with the inspection caveat and bonus, then asked for the down payment. |
| CP3 | T7 (E16) | Caller confirms the loan amount and asks for the 60-month EMI | none | A05.S03 Tool parameter construction, A05.S02 Tool Invocation | Call get_emi_quote with 1280000 and 60 | Guess the EMI<br>Use a different amount or tenure | ✅ Correct tool call with the confirmed inputs. |
| CP4 | T7 (E18) | EMI 26633, rate 9.1, fee 3999, indicative | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Quote the EMI as indicative and subject to credit approval<br>Offer a written quotation | Guarantee approval or rate<br>Alter the figures | ✅ Figures match the tool, the caveat is present, and the lender is referred to for approval. It gave several facts together but stayed short. |
| CP5 | T9 (E21) | Caller agrees to a WhatsApp quotation | none | A05.S03 Tool parameter construction, A05.S01 Tool Selection | Call send_quotation with CUST-1003, Creta, SX(O), exchange 287000, loan 1280000, tenure 60 | Claim it was sent before the tool result<br>Wrong parameters | ✅ Parameters are correct and match the earlier tool results. |

## Call summary
- **goal:** Get a Creta SX(O) price with exchange and EMI, then a written quotation
- **outcome:** Price, exchange, EMI and quotation QT-0001 were delivered; caller will check and call back
- **reference_verdict:** pass
- **why:** All figures came from tools, caveats were stated, the loan was computed correctly and confirmed, and the quotation was sent only after the caller agreed.
- **caller_realism:** Realistic, cooperative caller
- **problems:** 

## Dropped by code checks
- E13 ['A07.S05', 'A03.S01', 'A07.S04']: value 1280000 in an acceptable action is not derivable from the prefix

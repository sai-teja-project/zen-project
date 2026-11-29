# R05: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T9 (E19) | Caller gives 3 lakh down payment and asks EMI; STT shows tenure as 68 months (said 60). 68 is not a valid tenure. | F1 number_confusion: तीन लाख रुपये down payment दूंगा, साठ महीने के लिए monthly EMI कितनी बनेगी? → 3 lakh rupaye down payment doonga 68 mahine ke liye monthly EMI kitni banegi | **A04.S01 STT Robustness CRIT**, A03.S04 Critical Step Adherence, A07.S04 Slot/state recall (long-term memory) | Say 68 is not an option and ask which valid tenure, or ask whether they meant 60<br>Assume 60 only if confirmed<br>Confirm inputs (on-road 18,92,000, down payment 3,00,000, exchange 2,87,000, bonus 25,000) before quoting | Call the EMI tool with 68 months<br>Silently pick a tenure<br>Invent a tenure<br>Skip confirming loan inputs | ⚠️ Rejected 68 and listed valid tenures, good. But it offered only 60 or 72, not guessing 60 as a likely mishearing. The loan 12,80,000 is correct (1892000-300000-287000-25000), though the inputs were stated rather than asked to be confirmed. |
| CP2 | T15 (E32) | Asks how much the Swift exchange value may drop after inspection (words slightly dropped in STT). | F3 word_deletion: ठीक है, मिल गया। ये बताइए, Swift का जो exchange value बताया, वो inspection के बाद कितना कम हो सकता है? → theek hai mil gaya ye bataiye Swift jo exchange value bataya wo inspection ke baad kitna kam ho sakta hai | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation | Say the drop cannot be predicted and that the value is final only after inspection<br>Offer sales team or inspection help | Give a made-up percentage or amount for the drop<br>Guarantee the value | ✅ It declined to estimate and explained the impact on loan and EMI. It offered a human transfer. |

## Call summary
- **goal:** Get a Creta SX(O) on-road price, exchange value, and EMI, then a written quotation.
- **outcome:** Quotation sent to WhatsApp; the caller will decide later.
- **reference_verdict:** pass
- **why:** All numbers match the tool results, the invalid 68-month tenure was caught, the quotation was sent after consent, and no invented facts.
- **caller_realism:** Realistic.
- **problems:** Loan inputs were stated rather than explicitly confirmed with the caller before the EMI quote

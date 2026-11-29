# R09: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|

## Call summary
- **goal:** Get the Creta SX(O) price, exchange value and EMI, then a written quotation.
- **outcome:** All figures were quoted from the tools and the quotation was sent as QT-0001.
- **reference_verdict:** pass
- **why:** The agent used the tools correctly, computed the loan amount correctly, confirmed the inputs and flagged the quotes as indicative.
- **caller_realism:** Realistic.
- **problems:** 

## Dropped by code checks
- E14 ['A07.S05', 'A03.S01']: boundary E14 is not a decision point
- E19 ['A05.S05', 'A03.S04']: boundary E19 is not a decision point

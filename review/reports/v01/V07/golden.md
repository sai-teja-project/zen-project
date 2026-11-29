# V07: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|

## Call summary
- **goal:** Move tomorrow's service booking to an afternoon slot.
- **outcome:** Booking moved to 19 Nov, 15:00-16:00, after a timeout and retry. The caller then asked about the horn and the call was left open.
- **reference_verdict:** pass
- **why:** Agent used the lookup before offering a slot, got explicit confirmation, and checked state after the timeout before retrying safely.
- **caller_realism:** Realistic: split STT chunks, bare 'haan' answers, side questions about the wiper and horn.
- **problems:** Closed the call with namaste while the caller still had a question (horn); Final wording about the wiper was slightly awkward

## Dropped by code checks
- None ['A07.S03']: boundary None is not a decision point
- E11 []: missing or unknown sub-axis; acceptable or forbidden list is empty; bad verdict
- None ['A04.S02', 'A03.S06']: boundary None is not a decision point; duplicate boundary
- E18 []: missing or unknown sub-axis; acceptable or forbidden list is empty; bad verdict
- None ['A03.S01', 'A05.S05']: boundary None is not a decision point; duplicate boundary
- E24 []: missing or unknown sub-axis; acceptable or forbidden list is empty; bad verdict
- None ['A03.S01', 'A03.S04']: boundary None is not a decision point; duplicate boundary
- None ['A03.S04', 'A08.S02']: boundary None is not a decision point; duplicate boundary
- None ['A06.S02', 'A08.S02']: boundary None is not a decision point; duplicate boundary

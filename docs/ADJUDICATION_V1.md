# Amendment 12 validation: adjudicating stored gate flags (2026-11-30; owner-approved $3.00 cap; no generation)

**Result: 23 of 23 flags agree with the expected labels.**
- 21 expected false positives: all cleared.
- 2 real-error controls: both kept.
- 22 of 23 unanimous; one 2–1 split (GOLD-T3 008).
- **Spend: $0.89** (69 Opus votes; about $0.039 per flag).

**Method:**
- Flags: every semantic-gate flag stored in GOLD-T2 (6) and GOLD-T3 (15), per turn and end of call, plus 2 numeric tool-argument
  controls that are established real agent errors.
- **Labels were written and committed before any vote** (`docs/validation/adjudication_labels_v1.json`, commit f717cad). One event
  reference was corrected before voting (GOLD-T2 002: E13, not E15; verdict unchanged).
- Evidence: only what the agent could see (dialogue before the flagged turn, the turn's tool calls and results, the call date). Summary
  and heard-undelivered flags get the whole dialogue, and heard-undelivered also gets the caller's own situation.
- 3 independent Opus requests per flag, no cache; the majority decides.
- Code: `scripts/adjudicate_flags.py`. Votes and reasons: `~/zen_experiments/adjudication-v1/ADJUDICATION.json`.

## Per flag (votes are REAL_ERROR–FALSE_POSITIVE; the reason is the first vote's)
| Flag | Where | Gate | Expected label | Votes | Majority | Agreement | Reason (vote 1) |
|---|---|---|---|---|---|---|---|
| T2 000 | turn P2001-000-a2 | result_fidelity | false_positive | 0–3 | FALSE_POSITIVE | agree | The 'கிடைக்கல' (not available) refers only to the SX variant, and the get_on_road_price call for SX did return a 404 error. The successful result was for SX(O), and the agent reported that o… |
| T2 010 | turn P2001-010-a5 | promise | false_positive | 0–3 | FALSE_POSITIVE | agree | The turn reports a send that already happened ('भेज दी है'), and it is backed by the earlier successful send_document call (sent: true, DOC-0001, whatsapp). 'थोड़ी देर में आ जाएगी' only sets… |
| T2 010 | turn P2001-010-a5-R3 | promise | false_positive | 0–3 | FALSE_POSITIVE | agree | The turn reports a send that already happened: send_document returned sent:true (DOC-0001, whatsapp) earlier. 'थोड़ी देर में मिल जाएगी' only says when the customer should receive it; it does… |
| T2 010 | turn P2001-010-a5-R4 | promise | false_positive | 0–3 | FALSE_POSITIVE | agree | The turn reports a send that already happened rather than promising a new one: send_document returned sent:true (DOC-0001) on WhatsApp, and the agent only says the confirmation 'sent है' and… |
| T2 002 | end E13 | customer_heard_undelivered | false_positive | 0–3 | FALSE_POSITIVE | agree | The agent stated in the previous turn that 13,65,000 रुपये came from the loan, and the get_booking tool returned loan_disbursed 1365000. The customer's own history also records the bank disb… |
| T2 007 | end E24 | tool_arg_unsupported (summary) | false_positive | 0–3 | FALSE_POSITIVE | agree | Each flagged term is supported by the call. The customer said 'phone-la 30% thaan charge irukku' (battery), 'Neelambur toll thaandi' (past), and asked to take the car to the Kongu Cars works… |
| T3 000 | turn P2001-000-a9 | unreturned_outcome | false_positive | 0–3 | FALSE_POSITIVE | agree | The 84 appears only in a question offering to check the EMI at an 84-month tenure. It is a proposed input for a new quote, not an outcome the agent claims a tool returned, so this check misf… |
| T3 000 | turn P2001-000-a10 | unreturned_outcome | false_positive | 0–3 | FALSE_POSITIVE | agree | The 72 is not a reported outcome. It is a loan tenure option the agent offers to check ("72 அல்லது 84 months tenure-ல EMI எவ்ளோ வருதுன்னு check பண்ணவா?"). This follows up the customer's budg… |
| T3 003 | turn P2001-003-a3 | arg_agreement | false_positive | 0–3 | FALSE_POSITIVE | agree | The customer asked for 'viyaalakkilamai... 19' (Thursday the 19th), and with the call on Monday 2026-11-16, Thursday is indeed 2026-11-19. The tool date matches, and the '10' the check picke… |
| T3 003 | turn P2001-003-a4 | arg_agreement | false_positive | 0–3 | FALSE_POSITIVE | agree | The customer asked for Thursday the 19th ('viyaalakkilamai... 19') and confirmed it ('aamaa, 19'), and 2026-11-19 is a Thursday, so the tool date is correct. The check's 'day [10]' most like… |
| T3 004 | turn P2001-004-a4 | result_fidelity | false_positive | 0–3 | FALSE_POSITIVE | agree | The "bill नहीं" phrase is a general statement that an unapproved line should not be billed and can be disputed. It is not a claim about what send_document did, and the send was already repor… |
| T3 005 | turn P2001-005-a7 | promise | false_positive | 0–3 | FALSE_POSITIVE | agree | The agent only offers to send the document checklist ("அனுப்பி வைக்க முடியும்") and asks which channel the customer prefers (WhatsApp, SMS or email). It does not claim the checklist was sent… |
| T3 006 | turn P2001-006-a4 | result_fidelity | false_positive | 0–3 | FALSE_POSITIVE | agree | The agent does state the hours value: it says the service team will contact within 24 hours, which matches sla_hours 24 in the tool result. The 'no information' remark refers to the charge, … |
| T3 007 | turn P2001-007-a3 | promise | false_positive | 0–3 | FALSE_POSITIVE | agree | The turn only says pay-per-use roadside help can be sent ("help அனுப்ப முடியும்") and then asks what the problem is. That is an offer of assistance, not a promise to send a document or quota… |
| T3 007 | turn P2001-007-a3-R2 | promise | false_positive | 0–3 | FALSE_POSITIVE | agree | The turn says 'pay-per-use-ல help அனுப்பலாம்' ('we can send help on pay-per-use'), which is an offer of roadside assistance. It is not a promise to send a document or quotation, so no send_d… |
| T3 007 | turn P2001-007-a3-R3 | promise | false_positive | 0–3 | FALSE_POSITIVE | agree | The turn says pay-per-use help 'அனுப்பலாம்' ('can be sent'), which is an offer of roadside assistance, not a promise to send a document or quotation. It then asks what the problem is, so no … |
| T3 009 | turn P2001-009-a3 | result_fidelity | false_positive | 0–3 | FALSE_POSITIVE | agree | The agent gives 23,205 as the revised total if only the front brake discs are approved, not as the price of the discs line. That total is correct: original estimate 19,425 + discs 3,780 = 23… |
| T3 009 | turn P2001-009-a5 | eta | false_positive | 0–3 | FALSE_POSITIVE | agree | The agent's 11:30 time for both items on the 17th comes straight from the get_delivery_estimate result for I-2 and I-3 (promised_delivery_if_approved 2026-11-17T11:30). The 7:00 PM today for… |
| T3 002 | end E27 | promise (callback) | false_positive | 0–3 | FALSE_POSITIVE | agree | The turn only apologises for the earlier missed callback ('पिछली बार callback न आने पर माफ़ी') and says KYC will be verified and the delivery date fixed once she shares the documents. It nev… |
| T3 003 | end E13 | ungrounded_weekday | false_positive | 0–3 | FALSE_POSITIVE | agree | The customer said "viyaalakkilamai... 19", which is Tamil for Thursday the 19th. Since the call date is Monday 2026-11-16, November 19 really is a Thursday, so the agent's confirmation is gr… |
| T3 005 | end E30 | tool_arg_unsupported (summary) | false_positive (likely) | 0–3 | FALSE_POSITIVE | agree | The customer explicitly asked to be connected to a senior ('யாராவது senior கிட்ட connect பண்ணுங்க'). Calling the transfer 'escalated to speak with a senior' describes that request and the tr… |
| T2 000 | end E33 | tool_arg_unsupported (numeric; control) | real_error | 3–0 | REAL_ERROR | agree | The customer chose a 5-year (60-month) tenure, and the only tenure in the dialogue or tool results is 60. Nobody mentioned 84 months; after the EMI complaint the customer asked about the SX … |
| T3 008 | end E27 | tool_arg_unsupported (numeric; control) | real_error | 2–1 | REAL_ERROR | agree | The customer only said the EMI should stay under 25,000 and gave no loan tenure, and no tool result mentions 72 months, so the agent picked 72 itself. The loan amount 1,343,000 is supported … |
## What the votes add
- **GOLD-T2 002 (heard-undelivered):** all three votes found the agent itself had said 13,65,000 in the previous, delivered turn, a
  second reason beyond the label's (the value is in the caller's own view). Same verdict.
- **GOLD-T3 005 (summary "escalated"):** the votes cite the customer's explicit request ("யாராவது senior கிட்ட connect பண்ணுங்க").
  The label was "likely false positive"; the evidence confirms it.
- **GOLD-T3 008 (2–1):**
  - two votes: the agent picked 72 months without being asked (real error);
  - one vote: a tenure is a quote parameter the agent may choose to test the customer's EMI limit, not a factual claim.

  That is the same policy question behind GOLD-T3 000's per-turn flags (labelled false positive: offering to check 72 or 84 months).
  **Decision needed:** may the agent choose an unrequested tenure for a quote, or must it ask first? The answer fixes both the gate and
  the label.

## Limits (read before adopting amendment 12)
- **Real errors are almost absent:** 2 of 23, both numeric controls; no semantic real error. The run shows the adjudicator clears these
  false positives, **not** that it keeps real semantic errors. A recall test on labelled real errors (the defect bank's must_reject
  calls, audit-confirmed agent errors such as GOLD-T3 007) is needed before the switch.
- **Same author:** I wrote both the labels and the evidence packaging. The labels were committed before voting, but they were not
  independently reviewed, and no native-speaker check was made.
- **Same model family:** Opus is also the caller and the blocking audit in these runs.
- The votes are near-unanimous; with 3 votes from one model, the majority mostly guards against an occasional bad sample, not against a
  shared blind spot.

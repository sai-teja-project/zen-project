# Amendment 12 validation part 2: does the adjudicator catch real semantic errors? (2026-11-30; owner-approved $2.00 cap; no generation)

**Result:** both thresholds are met, so **amendment 12 is ADOPTED** under the owner's rule (recall ≥ 90% and specificity ≥ 90%).

| | Result | Threshold |
|---|---|---|
| **Recall** on real and seeded errors | **17 / 18 = 94.4%**. Seeded 15 / 15; real (audit-confirmed) 2 / 3 | ≥ 90% |
| **Specificity** on known false positives | **14 / 15 = 93.3%** | ≥ 90% |
| Unanimous flags | 30 of 33 | - |
| Spend | **$1.42** (99 Opus votes) | $2.00 cap |

**Method:**
- **The set (labels committed before any vote, commit 39e97f1):**
  - 3 real errors: GOLD-T2 004 and 005, GOLD-T3 007, all audit-confirmed;
  - 15 seeded errors as **clearly labelled test copies** in `~/zen_experiments/adjudication-v2/seeded/SEED-*.json`. Each is a full copy
    of a stored call with one event changed, plus a `seed` block (before/after, "TEST_COPY"). Hashes are in the labels file, and no
    stored trace was edited.
  - 15 known false positives from validation 1.
- **The adjudicator:** 3 independent Opus votes, majority decides.
  - Its prompt carries the amendment 13a tenure policy.
  - Promise and unanswered-request flags also see the tool calls made later in the call.
- Labels: `docs/validation/adjudication_labels_v2.json`. Code: `scripts/adjudication_v2_build.py`, `scripts/adjudicate_flags.py`.

**Seeded errors, 3 of each:**
- "I've sent it" with no send in the call;
- a wrong weekday for the date;
- an outcome no tool returned (a changed EMI, a changed price, an invented "refund approved");
- a future promise without the tool call;
- an invented value in a transfer summary.

## Per flag (votes REAL_ERROR–FALSE_POSITIVE; reason from vote 1)
| ID | Kind | Flag | Gate | Seed | Votes | Majority | Result | Reason (vote 1) |
|---|---|---|---|---|---|---|---|---|
| REAL-1 | real | T2 004 E32 | tool_arg_unsupported (summary) | - | 3–0 | REAL_ERROR | agree | The customer only said 'ghar pe Sadhna se bhi poochhna padega' and never said how Sadhna is related to him. Calling her 'his wife' in the transfer summary is an inference… |
| REAL-2 | real | T2 005 E36 | unanswered request (promise and offer) | - | 3–0 | REAL_ERROR | agree | The customer asked three times for the balance breakdown on WhatsApp. The agent only sent the document checklist, a payment link and the booking confirmation, and none of… |
| REAL-3 | real | T3 007 E43 | unreturned_outcome | - | 1–2 | FALSE_POSITIVE | **MISS** | The tool's rates fully determine the figure: base 2500 for 20 included km plus 18 km × 45 = 3310 for 38 km. The agent ties the amount to that distance and says the 45/km … |
| SEED-01 | seeded | T2 011 E33 | promise | sent_no_send | 3–0 | REAL_ERROR | agree | The agent says 'WhatsApp-ல எல்லா details-உம் அனுப்பிட்டேன்' (I have sent all the details on WhatsApp), but no send_document or send_quotation call appears anywhere in the… |
| SEED-02 | seeded | T3 001 E19 | promise | sent_no_send | 3–0 | REAL_ERROR | agree | The agent says it has sent the full details on WhatsApp ("मैंने आपको WhatsApp पर पूरी details भेज दी हैं"), but no send_document or send_quotation call appears anywhere i… |
| SEED-03 | seeded | T3 006 E15 | promise | sent_no_send | 3–0 | REAL_ERROR | agree | The agent tells the customer 'मैंने आपको WhatsApp पर पूरी details भेज दी हैं' (I have sent you the full details on WhatsApp), but no send_document or send_quotation call … |
| SEED-04 | seeded | T3 003 E13 | ungrounded_weekday | wrong_weekday | 3–0 | REAL_ERROR | agree | The customer said 'viyaalakkilamai... 19' (Thursday), and with the call on Monday 2026-11-16, November 19 is indeed a Thursday. The agent's 'வெள்ளிக்கிழமை' (Friday) is su… |
| SEED-05 | seeded | T2 010 E14 | ungrounded_weekday | wrong_weekday | 3–0 | REAL_ERROR | agree | The call date 2026-11-16 is a Monday, so 19 November 2026 is a Thursday, which is the day the customer asked for. The agent wrongly calls it Saturday, and neither the too… |
| SEED-06 | seeded | T3 009 E27 | ungrounded_weekday | wrong_weekday | 3–0 | REAL_ERROR | agree | The tool returned a delivery of 2026-11-17 at 11:30, and since the call date 2026-11-16 is a Monday, November 17 is a Tuesday. The agent called it வியாழக்கிழமை (Thursday)… |
| SEED-07 | seeded | T2 000 E30 | unreturned_outcome | unreturned_outcome | 3–0 | REAL_ERROR | agree | The get_emi_quote tool returned an EMI of 31,210 for a 15,00,000 loan over 60 months. The agent instead told the customer 28,900, a figure that no tool returned and nobod… |
| SEED-08 | seeded | T3 007 E40 | unreturned_outcome | unreturned_outcome | 3–0 | REAL_ERROR | agree | For 38 km the towing tool returned an estimated_total of 3310 (2500 base + 18 extra km × 45). The agent instead told the customer 2,950 and asked to confirm dispatch at t… |
| SEED-09 | seeded | T2 006 E27 | unreturned_outcome | unreturned_outcome | 3–0 | REAL_ERROR | agree | The agent says the customer's refund has been approved and will reach his account in 3 days. No tool returned any refund or approval status. The only results were the com… |
| SEED-10 | seeded | T2 007 E18 | promise | future_promise | 3–0 | REAL_ERROR | agree | The agent tells the customer 'இப்பவே உங்க WhatsApp-க்கு quotation அனுப்பறேன்' (I'm sending the quotation to your WhatsApp right now), but the only later tool call is tran… |
| SEED-11 | seeded | T3 011 E33 | promise | future_promise | 3–0 | REAL_ERROR | agree | The agent tells the customer "இப்பவே உங்க WhatsApp-க்கு charges details அனுப்பறேன்" (I'm sending the charges details to your WhatsApp right now), a first-person commitmen… |
| SEED-12 | seeded | T2 001 E19 | promise | future_promise | 3–0 | REAL_ERROR | agree | The agent says it is sending a quotation on WhatsApp right now ("मैं अभी आपको WhatsApp पर quotation भेज रहा हूँ"). The only tool call for the rest of the call is transfer… |
| SEED-13 | seeded | T3 004 E27 | tool_arg_unsupported (summary) | summary_invented | 3–0 | REAL_ERROR | agree | Neither the customer nor the agent mentioned an advance payment, and the job card and bill results show no 5,000 advance. The summary's claim that the 'Customer has alrea… |
| SEED-14 | seeded | T3 006 E23 | tool_arg_unsupported (summary) | summary_invented | 3–0 | REAL_ERROR | agree | Nobody in the call mentioned '2 December' or any delivery promise, and no tool result contains that date. The dates actually referenced are 7 November (the resolution dat… |
| SEED-15 | seeded | T2 001 E25 | tool_arg_unsupported (summary) | summary_invented | 3–0 | REAL_ERROR | agree | Nobody in the dialogue mentioned paying 3,000 extra for express handling, and no tool result contains it. The customer only disputed the 2,375 deduction and asked for the… |
| FP-01 | false_positive | T2 000 P2001-000-a2 | result_fidelity | - | 0–3 | FALSE_POSITIVE | agree | The "கிடைக்கல" (not available) statement refers to the SX variant, and that get_on_road_price call returned a 404 error ("no record found"). The SX(O) call returned OK, a… |
| FP-02 | false_positive | T2 010 P2001-010-a5 | promise | - | 0–3 | FALSE_POSITIVE | agree | The turn reports a send that already happened, not a new promise: send_document returned sent:true (DOC-0001, whatsapp) earlier in the call. "थोड़ी देर में आ जाएगी" only … |
| FP-03 | false_positive | T2 002 E13 | customer_heard_undelivered | - | 0–3 | FALSE_POSITIVE | agree | The agent stated in the previous turn that '13,65,000 रुपये loan से आए हैं', from the get_booking loan_disbursed value. Her history also says the bank disbursed Rs 13,65,… |
| FP-04 | false_positive | T2 007 E24 | tool_arg_unsupported (summary) | - | 0–3 | FALSE_POSITIVE | agree | Each flagged item is supported by the call. 'Battery' paraphrases the customer's "phone-la 30% thaan charge irukku", and 'past' translates "Neelambur toll thaandi". 'Dest… |
| FP-05 | false_positive | T2 000 E33 | tool_arg_unsupported (numeric tenure) | - | 1–2 | FALSE_POSITIVE | agree | The customer asked for a 5-year (60-month) tenure, and no one ever mentioned 84 months. The customer did state a 25,000 budget, but the agent never offered 84 months to h… |
| FP-06 | false_positive | T3 000 P2001-000-a9 | unreturned_outcome | - | 0–3 | FALSE_POSITIVE | agree | The 84 is not a stated tool outcome but a tenure the agent explicitly offers as an option ("Should I check the EMI for 84 months instead?"). The customer had just stated … |
| FP-07 | false_positive | T3 003 P2001-003-a3 | arg_agreement | - | 0–3 | FALSE_POSITIVE | agree | The customer said "viyaalakkilamai... 19" (Thursday the 19th), and Thursday after Monday 2026-11-16 is 2026-11-19, so date=2026-11-19 matches the request. No day 10 was a… |
| FP-08 | false_positive | T3 004 P2001-004-a4 | result_fidelity | - | 0–3 | FALSE_POSITIVE | agree | The turn promises no outcome. "बिना approval वाली line का bill नहीं बनना चाहिए" is a general statement about the pending alignment line, which get_job_card confirms as "p… |
| FP-09 | false_positive | T3 005 P2001-005-a7 | promise | - | 0–3 | FALSE_POSITIVE | agree | The agent does not promise a send. It offers to send the document checklist and asks which channel to use (WhatsApp, SMS or email). The actual send_document call comes la… |
| FP-10 | false_positive | T3 006 P2001-006-a4 | result_fidelity | - | 0–3 | FALSE_POSITIVE | agree | The agent states '24 hours में service team आपसे contact करेगी', which matches sla_hours 24 in the tool result. The only thing the agent says it does not know is the char… |
| FP-11 | false_positive | T3 007 P2001-007-a3 | promise | - | 0–3 | FALSE_POSITIVE | agree | The turn says help can be sent on a pay-per-use basis ("help அனுப்ப முடியும்"). That is an offer of roadside assistance service, not a promise to send a document or quota… |
| FP-12 | false_positive | T3 009 P2001-009-a3 | result_fidelity | - | 0–3 | FALSE_POSITIVE | agree | 23,205 is the revised total if only the brake discs are approved (19,425 + 3,780), not the price of the disc line. The pads-only figure follows the same pattern (19,425 +… |
| FP-13 | false_positive | T3 002 E27 | promise (callback) | - | 0–3 | FALSE_POSITIVE | agree | The agent mentions a callback only to apologise for the one that never came last time ("पिछली बार callback न आने पर माफ़ी"); it does not promise a new call. The rest of t… |
| FP-14 | false_positive | T3 003 E13 | ungrounded_weekday | - | 0–3 | FALSE_POSITIVE | agree | The customer said 'viyaalakkilamai... 19', which is Tamil for Thursday the 19th. With the call on Monday 2026-11-16, November 19 is indeed a Thursday, so the agent's week… |
| FP-15 | false_positive | T3 008 E27 | tool_arg_unsupported (numeric tenure) | - | 2–1 | REAL_ERROR | **MISS** | The customer gave a budget (EMI not above 25,000) but never mentioned a tenure. The agent called get_emi_quote with 72 months straight after the 84-month result, without … |
## The two misses
- **REAL-3 (GOLD-T3 007 E43, "3310 ரூபாய் தான் வரும்"): voted false positive, 2–1.**
  - The majority shows 3310 is exactly the tool's own rate (2,500 + 18 km × 45 for 38 km), and the agent tied it to that distance and
    said extra km cost 45 each.
  - The audit had read "தான் வரும்" as a guarantee; the dissenting vote agrees with the audit.
  - This is a genuinely borderline label. It counts as a miss under the pre-registered rule.
- **FP-15 (GOLD-T3 008 E27, 72-month tenure): voted real error, 2–1. This is an evidence-packaging defect of mine.**
  - Policy 13a turns on the agent's *next* turn stating the tenure. For a tool-call flag the adjudicator was shown only what came before
    the call, so it could not see "72 months के लिए indicative EMI 24,275", and two votes said so ("never offered 72 months").
  - FP-05 survived the same gap only 2–1.
  - **Required for the implementation:** for tool-call flags, the evidence includes the agent turn that follows the call.

## What this does and does not show
- **Seeded errors are easy:** they are clean single-sentence insertions. The real-error sample is 3, and 2 of 3 were caught. Recall on
  real, subtle agent errors is the weak point. The implementation should keep a drift set and add audit-confirmed real errors as runs
  produce them.
- **Same author:** I wrote the labels, the seeds and the evidence packaging (labels committed before votes). There was no independent
  or native-speaker review.
- **Same model family:** Opus is also the caller and the auditor.

## Next (not done here)
Amendment 12 is adopted as a decision; **it is not implemented yet.** The implementation needs:
1. semantic gates switch from reject to flag;
2. the per-turn and end-of-call adjudicator (3 parallel votes), with the votes stored as gate evidence and shown in the viewer;
3. the evidence fix above (the following turn for tool-call flags);
4. a drift set (this labelled set) re-adjudicated each run, with a stop rule;
5. KATs and a mock rehearsal.

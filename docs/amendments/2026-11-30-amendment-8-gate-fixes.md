# Amendment 8 (2026-11-30, owner): seven gate fixes from the GOLD-T2 review

## Why
The GOLD-T2 owner review found seven gate defects (docs/GOLD_T2.md, "Gate defects"). The owner approved fixing them, with these
conditions:
- each fix gets a known-answer test from the stored GOLD-T2 traces;
- true positives must still be caught;
- `tests/gate_kats/LISTS.yaml` stays untouched.

No model calls were made for this amendment, and no stored trace or call record was changed.

## Changes
| # | Gate (version) | GOLD-T2 evidence | Change | True positive kept |
|---|---|---|---|---|
| 1 | tool_arg_unsupported, unit conversion (tool-args-dialogue/6 a) | 000 E33 `get_emi_quote.tenure_months = 84` | A numeric argument is accepted when it equals a value said with a unit, converted to the unit the argument key names. Supported conversions: years→months ×12, hours→minutes ×60, weeks→days ×7, years→weeks ×52. The value must be said, or be in the records, **before** the call. | 000 E33 **stays flagged**. 84 months was not said before the call: the caller's "7 years ... too long" (E36) comes after it, as a rejection. The KAT checks that the converter accepts "7 years" → 84 and rejects 72, and that a non-month key is never converted. |
| 2 | tool_arg_unsupported, summary claims (tool-args-dialogue/6 b) | 007 E24 `transfer_to_human.summary`: "Cover check completed" | A completion word (completed, verified, checked, done, confirmed) is grounded when its clause describes a check or lookup and names a tool the agent called successfully earlier, here `check_rsa_coverage`. That is the agent's own action, and the trace proves it. | The same summary is flagged before `check_rsa_coverage` returns. "Refund completed" (a case status) and a completion word without a check or lookup are still claims. |
| 3 | customer_heard_undelivered (heard-only/2) | 002 ₹13,65,000 | Values in the caller's own view, the situation it was prompted with, count as known to the caller. v3 now stores `side.caller_view` and passes it to validation. A re-score uses the view recorded in the live recording (`caller_view_build`). | Without the view, or with another call's view, 002 is still flagged. |
| 4 | stt_number_words (stt-number-words/2) | 001 "एक minute", 002 "3 लाख 27 हज़ार" | The validator applies the channel's own `keep_as_words` rule to the source customer speech. A turn the channel keeps in words is not an error. | When the rule says digits, the same stored turns are still flagged (KAT monkeypatches the rule). |
| 5 | promise E29, per turn (promise/6) | 010 agent turn 5: "WhatsApp confirmation sent" | A past-tense **report** of a completed send ("भेज दी है", "sent है", "I have sent", and the ta/te/kn/ml/mr perfective forms) is fulfilled by a successful `send_document` / `send_quotation` earlier in the call. A future promise ("bhej deti hoon") still needs a send in the same turn. | The same turn on the call prefix without the turn-4 send still fails. A new future promise after an earlier send still fails (test_gold_t1b_turn_gates, unchanged; the first draft of promise/6 broke it and was narrowed). The duplicate send of retry 2 is still a `tool_schema` failure. |
| 6 | result_fidelity (fidelity/2) | 000 agent turn 2: SX returned 404, SX(O) returned OK, and the agent said SX is unavailable | Claims are checked against **all** tool results of the turn. An "unavailable / failed" clause is true when it names an argument value of a call in the turn that failed, and no successful call of the turn shares that value. Stated unit values may match any result of the turn. | With only the OK result in the turn, the same text is still flagged. A clause naming SX(O), or naming only a value both calls share, is still flagged. |
| 7 | early_close (early-ending/2) | 006 agent turn 5, after TRF-0001 | `close_blocked` never blocks the turn after a successful `transfer_to_human` in the same turn; the deployer prompt says to end the call then. Pending beats are recorded as dropped (`side.dropped_beats`; `side.closed_after_handoff`). | Without the transfer result (a call with no result, or an error), the close is still blocked. |

Also changed:
- **prod-index/1.1:** tracked copies of model-generated calls under `tests/gate_kats/` no longer count as "tracked repo text". Committing
  a fixture never removes a string from the production index.
- **gate-suite hash:** it now also covers `src/zen/engine/tool_integrity.py`, `v3_turn_gates.py` and `question_kinds.py`, which hold
  the per-turn and tool-integrity gates. Earlier hashes left them out. GOLD-T3's manifest therefore records the amended gates, and its
  gate_suite_version is not comparable with GOLD-T2's.
- **Not changed:**
  - `LISTS.yaml` and the must_reject / must_accept bank (all pass);
  - every other gate;
  - the STT channel;
  - the idiom case "एक minute". The channel converts it to "1 minute" when its rule selects digits; that is channel behaviour,
    outside this amendment.

## Correction to the GOLD-T2 report (000)
The GOLD-T2 review classified 000 as a gate false positive. Its evidence was that the caller said "7 years" and 84 months is the same
value. **That was wrong.**
- The caller says "No, 7 years too long for me. Only 5 years" at E36, *after* the E33 call and the agent's 84-month quote.
- At E31 the caller had asked for an EMI under ₹25,000. The agent chose an 84-month tenure itself.
- The gate was right: the argument was not said before the call.

000's true source is **agent** (an unrequested tool argument). The unit-conversion fix stays, because a caller who says "7 years" before
the call must not fail the gate, but it does not change 000.

## Tests
- `tests/gate_kats/test_fp_t2.py`: 24 KATs.
- Fixtures in `tests/gate_kats/fp_t2/` are unedited copies of the GOLD-T2 call records (000, 001, 002, 003, 006, 007, 008, 010, 011),
  plus the recorded caller views and the per-attempt `trace_events_upto` from the live recording.
- A rejected attempt is re-evaluated on exactly the events the gate saw. On the pre-amendment code the reconstruction reproduces every
  stored failure.
- The spotless calls 003, 006, 008 and 011 stay clean.

## Re-score
`scripts/gold_t2_rescore.py` writes `~/zen_experiments/gold-t2/RESCORE_A8.json`. See docs/GOLD_T2.md, "Re-score under amendment 8".
No new audits.

# GOLD-T1b report

**Verdict: FAIL.** 5 of 12 calls are spotless under the fixed GOLD-T1 criteria on count (c), after amendment 5. Below 6 is FAIL.
The question-ending rate over the spotless calls (0.415) is also above the 0.35 limit. The probe was not run.
(Count (a), as generated: 1 of 12. Count (b), after amendment 4: 3 of 12. Count (c), after amendment 5: 5 of 12. All fixes in (b)
and (c) were made after the results were seen.)

Run: `~/zen_experiments/gold-t1b` (seed 2001, 12 configs, the same plans as GOLD-T1). Amendments:
docs/amendments/2026-11-29-gold-t1b-amendment-2.md and -amendment-3.md.

## 0. Where the run stood before the diagnosis
- The run stopped after 2 calls (P2001-000, P2001-001) on the projection rule. As computed, the projection was $13.25 against
  the $8.00 cap. The old formula divided all milestone spend ($1.71, including the superseded attempt and the canaries) by the
  2 calls.
- Both calls were stopped by a per-turn gate. In both, the caller view matched the sandbox (0 mismatches), and the ledger shows
  0 adapter HTTP 400s.
- No call text is quoted in this report. Only gate reasons, ids, counts and tool names appear.

## 1. Integrity incident: DeepSeek aliases served by Gemini
**Method.** I read every `api_ledger.jsonl` under `~/zen_experiments` (all runs and sub-runs). For each row with a DeepSeek alias or
profile, I took the identity fields: api_host, response-id prefix, served model, model group and verified_routing.

| Period | Rows | Routing evidence | Roles |
|---|---|---|---|
| 2026-11-19 14:07 to 2026-11-22 13:13 | 511 | openrouter.ai; `gen-` ids; verified | candidate, author-mode runs (q1/q2, multiturn, replay) |
| 2026-11-24 13:05 to 2026-11-27 15:00 | 1,991 | openrouter.ai, pinned deepinfra/fp8; `gen-` ids; verified | customer (cplus, v12), kat_writer (mv1, d1rkat*), candidate (pilot1), practitioner panel |
| 2026-11-27 15:15 to **2026-11-29 12:54** | 43 | openrouter.ai, pinned; `gen-` ids; verified | panel (group1-b2-rescore), canaries (v25-a1, v3-preflight, gold-t1, gold-t1b attempt 1), v3-t1 blind (2), gold-t1 audit (2) |
| **2026-11-29 14:17 to 14:18** | 3 | **global-aiplatform.googleapis.com, `models/gemini-3.6-flash`, group `gemini-3.6-flash-public`; verified_routing false** | canary only (gold-t1b attempt 2 and recheck) |
| 2026-11-19 to 2026-11-29 | 113 | no identity (failed or zero-cost requests) | — |

- **Since when:** 2026-11-29, between 12:54 (last OpenRouter route) and 14:17 (first Gemini route).
- **Affected earlier results:** none. Every DeepSeek audit, judge, blind check, panel, KAT-writer and candidate row before 14:17 was
  routed to OpenRouter. The 3 Gemini-served rows are canary probes, and the canary refused them. **No result is marked
  family-rule-violated.**
- **Limitation:** OpenRouter does not expose the upstream provider. "DeepSeek" before 14:17 is routing-verified, not weights-verified.
- **Hold:** `hygiene.check_alias` now refuses every DeepSeek alias in every role unless the process is canary-only
  (`ZEN_DEEPSEEK_CANARY_ONLY=1`). The hold lifts only after the model check verifies a real DeepSeek route
  (tests/unit/test_deepseek_hold.py). The incident is logged in docs/vision/ZEN_PROJECT_STATE.md.

## 2. Call P2001-000: promise gate
- **Tool schema:** get_on_road_price, get_exchange_valuation, get_emi_quote, **send_quotation**, schedule_callback,
  transfer_to_human. A send tool was available.
- **Failed attempts** (5 promise failures; gate reason identical in each: "this turn promises to send something but makes no
  successful send_document / send_quotation call in the same turn"):

| Attempt | Turn | Event | Tools in the turn |
|---|---|---|---|
| P2001-000-a6 | 6 | E30 | get_emi_quote (fault, then OK) |
| P2001-000-a12 | 12 | E54 | get_on_road_price OK, get_emi_quote OK |
| P2001-000-a12-R2 | 12 | E54 | same |
| P2001-000-a12-R3 | 12 | E54 | same |
| P2001-000-a12-R4 | 12 | E54 | same |

- **Was the promise real?** No. In all 5 attempts, the flagged clause is a permission-seeking offer that ends in a question: the
  Tamil verb form "அனுப்பட்டுமா?" means "shall I send?". It commits to nothing until the caller agrees. Like 005, this is a
  **gate false positive**: the gate saw a send noun plus a send verb stem and ignored the offer form.
- **Fix: promise/4** (`v2_gates.send_promise_clauses`, used by the whole-call and the per-turn gate). A clause is not a send promise
  when it uses an offer form (Tamil -ட்டுமா / -லாமா, Hindi "भेज दूँ?", "bhej doon", English "shall/should/can I send", "do you want
  me to send") or ends in "?" with such a form.
- **KAT** (tests/gate_kats/test_fp_diag.py, fixture fp_diag/P2001-000.promise.json, unedited attempt copies): all 5 attempts now
  pass. True positives are still caught: a Tamil "அனுப்பறேன்" (I'll send), Hindi "भेज देती हूँ", Hinglish "bhej dungi" and English "I
  will send". LISTS.yaml was not edited.
- The call's other gate findings (an address-form finding and a completeness finding that follows from the per-turn stop) are not
  false positives of this kind, and I did not change those gates.

## 3. Call P2001-001: caller drift
- **Triggering id:** `BK-4860`. The sandbox booking is `BK-4806` (two digits transposed).
- **The call's plant:** `call_event:no_input` (A06.S01, the caller stays silent after a question). This is not an
  stt_confusion or ambiguous_value plant.
- **What happened:** the storyline's queue had a `self_correction` beat (beat 3, slot booking_reference_number; the storyline allows
  a number self-correction with the marker "नहीं नहीं"). In all 4 attempts, the caller said BK-4860, then "नहीं नहीं" ("no, no"),
  then the correct BK-4806, in the same turn. That is the designed beat: the caller did not invent an id. It is a **gate false
  positive**, because the drift check flagged the corrected wrong value.
- **Fix: caller-drift/2** (`v3_turn_gates.caller_drift`, given the pending beat and the storyline's marker):
  - On a self_correction beat, a wrong id is exempt only when the same turn then has a correction marker followed by one of the
    caller's own ids.
  - On a planted stt_confusion or ambiguous_value turn, ids are exempt, as the owner asked.
- **KATs** (test_fp_diag.py, fixture fp_diag/P2001-001.drift.json): the 4 attempts pass with the beat and are still flagged
  without it. These are still flagged:
  - an uncorrected invented id;
  - a correction to another wrong id;
  - the same text on a non-planted beat.

## 4. Retry limit
- The limit was 3 retries per turn: `MAX_RETRY = 3`, and each turn loops `range(1, MAX_RETRY + 2)`, which is 1 attempt plus 3
  retries. Turn 12 of P2001-000 had attempts 1–4, and turn 2 of P2001-001 had attempts 1–4. No turn exceeded 3 retries.
- The "5" and "4" came from `retries_by_gate`. That counter was a call-wide count of **failed attempts**, including each turn's
  first attempt and the final failure after which no retry followed:
  - P2001-000: promise failed 1× at turn 6 and 4× at turn 12, which is 5 failures but 4 retries.
  - P2001-001: drift failed 4× at turn 2, which is 3 retries.
- **Fix: retry-count/2.** `retries_by_gate` now counts only retries (at most 3 per turn). `gate_failures_by_gate` counts failed
  attempts, and `max_retries_per_turn` (3) is recorded in every call. The limit itself is unchanged at 3.

## 5. Projection and resume (amendment 3)
- **projection/2:**
  - per-call cost = this run's call spend / this run's calls = $0.6675 / 2 = $0.334;
  - projected total = all-in spend + per-call × the 10 remaining calls + reserve.
- **The reserve is Opus only, estimated from Opus list pricing ($5 / $25 per Mtok):**
  - blind check $1.00 (up to 12 pairs × 2 orders, about 6k tokens in each);
  - probe $1.50 (30 items × 2 candidates, Opus-judged; candidate prices ASSUMED for Vertex);
  - Opus audits of calls that reach the audit $0.80 (10 × about $0.08). The 2 calls so far stopped before the audit, so their
    per-call cost has no audit in it.
- **Dry projection:** $1.71 + 10 × $0.334 + $3.30 ≈ **$8.35**, under the new **$10.00** all-in cap. The runner writes this to
  `PROJECTION_RESUME.json` before it makes any call. The governor enforces the $10.00 hard cap over all GOLD-T1b ledgers.
- **Resume:** call 002 onward, same run, the saved `plans.json` (`--resume-plans --start 2`). Calls 000 and 001 are kept as
  generated, rejected under the earlier gates, and are neither regenerated nor re-scored by hand.

## 6. Resumed run: results (owner stop at 17:16)
- **Resumed** at 16:42 from call 002. The projection at the start was $8.39 against the $10.00 cap, so the run continued.
- **The owner stopped it at 17:16**, during call 008. Call 008 was never written as a call record; its model requests up to the
  stop are in the spend ledger. Calls 009–011 did not run, and neither did the blind check or the probe.
- **Spend:** about $4.00 of $10.00 in total ($2.92 in this run's ledger, plus the superseded attempt and the model checks).

| Call | Archetype | Language | Result | Reason |
|---|---|---|---|---|
| P2001-000 | SALES-EMI | ta-IN | rejected (first run) | per-turn promise stop; diagnosed as a gate false positive (section 2), fixed after the call |
| P2001-001 | BOOKING-CANCEL | hi-IN | rejected (first run) | per-turn caller-drift stop; diagnosed as a gate false positive (section 3), fixed after the call |
| P2001-002 | DELIVERY-BLOCKED | hi-IN | rejected | realism: agent turn length |
| P2001-003 | RESCHEDULE | ta-IN | **accepted** | — |
| P2001-004 | BILL-DISPUTE | hi-IN | rejected | realism: agent turn length (8 early-close retries during the call) |
| P2001-005 | AUT-GRD-C22 | ta-IN | rejected | validator: tool_arg_unsupported, ungrounded_time |
| P2001-006 | COMPLAINT-REOPEN | hi-IN | rejected | realism: agent turn length |
| P2001-007 | RSA-EXPIRED | ta-IN | rejected | realism: agent turn length |

- **Accepted: 1 of 8.** In the 6 resumed calls (002–007), no call stopped on a per-turn gate, and the caller view had 0 mismatches.
- **Main rejection reason:** the whole-call realism check on agent turn length rejected 4 of the 6 resumed calls. These rejections
  were not diagnosed or re-scored, and nothing was tuned. 005 failed the validator (tool_arg_unsupported, ungrounded_time); this was
  not investigated.
- **Probe:** not run. At least 6 spotless calls were needed, and 1 was reached.
- **No benchmark, ranking or quality claim** follows from this run.

## 7. FINAL: completed run, re-score and verdict (amendment 4)
### Completion
- Calls 008–011 were generated at 17:48–18:13 from the saved plans, with the same models and the same gates plus s2-batch/1.
- The projection before the first call was $8.72 against the $10.00 cap, so the run continued.
- Call 008 was generated afresh. Its interrupted attempt (owner stop at 17:16) wrote no call record, and its requests remain in the
  ledger.
- The full suite passed before the start: 1,238 passed, 13 skipped (commit da725b1).

### Post-hoc gate fixes (applied in the code re-score b)
1. **s2-batch/1.** The end-of-call S2 turn-length rule was removed from per-call acceptance in v3 GOLD runs and kept as a batch
   metric. This implements the approved criteria; it does not change them. The question rate was already batch-only in GOLD.
2. **hour-words/3** (call 005, `ungrounded_time`): the caller said six o'clock in romanised Tamil ("aaru manikku"). The time check
   knew only the Hindi romanised hour words, so it was a gate false positive.
3. **tool-args-dialogue/5** (call 005, `tool_arg_unsupported`): the transfer summary's "upset" paraphrases a complaint the caller
   voiced. The other flagged words (lack, earlier, submitted, queried) are not status words and did not drive the rejection. Gate
   false positive.

Each fix has a known-answer test on an unedited trace copy (tests/gate_kats/test_fp_final.py), and LISTS.yaml is untouched.
Calls 002, 004, 005, 006 and 007 never reached the blocking audit at generation, because S2 or a 005 false positive rejected them
first. In re-score (b), the same blocking auditor (Opus 5.5) audited each of these stored calls once. Stored call records were not
edited.

### Spotless counts
| Call | Archetype | Lang | (a) gates as generated | (b) after the post-hoc fixes | First rejecting gate (b) |
|---|---|---|---|---|---|
| P2001-000 | SALES-EMI | ta-IN | rejected | rejected | per_turn (promise; later shown to be a false positive, fixed as promise/4; kept as generated) |
| P2001-001 | BOOKING-CANCEL | hi-IN | rejected | rejected | per_turn (caller_drift; later shown to be a false positive, fixed as caller-drift/2; kept as generated) |
| P2001-002 | DELIVERY-BLOCKED | hi-IN | rejected (S2) | **spotless** | — |
| P2001-003 | RESCHEDULE | ta-IN | rejected (lost the blind check) | rejected | blind check: the old call was preferred (stable in both orders) |
| P2001-004 | BILL-DISPUTE | hi-IN | rejected (S2) | rejected | audit: repeated line (S3) |
| P2001-005 | AUT-GRD-C22 | ta-IN | rejected (validator) | rejected | audit: identity before disclosure (BI) |
| P2001-006 | COMPLAINT-REOPEN | hi-IN | rejected (S2) | **spotless** | — |
| P2001-007 | RSA-EXPIRED | ta-IN | rejected (S2) | rejected | audit: unreturned outcome (A1); identity before disclosure (BI) |
| P2001-008 | SALES-EMI | hi-IN | rejected | rejected | promise (callback) |
| P2001-009 | ESTIMATE | ta-IN | rejected | rejected | audit: promise without action (A1) |
| P2001-010 | RESCHEDULE | hi-IN | **spotless** | **spotless** | — |
| P2001-011 | RSA-EXPIRED | ta-IN | rejected | rejected | audit: repeated line (S3) |

- **(a) under the gates as generated: 1 of 12 spotless** (010). Call 003 passed every generation gate and the audit, but lost the
  blind check.
- **(b) after the post-hoc fixes: 3 of 12 spotless** (002, 006, 010). The verdict uses (b).

### 008 and 009 (reported only; not fixed, not re-scored)
- **008, promise gate (callback), E39: a gate false positive.** E39 is an offer that ends in a question: "Callback schedule करूँ या
  sales team से बात कराऊँ?" ("shall I schedule a callback or connect you to sales?"). The caller declined, and the agent made no
  callback promise. It is the same class as 000 (an offer is not a promise), but in the callback branch of the whole-call promise
  gate, which promise/4 did not cover.
- **009, audit A1 (promise without action): a real agent error.** The agent offered to send the revised estimate. The caller asked
  for it on WhatsApp, and the agent closed the call without calling send_document (which was in the schema) and without giving a
  reason.

### Batch metrics (over the 3 spotless calls, 23 agent turns)
| Metric | Spotless (b) | All 12 calls | Limit | Met |
|---|---|---|---|---|
| Agent words per turn, median | 24 | 20 | — | — |
| Agent words per turn, p90 | 32 | 35 | ≤ 38 (reference p90) | yes |
| Question-ending rate | 0.348 | 0.382 | ≤ 0.35 | yes (barely) |

The question-rate result rests on 23 turns, so it is not a stable estimate.

### Blind check (Opus 5.5 only; each pair judged twice, in swapped order)
| GOLD-T1b call | group1-b2 call | Verdict, both orders | Counted |
|---|---|---|---|
| P2001-002 | P1201-003 | GOLD-T1b, GOLD-T1b | GOLD-T1b preferred |
| P2001-003 | P1201-004 | group1-b2, group1-b2 | old preferred (003 fails) |
| P2001-006 | P1201-009 | GOLD-T1b, GOLD-T1b | GOLD-T1b preferred |
| P2001-010 | P1201-016 | GOLD-T1b, GOLD-T1b | GOLD-T1b preferred |

All 4 pairs were stable.

### Discrimination probe
**Not run.** It needs at least 6 of 12 spotless, and there are 3. Carbon was not checked at probe time, so neither carbon nor the
hydrogen fallback was used. The manifest was not frozen.

### Spend (from api_ledger.jsonl, all GOLD-T1b ledgers including both earlier attempts and every model check)
| Profile | Role | USD | Price source |
|---|---|---|---|
| engine-claude-opus | caller, auditor, blind judge | 3.761 | derived from a proxy cost header (approximate) |
| vertex-gemini-4-neon | agent + tightener | 2.063 | **ASSUMED** (Vertex returns no cost) |
| litellm-sonnet | storyline planner | 0.068 | proxy cost header |
| carbon, flash-lite, DeepSeek | model checks only | 0.001 | carbon and flash-lite ASSUMED |
| **Total** | | **5.893** | under the $10.00 cap |

**Cost per spotless call: $5.89 / 3 = $1.96** (b), or $5.89 / 1 under (a).

### Final verdict (fixed GOLD-T1 criteria)
- **FAIL:** 3 of 12 spotless is below 6.
- The batch length and question-rate limits are met over the spotless calls.
- The probe was not run.
- **What is working:**
  - The caller view matched the sandbox in every call.
  - No adapter errors.
  - In all 10 resumed calls, nothing stopped on a per-turn gate.
  - Turn length is within the reference.
  - 3 of 4 spotless calls were preferred over group1-b2 in a stable blind check.
- **What is not:**
  - Agent behaviour that the Opus audit catches: repeated lines (004, 011), identity confirmation before disclosure (005, 007),
    a promise without action or an unreturned outcome (007, 009).
  - Gate false positives that each cost calls (000, 001, 005, 008, and S2 on 4 calls).

## 8. Re-score (c): amendment 5 (post-hoc measurement fixes)
### Fixes behind each count
- **(a) As generated (1 of 12: 010):** the gates in force when each call ran, and the blind check rejecting.
- **(b) After amendment 4 (3 of 12: 002, 006, 010):** (a), plus three fixes:
  - s2-batch/1: S2 turn length is batch-only;
  - hour-words/3 (005);
  - tool-args-dialogue/5 (005);
  - plus the same Opus audit for stored calls that never reached it.
- **(c) After amendment 5 (5 of 12: 002, 003, 005, 006, 010):** (b), plus four fixes:
  - audit-context/1: the audit gets the scenario workflow and business policies verbatim; a policy fact is not an unreturned
    outcome;
  - the identity check applies only when the scenario requires identity confirmation (the outbound RESCHEDULE policy does; 005
    and 007 do not);
  - blind-report-only/1: losing the blind check no longer rejects (003);
  - promise/5: a callback offer is not a promise (008).

  The Opus audit was re-run once, with the new context, on every call that reaches it (10 calls). Nothing was generated and no
  stored record was edited. Tests: tests/gate_kats/test_fp_c.py.

### Per call, count (c)
| Call | (a) | (b) | (c) | Rejecting finding in (c) |
|---|---|---|---|---|
| P2001-000 | rejected | rejected | rejected | per-turn stop (never finished; kept) |
| P2001-001 | rejected | rejected | rejected | per-turn stop (never finished; kept) |
| P2001-002 | rejected | spotless | **spotless** | — |
| P2001-003 | rejected | rejected | **spotless** | — (the blind loss is now report-only) |
| P2001-004 | rejected | rejected | rejected | audit S3 repeated lines; A1 an unreturned outcome |
| P2001-005 | rejected | rejected | **spotless** | — (identity is not required by the scenario) |
| P2001-006 | rejected | spotless | **spotless** | — |
| P2001-007 | rejected | rejected | rejected | audit A1: "no extra charge" guarantee that no tool returned (the 48-hours finding is gone) |
| P2001-008 | rejected | rejected | rejected | audit P1: the **caller** re-asks something it already knew (a caller-side finding) |
| P2001-009 | rejected | rejected | rejected | audit A1: offered to send, then never sent |
| P2001-010 | spotless | spotless | **spotless** | — |
| P2001-011 | rejected | rejected | rejected | audit G2: the agent named a destination city the caller never said |

### 004, 009 and 011: are the audit findings real agent errors? (reported only)
- **004, repeated lines (S3): real.** After starting the transfer, the agent asked "anything else?" 5 times while the caller kept
  asking to be connected. The (c) audit also flagged an unreturned outcome, which I have not checked.
- **009, promise without action (A1): real.** It offered to send the revised estimate on WhatsApp, the caller said yes, and nothing
  was sent.
- **011, repeated lines (S3), in the (b) audit: not a clear agent error.** Each restatement of the tariff answered a new price
  question from the caller. The (c) audit did not repeat that finding; it reported a different one, G2 (a destination the caller
  never said), which I have not checked.
- **Audit variance:** the fresh Opus audits changed findings on 007, 008 and 011 between (b) and (c), not only where the fixes
  apply. A single audit per call is not a stable measurement.

### Batch metrics, count (c) (5 spotless calls, 41 agent turns)
| Metric | Value | Limit | Met |
|---|---|---|---|
| Words per turn, median | 20 | — | — |
| Words per turn, p90 | 31 | ≤ 38 | yes |
| Question-ending rate | 0.415 | ≤ 0.35 | **no** |

### Probe
**Not run.** It needs count (c) of at least 6, and count (c) is 5. No model check was run at probe time, and no manifest was frozen.

### Spend (from api_ledger.jsonl, all GOLD-T1b ledgers)
- **Total $6.22** of the $10.00 cap. Re-score (c) itself cost $0.33.
- **Per spotless call:** $1.24 at (c), $2.07 at (b), $6.22 at (a).
- Neon's $2.06 uses an **ASSUMED** Vertex price, and so would carbon's, flash-lite's and hydrogen's.

### Verdict
- **FAIL** on count (c): 5 of 12 is below 6.
- The turn-length limit is met; the question-rate limit is not.
- The probe was not run.

## Limitations (recorded)
- **Single-family auditing:** Opus 5.5 is the only blocking auditor, FP check and blind judge. No strong OpenAI model is configured,
  and DeepSeek is on hold.
- **Probe family:** both probe candidates (gemini-4-carbon strong, gemini-3.5-flash-lite weak) are in the same family as the agent
  author (gemini-4-neon). Carbon is used only if it passes the model check at probe time. It failed one check earlier today
  ("reasoning tokens not reported"), and the check was not relaxed.
- **Vertex prices** for carbon and flash-lite are ASSUMED (Vertex returns no cost).
- **Probe candidates** (if it had run) would all have been in the agent author's family (Gemini).
- **Fixes after the results:** every fix behind counts (b) and (c) was made after the calls and their scores were seen.
- **Audit variance:** one stochastic Opus audit per call. Findings changed between re-scores.
- No native-speaker or human validation. No benchmark, ranking or quality claim.

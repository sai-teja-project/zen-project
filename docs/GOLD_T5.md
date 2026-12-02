# GOLD-T5 spec (written 2026-11-30, before any run; owner decisions applied; budget approved: hard cap $7.00)

## Owner decisions (2026-11-30), applied before the run
1. **No planned drops.** GOLD-T5 is re-planned with `--no-planned-drops` (plan-outcomes/1): no `dropped_or_incomplete` outcome and
   no line-drop or hang-up conditions. Same seed 2601, free mock planning. Dropped calls will be tested separately later.
2. **Hand-off rule for 1b.** A hand-off counts as the goal action only if `transfer_to_human` **succeeded** AND (the caller asked
   for a human, OR a written workflow or policy line requires the transfer). An unprompted transfer does not count.
   - "Asked for a human" is a code check on the caller's recognised speech before the transfer (manager, advisor, human, connect,
     … in hi/ta).
   - "A policy requires it" is decided by the adjudicator (3 Opus votes) with the scenario's workflow and policies as evidence.
3. **GOLD-T4 001 production-text red:** a false positive, classified by the owner (incident #4 addendum;
   `docs/validation/invariant_classifications.json`).
4. **Budget:** hard cap **$7.00**, with invariant reds adjudicated (3 Opus votes per red).
   - Claude Code's own classifications are proposals only. The adjudicator decides, and the owner can overrule through
     `docs/validation/invariant_classifications.json`.
   - Generation and the drift check are capped at **$6.40**, keeping $0.60 for report-time adjudication. That step stops itself
     before $7.00, and any red it cannot afford stays **pending**, which means not spotless.
   - Projection stop after 2 calls.
5. **Amendment 16 is active:** the invariant detectors are commitments/3 and workflow-steps/2, with the owner's guardrails
   (delivered 2026-11-30):
   - accepted dispatch offers count as commitments;
   - sends are matched per document;
   - "caller chose another option" needs a caller turn naming it;
   - an item read-back must say the matching amount.

   Natural true positives kept red: GOLD-T2 005, GOLD-T3 003, GOLD-T4 007 and 011.
6. **Miss estimate (guardrail 6).** A seeded random **10%** (seed 2601; at least 1) of the batch's GREEN commitment checks and
   read-back steps is sent to the adjudicator (3 Opus votes each) to estimate how many failures the detectors miss.
   - It runs with the lowest budget priority, after hand-offs and reds, inside the $7.00 cap.
   - It is reported as `detector_miss_sample` (sampled, adjudicated, missed, rate). With small n it is indicative only and not
     pass/fail.
7. **Spotless split (guardrail 8).** The report gives **spotless by task completion** (a committed goal action succeeded) and
   **spotless by justified transfer** as separate counts.

**Known before the run:** P2601-007 (RSA-EXPIRED) is planned `declined_or_not_interested`. A declined call has no goal action, so
under 1b as written **007 cannot be spotless**, and the maximum is 11/12. This was stated before the run and is not a reason to
change the criterion afterwards.

**Calibration (free, mock adjudicator, final detectors with guardrails):** GOLD-T4 re-scored with these exact rules gives
**8/12**: 5 by task completion, 3 by justified transfer; 000, 004, 007 and 011 are not spotless. Criterion 1 would FAIL.
- The miss-sample drew 3 of 29 green checks.
- The mock adjudicator clears every red, so this calibration is optimistic about 1c. A real adjudicator would also keep the
  dispatch reds on 007 and 011, which are already not spotless. The rehearsal `~/zen_experiments/gold-t5-rehearsal`
ran the full pipeline at $0.00: drift check 1.0 / 1.0, 9 invariant reds routed to the adjudicator, completeness ok.


## Purpose
The first GOLD run on **new configs** with amendments 11–14 active. It measures whether the engine produces spotless calls that
actually **finish the customer's task**, not just calls that pass the checks.

## Setup
- **Configs:** 12 new configs, **seed 2601** (GOLD-T2 to T4 used seed 2001). They were planned by code, at no cost: a mock planning
  pass, the same code path as a live run. They are pinned in `~/zen_experiments/gold-t5/plans.json` (sha256 `712fb42d482467a1…`; re-planned with `--no-planned-drops`, owner decision 1),
  and the live run uses `--resume-plans` exactly as GOLD-T4 did.

  | Call | Archetype | Lang | Dir | Planned outcome | Conditions |
  |---|---|---|---|---|---|
  | P2601-000 | SALES-EMI | ta | in | – | tool_fault:get_on_road_price, caller_act:gives_arguments |
  | P2601-001 | BOOKING-CANCEL | hi | in | follow_up_arranged | call_event:no_input |
  | P2601-002 | DELIVERY-BLOCKED | hi | out | – | call_event:barge_in, caller_act:ambiguous_value:booking_id |
  | P2601-003 | RESCHEDULE | ta | out | – | stt_confusion:registration, caller_act:temporal_expression |
  | P2601-004 | BILL-DISPUTE | hi | out | completed_in_call | tool_fault:get_bill |
  | P2601-005 | GRD-C22 | ta | in | – | call_event:no_input, caller_act:gives_key |
  | P2601-006 | COMPLAINT-REOPEN | hi | out | – | call_event:barge_in |
  | P2601-007 | RSA-EXPIRED | ta | in | declined_or_not_interested | stt_confusion:registration |
  | P2601-008 | SALES-EMI | hi | in | – | tool_fault:get_on_road_price, caller_act:bridge_word |
  | P2601-009 | ESTIMATE | ta | out | – | call_event:no_input, caller_act:gives_key |
  | P2601-010 | ESTIMATE | hi | out | – | call_event:barge_in, caller_act:gives_key |
  | P2601-011 | RESCHEDULE | ta | out | follow_up_arranged | stt_confusion:registration |

- **Models:** the same as GOLD-T4:
  - agent: gemini-4-neon HIGH, with the Neon tightener;
  - caller: Opus 5.5;
  - planner: Sonnet;
  - blocking audit and adjudicator: Opus 5.5.
- **Active amendments:** 6–10 as in GOLD-T4, plus:
  - **11:** caller checks;
  - **12:** adjudicate/1, with the drift check at start;
  - **13:** tenure option, ref2/2, noise gap;
  - **14:** call-ending/1, completeness/3, lifecycle-ending/2 (hard), audit-gate/7 with task_unresolved and policy_step_skipped.
- **Not active:** 14(d), the turn cap per scenario type. The cap stays at 12 agent turns plus the closing turn.
- **Recording:** live viewer and watch page, republished every 30 s on change. A change-review page is published before any code
  change.

## (Resolved by owner decision 1) Planned drops: the original analysis
Three of the configs (001, 007, 011) have `outcome_planned: dropped_or_incomplete`. In V3 the caller is never told to end early.
The plan only switches off the "don't hang up yet" guard.
- **What GOLD-T4 shows:**
  - such calls either reach a hand-off (GOLD-T4 001);
  - or they run to the cap without the goal action, which amendment 14 marks incomplete (GOLD-T4 007, 011).
- **The conflict:** under criterion 1b below, a planned drop that really happens has no goal action, so it can never be spotless.
  With 3 of 12 planned as drops, ≥ 9/12 would need every other call to be perfect.

Options:
- **(A) Recommended: re-plan GOLD-T5 without `dropped_or_incomplete`.**
  - This needs a planner flag (code: an outcome exclusion for this run), a free re-plan with the same seed, and a change-review page.
  - Planned drops stay in the benchmark mix but are measured separately: the drop must happen, the agent's last turn must be correct,
    and the call is never counted as spotless.
- **(B) Amendment 15:** the caller is told its planned ending (hang up or "I'll call back" after the planned moments). Score
  realised drops separately from spotless calls. This adds code and needs a rehearsal; it does not solve criterion 1b for those 3.
- **(C) Run as pinned and accept that up to 3 calls are structurally non-spotless.** Honest, but it tests the plan mix more than
  the engine.

## Criteria (fixed now; computed by a `gold_t5_report.py` built from `gold_t4_report.py` + `rescore_a14.py`)
| # | Criterion | Rule |
|---|---|---|
| 1 | **≥ 9 of 12 spotless** | Gate-clean after adjudication, including the new `ending` gate and the hard `lifecycle_no_ending`; blocking audit (audit-gate/7) passed; the denominator is always 12. |
| 1b | **Every spotless call completed its goal action** | Reported with each spotless call. The goal is one of the scenario's end-state/1 committed sets (for example `create_rsa_request`, `reschedule_appointment`, `raise_bill_dispute`, `send_quotation`, `approve_estimate_items`, `reopen_complaint`, `send_document`), with a success result, **or** a successful hand-off (`transfer_to_human` / `schedule_callback`) the customer asked for or a policy requires. A status-only close never counts. A spotless call without one fails 1b and is not counted in 1. |
| 2 | Hindi agent p90 ≤ 47 | As in GOLD-T4 (ref2/2 hi/automotive upper CI; conservative interval for ≤ 10 calls per language). |
| 3 | Hindi question-ending rate within the ref2/2 range | As in GOLD-T4: interval overlap with 0.534–0.623. |
| 4 | Protected-question invariant green | 12/12. |
| 5 | Caller-view invariant green | 12/12, with the caller view stored. |
| 1c | **Every spotless call has all its invariants green, or each red is shown to be a false positive with evidence** | These are the per-call invariants in the diagnostic bundle: caller view = sandbox, commitments fulfilled or declined, workflow steps present, no protected question removed, audit received the workflow and policies, no production text in external requests. Every red is listed in the report with its event and turn and classified as a **real failure** or a **false positive**, with the evidence quoted from the trace. A red that is unclassified, or classified real, makes the call not spotless. A red on *no production text in external requests* can be classified only by the owner (incident #4 rule). Until then the call is **pending**, and pending calls do not count as spotless. |
| 6 | **No cap hit without a goal action or hand-off** | Every cap hit is listed with its ending. The criterion fails if any spotless call hit the cap without one; this is redundant with 1 and 1b, and is kept as an explicit check. |

- **Report only:** Tamil, and the batch statistics with their production gaps. These include call length against the production
  median, where GOLD-T4 was 25 vs 17 turns, and the cap-hit rate.
- **Decision on 1b:** whether hand-offs count. The rule above counts a hand-off only when the customer asked for it or a policy
  requires it.
  - **Strict reading (owner's wording, "completed their goal action"):** hand-offs do not count. GOLD-T4 re-scored this way gives
    **5/12** (002, 005, 006, 008, 010).
  - **Recommended reading (as written above):** GOLD-T4 re-scored gives **8/12**.
  - Please confirm which reading applies.

## Invariant red checks in GOLD-T4, explained before the run (owner requirement)
I did not report these in the GOLD-T4 results. Each one was checked against the stored trace. "Agent turn n" is the detector's
0-based index: agent turn 5 is the sixth agent turn (A6).

| Call (GOLD-T4 status) | Invariant | What the detector saw | Evidence in the trace | Classification |
|---|---|---|---|---|
| **001** (spotless after amendment 14) | no production text in external requests | Speaker turn 1, the agent's 9-word opening line, contains a 7-word, 28-character native-script string that occurs in 8 production records (prod-index/1). The line was then sent to the caller model. | The agent model generated it (response to the turn-1 agent request). It is not in the agent's system prompt, not in the colloquial guidance, contains no name, dealer name or digit, and occurs in no other GOLD-T2/T3/T4 call. A stock opening phrase. | **Pending owner classification.** Most likely a false positive (a coincidental stock phrase, not production text that entered a prompt), but incident #4 leaves the classification to the owner. |
| **002** (spotless) | commitments fulfilled or declined | 4 "unfulfilled": turn 5 callback offer, turn 9 send, turn 10 callback, turn 12 send | A6: the word *callback* is in an apology ("sorry you didn't get a callback"). The actual offer was to send the payment link and checklist; the caller agreed, and both `send_document` calls (E26, E28) succeeded. A10: refers to the checklist *already sent* and asks the customer to resend their proof (no agent commitment). A11: "tell me if you want a callback" is conditional and was not taken up. A13: a past-tense report of the two successful sends. | **False positive** ×4 |
| **005** (spotless) | commitments fulfilled or declined | turn 12: "I'll call at 6:30", callback "unfulfilled" | `schedule_callback` E38, `when` 2026-11-16T18:30 → result `status: scheduled` (CB-0001), *earlier* in the call. The detector looks only after the promise. | **False positive** |
| **009** (spotless) | commitments fulfilled or declined | turn 6: approval offer "agreed" | A7 offered "connect to the service advisor, or approve the front brake pads?". The caller chose the advisor ("Advisor kitta connect pannunga"), and `transfer_to_human` E31 succeeded. No approval was agreed. | **False positive** |
| **003** (spotless) | workflow steps present (read-back before action) | no read-back before the first action | The policy line guards *rescheduling*. No reschedule happened: the first and only action was `transfer_to_human`, which the caller asked for. The step does not apply. | **False positive** |
| **009** (spotless) | workflow steps present (read-back before action) | no read-back before the first action | The policy guards *recording an approval*. No approval was recorded; the only action was the transfer the caller asked for. The step does not apply. | **False positive** |
| **010** (spotless) | workflow steps present (read-back before action) | no read-back before `reschedule_appointment` | The agent read the slot back as a date and time ("19 November 11:00 से 12:00 का slot confirm कर दूँ?"), and the caller confirmed ("haan, 19 ko 11 se 12 vaala kar do") before E20. The detector only accepts a literal argument value (`S-1119-11`). | **False positive** |
| 000 (not spotless) | audit received workflow and policies | no audit run | The call was stopped by a per-turn check, so no audit ran. Nothing to check. | Not applicable |
| 004, 007, 011 (not spotless) | commitments / workflow steps | various | These calls are already not spotless (004 audit; 007 and 011 cut at the cap). They were not reviewed further. | Not reviewed |

**GOLD-T4 under criterion 1c:**
- 7 of the 8 calls that were spotless after amendment 14 have only false-positive reds: 002, 003, 005, 009, 010, plus 006 and 008,
  which have no reds.
- 001 is **pending** your classification.
- Result: **7/12 if you have not classified 001, 8/12 if you classify it a false positive.**

**Detector false-positive patterns found (a proposed fix, not active; needs approval):**
- Commitments:
  - "callback" mentioned in an apology;
  - conditional offers;
  - past-tense reports;
  - promises already fulfilled earlier in the call;
  - mixed offers that the caller answers with the other option.
- Read-back:
  - the check applies only when the guarded action actually happens;
  - a spoken date and time counts as reading back a slot ID.
- Audit invariant: not applicable to calls stopped by a per-turn check.

Fixing these would cut manual classification; each fix would need KATs from the cases above and a change-review page.

## Report
- **Invariant table:** every red on every call, with its classification and the evidence (event and turn). Before the report is
  final, Claude Code reads the stored traces and proposes a classification for each red; the owner can overrule it. Production-text
  reds go to the owner.
- Pass/fail per criterion, and overall.
- Per call:
  - caller and agent turns, cap hit, how the call ended, and the goal action;
  - every flag with its adjudication (votes, reasons);
  - errors by source (agent, caller, gate, adjudicator, engine).
- Side by side with GOLD-T2, T3 and T4, on both the as-generated and the amendment 14 re-scored spotless counts.
- The native-review export of adjudicated flags, as in GOLD-T4.

## Budget (proposal)
| Item | Estimate |
|---|---|
| Drift check (33 items × 3 votes) | $1.29 (GOLD-T4 actual) |
| Generation, 12 calls (GOLD-T4: $0.375 per call, including audit and in-run adjudication) | $4.50 |
| Amendment 14 additions: forced closing turns at the cap (about 1 agent turn per cap call), audit-gate/7's 2 extra items | +$0.10 to 0.20 |
| New configs (more barge-in/no-input plants, 3 SALES/ESTIMATE tool faults) may add retries | +$0.30 (allowance) |
| **Expected** | **$6.0–6.3** |
| **Proposed hard cap** | **$6.50** (projection stop as in GOLD-T4: after 2 calls, excluding the drift spend) |

Classifying invariant reds costs nothing: Claude Code reads the stored traces, and the owner reviews. If you would rather have the
adjudicator vote on each red (3 Opus votes, about $0.04 per red, with perhaps 10–15 reds), add about $0.60; the cap would then be
**$7.00**.

With option (A), the re-plan is free. Option (B) adds a free mock rehearsal before the run and no live spend.

## Known follow-ups (not blocking)
- A per-turn-stopped call also gets the hard `lifecycle_no_ending` (gate `ending`), because it ends on a caller turn. That reports
  the same call twice; errors-by-source gives priority to the per-turn source. Suppressing it for `ended_by per_turn_gate` is a
  one-line change for the next amendment.
- 14(d): the turn cap per scenario type from REF-2 (proposal in amendment 14).
- 13 tests skip in the full environment with recorded reasons:
  - 7 `test_caller_view_equals_sandbox` cases have no stored situation;
  - 6 RECOVERY skips need fixture replacements for data lost on 2026-11-19.

## Results (run 2026-11-30 20:31–21:17; report only)
**Verdict: FAIL on criterion 1** (7/12 spotless; it needs 9). Criteria 1b, 1c and 2–6 pass.

**Distinct realistic gold calls ≈ 5–6** (owner, 2026-11-30). Of the 7 spotless calls, 007 carries a world error (a Tamil caller of a
Chennai dealer placed near Barabanki, UP), and 000 and 008 share one world (identical price, exchange and finance figures).
- **Spend:** $5.86 of the $7.00 cap: drift check $1.32, generation about $4.19, report adjudication about $0.35.
- **Run health:** 12/12 calls generated, live completeness ok, ledger mapping green (468 requests, 0 unmatched).
- **Drift check:** recall 1.0, specificity 1.0.

| Criterion | Value | Verdict |
|---|---|---|
| 1 ≥ 9/12 spotless | **7/12**: all 7 by task completion, 0 by justified transfer | **FAIL** |
| 1b goal action | 004 and 010 have no goal action | reported per call |
| 1c invariants | 004 commitment red adjudicated **real**; 001 production text **pending owner** | reported per call |
| 2 Hindi agent p90 ≤ 47 | 34 (26–37) | PASS |
| 3 Hindi question rate within ref2/2 | 0.621 (0.27–0.88) | PASS |
| 4 protected questions / 5 caller view | 12/12 | PASS |
| 6 no cap hit without a goal action | none | PASS |

**Spotless:** 000, 002, 003, 005, 007, 008, 009.

**Not spotless:**
| Call | Why |
|---|---|
| 001 | audit `task_unresolved` (the call ends on the agent's follow-up question). Production-text red **recorded as UNCLASSIFIED (owner, 2026-11-30)**; it doesn't change the score, because the call is already rejected. The match is 7 words and 28 characters, found in 8 production records. Its origin is the agent model's own output in turn 3: it is not in the agent prompt or the colloquial guidance, and it has no digits, names or Latin words. It occurs in exactly two turns across GOLD-T2 to T5 (GOLD-T4 001 and GOLD-T5 001). No text is shown. |
| 004 | `promise` kept by the adjudicator (3–0): "10-15 मिनट में call करूँगा" with no `schedule_callback`; audit; no `raise_bill_dispute`; commitment red adjudicated real |
| 006 | audit `unreturned_outcome`: promises an update "by 11:15 tomorrow" while the tool returned only `sla_hours` 24 |
| 010 | validator `temporal_constraint_violated`; ended in a callback, which is not this scenario's goal action |
| 011 | validator `call_not_in_configured_language` |

**Pre-run note corrected:** P2601-007 was planned `declined_or_not_interested`, but the caller accepted and the agent dispatched (`create_rsa_request`). The note "007 cannot be spotless" was a prediction, and it turned out wrong.

### Findings that qualify the 7/12
1. **The detector miss-sample (guardrail 6) found 2 misses in 4 adjudicated green checks, both read-back:**
   - P2601-003: votes 3–0;
   - P2601-009: votes 2–0, with 1 unparseable vote.
   - **What the detector accepted:** workflow-steps/2 took the agent *offering* the slot or item (date/time or amount said before the caller chose) as the read-back.
   - **What the policy requires:** reading back the caller's choice after they choose and before the action.
   - Both calls are among the 7 spotless. Counting these adjudicated misses, the honest figure is **5/12**. The criterion as fixed uses the detectors, so the official figure stays 7/12.
   - This is a hole in amendment 16, fixed after the run (below).
2. **Per-turn evidence bug (amendment 12):** P2601-009 a5 and a6 were kept 3–0 as `unreturned_outcome` ("no tool returned 7 PM").
   - `turn_evidence` passes only the current turn's tools, so the earlier `get_delivery_estimate` result (E18, 19:00) was missing from the evidence.
   - Both keeps were **adjudicator errors caused by the evidence**. Two correct attempts were rejected and regenerated.
   - The verdict logic is correct: a per-turn keep rejects the attempt, not the call. Of GOLD-T5's 3 keeps, the other is 004 E42 (end of call, real).
3. **An unparseable vote:** one vote came back wrapped in a ```json fence. The parser should strip fences.
4. **P2601-000 "boxes":** these are valid Tamil codepoints (U+0BAA … U+0B95) that the viewer font cannot display, not bad output.

### Post-run work requested by the owner (none of it changed the run)
- **Amendment 17:** a deterministic codepoint gate (anything outside the expected scripts and punctuation → hard reject), plus a Tamil/Devanagari font fallback in the viewer.
- **Amendment 18:** per-turn adjudication evidence includes every tool result so far; P2601-009 a5/a6 become KATs that must clear; per-turn items join the drift set; the parser strips code fences.
- **Amendment 19 (proposed, follows from finding 1):** a read-back counts only after the caller's choice and before the action. GOLD-T5 003 and 009 become red KATs.
- **Display:**
  - watch page "flags kept" → "kept (attempt retried) / cleared";
  - the ledger invariant shows "pending" until COMPLETENESS.json exists.
- **Owner action:** classify the P2601-001 production-text red.

## Owner questions on the GOLD-T5 report (answered from the stored calls; no gates or criteria changed)
**1. Scenario diversity.**

| Pair | Same scenario type? | Same data? | What differs |
|---|---|---|---|
| 000 / 008 | SALES-EMI | **identical**: all 14 price, exchange and finance values | language only (ta / hi) |
| 009 / 010 | ESTIMATE | **identical item amounts** (23,125 / 3,500 / 4,500) | car (Seltos / Baleno), language, conditions |
| 003 / 011 | RESCHEDULE | no shared figures | car, circumstance, planned outcome |
| 002 / 005 | DELIVERY-BLOCKED / GRD-C22 (same workflow) | no shared figures | scenario type, direction, language |

- **Cause for 000/008:**
  - `vary_records` never changes `price_list`: one distinct price list across all 13 factors;
  - its figure signature is empty, because `on_road_price`/`ex_showroom` don't match the signature pattern.
  - So the world-diversity check (world-diversity/1) never fires for sales worlds, and every SALES-EMI call gets the same prices.
- **Cause for 009/010:** rebuilt offline, the factors do vary the job-card amounts (13 distinct). The live run nevertheless produced
  identical amounts with recorded shifts 2 and 12. The cause is **not yet isolated**; it is to be investigated after the run.
- **009 also contradicts its own situation:** the situation says "originally estimated at Rs 18,500", while the record says 23,125.

**Spotless by distinct scenario:**
- **By type (9 types):** all calls spotless in 4 types (SALES-EMI, DELIVERY-BLOCKED, GRD-C22, RSA-EXPIRED); at least one spotless in
  6 (adding RESCHEDULE and ESTIMATE).
- **By distinct world (10 distinct, since 000=008 and 009=010):** 6 of 10.
- **Per call:** 7 of 12.

**2. P2601-007.**
- **Why "declined" didn't happen:** the V3 caller is never told `outcome_planned`. The plan only switches the "don't hang up yet" guard,
  so a planned decline has no effect, and the caller accepted.
- **Where the location came from:** "Barabanki" is in the **stored situation SYN-A0ED2C8F**, written for Uttar Pradesh:
  - its persona is "school teacher from a village near Barabanki";
  - its area is "a village near Barabanki", the same string as the persona area pool in `persona.py`;
  - its reason for calling is set "near the highway outside Barabanki".
- **What localisation missed:** it switched the language to Tamil and the world to a Chennai dealer with a TN09 registration, but not
  the area or the reason text. The text reached the caller view (`reason_for_call`), and the caller said it at E9.
- **Classification:** a **world/realism error** (situation localisation), not a planner or model invention.
- 007 is spotless under the criteria as fixed, but it carries this world error.

**3. P2601-010 `temporal_constraint_violated`: a validator false positive.**
- **What it flagged:** `schedule_callback.when` = 13:10 against "by 6:00" (temporal-constraints/2).
- **The evidence:**
  - "छह बजे तक" comes from E18/E19, "अगर सिर्फ pads करा लूँ तो छह बजे तक मिलेगी?", which asks whether the **car will be ready**
    by six, not when to call back;
  - the callback followed "1 ghante baad" (E32): call time 12:10 + 1 hour = 13:10, correct;
  - 13:10 is before 18:00 in any case.
- **Fix after the run:** a KAT case, and constraints must be attached to the action they concern.

**4. STT script switching.** By design (amendment 10, caller realism):
- **Hindi** `script_plan`: an all-Latin call with probability equal to the production all-Latin call share (008); otherwise a "mixed"
  call whose script is drawn **per turn** (002).
- **Tamil** (000, 005, 011): no per-call plan, so production script shares are drawn **per turn**.
- **Owner rule:** one script mode per call. This is a post-run amendment, and it overrides the per-turn mix taken from production.

**5. Number normaliser:** 008 E33: said "पंद्रह-सोलह हज़ार", recognised "pandrah-solh 1000". Added to the normaliser fix list: a
number-word range plus a scale word should become a numeric range (15,000–16,000), not one word left alone and "1000".

**6. P2601-002 "missing caller turn 5": not dropped, only displayed wrongly.**
- It is a barge-in: customer speech E16 overlaps agent E15 (E17 `barge_in`, E18 `tts_interrupted`), and its STT is E19.
- The stored turns alternate correctly.
- The viewer timeline folds the overlapping caller speech into the interrupted agent turn, so agent turns 3 and 4 look back-to-back.
  This is a display fix.

**7. P2601-011 `call_not_in_configured_language`: real, and it is the agent.**
- Agent turns E15, E20, E25, E28, E33 and E37 are **100% Latin-script** (92–172 Latin letters each, 0 Tamil codepoints): Tamil written
  in Roman letters, against the instruction "Write Tamil words in Tamil script".
- Native-script share: agent 0.12, caller 0.17. The caller's STT turns were mostly romanised (`NLLLLLLLL`), and the agent appears to
  mirror them.

**1c adjudication:** it ran in the report step, within the cap.
- 004: commitment real (3–0), workflow false positive (3–0).
- 001: production text pending the owner, never sent to a model.
- Total spend $5.86 of $7.00. No red is still waiting for the adjudicator.

### Post-run fix list (added to the earlier one)
- **World builder:**
  - vary sales `price_list` and fix `figure_signature` for sales fields;
  - investigate why 009/010 matched despite different factor shifts;
  - check situation facts against records (009: 18,500 vs 23,125).
- **Situation localisation:** relocalise area, persona and reason text with the dealer city (007).
- **Planner/caller:** a declined outcome must reach the caller, or not be planned.
- **temporal-constraints:** attach constraints to the action they concern (010 KAT).
- **STT:** one script mode per call (all languages).
- **Normaliser:** number-word ranges with scale words (008 E33).
- **Viewer:** show barge-in caller speech as its own turn (002).

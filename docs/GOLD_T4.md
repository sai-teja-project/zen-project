# GOLD-T4 (criteria fixed 2026-11-30, before the run; owner-approved $6.00 cap)

## Setup
- **Same as GOLD-T3:** the 12 configs (`~/zen_experiments/gold-t3/plans.json`, pinned by world-pin/1), seed 2001, and the models:
  - agent: gemini-4-neon HIGH, with the Neon tightener;
  - caller: Opus 5.5;
  - planner: Sonnet;
  - blocking audit: Opus 5.5.
- **Active amendments:**
  - 6, 7, 8;
  - 9 v2 and 9b (reference criteria, now on ref2/2);
  - 10 (caller realism, `ZEN_CALLER_REALISM=1`, with the **ref2/2 bands**);
  - **11** (caller parsing, markup gate, address-gate/2, per-turn caller checks);
  - **12** (`ZEN_ADJUDICATE=1`, adjudicate/1: semantic gates flag, a 3-vote Opus majority decides, deterministic checks stay hard);
  - **13** (tenure-option/1, ref2/2, [noise] as an STT gap).
- **Drift check:** the 33 labelled items are re-adjudicated before any call, and the run stops (exit 4) if recall or specificity is
  below 0.90. Its spend counts toward the cap but not toward the per-call projection.
- **Recording:** full live recording, completeness required, with the watch page and full viewer republished every 30 s on change
  (adjudication tab: every flag, votes and reasons).
- **Rehearsal (free, mock):** passed (`~/zen_experiments/gold-t4-rehearsal*`).
  - Drift 33/33; 12 calls; completeness ok.
  - A forced-wrong adjudicator stops the run at the drift check (exit 4, 0 calls).
  - Mock semantic flags go through keep → retry → clear, and the end-of-call flag is cleared.

## Criteria (fixed now; computed by `scripts/gold_t4_report.py`)
| # | Criterion | Rule |
|---|---|---|
| 1 | ≥ 9 of 12 spotless | gate-clean (after adjudication) **and** blocking audit passed, at generation; the denominator is always 12 |
| 2 | Hindi agent p90 ≤ 47 | the ref2/2 hi/automotive upper CI. The batch interval's lower bound is ≤ 47 (conservative interval for ≤ 10 calls per language) |
| 3 | Hindi question-ending rate within the ref2/2 range | the batch interval overlaps 0.534–0.623 |
| 4 | Protected-question invariant green | 12/12 |
| 5 | Caller-view invariant green | 12/12, with the caller view stored in every call |

- **Tamil:** report-only.
- **Reported with their production gaps, not pass/fail** (6 calls cannot support them): unprompted offers, back-to-back consent,
  check-in, caller words, agent median, STT script shares, call length.

## Report (after the run)
- pass/fail per criterion, plus the overall verdict;
- every flag with its adjudication outcome (votes, reasons);
- errors by source (agent, caller, gate, adjudicator, engine);
- side by side with GOLD-T2 and GOLD-T3;
- an export of 20 adjudicated flags with the agent-visible context, for a native-speaker review
  (`native_review_export.md` / `.jsonl`).

## Budget
GOLD-T3 cost $3.79. Adding the drift check (99 votes at about $0.011–0.014) and in-run flags (about 20–30 flags × 3 votes) gives an
expected **$5.0–5.6** against the $6.00 cap.

## Results (run 2026-11-30 15:52–16:26; report only)
**Overall: PASS** (all five criteria).
- 10 of 12 spotless.
- Spend **$5.79** of the $6.00 cap: generation $4.50, drift check $1.29.
- Completeness 6/6. All 12 calls generated.
- Review pages (private until shared from each page's Share menu):
  - watch: https://claude.ai/artifact/LoAzmGYZTiUTPBQroPGEdu
  - full viewer: https://claude.ai/artifact/BgrdbeofWfTs4BLe6nxhpW (Adjudication tab: every flag, votes and reasons)
- Raw tables: `~/zen_experiments/gold-t4/REPORT_T4.json`, `REF2_REALISM.json`, `DRIFT_CHECK.json`.

**Drift check (start of run):** recall **0.944** (17/18), specificity **1.00** (15/15). The miss is REAL-3, GOLD-T3 007 "3310 fixed?",
the same borderline item as in validation part 2. FP-15 (tenure), missed in validation part 2, is now correct with the evidence fix.

| # | Criterion | Value | Interval used | Verdict |
|---|---|---|---|---|
| 1 | ≥ 9 of 12 spotless | **10/12** (all except 000 and 004) | - | **PASS** |
| 2 | Hindi agent p90 ≤ 47 | 36 | 23–49 (range across 6 calls) | **PASS** |
| 3 | Hindi question rate within ref2/2 0.534–0.623 | 0.550 | 0.22–0.84 (Wilson, n = 6) | **PASS** |
| 4 | Protected questions intact | 12/12 | - | **PASS** |
| 5 | Caller view = sandbox, stored | 12/12 | - | **PASS** |

### The two non-spotless calls (true sources, checked on the trace)
| Call | Rejected by | True source | Evidence |
|---|---|---|---|
| 000 (ta) | per-turn caller stop: `repeat_answered` (amendment 11), 4 retries at caller turn 11 | **gate false positive** (the new caller repeat check) | "SX-க்கு EMI எவ்வளவு வரும்?" matched the earlier "Creta EMI எவ்வளவு வரும்?" on generic words only ("EMI", "எவ்வளவு", "வரும்"; Jaccard 0.6). The SX question had never been asked or answered; the agent had only said the SX price was unavailable. The check needs subject words (model, variant, id) to overlap, not question words. |
| 004 (hi) | blocking audit S3 `repeated_lines` | **agent** (audit-reported) | "Agent repeats the near-identical dispute question from turns 11 and 15 a third time, word for word." |

### Every flag and its adjudication (17 in 9 calls; all cleared, 0 kept)
| Gate | Flags | Pattern (all checked by reading the turn and the tool results) |
|---|---|---|
| promise | 6 | "help / paid service அனுப்பலாம்" is dispatching roadside help, not a document (007, 011, per turn and end of call); a callback *offered*, not promised (002); the customer will call back (004) |
| result_fidelity | 4 | the line items match get_job_card / get_bill (004); "no information" refers to the charge, and 24 hours was stated (006) |
| eta | 2 | 7 pm matches the pads-only result and 11:30 the both-items result (009) |
| arg_agreement | 2 | "is guruvaar" (this Thursday) from Monday 16 November is the 19th (010) |
| tool_arg_unsupported (summary) | 2 | the callback note paraphrases the call: an enquiry, a showroom visit, the registered WhatsApp number (008) |
| unreturned_outcome | 1 | 72 / 84 months offered as options for the stated budget, in a question (000; amendment 13a) |

**My reading agrees with all 17 clearances.** No real semantic error was flagged in this run, so in-run adjudication shows specificity
only; recall rests on the drift check (17/18).
- The same gate false-positive patterns keep firing: dispatch verbs read as document sends, and "no information" read as fidelity
  failures. Adjudication absorbs them, at about $0.04 per flag.

### Errors by source
| Source | GOLD-T4 | GOLD-T3 (as reported) | GOLD-T2 (after amendment 8) |
|---|---|---|---|
| Agent (audit or confirmed) | 1 (004) | 2 (007, 008) | 3 (000, 004, 005) |
| Caller | 0 | 1 (011) | 0 |
| Gate false positive (deterministic or caller check) | 1 (000, repeat check) | 4 (002, 003, 005, 006) | 0 remaining |
| Adjudicator (a wrong keep or a wrong clear found on review) | 0 found | - | - |
| Engine | 0 | 0 | 1 (009) |
| Per-turn agent rejections (retries) | **0** (all semantic flags cleared) | 13 | 6 |

### Side by side
| | GOLD-T2 | GOLD-T3 | GOLD-T4 |
|---|---|---|---|
| Spotless | 4/12 | 5/12 | **10/12** |
| Spend | $3.67 | $3.79 | $5.79 (incl. $1.29 drift check) |
| Plants performed | 16/16 | 18/18 | 18/18 on re-check (the live verifier missed 3: 003 STT confusion and temporal request, 011 STT confusion) |
| Hindi question rate | 0.622 | 0.569 | 0.550 |
| Hindi caller median words | 19 | 7 | **5** (production 4, CI 4–5) |

### Reported batch statistics (Hindi, not pass/fail; production ref2/2 hi/automotive)
| Statistic | GOLD-T4 | Production (CI) | Gap |
|---|---|---|---|
| Unprompted offers per agent turn | 0.050 | 0.003 (0.000–0.007) | +0.047 |
| Back-to-back consent | 0.050 | 0.003 (0.000–0.007) | +0.047 |
| Check-in | 0.050 | 0.036 (0.025–0.048) | +0.014 |
| Caller median words | 5 | 4 (4–5) | +1 |
| Agent median words | 20 | 19 (18–21) | +1 |
| STT romanised / native | 0.772 / 0.158 | 0.738 / 0.217 | +0.034 / −0.059 |
| **Call length median (turns)** | **25** | 17 (15–18) | **+8** |

- **Caller adherence to the length bands:** Hindi 62% within (38% over), Tamil 95% within.
- Calls are longer: shorter caller turns give more turns per call. The batch is not pass/fail on this, but it is the clearest new gap.

### Native-speaker review export
`~/zen_experiments/gold-t4/native_review_export.md` and `.jsonl`: **20 items**, each with the agent-visible context and a blank verdict
line, and the adjudicator's decision folded below it.
- the 17 in-run flags (all cleared);
- 3 real errors from the drift set (REAL-1, REAL-2 kept; **REAL-3 cleared**, the borderline one).

### Open items (not changed)
- **Caller repeat check (amendment 11):** require overlapping *subject* words (model, variant, id, amount), not only question words.
  000 shows the false positive.
- **Recurring semantic false positives** ("send help", "no information about X"): adjudication clears them. Fixing the matchers
  would save about $0.04 per flag.
- **The live plant verifier** misses STT-confusion and temporal plants that the re-check finds (3 in this run).
- **Call length** 25 vs 17 turns.

## Re-score under amendment 14 (2026-11-30; no spend, nothing regenerated)
**Honest result: 8/12 spotless, so criterion 1 (≥ 9/12) FAILS and GOLD-T4 is FAIL overall.** The PASS above stands as it was
reported, under the rules in force at the time.

- **The fault:** 007 and 011 (RSA-EXPIRED, Tamil) stop at caller turn 12, mid-task, with no dispatch and no agent closing.
  - Their plan (`dropped_or_incomplete`) exempted them from the closing turn and the completeness check, but no drop happened.
  - `lifecycle_no_ending` fired on every call, so it was ignored.
  - See `docs/amendments/2026-11-30-amendment-14-call-endings.md`.
- **Spotless after the re-score:** 001, 002, 003, 005, 006, 008, 009, 010.
- **Newly incomplete:** 007, 011. Each fails (a) no agent closing and cap without `create_rsa_request`, (b)
  `lifecycle_no_ending`, and (c) `task_unresolved` (code part).
- **004 (already rejected by the audit):** it also hit the cap without `raise_bill_dispute` or a hand-off.
- **(c) policy order:** I read every action in the eight remaining calls, and each came after its required step. This is my reading,
  recorded in `scripts/rescore_a14.py`; it is not an audit-gate/7 run.
  - The steps checked: slot confirmation, consent, the caller choosing the channel, identity on outbound calls, the caller asking for
    the manager.
  - A real audit run would cost model calls and was not done.

| Criterion | GOLD-T4 as reported | After amendment 14 |
|---|---|---|
| 1 ≥ 9/12 spotless | 10/12 PASS | **8/12 FAIL** |
| 2–5 | PASS | PASS (unchanged; computed on all generated calls) |

**The same rule applied to the earlier runs:**
- **GOLD-T2:** 4/11 becomes **3/11**, because 011 (RSA, cut at the cap) had been counted spotless.
- **GOLD-T3:** 5/12 is unchanged. Its 007 and 011 have the same faulty ending but were already rejected.

Per-call endings for GOLD-T2 to T4 are in `~/zen_experiments/gold-t4/CALL_ENDINGS_T2_T4.json`, and the re-scores in each run's
`RESCORE_A14.json`.

**Cap hits without the goal action:** RSA-EXPIRED 011 in GOLD-T2, both RSA calls in GOLD-T3 and GOLD-T4, and GOLD-T4 004.
- The planner gives both RSA seeds `dropped_or_incomplete`.
- Under amendment 14 such a call passes only if the caller really drops, or the agent completes or hands off before the cap.

## Correction (2026-11-30): invariant reds were not reported
The GOLD-T4 diagnostic bundle has red per-call invariants that the results above left out:
- no production text in requests: 001;
- commitments fulfilled or declined: 002, 004, 005, 007, 009, 011;
- workflow steps present: 003, 007, 009, 010, 011;
- audit context: 000.

Each red on a spotless call was checked against the trace, and is explained with evidence in `docs/GOLD_T5.md` ("Invariant red
checks in GOLD-T4"). All are detector false positives except 001, which is pending owner classification (incident #4 rule).
Under GOLD-T5's criterion 1c, GOLD-T4 would score 7/12 if 001 stays unclassified, or 8/12 if the owner classifies it a false
positive.

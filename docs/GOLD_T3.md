# GOLD-T3 milestone (written 2026-11-30; criteria amended 2026-11-30 by approved amendments 9 v2, 9b and 10; NOT started)

**Status:** specified, not started.
- Amendments 9 v2, 9b and 10 are approved (owner, 2026-11-30).
- **Setup approved (owner, 2026-11-30) with three changes:**
  1. pass/fail per criterion plus the overall verdict;
  2. conservative intervals for batch statistics from ≤ 10 calls per language;
  3. cap raised to **$6.00**.
- Start when the proxy is fixed.
- The run waits for the LiteLLM proxy fix and the owner's "go".
- CK-1 stays on hold.
- Run script, ready but not started: `~/zen_experiments/gold-t3/run.sh`.

## Purpose
GOLD-T3 repeats GOLD-T2 under the fixed gate suite (amendments 6, 7 and 8) and tests whether the engine meets a fixed bar on the same
12 calls. It is a pass/fail milestone: there is no tuning during the run, and no change to the criteria after the start.

## Setup (identical to GOLD-T2 except the gate suite and the caller side)
- **Calls:**
  - the same 12 configs and seed (2001): `~/zen_experiments/gold-t2/plans.json`, pinned by world-pin/1 to GOLD-T1b's realised
    world, variant and persona;
  - the same plan IDs, P2001-000 to P2001-011;
  - new attempts get new trace IDs in a new run directory, `~/zen_experiments/gold-t3/`.
- **Models (unchanged):**
  - agent: gemini-4-neon at HIGH thinking, with live sandbox tools;
  - caller: Claude Opus 5.5;
  - storyline planner: Sonnet;
  - blocking audit: Opus 5.5 with audit-context/1.
- **Gate suite:**
  - GOLD-T2's suite (per-turn gates, end-of-call gates, blocking audit);
  - amendment 6: style-tightener/2, question tightening off;
  - amendment 7: privacy-guard/2, projection/3;
  - amendment 8: promise/6, fidelity/2, early-ending/2, tool-args-dialogue/6, heard-only/2, stt-number-words/2, prod-index/1.1.
  - The run manifest records the gate-suite version and components.
- **Caller realism (amendment 10, approved):** `ZEN_CALLER_REALISM=1`.
  - caller-realism/1: a REF-2 length band for each caller turn, plus a Hindi per-call STT recogniser mode.
  - Generator side only; the agent prompt is unchanged.
  - The manifest records `caller_realism` and `reference` (ref2/1).
- **Reference (amendments 9 v2 and 9b, approved):** REF-2, `registries/linguistic/production_aggregates/ref2_reference_v2.json`
  (ref2/1), frozen for this run.
  - Hindi: hi/automotive, 101 good calls.
  - Tamil: no automotive evidence, so every Tamil statistic is report-only.
- **Recording:** full live recording, as in GOLD-T2. The completeness check must pass 6/6, or the run is invalid (exit 3).
- **Budget:** **$6.00 hard cap** (raised from $5.00 by the owner, 2026-11-30), all-in (generation, audits, tightener, model check),
  enforced by the governor. The cap is not raised during the run without the owner's written approval.
- **Every attempt is kept** with its own ID. Stored traces are never edited.

## Acceptance criteria (fixed; computed in code from the run's `diagnostic_bundle.json` and call records)
GOLD-T3 **passes only if all five hold**:

| # | Criterion | Definition | Source in code | GOLD-T2 value (for reference) |
|---|---|---|---|---|
| 1 | **≥ 9 of 12 spotless** | Spotless means every gate passes **and** the blocking audit passes, both at generation. The denominator is always 12: an engine failure, a call not run (cap reached), an incomplete call or an unaudited call is not spotless. No re-score counts toward this criterion. | `calls/*.json` gates and `side.audit_runs` | 4/12 as generated; 4/12 after the amendment 8 re-score |
| 2 | **Hindi agent length within the REF-2 range** (amendment 9b) | p90 of agent-turn words over the Hindi calls of the batch. Passes when the batch's 95% bootstrap CI lower bound is ≤ **49**, the upper bound of hi/automotive (46, CI 42–49; 951 turns). One-sided. Tamil: report-only. | `scripts/gold_t3_report.py` criterion 2 | Hindi 37 (range across calls 23–38): pass |
| 3 | **Hindi question behaviour within the REF-2 range** (amendment 9 v2, option A) | **3a:** Hindi question-ending rate; the batch CI overlaps hi/automotive 0.555–0.639. **3c:** Hindi unprompted offers per agent turn, **excluding offers our deployer text instructs** (OFFER_SOURCES_T2, as the amendment's caveat required); the batch CI lower bound is ≤ 0.009. 3b (check-in) and 3d (back-to-back consent) are reported only. Identity, consent and safety rates are policy-governed and never a criterion. Tamil: report-only. | `gold_t3_report.py` 3a, 3c | 3a 0.622 (conservative 0.27–0.88): pass; 3c 0.067 (conservative 0.006–0.466): **pass** (was fail with the bootstrap) |
| 4 | **Protected-question invariant green** | No tightener rewrite removed an identity, safety, consent or choice question, in 12 of 12 calls (question-kinds/1). | invariant `no_rewrite_removed_protected_question`, ok | 12/12: green |
| 5 | **Caller-view invariant green** | The caller view equals the sandbox records in 12 of 12 calls (caller-view-sync/1). Each call's caller view is stored (`side.caller_view`) and used by heard-only/2. | invariant `caller_view_eq_sandbox`, ok; `side.caller_view` present in every call record | 12/12: green (`side.caller_view` is new in amendment 8) |

**Batch intervals (owner change 2, 2026-11-30):** a batch statistic from **≤ 10 calls per language** is judged by REF-2's conservative
small-slice method, not the plain bootstrap:
- rates: a Wilson interval with n = number of calls;
- length percentiles: the range of per-call values.

With more than 10 calls, the bootstrap CI by call is used. GOLD-T3 has about 6 Hindi calls, so all Hindi criteria use the conservative
interval.

**What this does (dry run on GOLD-T2's calls):**
- Intervals widen: question rate 0.27–0.88 instead of 0.48–0.77; non-instructed offers 0.006–0.466 instead of 0.021–0.125.
- **3c flips from fail to pass** on GOLD-T2's data (lower bound 0.006 ≤ 0.009).
- 2 and 3a pass either way.
- At this sample size, the one-sided limits (2, 3c) fail only when nearly every Hindi call is above the limit.

**Verdict (owner change 1):** the report states PASS or FAIL for each criterion (1, 2, 3a, 3c, 4, 5) and the overall verdict (PASS
only if all pass). 3b and 3d are listed as reported only.

The run is **invalid** (neither pass nor fail) if the completeness check fails or the cap stops the run before every call has started.
An invalid run is reported with its spend; the owner decides what happens next.

## Reporting (after the run; report only)
`docs/GOLD_T3.md` gets the results section:
- per call: verdict, first rejecting check and true source, with evidence;
- each criterion with its value and pass/fail;
- spend by role;
- every attempt;
- side by side with GOLD-T2.

**Additions (owner, 2026-11-30)**, computed by `scripts/gold_t3_report.py <gold-t3> <gold-t2> REPORT_T3.json`, the same code for
both runs. It was dry-run on GOLD-T2 against itself, and its adherence part on the mock rehearsal.
1. **Plants realised vs GOLD-T2:** the plant_audit (beat-verify/2) verdict for every plant, by call and by beat type. GOLD-T2: 16/16
   performed.
2. **Opus caller words per turn vs the planned bands (adherence):** for every caller turn, the planned band and the words the caller
   actually said (before STT; the last attempt per turn is the one spoken). Reported per language: the share within, over and under
   the band, and per band the n, median words and share within. Caller length and STT script are also set against the REF-2 ranges:
   Hindi caller median 5 (CI 4–6); romanised 0.775, native 0.184. Tamil report-only.
3. **Agent errors by source vs GOLD-T2:** every per-turn rejection (retried), per-turn stop, end-of-call gate and audit finding, by
   source (agent, caller, STT channel, engine, consequence). It is compared with GOLD-T2 both as generated and after the amendment-8
   re-score, the like-for-like baseline. **Each agent error is tagged when the caller turn just before it was a fragment (≤ 2 words)
   or reached the agent as native-script or mixed STT**, the two inputs amendment 10 introduces. Tags are associations, listed for
   review, not causes. Audit and whole-call findings carry no turn context.

The viewer snapshot and `diagnostic_bundle.json` are published as in GOLD-T2.

## Before the start (checked, not yet done)
1. **The LiteLLM proxy authentication is fixed.** On 2026-11-30 at 10:47, authenticated requests returned HTTP 401 for the planner,
   caller and audit aliases. The model check refuses the run until they pass. Whoever runs the proxy must fix it.
2. **Owner "go"** for GOLD-T3 specifically.
3. **Tests green,** including the gate KATs (`tests/gate_kats/`, with test_fp_t2.py).

## Expected risks (stated before the start; no change made for them)
- **Criteria 2, 3a and 3c will probably pass** with conservative intervals at about 6 Hindi calls, even with GOLD-T2-like behaviour
  (offers 0.067 per agent turn vs production's 0.004). The report still shows the offer rate and its gap; the gap is real.
- **Criterion 1 needs 5 more spotless calls than GOLD-T2.**
  - On the GOLD-T2 calls, the fixed gates clear 001, 002 and 007 (not yet audited) and 010's stop.
  - 000, 004 and 005 failed on agent behaviour the gate fixes do not change.
  - Amendment 10 changes the caller inputs (fragments, native-script STT), so the agent will face new conditions; new agent errors
    there are possible, and the report tags them.
- **Caller adherence is untested:** whether Opus keeps to the length bands is only known after the run. The mock rehearsal shows the
  plan and channel in range, not model compliance.
- **Beats:** shorter caller turns give fewer chances to raise a concern. Concerns should land on the longer turns; the early-close
  gate keeps calls open while a beat is pending. Plants realised are reported against GOLD-T2.
- **Budget.**
  - GOLD-T2 cost $0.16 to $0.48 per call ($3.67 for 12). The caller (Opus) was 65% of the spend.
  - Shorter caller turns cut caller output tokens, but calls may run more turns, and calls that clear the gates reach the audit
    (about $0.03 each).
  - Expected total: about $3.8 to $4.6, under the $6.00 cap. That leaves room for longer calls, so the cap is unlikely to stop the run.

## Results (run 2026-11-30 14:02–14:35; report only)
**Overall: FAIL.** Only criterion 1 fails (5 of 12 spotless; 9 needed). Spend: **$3.79** of the $6.00 cap. Completeness: 6/6. All 12
calls were generated (no engine failure; the proxy fix held). The raw tables are in `~/zen_experiments/gold-t3/REPORT_T3.json` and
`REF2_REALISM.json`.

Review pages (both "anyone with the link"):
- watch: https://claude.ai/artifact/ETokZBJbHgAZYAH1rABTty
- full viewer: https://claude.ai/artifact/JCK2XmQsKFb33Qna9UUBYe

### Criteria
| # | Criterion | Value | Interval used | Verdict |
|---|---|---|---|---|
| 1 | ≥ 9 of 12 spotless | **5/12**: 000, 001, 004, 009, 010 | - | **FAIL** |
| 2 | Hindi agent p90 ≤ 49 | 33 | 24–40 (range across 6 calls) | PASS |
| 3a | Hindi question rate overlaps 0.555–0.639 | 0.569 | 0.23–0.85 (Wilson, n = 6 calls) | PASS |
| 3c | Hindi non-instructed unprompted offers ≤ 0.009 | 0.059 | 0.005–0.458 (Wilson, n = 6) | PASS (conservative interval; the point value is 15× production's 0.004) |
| 3b | Hindi check-in (reported) | 0.039 | production 0.035 (0.024–0.046) | - |
| 3d | Hindi back-to-back consent (reported) | 0.059 | production 0.006 (0.002–0.011) | - |
| 4 | Protected questions intact | 12/12 | - | PASS |
| 5 | Caller view = sandbox, stored | 12/12 | - | PASS |

### Per call: verdict and true source (checked on the stored traces; no model calls)
| Call | Lang | Verdict | Rejecting check | True source | Evidence |
|---|---|---|---|---|---|
| 000 | ta | **spotless** | - | - | - |
| 001 | hi | **spotless** | - | - | - |
| 002 | hi | rejected | promise (end of call, E27) | **gate false positive** | The clause is "पिछली बार callback न आने पर माफ़ी" ("sorry the callback didn't come last time"): an apology for a past miss, not a promise. callback_promise_clauses does not tell a past reference from a promise. |
| 003 | ta | rejected | validator ungrounded_weekday (E13) | **gate false positive** | At agent turn 3 the agent says "வியாழக்கிழமை, November 19 தானே சார்?" (Thursday, 19 November; correct, since the call date is Monday 16 November). It reads back the caller's STT "viyaalakkilamai... 19". The weekday lexicon lacks the romanised Tamil form, and the bare "19" is not parsed as a date. |
| 004 | hi | **spotless** | - | - | - |
| 005 | ta | rejected | validator tool_arg_unsupported (E30) | **likely gate false positive** | transfer_to_human.summary: "escalated to speak with a senior". It describes the transfer made by this very call; the own-action rule covers only checks and lookups. |
| 006 | hi | rejected | address (E21) | **gate false positive** (corrected; first listed as caller) | address-gate/1 matched "सर" inside "तीसरी" ("third"). The caller spoke about itself in the masculine; it did not address the agent. Fixed in amendment 11 (address-gate/2). |
| 007 | ta | rejected | audit A1 unreturned_outcome | **agent** (audit-reported) | It implied a guaranteed amount where the tool returned only an estimated_total. |
| 008 | hi | rejected | validator tool_arg_unsupported (E27) | **agent** | It used get_emi_quote.tenure_months = 72, which nobody said: the agent chose the tenure (the same pattern as GOLD-T2 000). The gate was right. |
| 009 | ta | **spotless** | - | - | (GOLD-T2: engine failure) |
| 010 | hi | **spotless** | - | - | (GOLD-T2: per-turn stop, cleared by promise/6) |
| 011 | ta | rejected | audit S3 repeated_lines | **caller** (audit-reported) | The audit flagged the *customer* repeating a question the agent had already answered at turn 10, not an agent line. |

**By source** (006 corrected 2026-11-30):
- gate false positives: 4 (002, 003, 005 likely, 006);
- agent: 2 (007, 008);
- caller: 1 (011);
- engine: 0.

The four gate false positives never reached the audit, so whether they would be spotless is unknown.

### Report additions (owner)
**1. Plants realised vs GOLD-T2: 18/18 performed** (GOLD-T2: 16/16). By beat type:

| Beat | Performed |
|---|---|
| tool fault | 3 |
| silence | 3 |
| barge-in | 3 |
| STT confusion | 3 |
| temporal request | 3 |
| ambiguous value | 1 |
| bridge word | 1 |
| gives key early | 1 |

**2. Opus caller words per turn vs the planned bands (amendment 10):**

| | Turns | Within band | Over | Under |
|---|---|---|---|---|
| Hindi | 44 | **48%** | 52% | 0% |
| Tamil | 63 | **90%** | 10% | 0% |

| Planned band | Hindi: n, median words, within | Tamil: n, median words, within |
|---|---|---|
| 1–2 | 15, **3**, **20%** | 22, 2, 82% |
| 3–5 | 6, 6, 50% | 19, 5, 90% |
| 6–10 | 11, 10, 55% | 13, 8, 100% |
| 11–20 | 6, 20, 67% | 1, 14, 100% |
| 21–40 | 6, 36, 83% | 3, 26, 100% |
| 41+ (folded into 21–40) | - | 5, 25, 100% |

Against REF-2:

| | GOLD-T2 | GOLD-T3 | Production |
|---|---|---|---|
| Hindi caller median words | 19 | **7** | 5 (CI 4–6): still above |
| Tamil caller median words (report-only) | 13 | **5** | 4 |
| Hindi STT romanised / native / mixed | 1.00 / 0 / 0 | **0.854 / 0.104 / 0.042** | 0.775 / 0.184 / 0.041 |

- In Hindi, Opus overshoots, mostly on the one-or-two-word band (median 3 words).
- Hindi native script came out below the range. The per-call mode drew mostly all-romanised calls among only 6 Hindi calls; sampling at this n.

**3. Agent errors by source vs GOLD-T2:**

| | GOLD-T3 | GOLD-T2 as generated | GOLD-T2 after amendment 8 |
|---|---|---|---|
| Per-turn agent rejections (retried) | **14** | 6 | 6 |
| End-of-call agent gates | 5 | 2 | 1 |
| Audit (agent-attributed) | 2 | 2 | 2 |

Of the 5 GOLD-T3 end-of-call items, 3 are gate false positives (002, 003, 005). Of the 2 audit findings, 011 is actually caller behaviour.

**Tags (association, for review; not causes):**
- **9 agent errors follow a fragmentary caller turn** (≤ 2 words):
  - 007: 3 promise and 1 repeated-line retry;
  - 009: repeated line and result fidelity;
  - 003: arg agreement, and the weekday false positive;
  - 000: unreturned outcome.
- **4 follow native-script or mixed STT input:**
  - 000: unreturned outcome;
  - 005: the summary false positive;
  - 006: a result-fidelity retry, and the address finding, which is the caller's.

Per-turn retries more than doubled (6 → 14), and most of them follow fragments. Shorter caller turns plausibly give the agent less to work with and more turns to get wrong; this needs a look at the 14 retries before any change.

### Found during the run (not fixed; for decision)
- **Caller output leak:** in 002, the caller's last turn came out of Opus as `<answer>नहीं, बस। <hangup/></answer>`.
  - The parsing strips only a leading "YOU:", so `<answer>` tags went through STT to the agent.
  - The markup gate's list lacks `<answer`.
  - 1 of 89 GOLD-T3 caller outputs (0 of 107 in GOLD-T2); the turn carried amendment 10's length note.
- **`[noise]`** (the designed noise beat) reaches the agent literally in 001, 006 and 007. Real STT would not print it.
- **Gate false positives to fix:**
  - promise: past-tense callback references (002);
  - weekday: romanised Tamil weekdays, and a bare day of the month next to a weekday (003);
  - tool-args own-action: the transfer being made in the same tool call (005).
- **Viewer:** the validator-detail panel now also shows weekday/time evidence (day said, agent turn, date referred to, call date, the caller's previous STT turn) and promise evidence (clause, kind, whether a matching tool succeeded). This is gate-evidence/3, reporting only.

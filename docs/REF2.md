# REF-2: production reference from sampled good calls (2026-11-30; no API spend; code only)

**What it is:** realistic ranges for what we generate (automotive, hi-IN and ta-IN), from production calls selected by fixed code rules.
Every value carries its source slice, n and a 95% CI. These are **ranges, not targets** (CLAUDE.md principle, added in this milestone).

**Bottom line:**
1. **Hindi automotive has a usable reference:** 101 good calls of 200 sampled.
2. **Tamil has no automotive evidence:** 4 calls in total, 2 good ("low-n: indicative only"). By the owner's rule, Tamil falls back
   to Tamil service-domain calls (36 good: 32 real estate, 2 automotive, 2 finance).
   - Only real estate has at least 30 good calls, so domain stability cannot be tested without low-n slices.
   - **All 38 Tamil statistics are therefore report-only**, with ta/real_estate values and a ×2 tolerance.
   - The literal reading of the fallback rule would make 24 of them pass/fail-eligible. That reading is recorded in the reference
     file, and it is **your decision** (see "Decision needed").
3. **The old 0.28 question-rate reference was wrong for us.** Its largest bucket, labelled "Marathi", is actually Hindi
   *language-learning* calls (marker words: median 37 Hindi vs 0 Marathi per call). The real Hindi automotive question-ending rate is
   **0.596** (95% CI 0.555–0.639).
4. **GOLD-T2 Hindi's question-ending rate (0.622) is inside that range.** The excess is in the *kind* of question:
   - consent 0.244 vs 0.040;
   - unprompted offers 0.111 vs 0.004;
   - repeated consent asks 0.067 vs 0.006;
   - check-in filler 0.089 vs 0.035.

   GOLD-T2 asks too few information questions: 0.133 vs 0.308.
5. **Caller turns are far too long.** Hindi caller median: 19 words vs 5 (CI 4–6). That is the largest realism gap.

Files:
- **Code:**
  - `src/zen/evaluation/ref2_rules.py` (rules, committed first, ed155b1);
  - `src/zen/evaluation/ref2_metrics.py`;
  - `src/zen/evaluation/question_mix.py` (question-mix/2);
  - `scripts/ref2_build.py`, `scripts/ref2_gold_t2.py`, `scripts/ref2_pull.py`;
  - the private pool builder `~/zen_private_prod/ref2/build_pool.py`.
- **Aggregates:** `registries/linguistic/production_aggregates/ref2_{manifest,slices,reference}_v2.json` (counts and statistics only).
- **GOLD-T2 comparison:** `~/zen_experiments/gold-t2/REF2_REALISM.json`.

## 1. Sampling
**A fresh pull from the production Mongo was not possible here.** This machine has no `MONGODB_URI` or jumphost tunnel, and the keys
directory is never read. REF-2 therefore uses the **local read-only extracts already pulled from the same Mongo**: auto_sample,
agent_sample, interactions-2026-11-20, multilingual, balanced_good_calls and good_calls. That is 8,221 unique calls after dedup (1,204
duplicates).

`scripts/ref2_pull.py` is the stratified pull (agent × month × direction) for a machine with the tunnel. It is **untested** for that
reason.

**Labelling (code only, no text read):**
- **Language:** script plus Hindi/Marathi marker words. Totals: hi 4,937; ta 307; mr 20; other Indic 399; English/unknown 2,558.
- **Domain:** a per-agent keyword vote (one agent is one deployment), plus the automotive agent list and call_labels_v1. Agreement with
  the old reference's labels: automotive 30/30, real estate 129/129, dental 3/3, education 49/79.

**Strata available:**
- Month is present for only 9 of 251 Hindi automotive calls, and direction for none.
- Scenario labels exist for 42 Hindi automotive calls.
- Tamil: month for 16 calls, direction for 7.

So stratification was by whatever was present (month, direction, scenario-labelled or not) and is close to random sampling. **This is a
real limitation.** A Mongo pull with metadata would fix it.

| Slice (language/domain) | Available | Sampled (cap 200) | Good | Status |
|---|---|---|---|---|
| hi/automotive | 251 | 200 | **101** | normal |
| hi/real_estate | 1,789 | 200 | 103 | normal |
| hi/ecommerce_delivery | 668 | 200 | 105 | normal |
| hi/finance | 133 | 133 | 65 | normal |
| hi/education | 392 | 200 | 29 | low-n: indicative only |
| hi/dental_health | 976 | 199 | 22 | low-n: indicative only |
| ta/real_estate | 283 | 200 | 32 | normal |
| ta/automotive | 4 | 4 | **2** | low-n: indicative only (no automotive evidence) |
| ta/finance | 2 | 2 | 2 | low-n: indicative only |
| ta/dental_health | 1 | 1 | **0** | 0 good calls: no production reference |
| ta/education | 1 | 1 | **0** | 0 good calls: no production reference |
| ta/ecommerce_delivery | 2 | 2 | **0** | 0 good calls: no production reference |

Hindi and Tamil calls of unknown domain (hi 728, ta 14) and calls in other languages are not in any slice.
- **Slices with zero good calls have no production reference,** and no lower-quality calls are substituted.
- **Slices with 1–29 good calls** keep their aggregates labelled "low-n: indicative only" and are never used in pass/fail.

## 2. Good-call rules (ref2-good-call/1; fixed in code and committed before any result; no LLM)
| Rule | Definition |
|---|---|
| R1 connected, plausible length | 45–900 s (when the extract has a duration), and at least 4 agent and 4 caller turns |
| R2 natural end | a closing or farewell in one of the last 2 agent turns, and the call does not end on a caller "hello?" |
| R3 no excessive loop | no identical agent turn said 3 or more times, and repeats are at most 20% of agent turns |
| R4 no complaint about the agent | no "robot", "samajh nahi aa raha", "human se baat", "புரியல", "ஆள் கிட்ட பேசணும்", and similar |
| R5 outcome not failed or angry | **not applicable:** no extract has an outcome field (0 calls checked) |

**Calls removed, per rule** ("alone" = calls failing that rule; "sequence" = removed in rule order):

| Slice | R1 alone / sequence | R2 alone / sequence | R3 | R4 | Good |
|---|---|---|---|---|---|
| hi/automotive (200) | 53 / 53 | 73 / 45 | 1 / 1 | 0 / 0 | 101 |
| hi/real_estate (200) | 21 / 21 | 90 / 76 | 1 / 0 | 0 / 0 | 103 |
| hi/ecommerce_delivery (200) | 5 / 5 | 91 / 88 | 2 / 1 | 1 / 1 | 105 |
| hi/finance (133) | 0 / 0 | 67 / 67 | 1 / 0 | 1 / 1 | 65 |
| hi/education (200) | 0 / 0 | **171 / 171** | 4 / 0 | 1 / 0 | 29 |
| hi/dental_health (199) | **166 / 166** | 47 / 11 | 1 / 0 | 1 / 0 | 22 |
| ta/real_estate (200) | 101 / 101 | 114 / 59 | 11 / 3 | 12 / 5 | 32 |

**For your decision (rules unchanged):**
- **R2 removes the most calls everywhere.** In Hindi education it removes 171 of 200; teaching calls may close without the
  farewell words in the list.
- **R1 removes most Hindi dental calls,** probably short reminder calls.
- **Tamil loses half its calls to R1 and R2.** The Tamil closing list is short, and R2 may be strict for Tamil.

### All calls (unfiltered): NOT a reference, shown only to see what selection changes
These come from every sampled call, whether it passed the rules or not. They are never part of the reference; the "all" block in
`ref2_slices_v2.json` is labelled the same way.

| Slice | Good: n | Good: question rate | Good: agent / caller median words | **All calls: n** | **All: question rate** | **All: agent / caller median** |
|---|---|---|---|---|---|---|
| hi/automotive | 101 | 0.596 (0.555–0.639) | 19 / 5 | 200 | 0.575 (0.543–0.610) | 19 / 5 |
| hi/real_estate | 103 | 0.302 (0.249–0.354) | 19 / 5 | 200 | 0.287 (0.249–0.328) | 18 / 5 |
| hi/ecommerce_delivery | 105 | 0.377 (0.315–0.436) | 20 / 5 | 200 | 0.340 (0.293–0.388) | 20 / 5 |
| hi/finance | 65 | 0.060 (0.050–0.071) | 22 / 7 | 133 | 0.076 (0.066–0.086) | 20 / 7 |
| hi/education (low-n) | 29 | 0.384 (0.289–0.498) | 20 / 4 | 200 | 0.203 (0.180–0.229) | 23 / 4 |
| hi/dental_health (low-n) | 22 | 0.541 (0.444–0.646) | 19 / 7 | 199 | 0.567 (0.525–0.610) | 18 / 8 |
| ta/real_estate | 32 | 0.242 (0.142–0.346) | 13 / 4 | 200 | 0.298 (0.255–0.342) | 11 / 5 |
| ta/automotive (low-n) | 2 | 0.704 (conservative 0.18–0.96) | 18 / 3 | 4 | 0.661 | 18 / 2 |
| ta/finance (low-n) | 2 | 0.067 (conservative 0.00–0.70) | 18 / 5 | 2 | 0.067 | 18 / 5 |
| ta/dental, ta/education, ta/ecommerce | 0 | **no production reference** | – | 1 / 1 / 2 | (not a reference) | – |

Selection changes little in Hindi automotive. It matters in Hindi education (0.384 good vs 0.203 all) and Tamil real estate (0.242 vs
0.298).

## 3. Aggregates (ref2-metrics/1; 95% bootstrap CI by call; 1,000 resamples)
- **Measured:**
  - agent and caller turn lengths by turn function (median, p90);
  - the question-ending rate, overall and by kind;
  - unprompted offers (a send, callback or transfer offer when the caller's previous turn asked for none);
  - back-to-back consent asks;
  - call length in turns;
  - silences, the barge-in proxy, self-corrections, partial IDs;
  - STT output script shares.
- **Report-only rows:** a statistic on fewer than 20 units, for example consent-function turn lengths.
- **question-mix/2:**
  - romanised Hindi and Tamil consent and check-in forms;
  - "missing_value" now means an *information request*: a value or a fact the agent needs;
  - backchannels ("अच्छा?", "அப்படியா?") stay "other".

  "Other" is now **7.3%** of question endings in hi/automotive, 8.5% in other Hindi domains and 8.4% in Tamil, all under 20%. There are
  7 test functions. The labels were checked on generated text and by unit tests, **not by a human on production text** (privacy rule).
- **Barge-in proxy:** an agent turn ending in "-" or "…". At 0.17–0.24 per agent turn it most likely counts pause punctuation in
  production agent text, not interruptions. **Unreliable; report-only.** GOLD-T2 records barge-ins as events (0.089 per agent turn in
  Hindi), which is not comparable.

**Small-slice intervals.** A bootstrap CI cannot show the uncertainty of a 2-call slice (Tamil automotive's question rate came out
0.667–0.778 from 2 calls). Every slice with fewer than 10 good calls therefore also gets a **conservative interval**, used in every
comparison:
- rates: a Wilson interval with n = number of calls; Tamil automotive question rate: 0.18–0.96;
- lengths: the range across calls.

**Domain stability.** A statistic is domain-stable when its 95% CIs overlap across all domains with at least 30 good calls.
- **Hindi:** automotive, ecommerce, finance and real estate. **9 of 42 are stable**, for example agent median words, the silence rate
  and the caller-statement median. The question-ending rate differs a lot by domain: automotive 0.596, ecommerce 0.377, real estate
  0.302, finance 0.060.
- **Tamil (fallback):** only real estate has at least 30 good calls, so stability is **untested** and every Tamil statistic is
  report-only.

**Policy-governed statistics** (identity, consent and safety question rates) are never pass/fail in either language. Correct behaviour
comes from our scenario policies; read-backs sit inside missing_value.

### Key reference values
**Hindi (hi/automotive, 101 good calls; pass/fail-eligible):**

| Statistic | Value | 95% CI |
|---|---|---|
| Question-ending rate | 0.596 | 0.555–0.639 |
| Check-in (filler) | 0.035 | 0.024–0.046 |
| Consent | 0.040 | 0.027–0.055 |
| Information request (missing_value) | 0.308 | 0.269–0.344 |
| Identity | 0.105 | 0.089–0.123 |
| Unprompted offers | 0.004 | 0.001–0.009 |
| Back-to-back consent | 0.006 | 0.002–0.011 |
| Agent words, median | 19 | 18–21 |
| Agent words, p90 | 46 | 42–49 |
| Caller words, median | 5 | 4–6 |
| Call length in turns, median | 16 | 15–18 |
| STT script: Latin / native / mixed | 0.775 / 0.184 / 0.041 | |
| Self-corrections per caller turn | 0.020 | |
| Silences per caller turn | 0.010 | |

**Tamil (fallback; ta/real_estate, 32 good calls; all report-only; "domain stability untested, no automotive evidence"):**

| Statistic | Value (95% CI) | ×2 tolerance | Literal reading |
|---|---|---|---|
| Question-ending rate | 0.242 (0.142–0.346) | 0.04–0.448 | eligible |
| Check-in | 0.006 (0.000–0.015) | 0.000–0.022 | eligible |
| Unprompted offers | 0.003 (0.000–0.010) | 0.000–0.015 | eligible |
| Back-to-back consent | 0.000 | 0.000–0.000 | eligible |
| Agent words, median | 13 (11–15) | 9–17 | not eligible |
| Caller words, median | 4 (3–4) | 2.5–4.5 | eligible |
| Caller statement median | 7 (6–7) | | eligible |
| Call length in turns, median | 18 (15–21) | | not eligible |
| STT script, Latin / native | 0.524 / 0.354 | | eligible |

**Low-n slices: indicative only, never pass/fail** (conservative intervals):

| Slice | Question rate | Consent | Unprompted offers | Agent / caller median words |
|---|---|---|---|---|
| ta/automotive (2) | 0.704 (0.18–0.96) | 0.037 (0.00–0.68) | 0.0 (0.00–0.66) | 18 / 3 |
| ta/finance (2) | 0.067 (0.00–0.70) | 0.0 | 0.0 | 18 / 5 |
| hi/education (29) | 0.384 (0.29–0.50) | 0.022 | 0.010 | 20 / 4 |
| hi/dental_health (22) | 0.541 (0.44–0.65) | 0.027 | 0.0 | 19 / 7 |

## Decision needed: how domain stability is tested in a fallback language
Your fallback rule says to compare each statistic "across the domains present". Your quality rule says a slice with fewer than 30
good calls must not be used in any pass/fail criterion. For Tamil the two collide:
- **Literal reading:** compare real estate (32) with automotive (2) and finance (2). The 2-call slices have very wide honest
  intervals, so almost everything overlaps. **24 statistics** become "domain-stable" and pass/fail-eligible, including the Tamil
  question rate. 22 of those verdicts disagree with the stricter Hindi comparison. Low-n slices would then decide eligibility.
- **Applied (strict) reading:** stability is tested only between domains with at least 30 good calls. Tamil has one, so nothing is
  stable, and **all Tamil statistics are report-only** until there are at least 30 good Tamil automotive calls, or a second Tamil
  domain with at least 30.

I applied the strict reading because it keeps the quality rule absolute. `ref2_reference_v2.json` records the literal verdict for each
statistic (`literal_rule_reading`), so switching is a relabel, not a recomputation.

## 4. Old vs new reference
| Statistic | Old (agent-turn-function-reference/1, 318 calls, all languages and domains) | New, Hindi automotive (101) | New, Tamil |
|---|---|---|---|
| Question-ending rate | 0.28 (cap 0.35) | **0.596** (0.555–0.639) | 0.242, report-only |
| Agent p90 words | 38 (multi_part) | **46** (42–49) all turns; multi_part 54 (48–63) | 28, report-only |
| Agent median words | 24 (multi_part) | 19 (18–21) all turns; multi_part 25 (22–28) | 13 (11–15), report-only |
| Slice | pooled; its "mr" bucket is Hindi language learning | automotive Hindi | Tamil service domains |

Correction to docs/QUESTION_RATE_T2.md: I wrote that the 0.28 was dominated by **Marathi** calls. By marker words those calls are
**Hindi** (agent median 37 Hindi vs 0 Marathi markers); they are language-learning calls. The conclusion (the reference does not match
what we generate) stands; the reason was the domain, not the language.

## 5. GOLD-T2 against the new ranges (same measurement; caller text = STT output)
"Inside" means inside the production 95% CI. GOLD-T2 has 6 Hindi calls (45 agent turns) and 5 Tamil calls (51 turns, with 009
missing), so its own CIs are wide, and they are shown.

**Hindi (pass/fail-eligible rows):**

| Statistic | GOLD-T2 (CI) | Production hi/auto (CI) | Verdict |
|---|---|---|---|
| Question-ending rate | 0.622 (0.48–0.77) | 0.596 (0.555–0.639) | **inside** |
| Consent | 0.244 (0.17–0.37) | 0.040 (0.027–0.055) | above (policy-governed: never a criterion) |
| Unprompted offers | 0.111 (0.04–0.18) | 0.004 (0.001–0.009) | above |
| Back-to-back consent | 0.067 (0.00–0.18) | 0.006 (0.002–0.011) | above |
| Check-in (filler) | 0.089 (0.00–0.17) | 0.035 (0.024–0.046) | above (CIs overlap) |
| Information request | 0.133 | 0.308 (0.269–0.344) | below |
| Identity | 0.089 | 0.105 (0.089–0.123) | inside (policy-governed: never a criterion) |
| Agent words, median / p90 | 24 / 37 (33–38) | 19 (18–21) / 46 (42–49) | above / below: longer typical turns, shorter tail |
| Caller words, median | **19** (15–21) | **5** (4–6) | far above |
| Call length in turns, median / p90 | 14 / 20 | 16 / 35 | below (shorter calls) |
| STT script, Latin | 1.00 | 0.775 (0.71–0.84) | above: Hindi STT output is entirely romanised in GOLD-T2 |
| Self-corrections, silences | 0, 0 | 0.020, 0.010 | below |

**Tamil (all report-only; ta/real_estate, ×2 tolerance):**
- Outside even the ×2 tolerance:
  - question-ending rate 0.745 vs 0.242 (0.04–0.45);
  - unprompted offers 0.137 vs 0.003;
  - back-to-back consent 0.157 vs 0.000;
  - check-in 0.098 vs 0.006;
  - agent median 21 vs 13 (9–17);
  - caller median 13 vs 4 (2.5–4.5);
  - STT Latin share 0.72 vs 0.52 (0.37–0.67).
- Inside: call length, self-corrections, multi-part p90.
- None of this is pass/fail under the applied reading. Under the literal reading, the question rate, offers, back-to-back consent,
  check-in and caller median would all fail.

**Reading:**
- In Hindi, the overall question rate is realistic, but the mix is not. GOLD-T2's agent offers and asks permission far more than
  production agents, and asks for information less.
- Callers talk about 4× too long.
- Hindi STT output lacks Devanagari.
- These are not tuned here (no generator changes).
- By the principle, consent asks that our **scenario policies require** (before a mutating action) are correct behaviour, whatever the
  production rate. Only unprompted offers and repeated asks are style.

## 6. Criteria that relied on the old pooled reference
| Where | What it uses | Status |
|---|---|---|
| docs/GOLD_T3.md criterion 2 | agent p90 ≤ 38 (pooled multi_part p90) | relied on the old reference; Hindi automotive p90 is 46 (42–49) |
| docs/GOLD_T3.md criterion 3 | question-ending rate ≤ 0.35 (pooled 0.28) | relied on the old reference; see the amendment 9 v2 proposal |
| src/zen/engine/v3_turn_gates.py `function_cap` (style-tightener/2 length trigger, used in GOLD runs) | per-function p90 of the pooled reference | generator component; **not changed** (owner: no generator changes) |
| v3_turn_gates.py `reference()` / `rate_issues` (per-turn realism_rate, non-GOLD runs only) | pooled 38-word cap and 0.28 | not changed |
| src/zen/live/diagnostics.py aggregates | `reference_p90` 38 and `question_rate.reference` 0.28 in every diagnostic bundle | not changed; reports should cite REF-2 |
| scripts/gold_t1_post.py | GOLD-T1 criteria (p90 ≤ 38, question cap) | historical runs; not changed |
| src/zen/simulation/realism_gate.py (v2 S2 gate) | realism_reference_goodcalls_v1 by language; "hi_or_mr" pools language learning and real estate | not changed |
| src/zen/simulation/register.py, realism_control.py (generation guidance) | per-function lengths from the pooled reference | generator; not changed |
| src/zen/engine/planner.py `DROPPED_CALLER_TURNS = 5` | all-calls median of realism_reference_goodcalls_v1 | not changed |
| scripts/conversation_scorecard.py, scripts/v2_section7.py | realism_reference_goodcalls_v1 | report scripts; not changed |

## Limits
- The data is the existing local extracts, not a fresh stratified pull, and almost no month, direction or scenario metadata is available.
- There is no Tamil automotive evidence. All Tamil rows are report-only (strict reading; see "Decision needed").
- Language and domain labels come from code heuristics, checked against older labels (see section 1), not by a human.
- question-mix/2 has not been checked by a human on production text. The barge-in proxy is unreliable.
- The good-call rules were not tuned. Several remove many calls (see section 2); whether any is too strict is your decision.
- Production informs ranges only. Correct behaviour (identity, read-back, consent before acting) comes from our scenario policies.

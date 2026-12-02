> **APPROVED by the owner, 2026-11-30.** Applied in docs/GOLD_T3.md. Section 1, the one-sided rule. The other dependents stay unchanged: they are listed, and each needs its own amendment. GOLD-T3 has not started; it waits for the proxy fix.

# Amendment 9b (PROPOSED, not applied; for the owner's decision): GOLD-T3 length criterion and every dependent of the old pooled reference

**Status:** a proposal only. No code, gate, tightener, prompt or GOLD_T3.md change is made.

**Basis:** REF-2, `registries/linguistic/production_aggregates/ref2_reference_v2.json`.
- **Hindi:** hi/automotive, 101 good calls.
- **Tamil:** no automotive evidence. All Tamil statistics are report-only (strict reading, owner 2026-11-30), so no Tamil number below
  is proposed for pass/fail.

## 1. GOLD-T3 criterion 2 (replace "agent p90 ≤ 38")
| | Old | Proposed |
|---|---|---|
| Statistic | p90 of agent-turn words, all agent turns of the batch | the same, **Hindi calls of the batch** |
| Limit | ≤ 38 (agent-turn-function-reference/1: multi_part p90, pooled over all languages and domains) | **≤ 49**: the upper bound of the hi/automotive 95% CI (value 46, CI 42–49; 951 agent turns) |
| Rule | point value ≤ 38 | one-sided, small-n tolerance: the batch p90's 95% CI lower bound ≤ 49 |
| Tamil | included | report-only: ta/real_estate p90 28 (CI 26–34; ×2 tolerance) |
| GOLD-T2 Hindi | 37: pass | p90 37 (CI 33–38): **pass** |

**Why one-sided:** the old criterion was a limit, and agent turns shorter than production are not a defect for a voice agent.

**The alternative** is a two-sided rule (the batch CI must overlap 42–49). GOLD-T2 Hindi would **fail** it: 33–38 does not reach 42.
GOLD-T2's typical turn is longer than production (median 24 vs 19, CI 18–21) and its tail is shorter. If you want the median in the
criterion too: GOLD-T2's median CI is 23–32 against 18–21, so it fails.

## 2. Every other dependent of the old pooled reference (old value → REF-2 value; none changed)
| Dependent | What it does | Old value | REF-2 value, Hindi automotive (CI; units) | Note |
|---|---|---|---|---|
| style-tightener/2 length trigger (`v3_turn_gates.function_cap`, GOLD runs) | rewrites an agent turn longer than the p90 of its turn function (protected questions exempt) | multi_part 38 | **54** (48–63; 455) | the tightener would fire far less on multi-part turns |
| | | closing 34 | 34 (28–43; 245) | same |
| | | simple_answer 18 | 20 (18–22; 193) | |
| | | acknowledgement 5 | 5 (5–5; 48) | same |
| | | tool_result → multi_part 38 | 54 | the reference has no tool events; tool turns fall under multi_part |
| | | escalation 24, consent 32, clarification 41 | no eligible value (3, 2 and 5 units) | keep the old values or merge into multi_part; under 20 units is report-only |
| per-turn realism_rate (`v3_turn_gates.rate_issues`, **non-GOLD** runs only) | per-turn word cap and running question-ending share | cap 38; question share 0.28 | cap 54 (multi_part p90); question rate 0.596 (0.555–0.639) | not used in GOLD runs |
| diagnostics bundle (`live/diagnostics.aggregates`) | the reference shown in every viewer, report and invariant | `reference_p90` 38; `question_rate.reference` 0.28; `batch_cap` 0.35 | p90 46 (42–49); question rate 0.596 (0.555–0.639), per language with slice and n; batch cap: as amendment 9 v2 decides | reporting only; should label "hi/automotive (101 good calls)" and mark Tamil report-only |
| v2 realism gate (`simulation/realism_gate.py`, v2 engine) | per-call agent-turn length gate and R1 targets | per-call p90 limit hi 29, ta 28 (good-calls-v1 p90 25.5 and 24, ×1.15); R1 target median 19 / p90 25 | pooled hi/automotive median 19 (18–21), p90 46 (42–49) | **different statistic:** v1 is the median over agents of per-agent values, REF-2 pools turns; v1's "hi_or_mr" includes the language-learning calls. Not used by GOLD v3 (S2 is a batch metric there). |
| register guidance (`simulation/register.py`, `realism_control.py`) | per-function length guidance in generation | as the tightener row (pooled reference/1) | as the tightener row | generator; changing it changes generation, so it needs its own amendment |
| planner `DROPPED_CALLER_TURNS = 5` | expected caller turns of a dropped or short call | 5 (all-calls median, good-calls v1) | no REF-2 equivalent: rule R2 removes dropped calls from the good set by design | would need an all-calls statistic (labelled not-a-reference); keep 5 |
| gold_t1_post.py criteria | GOLD-T1 post-run criteria (p90 ≤ 38, question cap 0.35) | 38; 0.35 | - | historical runs; unchanged |
| GOLD-T3 criterion 3 (question rate ≤ 0.35) | | 0.35 / 0.28 | see amendment 9 v2 | proposed separately |

## If adopted
- GOLD-T3 criterion 2 is replaced before the start, with REF-2 frozen at `ref2_reference_v2.json` (ref2/1).
- The other rows are separate decisions. The diagnostics labels are reporting only and could change safely. The tightener and
  register rows change generation, so each needs its own amendment and a dress rehearsal.

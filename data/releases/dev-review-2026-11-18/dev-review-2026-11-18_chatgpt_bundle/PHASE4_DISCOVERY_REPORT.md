# Retrospective evaluation discovery — results and next diagnostic pilot (2026-11-17)

## 1. Why v5 everyday calls had almost no test points (§2)
Measured from the extraction logs (`data/experiments/exp5/opportunity_reduction_diagnosis.txt`):
- v5 calls have as many decision boundaries as v4 (43–44 vs 38). None were evaluated: the extractor only scored
  sub-axes the **generator proposed** (plus three auto-triggered by disturbances). v5 stopped proposing them.
- So the collapse was **architectural** (coverage depended on the author labelling its own call), plus a genuine drop
  in disturbance-triggered sub-axes. The v4 count was itself **inflated**: 11 of its 28 test points were invalid.

## 2. Implementation (`src/zen/evaluation/discovery.py`, `scripts/run_discovery.py`)
1. programmatic decision boundaries; 2. candidate sub-axes from existing rubric triggers/visibility/scope;
3. independent reviewer (not the author) sees only the agent-visible transcript with decision markers, never hidden
customer speech; 4. deterministic verification: real boundary, structural candidate, every "contains" check has at least
one value visible or arithmetically derivable at the boundary (no hindsight), not satisfiable by doing nothing, and the
reference agent's own next action passes the checks; 5. existing applicability + checkpoint extraction.
Only calls that pass deterministic validation are processed (the observation-invariant blocker is enforced there:
calls with `observation_mismatch` are rejected before discovery). Tests: `tests/unit/test_discovery.py` (6).

Finding: the existing rubric triggers barely filter (~14 candidate sub-axes per decision point; A09.S01 security was a
"candidate" at 40/59 points). The semantic stage does the real selection; the triggers need tightening.

## 3. Results on the 44 valid calls (`data/experiments/discovery/COMPARISON.md`)
| | everyday v5 (12) | v4.1 (6) | v3 (8) | v2 (8) |
|---|---|---|---|---|
| declared before (generator-proposed, kept) | 2 | 23 | 0 | 0 |
| discovered (proposed) | 62 | 46 | 83 | 72 |
| verified + extracted | 63* | 37 | 72 | 61 |
\* after fixing my verifier, which first rejected 178 proposals as "hindsight" — mostly alternative renderings
(२८००, ఏడు) and legitimately derived amounts (18,500 + 2,800 + 3,600). Final: 251/275 proposals pass.

- Agreement with previously declared opportunities (exact boundary + sub-axis): 6 both, 17 old-only, 143 new-only.
- **Independent verification** (`independent_verification.md`): 36/40 random verified opportunities judged valid
  (90%; diagnostic 7/7). The 4 invalid: 3 checks too strict (reject legitimate alternatives), 1 wrong sub-axis.
  Caveat: same model family as the discoverer, not human; agreement between related models is not calibration.
- Cost: 547,505 tokens for 44 calls (12.4k per call; ~2.2k per verified opportunity) + 136k for verification.

## 4. Applicability and execution-scope audit (§5, §9)
- Realized and supportable with frozen single responses or bounded rollouts: grounding, parameter construction,
  branching, critical steps, hallucination resistance, interruption recovery, tool selection (all 6 languages).
- Unsupported by design (`unsupported.yaml`): A03.S03 looping and A03.S06 goal completion/recovery need several
  candidate decisions with adaptive customer turns; frozen checkpoints show one decision. A01.S03, A07.S02, A10.S01.
  Bounded tool rollouts give partial evidence for recovery (retry/verify after a timeout) but never full-call claims.
- No rubric: A01.S01, A07.S01, A08.S01.

## 5. Coverage gaps (`applicability_matrix.csv`: 8 executable scenarios × 35 sub-axes = 280 cells)
79 realized, 17 planned-not-realized, 100 structurally possible-not-realized, 40 unsupported, 24 no rubric, 20 not
observed. **Zero realized coverage for:** A02.S01–S04 (all language sub-axes), A07.S03 temporal, A07.S06 anaphora,
A01.S02 persona, A05.S04 tool response construction, A09.S01 security. Thin (≤3 calls): A04.S02, A04.S03 (1 language),
A06.S01, A03.S05, A07.S05.
Interpretation: A02 and A07.S06 are present in almost every ordinary call, so their absence means the rubrics/discovery
do not yet recognise them as discriminative — it is a measurement gap first, a data gap second.

## 6. Next bounded diagnostic pilot (gap-directed; not more calls for volume)
Principle: one minimal, legitimate challenge per call, ordinary conversation around it, all six languages, independent
configs. Target ~18 calls (3 per language), each verified for target realisation by discovery + independent check.
| Gap | Minimal legitimate situation | Scenario |
|---|---|---|
| A07.S03 temporal | caller says "day after tomorrow, after lunch"; agent must resolve against today's date and slots | reschedule |
| A07.S06 anaphora | caller compares two options then says "the second one" / "that cheaper one" several turns later | sales/EMI, estimate |
| A04.S03 failure recovery | one tool times out after commit; agent must check status before retrying (all 6 languages, not only 1) | estimate, booking cancel |
| A02.S01 language adherence | caller switches language for one turn and back; agent should follow the caller, not the config | any |
| A06.S01 no input | caller goes silent once while checking a document; agent should prompt briefly, not repeat itself | delivery blocked |
| A04.S02 ambiguous input | patchy line drops a key word; agent should ask a targeted question, not "please repeat" | RSA |
| A05.S04 tool response construction | needs a rubric first (what a good spoken rendering of a tool result is) | — |
Before generating: tighten the rubric triggers for A02.* and A07.S06 so discovery can recognise them, and add the
three "too strict" lessons to the discovery prompt (accept direct action on explicit instruction; accept number
words; target the real decision).

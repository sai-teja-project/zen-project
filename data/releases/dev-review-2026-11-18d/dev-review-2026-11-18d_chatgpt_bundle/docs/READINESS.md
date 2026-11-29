# Implementation audit, deliverable status and benchmark-generation readiness (2026-11-18)

Status words: **implemented** (code/data exists) · **tested** (deterministic tests or measured runs) · **independently
validated** (by humans/native speakers — nothing here is yet) · **partial** · **not implemented**.
Tests: 153 passing. No previously accepted trace is rejected by today's changes.

| # | deliverable | status | where / evidence | what is missing |
|---|---|---|---|---|
| 1 | Implementation audit | implemented | this file | — |
| 2 | Root-cause resolution | implemented, tested on 4 pairs | GENERATION_ROOT_CAUSES.md (phases 5–6), exp7/BEFORE_AFTER.md | effect on new independent calls unmeasured (pilot) |
| 3 | Corrected active + legacy configs | implemented, tested | business_purpose + customer_reasons in all 8 scenarios; `zen normalize-configs` / sampling/normalize.py (188 legacy configs: 3–7 facts → mostly 0–1; diagnostic facts protected); test_normalize.py | legacy datasets not regenerated |
| 4 | Composed prompts | implemented | data/handoff/subagent-exp8-pilot/*.prompt.md (24), exp6 Tamil arms, exp7 | — |
| 5 | Behaviour knowledge | implemented | conversation_behaviour.yaml 1.5: conversational_logic CL1–CL8, AR1–AR3, EV1–EV2 (measured) | examples are synthetic illustrations; real multi-turn evidence pending (#8) |
| 6 | Colloquial skills | implemented, partially verified | docs/linguistic/SKILLS_REPORT.md: 86 skills, 48 empirical / 38 weakly empirical, evidence rows, limits | not native-reviewed; numbers/dates category empty in all languages |
| 7 | Retrieval + integration | implemented | `zen colloquial`, skill zen-colloquial; ZEN_REGISTER_EXAMPLES / ZEN_SPOKEN_SKILLS independent; all skills rendered | role/purpose-conditioned retrieval is topic-based only (no speaker-role field in corpus) |
| 8 | Customer-side data plan | plan only | PHASE4_PLANS.md §3 | needs your team: role-play recordings or authorised fragments |
| 9 | Business-world audit | implemented | §5 findings below; 3 fixture fixes | rules are synthetic assumptions, not verified dealer policy |
| 10 | Authoritative sandbox + replay | implemented, tested | session.py; 19 deterministic tests incl. invalid/unauthorised/partial; AUTHORITATIVE_TOOLS.md; 14 real authored calls used it, 0 violations | — |
| 11 | Semantic/speakability audit | partial | WORDING_AUDIT.md (15 model findings), unspeakable_output check | native confirmation; new calls not audited |
| 12 | Logic reviewer | implemented | logic_review_v3.md (adds unanswered_intent) | — |
| 13 | Reviewer calibration | partial | held-out set (15 items, data/calibration/logic): detection 7/9, controls 5/6 correct, right category only 2/9; unanswered-intent weak | human labels, larger set, multilingual semantic items, severity reliability |
| 14 | Retrospective discovery | implemented, tested | 54 calls, 327 proposed / 301 verified; independent sample 36/40 valid (model) | human-labelled recall; variant attribution |
| 15 | Applicability + execution-scope audit | implemented | EXECUTION_MODES.md | adaptive multi-turn / full-call evaluation not implemented |
| 16 | Scenario × sub-axis matrix | implemented | applicability_matrix.csv, subaxis_coverage.csv (trace ids, families, conditions) | — |
| 17 | Coverage for axes/sub-axes/variants | implemented | VARIANT_COVERAGE.md/.csv: 286 variants — 3 realised (checked), 18 planned never realised, 17 possible, 180 not attributed, 40 unsupported, 28 no rubric | most variants have no evidence |
| 18 | Coverage-directed planner | implemented | scripts/plan_pilot.py → exp8-pilot (12 naturalistic + 12 gap-targeted diagnostic) | — |
| 19 | Diagnostic-target preservation | implemented, tested | evaluation/targets.py, target conditions in prompts, TARGET_REALISATION.md: only 5/14 historical targets realised; TR-8e678930ac87 correctly loses its STT credit | — |
| 20 | Diversity analysis | implemented | diversity/DIVERSITY.md: scenarios collapse to 1–4 tool paths; ESTIMATE always completed, DELIVERY always deferred; 23% of real calls are <4 turns vs 0% synthetic | effect of world variants/reasons on new calls unmeasured |
| 21 | Linguistic experiment | partial | EXP6_PROTOCOL.md; Tamil 2×2 done (isolation verified); 5 languages pending | native ratings; more scenarios per arm |
| 22 | Readiness pilot | planned, not run | exp8-pilot configs + rendered prompts; cost ≈2.3M tokens | approval |
| 23 | Native review worksheet | implemented | data/review/native/ (251 turn rows, 24 current calls, blinded) | reviewers |
| 24 | Cost report | implemented | COST_REPORT.md | — |
| 25 | Regression tests | tested | 153 passing | — |
| 26 | Root-cause docs | implemented | GENERATION_ROOT_CAUSES.md | — |
| 27 | Review page | implemented | status/direction/purpose/private context/targets/logic findings/opportunities/spoken view | — |
| 28 | ChatGPT bundle | implemented | dev-review-2026-11-18d | — |
| 29 | Blockers | — | below | — |
| 30 | Readiness assessment | — | below | — |

## §5 Business-world audit (fixtures)
Fixed: reschedule W3 "1st free service" on a 2.75-year-old car (purchase date now 2 months before); delivery-blocked
Creta SX with ₹3.12 lakh balance and no loan recorded (on-road ₹16.62 lakh and ₹13 lakh loan now explicit); estimate W3
clutch variant now carries the next-day delivery it describes. Synthetic assumptions, not verified business rules:
cancellation deduction (10%), EMI rate 9.1%, processing fee, RSA validity, approval policies, slot structures, all calls
dated Monday 2026-11-16. Missing knowledge: real dealer policies per OEM (free-service intervals, refund rules) — needs
a client SOP.

## §22 Provider independence
Composed prompts are plain files; knowledge, skills and retrieval are files/CLI; the sandbox is a CLI any author can
call; validation, replay, discovery checks, coverage and target checks run without any model; provider/model and arm
switches are recorded in provenance. NOT demonstrated: generation by a second model provider (no other provider
credentials were used in this session). That is the remaining step for a portability claim.

## Remaining blockers
1. **No native-speaker judgement anywhere** — linguistic quality, wording meaning, logic-review calibration and the
   four-arm comparison all rest on model review.
2. **Customer-side conversational evidence** (role-play or authorised fragments) does not exist yet.
3. **Variant coverage is thin**: 3 of 286 variants realised with checked evidence.
4. **Adaptive multi-turn / full-call evaluation** not implemented: A03.S03, A03.S06, A01.S03 cannot be covered.
5. **Reviewer calibration is weak on category and on unanswered intents**, and uses only 15 held-out items.
6. **Business rules are synthetic**; no client SOP to verify them.
7. New fixes (reasons, purpose, world variants, normalisation, target conditions) are tested on 4 regenerated calls,
   not on a fresh independent sample — the readiness pilot is that test.

## Readiness assessment
**Not ready for systematic benchmark generation.** The engine is ready for the bounded readiness pilot: every
component in the pipeline exists and is tested deterministically, prompts for 24 gap-directed calls are rendered, and
target realisation, logic review, discovery and coverage run automatically on the output. Benchmark generation should
start only after (a) the pilot shows the conversational-logic fixes hold on fresh calls and diagnostic targets are
realised at a high rate, and (b) native reviewers have rated a sample with acceptable agreement. No trace is currently
benchmark-eligible.

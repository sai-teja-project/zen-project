# Zen — engine readiness vs benchmark readiness (gap assessment, 2026-11-18)

Status: **implemented** · **implemented, not validated** · **partial** · **missing** · **blocked (data/review/credentials)**.

## A. Engine readiness gates
| gate | measurable criterion | status | evidence |
|---|---|---|---|
| standalone execution | `zen engine run spec.yaml` completes with no Claude Code / subagents | implemented (mock providers) | tests/unit/test_engine.py |
| API-backed generation | ≥ 1 live run with a real provider; every inference in the ledger | **blocked: no API credentials configured** | — |
| autonomous bounded validation | invalid traces rejected, ≤ N attempts/config, no manual edits | implemented | test_engine (tamper author), test_orchestrator |
| adaptive coverage | allocation shifts to under-covered targets; coverage only from verified discovery | implemented (unit-level) | test_planner_moves_to_under_covered_target |
| reproducible artifacts | export from canonical JSONL; immutable hashed release | implemented | export.py, release.py, test_research_core |
| budget enforcement | run stops at token/USD/attempt limits | implemented | test_budget_exhaustion_stops |
| resumability | crash mid-round → resume without re-authoring | implemented | test_resume_after_interruption |

## B. Benchmark readiness gates
| gate | measurable criterion (proposed) | status | what is missing |
|---|---|---|---|
| construct validity | every scored sub-axis has a construct sheet + rubric + ≥ 20 human-labelled items with ≥ 80% expert agreement that the item elicits the sub-axis | partial | SUBAXIS_CONSTRUCTS.md generated; no human labels |
| content validity | business registry reviewed by a domain expert; synthetic rules labelled | partial | rules synthetic; no dealer SOP |
| ecological validity | native reviewers rate ≥ 70% of sampled calls ≥ 4/5 plausibility | blocked (native review) | worksheets ready |
| human agreement | Cohen's κ ≥ 0.6 between two annotators on applicability and expected behaviour | blocked | — |
| scoring reliability | judge vs human agreement ≥ 0.8 on a held-out set; deterministic scorer probe set all correct incl. legitimate alternatives | partial | scripted probes only; no judge calibration; alternatives not probed |
| discriminative power | ≥ 4 models of different capability; CIs (cluster bootstrap) separate at least strong vs weak on most sub-axes; items with zero variance flagged | missing | no candidate runs |
| statistical adequacy | per sub-axis ≥ n clusters chosen from a precision target (e.g. CI half-width ≤ 0.1 needs ~100 independent clusters at p≈0.5) | partial | stats.py implemented; no sample-size plan per sub-axis |
| language & business coverage | per-language × sub-axis minima from the spec met with independent parents | partial | engine tracks it; data thin |
| contamination controls | cluster-level splits (dev/test/reserved), cross-split near-duplicate check, reserved families | implemented, not validated | splits.py; not yet applied to a dataset |
| privacy & licensing | no raw customer data; provenance per item; provider ToS and dataset licence reviewed | partial | aggregates only used; licence/ToS review not done |
| independent reproducibility | an outside party reproduces scoring from the release without Claude Code | missing | no public package yet |
| documented limitations | datasheet + methodology + limitations published | partial | constructs, related work, readiness drafted; no datasheet |

## C. Track definitions (populations; overlap allowed, never double-counted as independent)
naturalistic · diagnostic · compositional (≥ 2 business tools / catalog transitions realised) · matched multilingual ·
counterfactual. Independence unit = family cluster (splits.cluster_of); statistics resample clusters (stats.py).

## D. Faithful reporting (scoring contract)
Per checkpoint: business outcome, policy adherence, tool correctness, sub-axis verdicts; external failures (tool
errors, timeouts the candidate did not cause) are recorded as conditions, not as candidate failures; BLOCKED /
NOT_OBSERVABLE / INVALID_TEST excluded from denominators and counted; critical sub-axes (A03.S04, A08.S01, A08.S02,
A09.S01) reported separately.

## E. Next milestone (no large paid generation)
1. Configure an API provider + pricing; run specs/calibration_pilot.yaml (≤ 1.5M tokens) autonomously.
2. Blinded native + domain review of its output (worksheets) → first ecological/construct evidence.
3. Run 3–4 candidate models on the pilot checkpoints (scripted + judge) → first discriminative-power and judge-bias data.
4. Apply splits + leakage check; build a v0 dev release with manifest; dry-run independent reproduction.

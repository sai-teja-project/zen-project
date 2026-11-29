# Rapid architectural alignment audit — 2026-11-18 (time-boxed, ~30 min, no code changes)

Repository: `~/zen_dev/Zen_Eval_Data_Engine`, branch `dev/api-engine`, HEAD `ce006ea`. Same VM and session as the
previous work (host maya-swara-india); no migration occurred. A revalidation job (`zen engine revalidate`) was running
during the audit; its results are not included.

Evidence classes: **D** demonstrated (live run or test executed, artefacts on disk) · **IU** implemented, unverified ·
**P** partial · **M** missing · **B** blocked. Nothing below is scientifically validated.

## 1. Actual production path (spec → export)

`zen engine run <spec>` → `zen.engine.runner.run`:

1. `engine/spec.py:load_spec` (DatasetSpec, `industry: Literal["automotive"]`) → `engine/feasibility.py:feasibility`
   (targets feasible/infeasible from `engine/opportunities.py:opportunity_map`).
2. Round loop: `engine/planner.py:plan_round` (deficit × prior × P(accept), exploration share, lever-assisted
   diagnostic targets) → `sampling/sampler.py:Sampler.sample_one` (+ `plan_targets`, `_ordinary_with_budget`) →
   `FAULTS` applied to `business_system`.
3. Authoring: `orchestrator._author` → `generation/generator.py:generate_one` (prompt v6; tool-assisted loop calling
   `environment/session.py:call` = signed sandbox; or single inference) → `providers/base.py:Client.complete`
   (identity check, budget guard, ledger).
4. `orchestrator._validate` → `validation/validators.py:validate_trace` (structure, event contracts, information
   boundaries, lifecycle, number grounding, labels, policy, outcome, STT/script, language, speakability; replay vs
   signed log). Retry once on hard violation / generation failure (`-R2`).
5. Semantic review `orchestrator._logic` (prompt `logic_review_v4.md`, 5 calls per request) → discovery
   `orchestrator._discover` (`evaluation/discovery.py:build_prompt` → `verify_proposal` + `scripts/run_discovery.py:reference_passes`).
6. Mutation gate `runner._harden` → `evaluation/harden.py:harden_entry` → `evaluation/mutation.py:test_checkpoint`
   (actual `evaluation/evaluator.py:evaluate`, fresh boundary sandbox per candidate) + one bounded repair.
7. `runner.kept_opportunities` (reference-defect exclusion) → `evaluation/targets.py:check` →
   `evaluation/business_path.py:analyse` (realised scenarios/transitions/outcomes from signed receipts) → `engine/ledger.py`.
8. Stop rules (`runner._stop`) → `engine/export.py:export` (checkpoints via `checkpoints/extract.py:extract`, hidden
   vs candidate files, coverage, cost, `scripts/review_bundle.py`, `scripts/review_page.py`, spoken view).

Not on this path: `pipeline.py` (older `generate/validate/extract` CLI), `orchestrator.run_batch` (human-gated batch
runner), `engine/compare.py` (comparison runner), `coverage/engine.py` (older checkpoint coverage; CLI only),
`engine/splits.py`, `engine/release.py`, `evaluation/stats.py` (imported only by tests), `validation/critic.py`,
`validation/audit.py` (CLI/scripts), `execution/runner.py` (candidate execution: used by mutation + scripts, not by
the engine run), `storage/freeze.py` (CLI `freeze`).

## 2. Answers to the twelve questions

**Q1 Alignment with a research-grade benchmark — P.** The skeleton is right: complete reference calls → validated →
discovered sub-axis opportunities → frozen checkpoints with hidden assertions separated from candidate input →
cluster-aware ledger; variants are guidance only. The measurement layer was not valid until today: mutation-v1 found
14/18 exported checkpoints accept demonstrably wrong replies (`data/experiments/mutation-v1/REPORT.json`, **D**). The
gate that fixes this is implemented (**IU**; revalidation running). Splits, release, statistics and human calibration
exist as modules but are not connected to the engine path (**P**).

**Q2 Autonomous direct-API generation — D.** smoke-e2e-v3 ran spec → export with no Claude Code involvement
(`data/runs/smoke-e2e-v3/run.log`); identity-verified routing per request (`providers/base.py:check_identity`), budget
guard, resumable ledger, CANCEL file. Claude Code was used only to build and monitor.

**Q3 Domain understanding — M/P.** The engine executes **8 hand-written archetypes**
(`registries/domains/automotive/scenarios/*.yaml`): 7 compositions + 1 standalone scenario; 17/67 scenarios, 7/51
compositions, 9/116 transitions (`zen domain matrix`, **D**). The catalogue (67/51/116) is imported but used only for
transition validity checks and the matrix. There is no entity model, capability registry, composition contract or
shared-state runtime; cross-scenario dependencies (exchange value → principal → EMI) exist only implicitly inside one
archetype's tools and prompt text. The grounding stage is a design document (`docs/engine/DOMAIN_GROUNDING.md`), **M**.
Realisation evidence rules (`registries/domains/automotive/realization.yaml`) and the assumption register are **IU**.

**Q4 Domain-agnostic architecture — P.** Generic: sandbox engine, session signing, validators, discovery, evaluator,
mutation gate, ledger, export. Automotive-bound: `DatasetSpec.industry: Literal["automotive"]`, `"automotive"`
hard-coded in `runner.run` (load_scenarios, business_path), `engine/compare.py`, `domain/matrix.py` defaults,
`generation/world.py` prompt text ("car-dealer" framing in review prompts), `domains/automotive/sandbox.py` tool
implementations (Python, per tool), `engine/opportunities.py` LEVERS/FAULTS keyed by Automotive archetype ids,
`configs/sampling/automotive_all.yaml`. A second domain would need these parameterised; no non-Automotive fixture
exists (**M**).

**Q5 Pre-generation selection — IU (live D for one round).** `planner.plan_round`: per (archetype, language) score =
(Σ deficit·p(s,t) + business deficit + language deficit) · P(accept); p from `opportunity_map` priors (discovery
history, archetype `opportunity_hints`) updated by realised yields; diagnostic picks only for sub-axes with a lever
(`LEVERS`: 9 sub-axes). Customer/environment/business circumstances come from `Sampler` with a **naturalistic budget
that sets 45% of calls to zero situational facts and forces cooperative, low-interruption, unremarkable settings**
(`sampler._ordinary_with_budget`, `configs/sampling/automotive_all.yaml: naturalistic_budget`). Allocation is by
archetype, not by catalogue composition.

**Q6 Realistic conversation generation — P.** Single generator prompt (`prompts/trace_generation/v6/contract.md` +
`naturalistic.md`/`diagnostic.md`), language registries (`registries/languages/*.yaml`: script policy, STT operators,
fillers), 86 spoken-language skills and colloquial examples (`linguistics/skills.py`, `linguistics/colloquial.py`),
behaviour knowledge (`registries/knowledge/conversation_behaviour.yaml`). Voice phenomena are schema-supported
(tts_interrupted with delivered_text, no_input, stt_inaudible, overlaps, backchannels, pending tools via `slow`
faults) and checked by validators, but the contract instructs "do not add … interruptions, mistakes or changes of mind
unless the situation calls for them" and the sampler suppresses the situations: the four v3 calls contain one STT
error and one tool error, nothing else. STT errors are author-chosen within per-language operator lists; there is no
model of acoustic/contextual plausibility or recoverability. Real-call aggregates exist
(`registries/empirical/turn_shape_2026-11-18.json`, `interruption_calibration_2026-11.json`,
`convozen_prod_sample_2026-11.json`) but **no source file reads them**; they enter only as prose in the knowledge YAML.
Native-language quality: never native-reviewed (**M**).

**Q7 Validation — D for deterministic layer, P for semantic.** Deterministic: replay vs HMAC-signed sandbox log
(`environment/session.py:verify_trace`), authoritative observations, grounding of numbers, consent, information
boundaries, lifecycle, STT recognition vs normalisation (`validation/stt_diff.py`), script/language. Semantic:
`logic_review_v4` (one LLM pass, uncalibrated; v3 measured 7/9 detection, 2/9 correct category on a 15-item set).
Business-state correctness beyond replay (policy preconditions, authorisation before mutation) is partly in
`check_policy`/`consent.py`, **IU** for the newer runtime contract (unknown outcome after 5xx, transfer handoff).

**Q8 Post-generation discovery — D.** `evaluation/discovery.py`: structural candidate boundaries and sub-axes
(`applicability.decide`) → LLM proposal → deterministic `verify_proposal` (visibility now includes the system prompt,
weak tool checks rejected) → mutation gate. Observed coverage concentrates on A03/A05 (task following, tool use); A02
language sub-axes are structurally never recognised and A06 turn-dynamics rarely, because the calls rarely contain the
phenomena.

**Q9 Scoring validity — P.** `evaluation/evaluator.py`: deterministic assertion types (tool_called + args_subset,
tool_not_called + predicates, no_mutation, state_equals, response_contains_any/all, response_not_contains,
script_adherence, spoken_format, no_completion_claim) + LLM judge for semantic criteria (`prompts/evaluation/judge_v1.md`).
Mutation-v1 (**D**): 4/18 qualified; partial replies falsely pass 7/15, wrong arguments/semantics 5/18 each, silence
escaped via NOT_OBSERVABLE (fixed: evaluator 0.2). No number/time normalisation beyond digit extraction, no role-aware
matching, judge uncalibrated against humans (**M**).

**Q10 Adaptive coverage — IU.** The loop exists (deficits → plan → generate → discover → ledger → re-plan) and yields
are fed back (`ledger.yields`), but it has run for one round only (v3 stopped at max_accepted=4); no multi-round run
shows allocation shifting. Business coverage for the planner is archetype call counts, not realised scenarios
(`ledger.business` now reports realised separately; the planner does not read it).

**Q11 Implemented but disconnected.**
| component | location | status |
|---|---|---|
| dataset splits (family-level) | `engine/splits.py` | tests only |
| immutable release | `engine/release.py`, `storage/freeze.py` | tests / CLI, not engine |
| cluster-bootstrap statistics | `evaluation/stats.py` | tests only |
| candidate execution + scoring | `execution/runner.py`, `scripts/candidate_eval.py` | mutation gate + script, never run on a real candidate |
| realised business path | `evaluation/business_path.py` | recorded in ledger; **not used by planner or stop rules** |
| empirical real-call aggregates | `registries/empirical/*.json` | not read by code |
| author comparison | `engine/compare.py` | separate CLI, not merged with engine runner |
| older critic / audit | `validation/critic.py`, `validation/audit.py` | scripts/CLI only |
| human-gated batch runner | `orchestrator.run_batch` | legacy path, still used for hi/ta batch 1 |

**Q12 Most consequential gaps** — see section 4.

## 3. Strengths (keep)
* Information boundary design: candidate input vs hidden data, delivered vs generated speech, STT vs reference text
  (`checkpoints/extract.py`, `checkpoints/interface.py`), verified by tests and by the visibility fix.
* Authoritative execution: signed sandbox log, replay validation, fault taxonomy with commit semantics, boundary
  snapshots per checkpoint (`environment/`).
* Provider layer: verified routing per request, sampling-fallback protection, disjoint cost categories, budget guard.
* Measurement gate: mutation testing against the real scorer with deterministic anchors (reference, silence) and a
  bounded, held-out repair.
* Provenance and reviewability: effective generation provenance, review bundle with receipts and final state.

## 4. Critical gaps (prioritised)
| P | gap | evidence | smallest corrective step |
|---|---|---|---|
| P0 | Existing benchmark items invalid until re-verified | mutation-v1 4/18 | finish revalidation; make gate mandatory in every export (done in runner, verify) |
| P0 | Judge and semantic assertions uncalibrated | no human set for judge | build a small human-labelled judge set per language; measure agreement before trusting semantic PASS |
| P0 | Planner credits planned archetype, not realised business path | `planner.plan_round` uses `calls_per_scenario` | switch business deficits to `ledger.business()["realised"]` |
| P1 | No domain grounding: catalogue not operationalised | matrix 7/51 | capability + composition contracts (DOMAIN_GROUNDING steps 1–3); lift existing 24 tools first |
| P1 | Naturalistic calls suppressed | sampler budget + contract wording | versioned rich sampling profile + prompt v7; measure realisation rates against config |
| P1 | Real-call aggregates unused | no reader | load turn-shape/interruption aggregates into sampling priors and realisation checks |
| P1 | Automotive hard-coding in core | see Q4 | parameterise domain in spec/runner/opportunities; minimal second-domain fixture test |
| P1 | STT error generation has no plausibility model | operator lists only | contextual-ambiguity and recoverability classes in validator + generation guidance; native calibration |
| P2 | Splits/release/stats not on engine path | Q11 | call splits + release from export; cluster-aware report |
| P2 | No candidate model ever evaluated | `scripts/candidate_eval.py` unused | run 2–3 candidates on gated checkpoints (dev set) |
| P2 | No native-speaker review | — | blinded review packets exist (`spoken.html`); schedule reviewers |
| P3 | Duplicated runners (pipeline, run_batch, compare, engine) | Q11 | keep engine runner as the single path; retire or wrap others |

## 5. Possibly unnecessary / overlapping
`pipeline.py` and `orchestrator.run_batch` duplicate the engine runner; `coverage/engine.py` duplicates
`engine/ledger.py` coverage; `engine/compare.py` re-implements authoring/review loops instead of reusing the runner
with an author list. Not harmful, but each has its own rules (e.g. compare.py has its own exclusion copy), which
invites drift.

## 6. Targeted tests for the next validation phase (cheap first)
1. Revalidation result: per checkpoint before/after qualification; false-accept rate by mutant kind (in progress).
2. Real candidate execution on gated checkpoints with sandbox restore (`scripts/candidate_eval.py`), 1 model, dev only.
3. Planner adaptation: 3-round mock run asserting allocation shifts toward an unrealised target and away from a
   realised one; then the same with realised (not planned) business coverage.
4. Domain extensibility: a minimal non-Automotive fixture domain (2 tools, 1 composition) through validate → export
   with mocks; expected to fail today at `DatasetSpec.industry`.
5. Realisation audit: for N existing traces, sampled circumstances (interruption tendency, noise, emotion) vs observed
   events; aggregate realisation rates.
6. Judge calibration: 30 human-labelled replies per 2 languages; agreement of judge_v1.

## 7. Not examined in this time box
Per-validator correctness, `checkpoints/extract.py` twin generation and scope assignment in detail, language
registries and STT operator content, `linguistics/*` quality, `export/harness.py`, older experiment artefacts
(exp5–exp9), the 86 skills, rubric YAML content per sub-axis, A02/A06/A08/A09 applicability rules.

# Repository map (Zen Eval Data Engine, state of 2026-11-25, v1.2 frozen)

Pipelines:
- **C+ engine** — interactive simulation: situation → caller model (DeepSeek/Flash) ⇄ agent model (Sonnet) through a deterministic STT/TTS channel and a signed tool sandbox → gates → discovery → mutation qualification → freeze. Produced ZenVoice-Bench v1, v1.1 and v1.2.
- **zen CLI** — the earlier single-author pipeline (`zen generate / validate / extract`, `zen engine run <spec>`): one author writes a whole trace from a config + prompt (trace_generation/v1–v7); validators and checkpoint extraction. Produced exp5–exp9 (exp9-hita is the run whose traces are in `exp9_traces/`).
- **shared** — used by both.

## Top-level directories
| Path | What it is | Pipeline |
|---|---|---|
| `configs/` | sampling, coverage, provider profiles, generation/eval/simulation settings | shared |
| `data/` | datasets, handoff files, experiment outputs, releases (generated; not in the GitHub export) | both |
| `docs/` | handover, limitations, root-cause analyses, audits, engine design notes | shared |
| `experiments/` | frozen experiment plans (batch YAMLs, incl. v1.2 branch plans) | C+ |
| `prompts/` | trace-generation prompts v1–v7, evaluation and semantic-validation prompts | zen CLI (+ review prompts shared) |
| `registries/` | domain (catalog, tools, scenarios, situations), taxonomy, rubrics, contracts, opportunity designs, linguistic and behaviour knowledge | shared |
| `scripts/` | batch runners and reports (`cplus_batch.py`, `measure_downstream.py`, `branch_batch.py`, `requalify_design_checks.py`, …) | mostly C+ |
| `specs/` | `zen engine` run specs | zen CLI |
| `src/zen/` | the Python package (below) | — |
| `tests/` | unit and integration tests (pytest) | shared |
| `site/` | static review-site sources | shared |

## Key modules (`src/zen/`)
| Module | What it does | Pipeline |
|---|---|---|
| `cli.py` | `zen` command line (generate, validate, extract, export-harness, engine …) | zen CLI |
| `pipeline.py` | generate → validate (+replay) → extract checkpoints | zen CLI |
| `engine/` | autonomous spec-driven dataset engine (`zen engine run`) | zen CLI |
| `generation/generator.py` | renders the trace-generation prompt (v1–v7: knowledge, skills, register examples) and parses the author's trace | zen CLI |
| `generation/knowledge.py` | renders behaviour knowledge (`registries/knowledge/conversation_behaviour.yaml`, behaviour-knowledge/1.5) | zen CLI |
| `generation/world.py` | builds the world: initial state, agent prompt components (deployer vs zen classes), screen-pop | shared |
| `linguistics/skills.py` | renders verified spoken-language skills per language | shared |
| `simulation/engine.py` | **C+ main loop** (`_run_interactive`): agent/caller turns, barge-in, end-of-call lifecycle, branch hooks | C+ |
| `simulation/customer_single.py` | **caller simulator** (single-call mode): reaction draws, cut-in, intentions, guards | C+ |
| `simulation/runtime.py` | **runtime + STT channel**: events, timing, barge-in cut, line dropout, endpoint splits, recognition | C+ |
| `simulation/channel_det.py` | deterministic STT realiser (romanisation, recognition errors) | C+ |
| `simulation/branch.py` | branch/1: fork a stored call at an agent turn, replay its signed tools, plant a designed caller line | C+ (v1.2) |
| `simulation/triggers.py` | scripted-trigger/1: planted caller lines at a chosen turn | C+ |
| `simulation/profiles.py` | run profiles (legacy, v1, v1.2) = sets of feature flags | C+ |
| `simulation/situation.py`, `synthesis.py` | situation schema and synthesis (private caller context) | C+ |
| `simulation/audit.py` | source gate and segment quarantine | C+ |
| `simulation/receipts.py` | signed tool receipts and replay verification | C+ |
| `environment/sandbox.py`, `domains/automotive/sandbox.py` | tool sandbox and automotive tool implementations (incl. tool-chain/1) | shared |
| `validation/validators.py` | trace validators (lifecycle, interruption structure, grounding, final state …) | shared |
| `qa/trace_conformance.py` | conformance checks incl. hidden_reference_leak, customer_heard_undelivered, final_state_mismatch | shared |
| `evaluation/applicability.py` | the 5-check gate a generator label must pass to become an applicable sub-axis | shared |
| `evaluation/discovery.py` | blind discovery of decision points, proposal verification, design checks, branch-after-fork filter | C+ (discovery/2) |
| `evaluation/mutation*.py`, `harden.py` | mutation qualification: a check must pass the reference and fail wrong replies | shared |
| `evaluation/check_lint.py` | check-lint/1: an item's checks grade only its tagged sub-axis | C+ (v1.2) |
| `evaluation/invocation_rule.py` | invocation-rule/1: code-decided A05.S02 "lookup due now" points | C+ (v1.2) |
| `evaluation/coverage_rule.py` | coverage-rule/2: ≥10 items, ≥5 calls, ≥2 personas/registers | shared (v1.2) |
| `evaluation/scoring.py` | scoring/1 (task vs conversation, pass^k), by_origin, scoring/2 hierarchical macro | shared |
| `checkpoints/` | checkpoint extraction and candidate interface rendering | shared |
| `providers/` | API clients, ledger, cache, spend governor, privacy guard | shared |
| `schemas/` | Pydantic models (trace, config, checkpoint) | shared |
| `registries/` | loaders for domain/taxonomy/tool registries (+ contract overlays) | shared |

## What is in this bundle (paths mirror the repo)
- `prompts/trace_generation/v5/`, `registries/knowledge/*`, `registries/behaviour/skill_library_v1.json`, `registries/linguistic/skills/{hi-IN,ta-IN}.yaml`, `registries/linguistic/skill_layers.yaml` + `src/zen/generation/{generator,knowledge,world}.py`, `src/zen/linguistics/skills.py` — the exp9 prompt sources and the code that renders them. The exact rendered prompt of each included trace is in `exp9_traces/*/*.exact_prompt.md`.
- Validators/gates: `src/zen/validation/validators.py`, `src/zen/qa/trace_conformance.py` (hidden_reference_leak, customer_heard_undelivered, final_state_mismatch), `src/zen/evaluation/applicability.py` (5-check gate), `check_lint.py`, `invocation_rule.py`.
- Registries/configs, taxonomy, rubrics (full draft + extract for A01.S01, A04.S01, A08.S01, A09.S01).
- C+ engine: `engine.py`, `customer_single.py`, `runtime.py`, `channel_det.py`, `branch.py`, `triggers.py`, `profiles.py`.
- `exp9_traces/`: 5 accepted + 1 rejected (the only rejected trace exp9 produced; 260 other attempts were provider errors with no trace).

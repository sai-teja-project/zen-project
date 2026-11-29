# Zen Eval Data Engine

Builds coverage-aware **frozen-checkpoint benchmarks** for the conversational LLM inside cascaded Indic voice
agents (Audio → VAD → STT → **LLM** → tools → TTS). Domain: Automotive. Languages: hi-IN, ta-IN, te-IN, kn-IN,
ml-IN, mr-IN.

```
sample config ──► one LLM call ──► full reference call (event trace)
   (code)          (generator)            │
                                          ▼
                 validate (schema, chronology, visibility, leakage, hearing) + sandbox replay ──► reject
                                          │
                                          ▼
                 extract frozen checkpoints at agent decision points
                 (applicability gate: generator labels accepted only if rubric triggers hold)
                                          │
                                          ▼
          freeze (family-level splits) ──► run candidates (single response / bounded tool rollout)
                                          ──► deterministic assertions + batched judge ──► report
```

Status: **engineering pilot**. Everything runs locally with mock providers; no real model has been called. Read
[docs/LIMITATIONS.md](docs/LIMITATIONS.md) before interpreting any number.

## Setup

```bash
python3 -m venv .venv && .venv/bin/pip install -e '.[dev]'
export PATH=$PWD/.venv/bin:$PATH
cp .env.example .env   # only needed for real providers; set model names + keys there
./scripts/demo.sh      # full local pipeline with mocks (~20 s)
pytest -q              # 63 tests
```

## CLI

```bash
zen import-taxonomy --file "Zen eval axes.xlsx"                       # 10 axes, 35 sub-axes, 286 variants
zen import-domain --domain automotive --file source/automotive_artifact/automotive.html
zen sample --dataset exp1 --count 100 --seed 42                        # naturalistic configs, no LLM
zen sample --dataset exp1 --count 5 --seed 7 --matched                 # matched families x 6 languages
zen pilot-configs --dataset pilot                                      # 30 matched + 4 counterfactual
zen prompt-preview --dataset exp1 --index 0                            # inspect the exact generation prompt
zen generate --dataset pilot --provider mock-generator --dry-run       # 1 inference per config, resumable
zen validate --dataset pilot
zen audit --dataset pilot --provider mock-auditor --sample-rate 0.2    # optional, costed as stage=audit
zen extract-checkpoints --dataset pilot
zen coverage --dataset pilot                                           # variant x language, sqlite + json
zen generate-gaps --dataset pilot --out-dataset gaps --max-configs 30  # greedy diagnostic configs for deficits
zen freeze --dataset pilot --version v0.1 --allow-provisional
zen evaluate --benchmark v0.1 --model mock-candidate-careful --judge mock-judge
zen compare --benchmark v0.1 --models mock-candidate-careful,mock-candidate-eager
zen report --benchmark v0.1 --model mock-candidate-careful --dataset pilot --output report.json
zen export-harness --benchmark v0.1 --output harness_turns.jsonl
zen costs --dataset pilot --benchmark v0.1 --model mock-candidate-careful
```

Real providers: profiles in `configs/providers/profiles.yaml` (`claude-generator`, `gemini-generator`,
`candidate-openai-compat`, `candidate-local-vllm`, `judge-gemini`, …). Model names come from env vars; keys are
read from the environment only. `--dry-run` refuses any non-mock call. **No paid run happens unless you choose a
non-mock profile.**

## Repository layout

```
configs/      providers/ (profiles, pricing) sampling/ (dimensions, constraints) coverage/ (targets)
registries/   evaluation/ (zen_taxonomy.json + rubrics/*.yaml)  languages/ (6 locale YAMLs)
              domains/automotive/ (catalog.yaml imported from source, tools.yaml, scenarios/*.yaml)
prompts/      trace_generation/v1 (contract + naturalistic + diagnostic), evaluation/judge_v1, semantic_validation/audit_v1
src/zen/      schemas/ registries/ sampling/ generation/ providers/ environment/ domains/automotive/
              validation/ checkpoints/ execution/ evaluation/ coverage/ reporting/ storage/ export/ fixtures/ cli.py
source/       automotive_artifact/ (downloaded ZenVoice-Bench catalogue files, read-only input)
data/         datasets/ benchmark_versions/ execution_results/ cache/   (generated)
docs/         CANDIDATE_INTERFACE.md  HARNESS_INTEGRATION.md  LIMITATIONS.md
tests/        unit/ integration/
```

## Key design rules (where they are enforced)

| Rule | Enforced in |
|---|---|
| Agent never sees reference speech, background speech, customer state, future events, labels | `schemas/trace.py` default visibility; `checkpoints/interface.py`; `checkpoints/extract.py::assert_no_leak`; tests |
| Agent output must not use values only present in hidden speech; customer cannot react to undelivered speech | `validation/validators.py::check_information_boundaries` |
| Tool results must equal deterministic sandbox replay (incl. faults); mismatch rejects the trace | `validators.py::replay_tools`, `environment/sandbox.py` |
| Timeout before vs after commit; idempotent retries | `environment/sandbox.py` |
| Generator labels are proposals; accepted only if rubric triggers hold at the boundary | `evaluation/applicability.py` |
| Applicability fixed before the candidate runs (no dodging by silence) | `evaluation/evaluator.py` |
| Candidate runs isolated from each other | `execution/runner.py::restore_sandbox` |
| Coverage per language, clustered by parent trace | `coverage/engine.py` |
| Splits by scenario family; versions immutable | `storage/freeze.py` |
| Costs separated: generation / audit / candidate / judge | `providers/base.py::Ledger` |

See [docs/HARNESS_INTEGRATION.md](docs/HARNESS_INTEGRATION.md) for the Zen Harness assessment and adapter.

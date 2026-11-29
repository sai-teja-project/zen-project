---
name: zen-benchmark
description: Build, validate and run Zen frozen-checkpoint benchmarks for the LLM inside Indic voice agents (Automotive; hi/ta/te/kn/ml/mr). Use when the user wants to sample call configs, generate complete reference calls (incl. Claude Code authoring via the handoff provider), validate traces, extract checkpoints, check sub-axis coverage, freeze a benchmark, evaluate candidate models, or export review material. Not for training-data generation.
---

# Zen benchmark workflow

Repository: the `Zen_Eval_Data_Engine` root (contains `registries/`, `configs/`, `src/zen/`). Always run
`export PATH=$PWD/.venv/bin:$PATH` first. Read `README.md` and `docs/LIMITATIONS.md` before interpreting results.

## Non-negotiable rules
1. **Sub-axes are the evaluation unit.** Axis = aggregation; variants (e.g. `A04.S01.V07`) are breadth guidance and
   descriptive manifestations only. Never report per-variant scores or set variant coverage targets.
2. **The unit of generation is a complete call** (opening → progression → ending). Outbound prefetch goes in
   `phase: "pre_call"` before `call_started`; nothing in-call happens before someone speaks.
3. **Conversation first, labels after.** Write the call from sampled conditions; propose opportunities afterwards.
   Never shape dialogue to hit labels. Straightforward calls are valid data.
4. **Information boundaries.** The agent sees only its prompt, pre-call context, final STT, runtime events and tool
   results. The customer reacts only to delivered speech. Validators reject leaks — do not weaken them to pass a trace.
5. **Never patch a wrong tool result** that later dialogue depended on: fix and regenerate the trace.
6. **A 100% acceptance rate is not a goal.** Report rejections honestly with their codes.
7. **No paid API calls** without explicit user authorization; use `--dry-run` with mock profiles otherwise.
8. Do not present hand-authored or Claude-Code-authored traces as evidence of a production generator's quality.

## Pipeline (CLI)
```bash
zen sample --dataset D --count N --seed S [--matched]       # scenario-conditioned configs (no LLM)
zen prompt-preview --dataset D --index 0                     # inspect the exact v2 generation prompt
zen generate --dataset D --provider <profile> [--dry-run]    # one inference per config, resumable
zen validate --dataset D                                     # deterministic validation + sandbox replay
zen audit --dataset D --provider <judge-profile>             # optional semantic audit (separate cost stage)
zen extract-checkpoints --dataset D                          # 5-check sub-axis applicability gate
zen coverage --dataset D                                     # sub-axis x language, clustered by parent trace
zen generate-gaps --dataset D --out-dataset G                # diagnostic configs for deficits (+ diversity hints)
zen freeze --dataset D --version V [--allow-provisional]     # immutable, family-level splits
zen evaluate --benchmark V --model <candidate> --judge <judge>
zen report --benchmark V --model M --dataset D --output r.json
zen compare --benchmark V --models A,B
zen review-export --dataset D [--benchmark V --model M]      # human-review Markdown per trace/checkpoint
zen export-harness --benchmark V                             # Zen Harness turn format
zen costs --dataset D [--benchmark V --model M]
```

## Generating calls with Claude Code (handoff provider)
1. `zen generate --dataset D --provider claude-code-handoff` writes `data/handoff/claude-code-handoff/<config_id>.prompt.md`.
2. Read each prompt (or a condensed brief of its facts — never anything the generator would not have). Author the
   response with `scripts/handoff_authoring.py` (`T`, `.precall`, `.c`, `.cut`, `.backchannel`, `.silence`, `.call/.res/.err/.pending`,
   `.opp`, `E()` for STT errors with recoverability). Put scripts in `scripts/handoff_traces/`.
   - Compute tool results only from the documented rules in the prompt; use a calculator for arithmetic; never call the sandbox.
   - STT transcripts render numbers as digits; reference speech keeps the spoken words.
   - Vary flow per language in matched families; never translate one dialogue.
3. Run `scripts/check_handoff.sh D` (ingest + validate + observed complexity). Fix genuine trace errors, record them
   as rejections in your report, then re-run. The handoff provider is never cached.

## Interpreting validator codes (fix the trace unless noted)
`lifecycle_mid_call_start` prefetch not marked pre_call · `hidden_reference_leak` agent used unheard words ·
`customer_heard_undelivered` customer used content from a cut-off reply · `ungrounded_number` /
`ungrounded_tool_argument` value not visible/derivable at that point · `tool_result_mismatch` / `final_state_mismatch`
result contradicts the sandbox · `interruption_structure` cut without a valid barge-in ·
`stt_missing_reference` claimed STT error without reference speech · `terminal_state` outcome not allowed by the
scenario (check whether the scenario registry is too narrow before changing the trace).
Warnings: `stt_undeclared_difference` (often digit normalisation), `intended_complexity_not_realised`, `lifecycle_*`.

## Where things live
Taxonomy `registries/evaluation/zen_taxonomy.json` · sub-axis rubrics `registries/evaluation/subaxis_rubrics/` ·
domain `registries/domains/automotive/{catalog,tools}.yaml, scenarios/` · languages `registries/languages/` ·
prompts `prompts/trace_generation/v2/` · sampler `configs/sampling/` · coverage targets `configs/coverage/`.
Tests: `pytest -q` (must stay green). Root-cause history: `docs/ROOT_CAUSE_ANALYSIS.md`.

## Report back with
accepted/rejected counts and codes, observed (not intended) complexity, checkpoints and sub-axis labels per
checkpoint, coverage deficits by sub-axis × language, manifestation diversity, cost per stage, and what remains
provisional (draft rubrics, mock judge, no native review).

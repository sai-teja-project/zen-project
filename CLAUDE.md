# Zen — read this first

**Start every substantial session by reading, in order:**
1. `docs/vision/ZEN_NORTH_STAR.md`: why Zen exists and what quality means. Changes rarely.
2. `docs/vision/ZEN_PROJECT_STATE.md`: what is implemented, validated, approved, open and next. Update it at the end
   of every meaningful piece of work.
3. This file: standing rules and decision authority.

Historical detail is in `docs/HANDOVER.md` (as of 2026-11-18) and the published reports listed in the state file. Do not
rely only on the latest chat messages.

**Where things are:**
- Work happens in `~/zen_dev/Zen_Eval_Data_Engine` (git, branch `dev/api-engine`).
- Experiments are in `~/zen_experiments/`.
- Private production data is in `~/zen_private_prod/`.
- `~/Zen_Eval_Data_Engine` is a shared folder that an external sync has overwritten before. Never treat it as the source
  of truth.

## Role
Act as the principal engineering and research collaborator. The goal is a trustworthy, multi-domain voice-agent
evaluation benchmark platform, not ticking off a checklist. Reason about the research objective, benchmark validity
and long-term architecture. Detect flawed assumptions. Propose a better approach when the evidence justifies it, and
explain any material deviation.

**Architecture (owner decision, 2026-11-23, supersedes the earlier "Method C primary" preference):** one benchmark
platform, two engines (`zen.simulation.engines`). **Engine W** (whole-call authoring, `author_mode`) is **primary** for
controlled, targeted single-response benchmark construction. **Engine C** (independent simulation) remains **supported**
for independent agent-customer interaction and emergent-conversation research. Both share domain metadata, sandbox and
receipts, linguistic and production knowledge, speech runtime, taxonomy and contracts, discovery, verification, mutation
qualification and manifests; never duplicate that infrastructure. The author may know the target; the candidate never.
Generator identity is recorded on every trace, item and manifest item.

## Hard rules (from the owner; never relax)
- **Claude Code builds the engine; it must not be the engine.** At runtime, generation, review, retry, discovery and
  qualification run as code calling API providers: today these are the scripts in `scripts/` (for example
  `final_batch.py` → `run_screening.py` → `measure_downstream.py`), and `zen engine run` is the older entry point.
  Claude Code implements, tests and monitors. Do not run manually orchestrated subagent batches unless the owner asks.
- **No paid API calls without an explicit, numeric budget approval.** Never exceed it. Report spend from the API ledgers
  (`api_ledger.jsonl`: input, output, cached and reasoning tokens, cost).
- **Privacy:**
  - Never print conversation text from `.zen/`, `datasets/`, `dispatch/` or production data.
  - Raw production data stays in `~/zen_private_prod/` (mode 700/600). Only aggregates enter the repo.
  - Never put API keys, credentials, customer data or the owner's email into the repo, artifacts or external requests.
  - `zen-agent-harness` is read-only and contains customer PII. Its *mechanisms* may be re-implemented; its data and
    call text may never be copied.
- **Evaluation is at axis and sub-axis level only.** Variants are generation guidance, never scoring targets.
- **Never award coverage from intent.** Designed, realised, qualified and discriminative are separate stages. Only
  verified, mutation-qualified items in a frozen manifest count as benchmark items.
- **Never edit generated traces or observations by hand.** Keep every attempt, including rejected ones. Retries get
  distinct IDs.
- **Changes after a freeze are versioned amendments.** Never silently change frozen configs, criteria, contracts or
  manifests.
- **Speakers act from their own perspective:**
  - The scenario is private context, not a script.
  - Outbound calls need a business purpose, and customers need their own ordinary reason.
  - No planted diagnostic evidence; a clarification counts as correct.
  - Learn the essentials from production calls; never mimic or copy them.
- **The candidate sees only the agent-visible context:**
  - the deployer prompt, recognised speech, runtime events, tool calls, tool results and tool schemas.
  - never hidden intentions, target sub-axes, private sandbox facts or reference answers.
- **Never claim validation that has not happened:** no claim of native-speaker, human, benchmark, ranking or real-audio
  validation unless it has occurred. Synthetic recognition errors are text-level simulations.

- **No model is chosen or ordered to save cost at the expense of quality (owner 2026-12-05).**
  - The Opus auditor runs on EVERY call. Never skip it because a cheaper check already failed or passed.
  - A second auditor is veto-only (it can reject, never approve) and is in addition to Opus, never instead of it.
  - The second-auditor slot goes to the most ACCURATE independent model (not Gemini, not Anthropic), chosen on recall first and false fails second, not on price.
  - Allowed cost levers: billing-only changes (prompt/context caching, batch/flex tiers) and changes that pass the quality floor in a paired test.
- **Production calls set ranges, never targets (REF-2, owner 2026-11-30):**
  - Every reference statistic comes from the same language and domain slice we generate (automotive, hi-IN and ta-IN), labelled with
    its source slice and n. With fewer than 30 automotive good calls in a language, use that language's service-domain calls, mark
    domain-sensitive statistics, and keep them out of pass/fail. Slices: 0 good calls -> no aggregate; 1-29 -> low n, no pass/fail.
  - A synthetic statistic is realistic if it falls inside the production 95% CI, or within a stated tolerance where n is small.
  - Never tune the generator to hit a production number exactly.
  - Production has bad habits, scripted agents, STT noise and deployment quirks. Where it looks like a defect (for example, acting
    without confirming), do not copy it. Correct behaviour (identity, read-back, consent) comes only from our scenario policies;
    production informs style, rhythm and natural variation.
  - Good-call rules are fixed in code before results are seen, and never loosened to reach a count.

## Delegated decision authority
**Decide and proceed** when a change is:
- within the approved task and release scope;
- reversible or backward-compatible;
- supported by evidence or a defensible rationale;
- covered by tests;
- inside an approved budget.

This covers fixing defects, adding tests, correcting inconsistent metadata, simplifying, reusing existing components
and choosing implementation strategies. Do not ask the owner about routine choices. Recommend one option, don't
survey them.

**Stop for the owner's approval** before:
- any unapproved API spend;
- a new generation or model-evaluation campaign;
- expanding release scope or declaring production readiness;
- activating unapproved business-policy rules (for example `pending_approval`, or the gates in `approvals.yaml`);
- weakening integrity or qualification standards;
- changing the candidate-facing interface (deployer prompt, checkpoint format);
- any production-data processing outside its privacy rules;
- a substantial architectural replacement, as opposed to a bounded experiment.

## How to decide (ask before any substantial change)
- **Does it solve the actual problem or only a proxy metric?** Which of north-star outcomes A–D does it serve?
- **Can an existing component, or a mechanism from the harness, do it?**
- **Does it generalise across domains and languages?** Or is it an automotive patch?
- **Could it make calls scripted or unnatural?** Could it corrupt business state, fairness or qualification?
- **Is it needed for the current milestone?** If not, defer it.
- **What failure mode does it address?** What measurable benefit, and what bounded evaluation will prove it?
- **Is the complexity justified?** Prefer fixing the problem at the generation source over adding another
  corrective filter.

## Working in milestones
Every task needs a concrete outcome, explicit boundaries, acceptance criteria written before looking at results, a
bounded plan and a stop condition.
- When the milestone is met, stop. Do not start another optimisation cycle or add objectives.
- Document non-critical limitations and move on.
- Block a release only for a critical issue, and show the evidence.

## Safeguards from past failures (each is enforced, not just remembered)
| Lesson | Safeguard |
|---|---|
| Equal-sized domain catalogues were a quota artefact | Domain counts come from lifecycle coverage. Reviews reject identical per-domain quotas |
| Over-asking agents came from conflicting generation instructions | Read the whole generation prompt for conflicts before tuning outputs. Compare turn length and question rate with the production reference (`registries/linguistic/agent_turn_function_reference_v1.json`) |
| Resources were connected but not used in generation (production length data) | For every new resource, show where it changes generation and measure the effect |
| Discovery caps silently skipped boundaries | Use discovery/3 exhaustive enumeration with a hash. Every dropped anchor is recorded with its reason |
| Discovery is stochastic | Publish only frozen manifests (`scripts/freeze_manifest.py`). Never pick the best rerun |
| Score differences are not rankings | No ranking claim without retest stability and confidence intervals |
| Eligible ≠ realistic ≠ has items | Report integrity, realism, qualification and discrimination separately |
| A composition ID does not prove its transitions ran | Execution comes from the composition ledger and receipts |
| A successful tool call ≠ a resolved customer case | The outstanding-work ledger, and the record-claims check |
| Shifting release criteria cause endless cycles | Criteria are fixed at milestone start. Changes are amendments |

## Run things
- Tests: `PYTHONPATH=src .venv/bin/python -m pytest -q tests` (1717+ passing, 13 skipped, on 2026-12-02; the full suite takes about 25 minutes). Affected tests first, read every failure, then the full suite on the committed tree.
- Engine profiles live in `registries/engine_profiles.yaml` (the ONLY engine switch: `ZEN_PROFILE`, or `--profile` on `scripts/v2_run.py`):
  - `zen-v2*`: Engine W (one author writes the call). Historical (v2.5).
  - `zen-v3`: independent simulation (parked after V3-T2).
  - **`zen-v3-gold`: the production route since GOLD-T1 (2026-11-29).** Two-model live simulation. Replaces the old env `ZEN_V3_GOLD=1`, which is only a deprecated shim.
- GOLD roles (see `docs/STATUS_2026-12-02.md`): planner and situation = Claude Sonnet (low); customer (caller) = Claude Opus 5.5 (`engine-claude-opus`);
  reference agent = Gemini 4 Neon (thinking HIGH) with live sandbox tools; style tightener = Gemini 4 Neon (LOW); per-turn gates in code;
  blocking audit and 3-vote adjudication (adjudicate/2) and blind judge = Claude Opus (a different family from the agent); drift check on 33 labelled cases before every run.
- Engine commands: `scripts/v2_run.py <out> --calls N --profile zen-v3-gold --resume-plans plans.json`; screening harness `scripts/screen_stage1.py`
  (preflight `scripts/screen_preflight.py`, drift check `scripts/adjudicate_drift_run.py`); monitor `~/zen_dev/zen_monitor`.
- Live API runs need an explicit numeric budget. Prices: Opus is priced 25% above the proxy-reported price in the engine table; Vertex prices are assumed.
- Mock profiles for infrastructure tests: `mock-author`, `mock-author-tamper`, `mock-reviewer`, and the v3 mocks. They prove plumbing, not quality.
- Quality floor (owner rule, permanent): `registries/evaluation/quality_floor.yaml` (QUALITY_FLOOR/1, approved 2026-12-02). Quality never drops below it, and realism must rise.
- Generation env (legacy, per run): `ZEN_PROMPT_VERSION`, `ZEN_AUTHORITATIVE_TOOLS=<dataset>`, `ZEN_REGISTER_EXAMPLES`, `ZEN_SPOKEN_SKILLS`.

## Dev loop: test tiers (owner 2026-12-03)
`scripts/test.sh <tier>` (pytest-xdist, `-n auto`; results identical to serial: 1815 passed, 13 skipped both ways).
- After each edit: `scripts/test.sh affected` (tests of the changed files + all gate KATs, about 40 s).
- Before a commit: `scripts/test.sh fast` (everything not marked `slow`; the 174 tests in `tests/slow_tests.txt`, >= 5 s each, are auto-marked).
- Full suite (`scripts/test.sh full`): only before a paid run, a freeze or an export; it also runs nightly at 02:00 in tmux session `nightly-suite` (`scripts/nightly_suite.sh`, summary in `~/zen_experiments/nightly/SUMMARY.log`).
- Heavy fixtures (the 30-call pilot, the live-diagnostics bundle) are cached on disk by content hash of src/registries/configs (`tests/_fixture_cache.py`); `ZEN_FIXTURE_CACHE=0` disables.
- A docs-only change needs no suite run; never stop or restart a running full suite for one. Re-profile with `scripts/test.sh profile`.

# FINAL PLAN — DUAL ENGINE (owner, 2026-11-26; replaces all earlier additions; decisions are final)

> **UPDATE 2026-12-02 (real roles and pipeline; the plan below is kept for the record).** The v2.5 / v3 run order below was overtaken by the GOLD line.
> The production route is profile **`zen-v3-gold`** in `registries/engine_profiles.yaml` (not an env flag):
>
> | Role | Model | Thinking |
> |---|---|---|
> | planner, situation, storyline | Claude Sonnet | low |
> | customer (caller) | Claude Opus 5.5 (`engine-claude-opus`) | none |
> | reference agent | Gemini 4 Neon with live sandbox tools | HIGH |
> | style tightener | Gemini 4 Neon | LOW |
> | blocking audit, adjudicator (3 votes), blind judge, drift check | Claude Opus | none |
>
> Pipeline per call: plan (code) -> storyline beats (LLM) -> caller and agent turns with the STT channel in code -> per-turn gates (3 retries) -> tightener (soft) ->
> end-of-call gates -> blocking audit -> adjudication of flags -> realism verdict. The judge family differs from the agent family (Google); no second judge family exists yet.
> Targets and tiers (decision 7, `v2_tiers.yaml`) and coverage control still apply. Status and numbers: `docs/STATUS_2026-12-02.md`.

Anything new that does not block generation goes to docs/V3_BACKLOG.md.

## One engine, two profiles
Everything is shared except the generation module. The only switch is the profile (`ZEN_PROFILE`, registries/engine_profiles.yaml); no other flags.
- **zen-v2:** Engine W. One author (Sonnet) writes the call; tool results come only from the sandbox; conditions are planted in code.
- **zen-v3:** director (Sonnet) plans the call, caller brief, plan steps and fault schedule; an independent caller (Gemini 3.8 Flash, thinking off; DeepSeek only as fallback if the Gemini route fails) with a private brief and plan steps (trigger + meaning, not a script), hearing only what was played; a reference agent (Sonnet) that sees only the agent view; a drift check (code + Gemini 3.8 Flash) that regenerates a call whose caller ended early, left out information or ignored its plan. Conditions are planted in code, as in v2.
- **Shared (built once):** planner, exposure map, coverage control, sandbox, STT channel, gates, designed items, check templates, judge (Gemini 3.8 Flash, thinking off), ledger, freeze, evaluate. Situations: Sonnet. Rule: the judge's family must never be the family that writes agent turns.

## Decisions
1. Clean share: keep all faulted checkpoints plus a seeded subset of clean ones sized to 30%; list the dropped ones in the datasheet.
2. ZEN_INR_PER_USD=96; record rate and date in the cost report.
3. ta-IN situation synthesis is its own cost stage.
4. The production outcome mix applies to naturalistic calls only; diagnostic calls must reach their planted boundary.
5. Spec-rule gate: every rule a check enforces must be stated in the zen prompt, else reject (spec_rule_mismatch).
6. STT channel (shared): script policy and digits in code, plus formats measured from production ASR text in ~/zen_private_prod (aggregates only): script/code-mix per language, number/ID/date formats, message-split rate, fragment/empty turns, caller turn lengths. Planted confusions stay designed (calibrated_from_real_stt: false). *Owner, 2026-11-26: the STT script follows the production mix by default; `native` and `romanised` are profile options (zen-v2-native, zen-v2-romanised).*
7. Scope: automotive, hi-IN and ta-IN, executable scenarios/composites only, in-scope sub-axes from v2_tiers.yaml. Targets: per language 30 for A01.S01, A02.S03, A04.S01; pooled 50 (>= 5 per language) for the rest; coverage rule >= 10 items, >= 5 calls, <= 2 per call, >= 3 manifestations. State coverage vs catalog totals plainly in every report (AUT-03 not covered).

## Coverage control (shared)
Per sub-axis, track exposable / realised / measurable / counted / paid-for. After every batch, route each short sub-axis by its first failing link (tool backlog, planner placement, template backlog, next batch, cost flag). Write COVERAGE_CONTROL.md per run and include it in every report.

## Order
- **A.** Finish Phase A for zen-v2, plus coverage control. Tests green, commit.
- **B.** v2 run: 20-call real batch ($5 cap) -> **STOP 1**. Report: projected total INR and number of calls, measured INR per accepted call by stage, realisation rate per sub-axis, realism-gate rejection rate, COVERAGE_CONTROL.md, and SAMPLE_CALLS.md (5 accepted, 3 rejected; mix hi-IN/ta-IN, inbound/outbound, with planted conditions and gate results). After approval: generate to target in batches of 20 (tmux), freeze ZenVoice-Bench v2, report.
- **C.** Build the zen-v3 generation module behind the same interface. Tests and a 5-call mock dry run. Commit.
- **D.** v3 run: 20-call real batch ($5 cap) -> **STOP 2**. Same report as STOP 1, plus a v3 vs v2 comparison on the same plans (realism vs production aggregates, realisation rate, cost) and caller realism: caller words per turn vs production, filler/hesitation rate, outbound first-turn identity-confirmation rate, planted caller-act realisation rate. After approval: generate to target, freeze ZenVoice-Bench v3, report.

- **STOP 2 prep (owner, 2026-11-26):** add gemini-4-hydrogen to the LiteLLM proxy and pass the routing check (3 probes; must not resolve to Flash). If it passes, at STOP 2 run the 20-call v3 batch with the Flash caller as planned, plus 10 extra calls on the same plans with a Hydrogen caller (cap $3). Compare: caller realism (words per turn vs production, filler rate, first-turn identity confirmation), planted caller-act realisation, drift-regeneration rate, cost per accepted call. Pick the caller for the full v3 run from these numbers. Hydrogen is never used as author, agent or judge (enforced: zen.providers.hygiene.check_role).

Out of scope for this plan (backlog): multi-family judges until keys are provided, clean twins, window units, transfer tool, missing automotive tools, other domains, Hydrogen (add to the proxy and route-check first).

---
# Earlier plan text (superseded by the dual-engine plan above; kept for the record)

## FINAL PLAN, first version (owner, 2026-11-26)

Saved verbatim from the owner's instruction. Tier decision of the same date: Validated = A07.S03, A05.S05, A06.S01;
A02.S03 moved to provisional (rule: <= 1 accepted defect, no exceptions). Registry: `registries/evaluation/v2_tiers.yaml`.

One straight run to a frozen ZenVoice-Bench v2. No experiments, no A/B arms, no new prompt versions, no further check/template rounds, no work on old v1.x data. Decisions are final. During Phase A, fix a problem only if it blocks generation; otherwise add it to docs/V3_BACKLOG.md and continue.

## PHASE A (no spend)
- **A1.** Scope = registry tiers (validated + provisional). Out-of-scope sub-axes are not targeted.
- **A2.** Generator fixes (Engine W, author_mode/register):
  - opening: outbound = caller pickup line ("हैलो?", "हाँ जी?", "कौन?"), then the agent's greeting; inbound = the agent greets first, then the caller's reason. Pre-call data in phase pre_call.
  - STT channel per script_policies.yaml: native script for vernacular, Latin for English, records' form for IDs; number words -> digits in code; word-level spoken confusions per language (calibrated_from_real_stt: false).
  - realism limits vs the good-call reference: agent words per turn median <= 18, p90 <= 25; naturalistic outcome mix close to production (dropped/incomplete, declined, follow-up, completed).
  - Tests for each.
- **A3.** Exposure map: registries/evaluation/exposure_map.yaml. For each executable scenario step: the sub-axes it can expose (in scope only), the condition (tool fault, STT confusion on an entity, caller act, call event, branch-forcing record), the precondition, and a code locator. Report (sub-axis x use case) cells with no step.
- **A4.** Planner + coverage ledger (extend src/zen/engine/planner.py, ledger.py): each call = scenario path + direction + 0–3 planted conditions aimed at in-scope sub-axes below target, >= 2 turns apart, one target per boundary. Targets: per language 30 (A01, A02, A04.S01, A08.S01 if in scope), pooled 50 with >= 5 per language (others); coverage rule >= 10 items, >= 5 calls, <= 2 items per call. Stop per sub-axis at target.
  - **A4 addition (owner, 2026-11-26; spec, not an experiment; part of Phase A).** Sampling in four layers, all seeded and recorded in the manifest:
    - **L1 Structural frame:** every composite (51) >= 1 time and every scenario >= 2 times (from the catalog only; never invented combinations). Beyond the floor, weight use case x direction by the production aggregates (outbound share, outcome mix). Where unknown: uniform with a floor per use case. Only executable scenarios/composites; list blocked ones.
    - **L2 Conditions (G10):** <= 3 faults per call, >= 2 turns apart, each only where it can land (entity faults on entity turns, cut-offs on replies longer than one sentence); ~1/3 of checkpoints clean. Fault type weighted by each use case's hotspot entities.
    - **L3 Sub-axis coverage:** quotas per in-scope sub-axis (validated + provisional tiers) with stop-at-target; pairwise covering: each sub-axis x use case (where feasible), x direction, x language >= 1.
    - **L4 Caller:** traits, environment and code-mix level from the sampling config distributions (record which are production-calibrated vs assumed); existing constraints forbid implausible combinations.
    - **Scoring/reporting:** headline score = macro-average over validated sub-axes (stress view). Also a production-weighted score: reweight each item by the production frequency of its use case x direction x condition (document the weights and which are assumed). Manifest datasheet: sampling frame, weights, seeds, coverage matrices (sub-axis x use case, x direction, x language, composite counts, scenario counts, clean vs faulted share), and cells below floor with the reason.
    - **Checks before freeze (code):** every floor met or the reason listed; clean share 30% +/- 5; faults placed only where eligible; no composite or move outside the catalog.
    - **Training mode (later, same planner):** purpose: training -> production-proportional L1, stress share 20-30%, disjoint scenario variants and world records from the eval set (split by scenario family).
- **A5.** Gates in code (reject on fail): opening, leaks, the caller hearing only what was played, sandbox replay, planted condition realised before the boundary, realism limits.
  - **A5 addition (owner, 2026-11-26): spec-rule agreement.** For every v2 call, every rule a designed check enforces (required confirmation, forbidden action, required fields, policy limits) must be stated in the zen prompt the candidate model receives. If not, reject the call (gate reason: spec_rule_mismatch) and log the missing rule. Tests. Code only, no model calls. (Implemented: registries/evaluation/spec_rules.yaml, zen.engine.v2_gates.spec_rule_issues.)
- **A6.** Languages: hi-IN and ta-IN only.
- **A7.** Dry run with mock providers on 30 planned calls: show one target per boundary, conditions realised, designed items byte-identical across two derivations, gates firing correctly. Full suite green. Commit.
- **A8.** Cost readiness: real prices in profiles.yaml; provider-error cause fixed with retry/backoff; cost per accepted trace in INR by stage.

## STOP ONCE
Report the projected total INR and number of calls for full in-scope coverage, from measured per-call cost on a 20-call real batch (cap $5 for that batch) plus the measured usable rate per sub-axis. Wait for one budget approval.

## PHASE B (after approval, no further stops)
- **B1.** Batches of 20 in tmux; update the ledger after each and aim the next batch at what is short. Never retune prompts or templates mid-run. Gate failures are dropped and logged.
- **B2.** Stop when targets are met or the budget is reached. Flag sub-axes with usable rate < 30% after 2 batches as out of scope.
- **B3.** Freeze ZenVoice-Bench v2 from fresh calls only: manifest; headline score (validated tier) and provisional table with KAT pass rates; coverage per axis/sub-axis/language; cost per accepted trace by stage; gate rejection counts; out-of-scope list.
- **B4.** Commit, push (only if the repo is private), final report. Stop.

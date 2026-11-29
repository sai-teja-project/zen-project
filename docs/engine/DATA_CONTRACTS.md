# Zen data contracts: benchmark, dual-prompt evaluation, future training corpus (2026-11-20)

Status: architecture and contracts. Implemented pieces are marked; **no training is authorised**.

## 1. Three prompt artifacts per trace

| Artifact | Purpose | Given to | Status |
|---|---|---|---|
| Generation prompt | Reference-agent request incl. generation scaffolding (voice style block, colloquial examples) | reference agent only | stored per request (payloads) |
| Deployer prompt | Actual deployable agent prompt; `build_agent_prompt` = all components | candidates (Deployer mode); prefix of the generation prompt | **implemented**; reproduced byte-identically for all 27 historical traces |
| Zen prompt | Business-complete, behaviourally minimal: business + interface + security components | candidates (Zen mode) | **implemented** (`agent-prompt-components/1`, `zen.evaluation.prompt_modes`) |

Component classes (`zen.generation.world.agent_prompt_components`): **business** (identity, persona, call context, records,
workflow/SOP, policies), **interface** (voice pipeline, TTS script and digits, no markup, runtime event protocol, STT
caveat, end-call and transfer semantics, error/timeout = outcome unknown), **security** (regulated guidance only as
policy states), **coaching** (language mirroring, reply length, generic grounding reminder, generic tool-use reminder,
error-recovery strategy). Zen keeps the interface facts embedded in coaching lines and drops the coaching.

Known gap: historical generation scaffolding (voice style, colloquial examples) was never part of the Deployer prompt, so
the reference agent was instructed more richly than Deployer-mode candidates. Going forward those become classified
Deployer components (coaching) so the reference agent and Deployer candidates share instructions and Zen omits them.

## 2. Checkpoint contract (dual mode) — implemented

`Checkpoint.prompt_modes` = {deployer, zen: {sha256, chars, component_version, provenance}}; `mode_applicability` =
{deployer, zen: {applicable, reason}}. Same history, tools, sandbox snapshot, limits; sandbox restored per run.
Zen qualification is run independently (never inherited). Sub-axes whose correct behaviour is defined only by an omitted
instruction are Zen-not-applicable (A02.S01 switching rule, A07.S01 formatting). Paired results only on items qualified
and applicable in both modes.

Reported scores: Deployer (instruction-assisted), Zen (minimal scaffolding), Prompt Dependency Gap = paired Deployer −
Zen on common items, per axis/sub-axis with n and families. Zen mode is not a pure measure of model weights: the frozen
history itself demonstrates behaviour.

## 3. Benchmark / training separation — implemented (`zen.data.splits`)

Families are assigned to `benchmark | train | dev` deterministically at creation (salted hash; overrides recorded).
Records are typed and may come only from their split: benchmark_item / candidate_evaluation ← benchmark;
sft_example / preference_pair / trajectory ← train; generation_tuning ← dev. `check()` fails closed.
Never trained on: frozen benchmark items, hidden assertions, candidate responses, reference answers of benchmark families.

## 4. Training record types (contract only)

| Record | Context | Target | Eligibility gate |
|---|---|---|---|
| SFT example | Zen prompt + permitted agent-visible history + tools | verified desirable agent response or action | supervision gate (below) |
| Preference pair | same context | desirable vs undesirable response, with labelled reason | both sides judged; the undesirable side must fail a named criterion |
| Interactive trajectory | Zen prompt + simulator | full agent trajectory with tool executions | whole-trajectory validity + per-turn supervision gate |

Supervision gate (separate from benchmark validity): a reference response becomes positive supervision only if
(a) the trace is validator-clean and not quarantined, (b) the turn passes business-fact and integrity checks,
(c) it is not flagged by the pragmatics review, and (d) a sampled native audit agrees. A conversation can be valid
benchmark material while containing agent behaviour unsuitable as positive supervision (e.g. long written-style turns).

## 5. Provenance carried by every record

family_id and split, situation sha, generation method and models (served identities), prompt artifact hashes, validator
version, quarantine/exclusion decisions, qualification version, and the human/native review status (never implied).

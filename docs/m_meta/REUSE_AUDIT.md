# M-META reuse audit (Phase 0, item 1; 2026-12-01)

What already existed before M-META was built, what M-META reuses, and what is missing. Counts come from the files themselves. No
production text was read into this report; production files were inspected for field names and counts only.

## 1. Metadata v2 package (`~/zen_private_data/repo_local/Zen_Automotive_Metadata_v2_REVISED.zip`, v2.0.0)

| Part | What exists | Reuse in M-META | Missing for M-META |
|---|---|---|---|
| `catalog/use_cases.yaml` | 6 use cases: owner role, KPIs, sensitive domains, authority principle, capability groups | Seed refs for the `use_cases` authoring layer (passed as input refs) | Direction, SOP, persona, policies (typed) and the outbound business purpose as schema fields; owner approval. Your start list has 8 families (dealer sales, service, OEM care, finance, insurance, RSA, test drive/booking, delivery); v2 folds test drive and delivery into sales and has no OEM care |
| `catalog/scenarios.yaml` | 67 scenarios: stage, direction, use case, execution contract, runtime binding | Seed refs for the `scenarios` layer | Paths with typed steps, branches, the 4 outcome kinds, and the caller's private reason per outcome (the GOLD-T5 planned-outcome defect) |
| `catalog/transitions.yaml` | 117 transitions with a source reason and a contract; **no evidence tag, weight or approval** | Seed refs for the transition registry | Evidence (production-observed vs plausible-unobserved), counts, preconditions, direction, `raised_by`, approval |
| `catalog/compositions.yaml` | 51 compositions (39 of 2 scenarios, 12 of 3; 27 inbound, 24 outbound) | Reference only. Under M-META code walks approved edges and never stores fixed compositions | Chain lengths come from production, not from this list |
| `execution/tool_capabilities.yaml` | 97 semantic capabilities, `live_binding` mostly null | Input to the `tools` layer: capabilities to cover | A canonical (entity, operation, scope) per tool; uniqueness |
| `contracts/*` (authority rules, dynamics, faults, governors) | 7 action classes, 9 invariants, 19 faults, 10 governors | Policies and faults feed the use-case and plant layers as refs | Typed policy kinds (identity_gate, refusal, format, tag, …) |
| `metadata_v2/RECONCILIATION.json` (repo) | Runnable status: 12 scenarios runnable with events, 5 lookup-only, 45 missing a capability | Shows which scenarios the current 25 tools can complete | 45 scenarios lack a tool. The scenario×tool matrix must close this gap |

## 2. Repo registries

| Asset | Exists | Reuse | Missing / defect |
|---|---|---|---|
| `registries/domains/automotive/catalog.yaml` | v2 catalogue in repo form (6 use cases, 67 scenarios, 51 composites, 116 transitions) | Same as above | `meta` is stored as a string (it reads as single characters); not schema-validated |
| `tools.yaml` + `tool_chain_v1.yaml` | 25 tools with params, returns and `_errors`; tool-chain/1 adds dependent refs (`price_ref`, `appointment_id`) | Refs for the `tools` layer. The tool-chain idea is kept as `ToolParam.type = ref` with `depends_on` | No canonical tuple. Overlaps: `get_job_card` serves 3 capabilities; `create_rsa_request` serves 4 (bindings.yaml). This breaks "one capability per tool" |
| `metadata_v2/bindings.yaml` | Capability → live tool binding | Overlap evidence for the tools layer | n/a |
| `vehicle_models.yaml` | 11 models; prices only for Creta (2 variants); `price_tolerance 0.15` | `Domain.price_tolerance` concept; band ± tolerance pricing (amendment 17) | Brand↔model rules, prices for the other models, regulatory limits. These are authored in the `domain` layer |
| Archetypes (`exposure_map.yaml`: 9 archetypes, 13 in-scope sub-axes) | Archetype → exposure steps per sub-axis | Not reused for selection: M-META replaces archetype-driven planning with obligations (the GOLD-T2–T5 coverage problem) | n/a |
| `v2_targets.yaml` | Per-language/pooled targets, coverage rule, planting rule (max 3 conditions, min gap 2, 1 target per boundary) | The planting constants (gap 2, one target per turn) carry over; max plants is now 2 (your rule) | Targets per (sub-axis, variant, language, difficulty) cell: the new coverage ledger |
| 167 situations (`situations/*.yaml`) | Hand-shaped situations with literal dates and days (e.g. "17 Nov", "Friday 20th") and literal figures | **Not reusable as templates**: they break clarification 2 (no literals) | Slot-only situation templates (authoring layer) |
| World builder (`situation.build`, `author_mode.vary_records/remap_ids`, `world_check`) | Factor-shift variation, ID remapping, figure signature | Ideas folded into `zen/meta/world.py`: per-call figures, signature over prices and amounts, loud exhaustion (amendment 17) | /1 left sales worlds with an empty signature, and its variation reached only 13 base factors |
| Languages (`registries/languages/{hi,ta}-IN.yaml`) | Script, ranges, politeness, temporal words, weekdays, number conventions, retained English terms, one region default | **Compiled** into the hi-IN/ta-IN locale packs (`zen/meta/locale.py`) | Fraction forms (डेढ़/ढाई/सवा, அரை), gender agreement forms, cities with registration prefixes and dealers (1 per locale today), colloquial slices, per-use-case code-mix norms → `locale_phrasing` layer |
| `stt_confusions_v2.yaml` | Digit and word pairs for hi/ta (`calibrated_from_real_stt: false`) | Compiled into the packs | Calibration against real STT |
| `persona.py` pools | Fictional hi name/area lists; a ta-IN pool (persona/2) | Names compiled into the packs | The hi `AREA` list (which includes "a village near Barabanki") was the source of the GOLD-T5 007 leftover; the M-META locale check treats it as foreign for every non-hi call |
| Colloquial register (`colloquial_sanitized.jsonl`, 21,992 entries) | Phrase-level corrections | Source for the colloquial slices (Phase 1, by concept) | Concept keys (it is phrase-level today) |
| Live viewer stack (`zen/live/events.py`, `diagnostics`, `watch_page`, server) and `providers/base.Client` + `api_ledger.jsonl` | Full request/response events, tokens, cost, latency, ledger rows | **Reused**: authoring goes through `Client` (ledger and `request` events). Added event types `meta_authoring`, `meta_review` and `meta_alarm`, plus a page renderer `zen/live/meta_page.py` on the same events | n/a |
| Privacy guard (`privacy/prod_index.py`) | Production-string index (≥ 24 characters) | Reused by the authoring alarm on every outgoing authoring/review request, mock included | n/a |

## 3. Production data (`~/zen_private_prod`, structure and counts only)

| Source | What it holds | For M-META |
|---|---|---|
| `ref2/pool.jsonl` | 8,172 unique calls. Automotive 519 (hi 240, ta 4, en/unknown 244, other 31) | Input to the local miner |
| Turn format | `[speaker, text]` pairs | **No tool-call logs** and no direction (null for all 519 automotive calls) |
| Scenario labels | 123 of 519 automotive calls carry a scenario label (from earlier labelling) | Possible check set for precision |
| `call_labels_v1.jsonl`, `production_aggregates/call_mix_v1.json` | Earlier code-rule labels (call-mix/1: keyword rules, no model) | Same method family as the proposed labeller |

## 4. What was missing, now built in Phase 0 (code, tests, no catalog content)

- **Schemas** (`zen/meta/schemas.py`, meta-schemas/1) for: domain, use case, policy, tool, scenario/path/step/outcome, situation template, transition edge, composition, locale pack and phrasing, checkpoint, checkpoint set, plant, views, CallInfo, deployment, prompt version and runtime context.
- **Validators:** literal leaks, tool overlaps, the scenario×tool matrix, near-duplicates, zen_prompt coaching, prompt fact/policy parity, deployment subsets.
- **Obligation rules** (core and locale) and the reachability table.
- **Selection machinery:** checkpoints, plants, the coverage ledger and difficulty.
- **World** (3 views + ground truth) and the transition walker with its constraints.
- **The compiler and 12 assertions.**
- **Authoring engine** with reviewer, families, alarms and lineage.
- **Mock profiles** and the observability page.
- **Local miner.**
- **Amendment 17:** parked as stash `stash@{0}` plus branch ref `park/amendment-17` (uncertified).
  - Its 20 failures came from an environment leak: `tests/gate_kats/test_world_diversity.py` imports `scripts/v2_run.py`, which sets `ZEN_PROFILE` and `PROFILE_ENV` (e.g. `ZEN_DOMAIN_CONTRACTS=3`) for the whole pytest process. Older tests restore `os.environ`; the new one did not.
  - Reproduced by running it before `test_opening_gate.py` (7 failures), while each failing test passes alone.
  - The fix's substance is folded into `zen/meta/world.py`, which does not import `v2_run`.

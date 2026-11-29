# Domain understanding and grounding — architecture and plan (2026-11-18)

Status: **design + first deterministic component (implementation matrix)**. The grounding stage below is NOT yet
implemented. Nothing here is claimed as working until its tests and a generation run prove it.

## 1. Responsibilities

| responsibility | owner |
|---|---|
| Domain preparation: use cases, scenarios, compositions, transitions, business knowledge | the Zen team (supplied design) |
| Domain understanding and grounding: turn the design into executable, validated contracts | the engine (`zen domain …`) |
| Benchmark generation, validation, discovery, coverage, export | the engine (`zen engine …`) |

The engine does not research industries or invent scenarios. It interprets what is supplied, derives what is needed
to execute it, and reports every gap or assumption.

## 2. Current state (verified by `zen domain matrix`, docs/engine/AUTOMOTIVE_IMPLEMENTATION_MATRIX.md)

* Supplied design is imported completely: 6 use cases, 67 scenarios, 51 compositions, 116 transitions, 8 call events,
  6 call shapes (`registries/domains/automotive/catalog.yaml`, sha256-identical to the artifact's `automotive.html`).
* Executable: **17/67 scenarios, 7/51 compositions, 9/116 transitions**, through 8 hand-written archetypes
  (7 compositions + 1 standalone scenario, AUT-04-S10). 24 tools.
* There is no shared capability or state layer: each archetype owns its tools, policies and world. The engine is
  therefore *loading eight workflows*, not operationalising the catalogue. One composition has all its scenarios
  executable but in different archetypes and still cannot run, because nothing carries state between them.
* Related but unreconciled source: the artifact's `api/domains/AUT.json` (test-design index from the canonical
  scenarios workbook: 60 use-case items = 42 source + 12 organisation-side + 6 customer-gap, 187 scenarios, 696 test
  designs). It uses a different id space (AUT-UC…, ORG-AUT-…, GAP-AUT-…) with no deterministic mapping to AUT-0x-Sy.
  Treated as supplementary material until the team supplies a mapping.

## 3. Knowledge layers

| layer | scope | today | to build |
|---|---|---|---|
| A. conversational intelligence | all domains | `registries/knowledge/conversation_behaviour.yaml` (CL1–CL8, AR1–AR3, EV1–EV2), 86 spoken-language skills, STT operators per language, turn-shape aggregates | consolidate as a versioned package; retrieval by phenomenon |
| B. business-interaction intelligence | all domains | implicit inside archetype policies | generic primitives: identity/entity resolution, eligibility, scheduling, quotation, authorisation, transaction, commitment, cancellation/refund, dispute, escalation, callback, handoff — each with state schema, preconditions, effects and failure modes |
| C. domain intelligence | per domain version | catalogue + 8 archetypes | grounded package (section 4), derived per domain version, with provenance |

## 4. Grounding stage (once per domain version) — outputs

`registries/domains/<domain>/grounded/<version>/`, each artefact versioned and hashed, each item carrying
`provenance ∈ {supplied, derived, inferred, assumed, missing}` and a pointer to its source:

1. **Entity registry**: customer, vehicle (registration, model/variant, fuel/EV), booking, quotation, exchange
   valuation, loan/EMI, appointment, job card, estimate item, invoice, policy, claim, RSA cover/request, complaint,
   callback, document; relationships (vehicle ↔ booking ↔ loan, job card ↔ estimate items ↔ invoice, …).
2. **Capability registry** (reusable operations = tool contracts): e.g. `quote_on_road_price`, `value_exchange`,
   `quote_emi`, `book_test_drive`, `get_booking`, `cancel_booking`, `schedule_delivery`, `get_service_slots`,
   `book/reschedule/cancel_appointment`, `get_job_card`, `approve_estimate_items`, `get_bill`, `raise_dispute`,
   `check_rsa_coverage`, `create_rsa_request`, `get_complaint`, `reopen_complaint`, `schedule_callback`,
   `transfer_to_human`, `send_document`, … Each: arguments, returns, preconditions, state effects, authorisation,
   error modes. The 24 existing tools become the first members (they are already shared by name).
3. **Policy and constraint registry**: every rule an agent must follow (e.g. "estimate items need explicit customer
   approval", "refund amount per cancellation policy"), with provenance. Inferred or assumed consequential policies
   are listed in the assumption register and are NOT used for scoring until approved.
4. **Scenario contracts** (67): prerequisites, applicable policies, available capabilities, required customer
   information, authorisation needs, state transitions, valid outcome classes, compatible next scenarios, potential
   sub-axis opportunities (prior only).
5. **Composition and transition contracts** (51 / 116): shared entities, state carried between scenarios, dependency
   edges (e.g. C02: exchange valuation → reduces principal → changes EMI quote), legitimate branches (defer, abandon,
   revisit, withdraw authorisation), never a dialogue template. Coverage is credited only for transitions actually
   realised and validated in the call.
6. **World generators**: synthetic reference data (prices, registrations, slots, job cards, policies) within supplied
   or approved constraints; seeded and reproducible.
7. **Opportunity map**: per scenario/composition/transition, plausible sub-axes and the observable conditions they
   need (planning prior only; coverage only from verified discovery).
8. **Readiness report**: the implementation matrix extended with contract completeness, plus an **assumption
   register** and **missing-dependency report** for the team to confirm.

Process: deterministic parse of the supplied design → bounded, structured LLM proposals (direct API, one domain pass,
cross-family check) for contracts the design does not state → deterministic consistency checks (every capability has
an executable implementation; every transition's carried state exists in both scenarios; outcome classes are reachable)
→ team confirmation of consequential assumptions → compile.

## 5. One contract for generation, sandbox and validation

* Sandbox: a generic interpreter executes capability contracts over a single world state for the whole call (no reset
  between scenarios), replacing per-archetype tool lists with the capabilities a composition needs.
* Generation: the request retrieves only the relevant subset (the composition's contracts, policies, tool schemas,
  initial world, customer circumstances, conversational guidance, target conditions). No raw catalogue dump; no script.
* Validation: realised business path, transitions, outcomes and shared-state consistency are checked against the same
  contracts (invalid actions, missing prerequisites, unsupported promises, inconsistent financial dependencies,
  invalid authorisation, wrong outcome class).
* Planning: allocation reads readiness (only executable compositions are allocated) and the opportunity map, and
  updates priors from verified discovery after every round.

## 6. Implementation plan (ordered; each step ends with tests and a generation proof)

1. Schemas for the grounded package + provenance labels; matrix extended to contract completeness. (no model calls)
2. Lift the 24 existing tools and 8 archetypes into capability + scenario contracts without behaviour change;
   regression: existing traces replay identically.
3. Generic composition runtime (shared world state, carried entities); prove on the one composition whose scenarios
   are all executable but split across archetypes.
4. Grounding pass for the **sales/finance cluster** (AUT-01-S1/S2/S3/S4/S5/S15/S16/S17, AUT-02-S1/S2) → compositions
   C01, C02, C03, C08, C26, C27, C41, C42, C44, C46: rich dependent operations (price → exchange → EMI).
5. Workshop cluster (AUT-04, 18 scenarios; C13–C18, C34–C36, C40, C43, C51), then complaints/warranty (AUT-06),
   RSA (AUT-05), insurance (AUT-03), loan servicing/collections (AUT-02).
6. Each cluster: assumption register reviewed by the team before its compositions are allocated for benchmark data.

## 7. Known limits

* Inferred policies are not ground truth until confirmed; until then they may guide generation but not scoring.
* Native-speaker and human validation remain separate, explicit steps.
* The AUT.json test-design layer is not used until it is mapped to the authoritative ids.

# M-META (owner-approved scope, 2026-12-01)

Saved verbatim from the owner's message. Its acceptance criteria are fixed now; any change is a versioned amendment
(`docs/amendments/`). Three parts: the milestone, the Phase 0 clarifications, and the observability requirement.

---

## Part 1: the milestone

New milestone M-META (owner-approved scope). Save this whole message as docs/M_META.md. Its acceptance criteria are fixed now; any change is a versioned amendment.

WHY
GOLD-T2 to T5 plans targeted only 9 of 35 sub-axes: calls were built from archetypes, and the rotation step overrode the planner's coverage-gap choice. GOLD-T5 also showed defects in the data calls are built from:
- shared price lists (000/008);
- identical repair amounts (009/010);
- a record contradicting its situation (009: 23,125 vs 18,500);
- a localisation leftover (007, Barabanki);
- planned outcomes that are never given to the caller;
- STT switching script within a call.
M-META makes the metadata define what each call must test before anything is generated.

PRINCIPLES
1. The LLM proposes, code verifies, the owner approves. Catalog content (use cases, scenarios, SOPs/policies, tool specs, situation templates, locale phrasing, unobserved transitions) is authored by SCRIPTS calling API providers, logged in api_ledger.jsonl. Claude Code builds the engine and is not the engine: never write catalog content by hand.
2. Selection is code-only: obligations, checkpoints, checkpoint sets, plants, difficulty and language, all from a coverage ledger. No LLM picks sub-axes. Remove the rotation override for anything compiled this way.
3. No coverage from intent. A sub-axis counts for a call only with a checkpoint: a trigger turn/phase, the expected behaviour, a hidden ground truth and the failure it catches. Designed ≠ realised ≠ qualified ≠ discriminative.
4. Reuse first: audit Zen_Automotive_Metadata_v2, archetypes, exposure steps, v2_targets.yaml, tools.yaml, the world builder and any transition graph, and report what exists and what's missing before building.
5. Business situations, never scripts. Each speaker acts from their own perspective. Never copy or mimic production text.

LAYERS (versioned registries, with schemas and validators)
- Domain (automotive): entities, brand↔model rules, regulatory limits.
- Use cases: a canonical set for Indian automotive (start from: dealer sales, dealer service, OEM customer care, finance/loans, insurance/renewal, roadside assistance, test drive/booking, delivery; evidence-based additions allowed). Each has a direction, SOP, persona, policies, and the business purpose for outbound calls. I approve the list.
- Scenarios per use case: business paths, branches and outcomes (resolved/declined/escalated/dropped). Each outcome gives the caller its own private reason, so planned outcomes actually happen.
- Tools: a canonical, non-overlapping set (one capability per tool). A scenario×tool matrix proves every scenario is completable; an overlap check fails if two tools serve the same capability.
- Compositions: a single scenario, a within-use-case chain or a cross-use-case chain, inbound or outbound (see COMPOSITIONS).
- World state: sandbox records, computed figures and 7-day slots, split into 3 synced views (agent_view, caller_view, sandbox_state). Figures vary per call, and the diversity signature covers prices and amounts. Records must match their situation.
- Locale pack (see LANGUAGES).

COMPOSITIONS (code never invents them)
- Code only walks edges in an approved transition registry. Each edge has: from/to scenario, the customer's real reason for moving on, state preconditions, direction, an evidence tag (production-observed | plausible-unobserved), a weight and an approval record.
- Production evidence: a pass over ~/zen_private_prod labels each call's intent sequence. Only aggregates go into the repo: transition counts, the distribution of scenarios per call, the in/outbound split. No call text. If labelling needs a model, propose the method, its privacy handling and cost first.
- Unobserved edges: LLM-proposed with a real-world reason, checked by a reviewer from a different family, approved by me. Tag them plausible-unobserved, cap them (propose a %) and report them separately.
- Code constraints:
  - the same customer, vehicle and state throughout the chain;
  - outbound calls have one business purpose, and any later scenario is raised by the customer;
  - chain length follows the production distribution;
  - no cross-business chains without a real shared channel.
- After generation, the audit checks each transition for naturalness; edges that keep failing get demoted.

SUB-AXIS SELECTION
1. Obligations: code derives from the call facts the sub-axes the situation forces. For example:
   - a dated tool → A07.S03;
   - an identity gate before disclosure → A03.S04;
   - two options → A03.S02;
   - a value needed again later → A07.S04;
   - a policy refusal → A08.S01/S02.
   Map the obligation rules against all 35 sub-axes. Mark each sub-axis no rule can force as plant-only or unreachable, with the reason.
2. Checkpoints: each obligation becomes a checkpoint (trigger, expected behaviour, hidden ground truth, failure caught). "Always-on" credit is not allowed.
3. Checkpoint sets: each CallInfo yields 5–6 sets of 4–5 sub-axes; each set is a candidate eval item.
4. Plants: at most 2, in different phases, at least 2 turns apart, one target per turn, feasible only. They cover sub-axes that no obligation forces.
5. A coverage ledger over (sub-axis, variant, language, difficulty) drives selection toward the emptiest cells.

DIFFICULTY
Easy/medium/hard come from measurable settings: chain length, number of plants, ambiguity, recall distance, tool faults and language mixing. These are hypotheses until calibrated by model pass rates.

LANGUAGES
- Each CallInfo = a language-neutral core (use case, scenario, composition, tools, world structure, outcomes, neutral obligations) + a locale binding.
- Locale packs for hi-IN and ta-IN now (schema stubs for te/mr/kn/ml/bn/en-IN):
  - script and code-mix norms per use case;
  - honorifics and gender agreement;
  - number forms (lakh/crore; fractions डेढ़/ढाई/सवा and அரை);
  - date, time and daypart expressions;
  - STT confusion pairs;
  - names, cities, dealers and registration states consistent with the locale;
  - colloquial slices;
  - ONE STT script mode per call.
- Checkpoints store the expected behaviour language-neutral, plus per locale: the trigger phrasing, the accepted surface forms and the failure forms.
- Language-specific obligations come from the locale pack and are never translated across. For example:
  - Hindi परसों ambiguity → A07.S03;
  - fractional amounts → A07.S05;
  - agent gender agreement → A01.S02;
  - native-script share → A02.S03.
- Parallel items: the same core bound to several locales, with re-sampled names and figures and a shared pair_id. Difficulty is measured per language, never assumed equal.
- No native-speaker validation claims; mark everything as not reviewed by a native speaker.

CALLINFO COMPILER: ASSERTIONS BEFORE ANY LLM CALL
- views in sync (the caller view is derived from the sandbox after variation and ID remapping);
- no leaks into the agent view (private notes, ground truth, clean pre-STT values);
- every plant feasible;
- spacing rules;
- every checkpoint complete;
- world diversity (no shared figure signature within a batch);
- records consistent with their situation;
- locale consistency (names, cities, registration state, dealer, no cross-locale leftovers);
- compositions only from approved edges.
KATs from the GOLD-T5 cases: 000/008, 009, 007 Barabanki, planned outcomes, STT script switching.

AMENDMENT 17
Keep it parked on its branch. Report the cause of its 20 failing tests read-only, then fold the fix into the M-META world build.

SPEND
NO paid calls until I approve a budget. NO generation runs in this milestone.

PHASE 0 (₹0, then STOP)
1. The reuse audit report.
2. All schemas, validators, the coverage ledger, the CallInfo compiler and its assertions, plus unit tests and KATs.
3. The authoring scripts (catalog layers, locale phrasing, unobserved transitions), each with a reviewer from a different family, run on mock profiles only. Every output is validated against its schema.
4. The obligation rules, plus the reachability table for all 35 sub-axes.
5. The transition registry schema, the production aggregate miner (dry run, counts only) and the composition constraints; propose the labelling method.
6. A budget proposal: tokens and cost per authoring layer and for production labelling, a hard cap, a projection stop, and the models (authoring and reviewer from different families, from profiles.yaml).
7. A review page, a clean full test run, a commit and the bundle.
STOP and show me: the audit, the reachability table, the labelling method, the budget, and the review page link.

PHASE 1 (only after I approve the budget)
- run the authoring and production labelling;
- I approve the use-case list, scenario catalog, tool set and transition registry;
- the scenario×tool matrix is complete with zero overlaps.
Acceptance (fixed now):
- dry-compile 300 CallInfos at ₹0, all assertions passing;
- all 35 sub-axes reachable, or each listed with its reason;
- the coverage distribution by sub-axis × language × difficulty;
- the transition registry with evidence counts, the plausible-unobserved share, and the chain-length distribution vs production;
- 10 sample CallInfos and 3 parallel hi/ta pairs shown to me;
- spend within the approved cap, reported from the ledgers.
STOP. Generation is a separate decision.

---

## Part 2: Phase 0 clarifications

Phase 0 clarifications:
1. Checkpoint set = one boundary (a turn/phase prefix) bundling the 4–5 checkpoints active there. Every checkpoint in the set needs its own trigger at that boundary, a discriminating expected behaviour and a ground truth. No sub-axis is credited at every boundary by default.
2. Situation templates: forbid literal numbers, cities, dealers, vehicle models and names. Use parameterised slots only, filled after variation and locale binding; the validator fails on any literal.
3. Tools: each declares a canonical (entity, operation, scope) tuple, and pytest asserts uniqueness. The reviewer overlap check still runs for semantic overlaps.
4. Production labelling: propose a fully local method first (tool-call logs, metadata, local rules), with no production text sent to any external API. Report its precision on a small hand-checked sample before using its counts.
5. Approvals: present catalog items to me in batches, reviewer flags first.
6. Mark A10.S01 as undefined (TBD) in the reachability table; don't invent a definition.

---

## Part 3: observability for metadata authoring

Observability for metadata authoring (reuse the live viewer, publishing and diagnostics stack; do not build a parallel one):
1. Every authoring/reviewer/labelling request records: system and user prompt (full text), template id+version+hash, input references, model/provider/profile/params/seed, raw output, parsed output, truncation/refusal/stop reason, per-field schema result, reviewer verdict and reasons, retries with distinct ids and retry reasons, tokens (in/out/cached/reasoning), cost and latency from api_ledger.jsonl. Nothing edited by hand; keep every attempt.
2. Lineage: each registry item → request ids → reviewer verdicts → owner approval → version, with diffs between versions.
3. A live page (private artifact, republished on change, plus the local viewer) with:
   - per-layer progress;
   - schema failure rates per template;
   - reviewer rejection/disagreement and the top reasons;
   - near-duplicates and tool overlaps;
   - literal leaks in templates;
   - catalog coverage (use case × scenario × direction, scenario×tool matrix, sub-axis reachability, language split);
   - locale mismatches;
   - truncations/refusals/empty outputs;
   - spend vs cap, with a projection stop.
   Click any item to see its full lineage, prompts and outputs.
4. Alarms that stop the run and report: schema failure >20% on a template, reviewer rejection >30% on a layer, the projection exceeding the cap, or any production text detected in an external request.
5. Production labelling stays local; the page shows aggregates only.
6. Models: the author family ≠ the agent-under-test family (the agent is Gemini), and the reviewer family ≠ the author family. Propose a pilot inside the Phase 1 budget: 5 items per layer from 2–3 candidate authors, compared on schema pass, reviewer rejection, diversity, realism and cost. Pick from the evidence, report it, then run full authoring.
7. Phase 0 deliverable: the observability schema, the page built on mock-profile runs, and the alarms tested with KATs.

---

## Part 4: amendment A1, deployments, sandbox and prompts (owner, 2026-12-01)

Deployments, sandbox and prompts (owner-approved change to the candidate-facing interface; record it as an amendment):
1. Deployments: group use cases into realistic agent deployments (e.g. dealer service line, dealer sales, RSA helpline, finance/collections, OEM care), each with: the business (brand, cities, hours), handled use cases and directions, a tool subset from the canonical set (no deployment gets all tools), the KB, policies, and a sandbox scoped to that tool subset over a per-business world DB. Propose the deployment list with its reasons; I approve it. Every CallInfo has exactly one deployment_id. Cross-use-case compositions are allowed only within one deployment's capabilities. Large KBs are served through a search_kb tool, as in production.
2. Two static prompts per deployment, both versioned and frozen:
   a. production_prompt: persona, business info, KB/KB-tool usage, SOPs, policies, and explicit behaviour rules (silence, interruption, escalation, no unbacked promises, read-back, brevity, TTS number formatting, language rules), authored in production style.
   b. zen_prompt: persona, business info, policies stated as business rules, and KB/KB-tool. NO behavioural coaching.
   Code checks that the zen_prompt contains no behavioural instructions (a rules list + the reviewer), and that both prompts carry identical business facts and policies.
3. A runtime context block per call (date/time, direction, outbound purpose, caller id, records on screen, language setting) in one fixed template, identical under both prompts. Static prompts never vary per call. Prompt-style variants are a later, explicit robustness factor, not part of this milestone.
4. Validity assertion: every checkpoint's expected behaviour must be derivable from zen_prompt + runtime context + tool results. Reject or flag any checkpoint that needs a production_prompt-only rule.
5. Gold generation uses the production_prompt. Evaluation supports both conditions on the same items, and reports the gap per sub-axis as prompt dependence.
6. Observability: the prompt texts, versions and hashes are shown per deployment on the live page; every CallInfo links to its deployment and both prompt versions.
7. Phase 0 (₹0): the schemas, validators and assertions above, plus prompt templates (filled later by authoring) and the deployment proposal, shown to me with the rest.

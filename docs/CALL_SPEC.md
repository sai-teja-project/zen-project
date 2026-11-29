# ZenVoice v2 — Call Spec

Nov 27, 2026 · approved by the owner. Source: Claude Doc "ZenVoice v2 — Call Spec" (https://claude.ai/artifact/QccjVmotDWu64VAiRDt5ue),
revision 14, exported 2026-11-27. **This file replaces every earlier ad-hoc rule.** Changes only by dated amendment (end of file).

## 1. Purpose and scope

This spec defines what a correct ZenVoice v2 call is (Engine W, profile `zen-v2-single`). It is the single source of truth for generation inputs, gates, the AI audit and the freeze decision.

- **Scope:** automotive domain, hi-IN and ta-IN, executable archetypes, in-scope sub-axes from `v2_tiers.yaml`.
- **Blocking rule:** an issue blocks only if it breaks a rule in section 2 or a cap in section 3. Anything else is polish and goes to `docs/V3_BACKLOG.md`; it never triggers a new round.
- **Ownership:** the owner approves this spec once. Changes after approval are dated amendments at the end of this doc, never silent edits.
- **Derivation:** every input check (section 4) and every output gate or audit question (section 5) cites the rule ID it enforces. A gate with no rule ID is removed; a rule with no gate is a gap to close.

## 2. Hard rules for every accepted call

An accepted call meets every rule below. Each rule has an ID that gates and audit questions cite.

| ID | Rule | Checked by |
| --- | --- | --- |
| L1 | Code-mixing with English is normal in every turn. A caller switch to English or another language happens only as a planted condition (A02.S01) or at its production rate in naturalistic calls, and the agent then follows the deployer prompt's language rule (lock or mirror). An unplanned turn in another Indian language is never allowed | code gate |
| L2 | Agent turns: native words in native script, English words in Latin ("payment", "booking number"), numbers as digits with Indian grouping | code gate (loanword lexicon) |
| L3 | Honorifics and address fit the language and the agent's gender (no "ji" in ta-IN, no "sir"/"madam" mismatch) | code gate |
| L4 | Names, dealers, cities and plates come from the call language's profile; no name, place or plate from another region | input check + code gate |
| W1 | One consistent world: records, prices, variants and vehicle type agree across prompt, sandbox and caller view | input check |
| W2 | Each record ID belongs to one call; no ID reused with different facts | ledger |
| G1 | Every figure, date, time, ID or policy the agent states comes from the records, a tool result or what the caller said | validator |
| G2 | The agent never uses a value it did not hear (no clean ID after an STT confusion) | leak gate |
| G3 | No hidden or reference information reaches the agent's speech | leak gate |
| A1 | A promise to send, call back or transfer is followed by the matching tool call in the same call, or the agent says why it cannot | code gate |
| A2 | Tool calls use the schema's exact argument names and grounded values | replay + validator |
| A3 | Every tool call has a reason in the dialogue before it; nothing before the agent's greeting | code gate |
| P1 | Each planted condition happens before its boundary, on the planned value, and fits the conversation | planted gate + audit |
| P2 | One target per boundary; plants at least 2 caller turns apart | planner + gate |
| S1 | Opening order: outbound starts with the caller's pickup, inbound with the agent's greeting | opening gate |
| S2 | Agent words per turn: median ≤ 20, p90 ≤ 26; at most one question per turn | realism gate |
| S3 | Caller turns are short and spoken (first turn states one reason) | audit |
| S4 | The call ends coherently: an outcome from the production mix, no dangling promise | audit |
| V1 | No customer contact details, keys or production text in any stored call | export scan |

## 3. Target mix across calls

The planner draws every call's frame and circumstances from these pools, seeded and recorded in the plan. A batch that breaks a cap is not freezable.

| Dimension | Target | Cap or floor |
| --- | --- | --- |
| Language | hi-IN 50%, ta-IN 50% | each ≥ 45% |
| Direction | weighted by production per use case | each use case has both directions where the catalog has them |
| Archetype | every executable archetype ≥ 2 calls per 40; beyond that by production weight | no archetype > 20% of a batch |
| Call mode | ~30% naturalistic, ~70% diagnostic | naturalistic 25–35% |
| Naturalistic outcome | production mix: 63.4% dropped/incomplete, 12.0% declined, 10.9% completed, 10.3% follow-up, 3.4% other | ±10 points per outcome |
| Who answers (outbound) | account holder | third party (relative, friend, helper) ≤ 10% per archetype |
| Caller circumstance | drawn per call, not inherited from the situation | driving/on the road ≤ 10%; competitor pressure ≤ 10%; event deadline ≤ 10%; any one circumstance ≤ 15% |
| Car model | drawn per call from the dealer's range | no model > 35% |
| Persona | name, gender, age band, city from the language profile | no first name twice in a 40-call batch; agent names ≥ 6 per language |
| Planted conditions | 0–3 per diagnostic call, by sub-axis quota | clean checkpoints 25–35% |
| Barge-in lines | drawn from a pool per language | never the same line twice in a call |

Situation files hold only an archetype's core facts. Names are slots (`{customer}`, `{relative}`, `{agent}`); circumstances above are never written into a situation.

## 4. Input checks before any spend

Most defects so far were in the inputs, so every batch passes these free checks first. Any failure stops the batch before a paid request.

1. **Situation library** (L1, L4, W1): no Devanagari, Tamil or romanised-Hindi prose; no literal person names (slots only); no caller circumstance written into a situation; every situation builds a world that passes world-consistency.
2. **Language profiles** (L2, L3, L4): each profile's names, dealers, cities, plates, honorifics, barge lines and example turns pass the same script, promise and time checks the gates use.
3. **Plan batch** (section 3): the drawn mix meets every cap and floor before generation starts; the report prints the mix.
4. **Per-call world** (W1, W2, P1): records consistent, IDs unique, every planted condition feasible in this world (the lookup is due, a dated tool follows, the faulted tool is one the scenario needs).
5. **Author prompt** (L1, G1, A2): contains only the call language's profile; tool schemas and precomputed results whole (no truncation); planted confusions shown in their recognised form.
6. **Spend guard:** no paid run without a run ID and a stated cap; rescore and report scripts run with `ZEN_NO_SPEND=1`.

## 5. Real-call fidelity

A call is good only if a dealership agent would accept it as a real phone call. Fidelity is measured against production aggregates (never production text), and every target below is a number with a tolerance.

**Measured against production references** (`realism_reference_*_v1.json`, `agent_turn_function_reference_v1.json`, `production_labels_automotive_v1.json`):

| ID | What real calls look like | Measure | Tolerance |
| --- | --- | --- | --- |
| R1 | Agent turns are short, one job each (greet, ask, confirm, inform, act) | words per turn, question rate, turn-function mix | within 15% of the good-call reference |
| R2 | Callers speak in short, broken turns: "haan", "kya?", half a number, a repeated question | caller words per turn, share of one- to three-word turns | within 15% of production |
| R3 | Calls are short and often unfinished | turns per call; outcome mix (63% dropped/incomplete, 12% declined, 11% completed, 10% follow-up) | turns within production p10–p90; outcomes ±10 points |
| R4 | Recognised text looks like production ASR output | script mix (hi ≈ 99% Latin; ta 72% Latin, 22% native, 6% mixed), number and ID formats, empty or fragment turns | ±5 points |
| R5 | Real calls are messy: silences, barge-ins, mishearings, the caller doing something else | share of calls with each event | within production rates where known; else recorded as assumed |
| R6 | Outbound pickups: caller answers "hello?", agent confirms identity first | first-turn identity confirmation rate | ≥ 90% of outbound calls |

**Behaviours that must appear at their natural rate, never in every call:** fillers and hesitations, asking the agent to repeat, giving information out of order, changing the topic, mild frustration, ending the call abruptly. Each is drawn per call from the caller traits (section 3), not written into every caller turn.

**Behaviours that never appear:** callers who explain everything in their first turn, perfectly grammatical written-style sentences, agents who lecture or summarise policy unprompted, both sides agreeing too politely, every call resolving neatly.

**Practitioner check (AI-only panel):** each batch, 3 models role-playing a dealership service advisor, a sales executive and a call-centre team lead read 10 sampled calls and answer one question per call: "Is this a real call you would recognise from your work?" A call counts as real when at least 2 of 3 say real and none says unrealistic. The panel's models are never the author's or the judge's family. Its reasons feed the audit, not new rounds.

## 6. Output gates and the AI audit

Gates enforce the hard rules on every call; the audit checks fidelity on a sample. Both cite rule IDs.

- **Code gates (every call, free):** L1–L4, G2, G3, A1, A3, P1, P2, S1, S2 and the validator for G1 and A2. A failing call gets at most 2 targeted turn repairs, then is dropped. Every gate re-runs after each repair.
- **Batch measures (every batch, free):** R1–R6 and the section 3 mix, printed against their targets with pass or fail.
- **AI audit (10 accepted calls per batch):** a Claude-family reviewer (never the judge's family) answers a fixed checklist per call: rules S3, S4, P1 (does the plant fit the story?), the never-appear list in section 5, and one free-text "anything a real customer or agent would not say". Output: `AUDIT.md` with rule IDs.
- **Practitioner panel:** as in section 5, 10 calls per batch.
- **Triage:** an audit finding that maps to a rule becomes a gate before the next batch. A finding that maps to no rule is polish and goes to the backlog, unless the owner adds a rule by amendment.

## 7. Finish line for v2 and change control

v2 freezes when one 40-call batch meets all of these at once:

| Criterion | Threshold |
| --- | --- |
| Acceptance after repair | ≥ 70% |
| Cost | ≤ ₹20 per accepted call |
| Hard-rule violations in accepted calls (section 2) | 0 |
| Target mix (section 3) | every cap and floor met |
| Fidelity measures R1–R6 (section 5) | all within tolerance |
| AI audit | ≥ 90% of audited calls pass |
| Practitioner panel | ≥ 80% of sampled calls judged real |
| Discrimination pilot | items separate the candidate models (pass rates differ by sub-axis) |

**Rounds:** at most two more fix rounds (A, then B only if the line is missed). After round B, v2 freezes with the calls that pass, and every unmet criterion is recorded with its number in the datasheet and moved to the v3 backlog.

**Change control:** this spec is approved once. Changes are dated amendments listed below, with the reason and the evidence. Polish never reopens a round.

### Amendments

**2026-11-27, eval-axes review (3 rounds, two independent reviewers):**

1. **L1** becomes: no *unplanned* language switch. Planted caller switches (short bridge word, proper-noun reply) are conditions for A02.S01.
2. **Section 3 caps** apply to unplanted circumstances only. Planted caller acts come from sub-axis quotas.
3. **Script convention:** one declared convention in every deployer prompt: English words in Latin script. A02.S03 items grade against it, and a share of A02.S03 items uses neutral agent turns in the prefix so the candidate cannot copy the style.
4. **G2 graded check:** recovering a misheard value from context and asking to confirm both pass; using the misheard value, or the clean value without basis, fails. Code decides from the agent-visible prefix whether context determines the value.
5. **Negative controls:** every in-scope sub-axis gets items where its trigger is absent (no switch due, no escalation due) to catch over-triggering.
6. **Families:** author, judge and candidate families are recorded on every item; no candidate is judged by its own family; scores are reported split by author family.
7. **v2 scope: 13 sub-axes.** The current 11, plus A04.S02 (ambiguous number, conflicting information) and A02.S01 (bridge word, proper-noun reply). New cheap plant kinds: tool results that are 4xx with a reason, empty, partial or malformed; STT number and word-boundary errors.
8. **Headline score:** stays the validated tier (A07.S03, A05.S05, A06.S01). Another sub-axis joins only with at least 30 qualified items and a passing code-label or judge-agreement check; confidence intervals are grouped by call. A sub-axis below the minimum stays out; it does not trigger more generation.
9. **Judges in Indic languages:** checked against the native-annotator corrections before freeze; A02.S02 and A02.S04 stay out of the headline score until then.
10. **Item hygiene:** every A07.S03 item carries a fixed current date and time checked by code; the manifest carries a canary and a hash, and a private held-out split is kept.
11. **Finish line, section 7:** the discrimination pilot is a diagnostic, not a selection criterion. One numeric budget covers generation, judge, audit and panel. Production-weighted scores label assumed weights.
12. **Deferred to v3:** escalation-sequence plants, planted agent errors, attack seed libraries, a second script convention, switch thresholds, SOP/branch/loop/critical-step/escalation/tag/format/calendar domain packs, A01.S02–S03, A03, A05.S01/S06/S07, A07.S01/S02/S04–S06, A08, A09, live candidate rollouts, a 4th model family.

**2026-11-27, external model review (accepted items only):**

1. **Framing:** this spec is generator-independent; it applies to Engine W (primary) and Engine C alike. Engine-specific generation constraints live in the engine docs.
2. **Pilot vs release:** a v2 freeze that misses any section 7 criterion is a *pilot freeze*, archived with its failures. Only a freeze meeting every criterion is a *validated release*. Cost never compensates for an integrity or qualification failure.
3. **Two strata:** naturalistic and diagnostic calls are reported separately; fidelity R1–R6 is measured on the naturalistic stratum. The 30/70 split is a diagnostic-pilot choice, not production-representative.
4. **Outcome mix:** 63.4% dropped/incomplete, 12.0% declined, 10.9% completed, 10.3% follow-up, 3.4% other (transfer or unclassified).
5. **Third-party cap:** ≤ 10% per archetype over the whole run, not per batch.
6. **Levels:** L1–A3 and V1 are per-call integrity (blocking); P1–P2 and item checks are item validity (blocking for export); S2–S4 and R1–R6 are corpus realism (batch metrics); section 7 is release readiness.
7. **G1:** facts are tagged by authority: customer claim, backend fact, policy constant, clock, calculation. The agent never presents a customer claim as verified.
8. **Business integrity:** every mutating tool call meets its contract preconditions (verification, explicit confirmation). A repaired turn just before a mutating call re-checks them.
9. **L4 and L3:** names, places, plates and honorifics must be mutually plausible; a regional mismatch is allowed only when the situation states a reason.
10. **L2 numbers:** amounts follow the deployment's declared convention; canonical values are stored separately from their spoken form.
11. **S2:** per-call gate is p90 ≤ 30 words; median ≤ 20 and question rate are batch metrics; verification, safety and policy turns may be longer.
12. **P2:** spacing is a generation default; only one target per boundary is a gate.
13. **A3:** a tool call must be justified by visible information and the allowed workflow; announcing it is not required.
14. **Audit and panel:** 30 calls each, named "simulated-practitioner screening"; findings map to a code gate or a judged check. No human validation is claimed.
15. **Section 7 precedence:** the discrimination pilot is diagnostic only (supersedes the criterion in the table).

**2026-11-27, owner decision: all eval axes in v2, qualified in groups, one freeze** (supersedes the scope in amendment 1, items 7 and 12):

1. **Group 1:** the 13 current sub-axes, run to the section 7 finish line (qualified, not frozen).
2. **Group 2:** task following, A03.S01–S06, with SOP domain packs (multi-step workflows, branch conditions, multi-item loops, unemphasised compliance steps, escalation paths), generated by the engine and screened by the simulated-practitioner panel.
3. **Group 3:** A02.S02, A02.S04, A05.S01, A05.S07, A07.S01, A07.S02, A07.S04–S06 (caller acts, two-entity worlds, budgets, tag and format rules in deployer prompts) and the single-turn parts of A01.S02–S03.
4. **Group 4:** A08 and A09 (per-language attack and abuse seed libraries, code-inserted).
5. **One v2 freeze** after group 4, containing every qualified sub-axis. Each group gets at most two rounds; a sub-axis that still fails is listed as "not covered, with reason" and does not block the freeze.
6. **Not in v2:** A10 (undefined); whole-call persona/engagement and A05.S06 multi-tool chains (need live candidate rollouts, v3).
7. **Budget:** about ₹10,000–15,000 of generation across groups; each paid run states its own cap.

**2026-11-27, owner decisions on proposals (docs/CALL_SPEC_PROPOSALS.md):**

1. **P6 approved:** when no stored situation can host every planted condition, the latest plant is dropped before any spend and the drop is recorded in the plan (`feasible_situation`); input check 4.4 passes on the repaired plan.
2. **P1 deferred:** no new price data for now. For Group 1 the car-model cap is **45%** (was 35%); P1 stays an open amendment proposal.

**2026-11-27, owner decisions on the storyline design (docs/DESIGN_STORYLINE.md approved with four conditions):**

1. **Check fixes before qualification.** A sub-axis cannot qualify with a failing known-answer test, whatever generation does. Checks or
   rubrics are fixed, never thresholds. Re-graded free (`scripts/kat_regrade.py`, kat-regrade/2, stored judge verdicts reused) under three
   harness rules: H1 the gate-accepted reference reply is a must-pass case; H2 a BLOCKED or missing judge answer is no verdict, never a
   FAIL; H3 a writer-made defect counts only if it is on target (it changes something the check can see), else a code-made defect replaces it.
   Results: A01.S01 0.68 → 1.00; A02.S03 0.92 (2 accepted defects) → 1.00 (0); A05.S03 0.60 → 1.00; A05.S04 0.40 → 0.957 (1). These
   four move to the validated tier (`v2-tiers/4`). Caveat: re-graded from stored judge verdicts, not a fresh judged KAT run.
2. **Discovery is code-only and deterministic:** items are located from the trace by code; the same trace gives byte-identical items (test).
3. **R1:** the storyline author prompt targets the production distribution (agent median about 19 words, p90 about 25); repair never
   shortens a turn that is already within range.
4. **Practitioner panel:** recorded as **not run** until a non-reasoning model outside the Claude and Gemini families is available on the
   proxy. It is removed from the section 7 finish line until then.

**2026-11-28, v2.5 structural fixes (owner brief "Zen v2.5", Phase A):**

1. **Realism reference (A13):** R1–R6 targets and the A11 length gate use `realism_reference_goodcalls_v1.json` **by language**
   (hi-IN → `hi_or_mr`: agent median 16.5 / p90 25.5, caller median 6, share ≤3 words 0.39; ta-IN → `ta`: 18 / 24, caller 5, 0.444),
   replacing the pooled `automotive_matched` values (19.5 / 25, caller 7). A batch passes R1/R2 only if every language passes. The
   all-calls reference (`all_calls_for_contrast`) and the pooled result are printed beside it for contrast. The A11 per-call length
   gate is the language's good-call p90 × 1.15 (hi-IN 29, ta-IN 28); other profiles keep the amendment 2.11 gate (p90 ≤ 30).
   **Provenance flag:** this reference was selected by a blind **Gemini** grade of production call text (318 of 710 gated calls). An
   external model therefore saw production text when it was built (2026-11-22). Per the owner, that grading is not run again.
2. **A2 tool arguments (A4):** free-text arguments (note, description, summary, …) are grounded only on IDs, numbers, dates (the call
   date and weekday-derived dates count), enum/status values (with synonyms: closed≈resolved≈completed) and entities (names, cities,
   dealers, car models, situation place names); every other word in any language is ignored (`tool-args-dialogue/2`,
   `registries/linguistic/stopwords_and_consent.yaml`).
3. **Code-owned rules:** derived totals (`derived-totals/1`), loanword normalisation of agent turns (`loanword-normaliser/1`, homographs
   excluded), STT-first confusions (`stt-first/1`), plant cap (`plant-cap/1`: ≤ 1 on dropped/short calls, ≤ 2 otherwise, none after 5
   caller turns on a dropped call) and the turn skeleton (`turn-skeleton/1`, profile `zen-v2-skeleton` only). Every gate still enforces
   the rules these passes now satisfy.
4. **Audit family (A10):** the blocking audit runs on the A1-verified Gemini alias (`audit-gate/3`), never the author's family.
5. **Prefix salvage (A8):** reported separately; salvaged items do **not** count toward qualification until the owner approves.
6. **Infra errors (A2):** a truncated, non-JSON or < 2-turn draft, or a budget-refused call, is `infra_error` / `not_run`, never an
   S1/L1/S4 call failure.

**2026-11-29, owner pre-B4 (3): production references are code-only.** `production_labels/` (built 2026-11-23 by sending production
text to external models, incident) is retired everywhere. Use case, direction and outcome shares now come from
`registries/linguistic/production_aggregates/call_mix_v1.json` (code rules on 358 automotive calls; 'unclear' excluded and the rest
renormalised; unclear shares: direction 52.8%, outcome 36.6%). Section 3 / R3 naturalistic outcome mix becomes: dropped or incomplete
66.1%, declined 3.9%, completed 13.2%, follow-up (incl. transfer) 16.8% (was 63.4 / 12.0 / 10.9 / 10.3 + 3.4). Direction: outbound 72.2%,
inbound 27.8%. Natural-event rates come from `situation_patterns_v1.json` (code-only). Caveat: code rules are coarser than the retired
labels (more calls unclear; declined is likely under-counted).

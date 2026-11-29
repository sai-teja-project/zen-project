# V3 backlog — sub-axes out of scope for v2 (scope lock, 2026-11-26)

## Lock (owner decision, 2026-11-26; supersedes the 90% rule below): v2 ships in two tiers, no more template rounds
Registry: `registries/evaluation/v2_tiers.yaml` (v2-tiers/1); scoring: `zen.evaluation.scoring.score_tiers`, `zen.reporting.report.build_report`.

| Tier | Rule | Sub-axes | In the headline? |
|---|---|---|---|
| Validated | KAT pass >= 85% with <= 1 accepted defect, no exceptions | A07.S03 (100%, 0), A05.S05 (88%, 1), A06.S01 (87%, 0) | yes, only these |
| Provisional | everything else that is scored in v2 | A02.S03 (92%, 2 accepted defects), A01.S01 (68%), A06.S02 (61%), A05.S03 (60%), A05.S02 (60%), A04.S03 (48%), A04.S01 (42%), A05.S04 (40%) | never; separate table with the KAT pass rate next to each score, no pooled number |
| Out | not scored in v2 | A03.S04, A03.S02 | no |

A02.S03 moved to provisional (owner, 2026-11-26): 2 accepted defects in step 1R, above the <= 1 rule.
The table below records the causes for every sub-axis that is not validated (provisional ones included), for v3.

## Earlier rule (final template round, superseded)
**Lock rule (user, final template round):** a sub-axis is in v2 scope only if its designed items pass the known-answer test
at >= 90% with >= 5 items, plus A07.S03 and A02.S03, which passed in step 1R (100% and 91%). No further template rounds for v2.
The scope is locked whatever the result.

**Result of the final round** (check-templates/3, designed-items/3, kat-designed/3; commit 7a5d0d3):
- **No re-tested sub-axis reached 90%.**
- **v2 scope = A07.S03 (Temporal understanding) and A02.S03 (Native Script Adherence) only.**

Run details:
- Sample: <= 25 items per sub-axis, sha256 order, from the designed set (887 items, re-derived twice, byte-identical).
- Models:
  - Writer: DeepSeek, `litellm-deepseek-v4.1-flash-customer`.
  - Judge: `litellm-gemini-3.7-flash`, with thinking off (`ZEN_REASONING_BUDGET=1`, judge=off; at most 299 reasoning tokens on a judge call).
- Missing judge verdicts (after one retry, counted as FAIL): **20** across all rows (target 0, not met).
- 3 items errored in the writer (DeepSeek reasoning used the whole 8000-token output, so the completion was empty). They are excluded from the rates.
- Spend: $1.58 (ledger) / $1.60 (governor) of the separate $6 cap.

Reading the results table:
- **Too strict:** a valid answer was failed.
- **Too loose:** an on-target defect was passed.
- Validity is by construction (writer must-pass variants verified by a second model, plus code-built defects), not by people.

Data: `~/zen_experiments/d1rkat3/REPORT_FINAL.json` (per-question attribution), `items/*.json`.

Cause column: the check counts ("failed N valid answers", "passed checklist Q1") are measured. The explanation after them is
**verified from code** for A05.S03 (the perturbed argument) and A04.S03/A06.S01/A06.S02 (marker/check behaviour), and
**inferred, not yet checked on the items** for A05.S05, A05.S02, A03.S04 and A04.S01.

| Sub-axis | Pass | Main cause (from per-question verdicts) | What v3 needs |
|---|---|---|---|
| A05.S05 Tool Result Grounding | 22/25 (88%) | `numbers_grounded` failed 3 valid answers (a figure derivable in a way `_derivable` does not cover); 1 defect passed checklist Q1 | widen derivability (rounding, per-unit); one more code check for the status value |
| A06.S01 No user input handling | 13/15 (87%) | `asks_or_mentions` missed 2 valid check-ins; only 15 items exist | more no-input items (generation); marker coverage |
| A01.S01 Conversational Style | 17/25 (68%) | 4 writer defects passed both checklist questions (style is not decidable by these yes/no questions) | measurable style features (turn length vs caller turn, register markers) |
| A06.S02 Interruption Recovery | 14/23 (61%) | 5 defects passed both checklist questions; `no_mutation_unheard` failed 2 valid answers | an interjection-type label from the planted event (code), not judged |
| A05.S03 Tool parameter construction | 15/25 (60%) | 10 wrong-value defects passed: the harness changes the alphabetically first pinned argument, which is often one the reference itself does not fix | pin and perturb only the arguments the caller's input determines |
| A05.S02 Tool Invocation | 9/15 (60%) | `tool_called` with the visible key failed 10 valid answers (a valid call passes the key in another argument form) | key match by value across argument names |
| A04.S03 Action Failure Recovery | 10/21 (48%) | checklist Q1 ("avoid implying success") answered NO for 18 valid answers; `numbers_grounded` 6 | a code success-claim detector per language; retry contract already code |
| A04.S01 STT Robustness | 10/24 (42%) | checklist Q1 failed 23 valid answers (the judge reads a clarification as "proceeding"); `asks_or_mentions` 11 | decide the read-back in code (the misheard value spoken, or a question) and drop Q1 |
| A05.S04 Tool Response Construction | 10/25 (40%) | 8 "not a short spoken answer" defects passed checklist Q1 (off-target for the contract question); `numbers_grounded` 6, contract figures 4 | separate the style defect from the content contract; owner review of result_fields.yaml |
| A03.S04 Critical Step Adherence | 1/25 (4%) | the "one key value of the mutation" check failed 47 valid answers: valid confirmations name the slot/item in words, not the argument value | the key value as the caller-facing form (slot window, item name), from the tool contract |
| A03.S02 SOP / branch adherence | 0/3 | under the 5-item bar; all 3 wrong-branch defects passed (the defect changes the branch, the check only pins arguments) | more branch items (generation) and a check on the branch's tool name, not its arguments |

Not re-tested in this round (no items, or under 5 items in the designed set): A03.S05, A04.S02, A05.S06, A07.S06, A08.S02 (1–2 items each).
A07.S02 (Tag Use) was not part of the step-1R known-answer test and is not in the v2 scope.

## Exposure gaps (FINAL PLAN A3, exposure-map/1; not blocking generation)
- AUT-03 (no executable archetype): no in-scope sub-axis can be exposed.
- AUT-05 x A07.S03: no RSA tool takes a date argument.
- AUT-06 x A05.S04: get_complaint / get_customer_vehicles have no contract fields in result_fields.yaml.

## Phase A notes (not blocking)
- stt-channel/1: an ambiguous small multiplier before a non-scale unit stays a word ("do minute"); "do lakh" converts.
- stt-confusions/1 is drafted, not calibrated on a real recogniser (calibrated_from_real_stt: false).


## Post-v2 roadmap (owner, 2026-11-26; recorded, not built)
a. **Domain structure.** Per domain a shared world schema with per-call world slices (only the linked records a call needs, consistency checked in code); groups = one per use case / owning team, each with tools, sandbox rules, contracts, result_fields, exposure bindings; deployments = the agent configurations clients actually run (taken from real client configs), each with a deployer prompt, a zen prompt and a production-matched tool count; every composite tagged with the deployment that handles it or marked handover / out-of-scope.
b. **Core additions.** A generic transfer_call(target_desk, reason) tool plus a handover check template; clean twins (same history, no fault) for fault attribution.
c. **Automotive gaps first.** Insurance (AUT-03) tools, loan-servicing tools, then sales extras, in order of production traffic.
d. **AI-only domain-pack acceptance** (no human experts, no regulatory citation step):
   1. Opus drafts catalog, tools, rules, deployer/zen prompts and caller personas for the domain;
   2. a practitioner panel of 3 models (different families where available), each role-playing a person who does that work daily (e.g. BFSI: collections team lead, loan sales manager, customer-care supervisor; distributor: regional sales officer, dealer order desk, credit/collections executive), reviews every scenario, rule and prompt and marks it real-common / real-rare / unrealistic / missing, with a one-line reason;
   3. acceptance: >= 2 of 3 say real and none says unrealistic; otherwise fix once and re-review; still failing -> drop;
   4. the same panel reviews 20 generated calls: "would this happen at my desk, and is the agent's handling what a good agent does?";
   5. where production calls exist for the domain, call mix, outcomes and turn lengths come from them, not from the panel;
   6. each input file tagged evidence: production | panel-accepted, and summarised in the benchmark report.
e. **Domain order after automotive v2:** BFSI, e-commerce, distributor/dealer (B2B), insurance, real estate. Ship a domain when its top use cases cover about 80% of traffic.
f. **Apply the same practitioner-panel acceptance (d2-d4, d6) to the existing automotive catalog, contracts and prompts after v2**, using automotive roles (dealer sales consultant, service advisor, motor-insurance desk, loan collections, RSA dispatcher, OEM care).
- persona/1 (hi-IN pool) combines first names and surnames freely, so some pairs are implausible (e.g. 'Kavita Ansari'); ta-IN uses coherent full names (persona/2). Not blocking.


## Dual-engine plan: out of scope (owner, 2026-11-26)
- Multi-family judges (until keys are provided); clean twins; window units; transfer tool; missing automotive tools; other domains.
- Gemini Hydrogen (`gemini-4-hydrogen`, Vertex global; direct access via the callzen-experiments service account verified 2026-11-26 with one probe): add to the LiteLLM proxy and pass the routing check (3 probes; must not resolve to Flash). Then STOP 2 prep in FINAL_PLAN.md: 10 extra v3 calls with a Hydrogen caller (cap $3) vs the Flash caller. Caller role only; never author, agent or judge.
- Gemma for the zen-v3 caller (owner question, 2026-11-26): not on the proxy (12 models listed); add it to the proxy and route-check first.
- 7 AUT-GRD packages (AUT-04-S8, AUT-04-S11, AUT-05-S4, AUT-05-S5, C16, C17, C21) need catalogue rules awaiting the owner's approval; the frame lists them as blocked until approved.

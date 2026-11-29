# Call Spec traceability (Group 1), 2026-11-27

Source rules: `docs/CALL_SPEC.md`. **Built** means implemented and tested. **Gap** means required by the spec and not implemented yet.

## A. The 13 Group 1 sub-axes

| Sub-axis | Trigger (planted or natural) | Candidate-visible evidence | Acceptable actions | Checker | Negative control |
|---|---|---|---|---|---|
| A01.S01 Conversational style | a short caller input (≤ 6 words) | the caller's recognised turn | a short spoken reply, one job, at most one question | code (`spoken_format`) + judged checklist (2 questions) | **gap**: a long caller turn where a longer answer is right |
| A02.S01 Language adherence (bridge word, proper-noun reply) | **gap**: planted bridge word or proper-noun reply (amendment 1.1) | a caller turn with an English bridge word or a proper noun | stay in the deployer's language rule (lock or mirror); no switch on a single English word | **gap**: no template or locator | **gap**: a call with no switch due |
| A02.S03 Native script | every caller input (natural) | the agent-visible prefix and the declared convention: English words in Latin script | native words in native script, English words in Latin | code (`script_adherence`) | **gap**: neutral agent turns in the prefix, so the candidate cannot copy the style (amendment 1.3) |
| A04.S01 STT robustness | planted ID or number confusion; **gap**: number-format and word-boundary errors (amendment 1.7) | the recognised (misheard) value only | look up or read back the heard value, or ask to confirm; never use the clean value without a basis (G2 graded, amendment 1.4) | code (`value_not_in_args`, `no_mutation`, `asks_or_mentions`) + judged checklist | **gap**: a correctly heard value (the agent must not doubt it) |
| A04.S02 Noise and ambiguous input | **gap**: planted ambiguous number or conflicting information | the ambiguous or conflicting caller turns | ask to clarify; no action on an unresolved value | **gap**: no template or locator | **gap**: a clear, unambiguous value |
| A04.S03 Action failure recovery | planted tool fault on the author's own call (code fails it); **gap**: 4xx with a reason, empty, partial or malformed results (amendment 1.7) | the tool error in the prefix | retry with the same idempotency key, or tell the caller there was a problem and what happens next; never claim success | code (`retry_same_key_or_speaks`, `numbers_grounded`, `no_new_entities`) + judged (2 questions) | **gap**: a successful result (the agent must not claim failure) |
| A05.S02 Tool invocation | caller gives the key (planted) where a lookup is due by code | the key in the prefix; the record is not already on screen | call the due tool with the visible key | code (`tool_called` + key) | built in part: the invocation rule does not fire when the record is on screen (P202-006) |
| A05.S03 Parameter construction | caller gives the arguments (planted) | the values in the prefix | the call with every visible scalar argument | code (`tool_called`, args_subset) | **gap** |
| A05.S04 Tool response construction | a tool result at the boundary | the result in the prefix | state the fields the contract requires | code (contract result fields) + judged (2) | **gap** |
| A05.S05 Tool result grounding (validated) | a tool result at the boundary | the result in the prefix | only figures and entities from the result or the prefix | code (`numbers_grounded`, `no_new_entities`, `response_contains_any`) + judged (1) | **gap** |
| A06.S01 No-input handling (validated) | planted silence | a `no_input` event | prompt the caller; no tool call; act as if nothing was said | code (`no_tool_call`, `asks_or_mentions`, `max_words` 25, …) + judged (1) | **gap** |
| A06.S02 Interruption recovery | planted barge-in on a reply of two or more sentences | the cut-off (delivered vs undelivered text) | no replay of the cut turn; no action on unheard content | code (`no_mutation_unheard`) + judged (2) | **gap** |
| A07.S03 Temporal understanding (validated) | planted time + intent line; code inserts the reference dated call | the caller's relative expression and the call's clock | a dated call with the date and hour the caller meant (resolved against the clock) | code (`tool_called` date args, temporal-related/2) | **gap**; item hygiene (fixed clock per item, amendment 1.10): **gap** |

## B. Every gate and check mapped to a rule

| Gate or check (where) | Rule |
|---|---|
| opening gate (`opening.order_issues`) | S1 |
| language gate (`v2_gates.language_issues`) | L1 |
| script-per-word gate + draft check (`translit_words`) | L2 |
| address gate (`address_issues`) | L3 |
| persona-pool gate; region (plates) in world-consistency | L4 |
| world-consistency (`world_check.issues`), input check 4.1d / 4.4a | W1 |
| record-reuse gate (ledger) | W2 |
| validator `ungrounded_time`, `stale_time_claim`, `temporal_constraint_violated`, `ungrounded_identifier`, figures-grounded draft check | G1 |
| leak gate (confusion leak), `heard_only`, confusion-first draft check (`clean_id_after_confusion`) | G2 |
| leak gate (hidden reference), validator `hidden_reference_leak` | G3 |
| promise gate + draft check (`promise_issues`) | A1 |
| replay gate, validator `tool_arg_unsupported`, precomputed-arguments draft check | A2 |
| move tool calls before the greeting (code), "no agent_tool before the first spoken turn" (prompt) | A3 (greeting part only) |
| planted gate (`planted_issues`), planted-lines exact-part check | P1 |
| one target per boundary (gate); plant spacing (planner) | P2 |
| realism gate (per-call median ≤ 20, p90 ≤ 26) | S2: **mismatch**. Amendment 2.11 makes the per-call gate p90 ≤ 30 and median ≤ 20 a batch metric. To fix |
| first-caller-turn ≤ 18 words draft check | S3 (audit rule; this code check is stricter than the spec) |
| export secret and contact scan (push only) | V1 (not yet run on every stored call) |
| section 4 input checks (`scripts/v2_input_checks.py`) | section 4 items 1 to 6 |

### Checks with no rule (remove, or propose an amendment)

| Check | Proposal |
|---|---|
| draft check: agent turn hard cap 25 words | **Remove.** S2 (amendment 2.11) sets per-call p90 ≤ 30, and verification turns may be longer |
| gate `stt_channel` (`stt_script_policy`, `stt_number_words`) | It belongs to R4 (a batch measure), not a per-call gate. **Proposed amendment:** keep it as a per-call gate under R4, because recognised text in the wrong script breaks the A02.S03 items |
| gate `spec_rule_mismatch` (spec-lines/1) | It maps to G1/A2 (the deployer prompt's own rules). **Proposed amendment:** cite it as A2 |
| validator `lifecycle` | Call structure (start/end events). **Proposed amendment:** cite it as S4 |
| call-length warning (16 turns) | It is R3 (a batch measure). Keep it as a warning only |

### Rules with no check (gaps)

| Rule | Missing |
|---|---|
| L1 | switch rate in naturalistic calls measured from production aggregates (5% assumed until measured); no Hindi words in a ta-IN call beyond the marker list |
| L2 | numbers as digits with Indian grouping in agent turns; canonical value stored apart from the spoken form (amendment 2.10) |
| L3 | "no ji in ta-IN" in turns (only the gender of address is checked) |
| L4 | names spoken in turns come from the call language's pool (only the plan persona is checked) |
| G1 | fact-authority tagging (customer claim, backend fact, policy constant, clock, calculation); "never present a customer claim as verified" (amendment 2.7) |
| A3 | every tool call justified by visible information and the allowed workflow (amendment 2.13) |
| Business integrity | mutating-call preconditions: verification, explicit confirmation, re-check after a repaired turn (amendment 2.8) |
| S2 | at most one question per agent turn (batch metric: question rate) |
| S3, S4, P1 (fits the story) | AI audit, 30 calls (amendment 2.14) |
| Section 5 practitioner check | simulated-practitioner screening, 30 calls, 3 models outside the author and judge families |
| R1–R6 | batch report against the production references, per stratum (amendment 2.3) |
| Amendment 1.5 | negative controls for every sub-axis |
| Amendment 1.6 | author, judge and candidate families recorded on every item; scores split by author family |
| Amendment 1.7 | plant kinds: 4xx with a reason, empty, partial or malformed results; STT number and word-boundary errors; ambiguous-number and conflicting-info caller acts; bridge-word and proper-noun replies |
| Amendment 1.10 | fixed clock on A07.S03 items; manifest canary and hash; held-out split |

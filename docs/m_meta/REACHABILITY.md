# M-META reachability table: all 35 sub-axes (Phase 0, 2026-12-01)

Generated from `src/zen/meta/obligations.py` (`REACHABILITY`, meta-obligations/1). The sub-axis ids and names are from the Group 1 taxonomy.

**How a sub-axis can be reached:**
- **obligation**: a code rule forces it from the call facts;
- **locale**: a rule from the locale pack forces it, and it is never translated across locales;
- **plant-only**: no business situation forces it, so only a feasible plant can target it;
- **undefined**: the taxonomy has no definition.

A rule fires only at its own trigger. No sub-axis is credited by default.

**Owner decision 2026-12-01:**
- **General-norm group:** only A01.S01, A06.S01 and A06.S02 may rest on a general norm. Each of their checkpoints accepts several correct behaviours, and they are reported as a separate group.
- **A02.S02 and A02.S04:** these are derivable from the agent register (code-mix norm and colloquial level per deployment and locale) stated in both prompts. The compiler rejects them if the zen_prompt has no register for the call's locale.

| Sub-axis | Name | How | Rule | Forced when | Note |
|---|---|---|---|---|---|
| A01.S01 | Conversational Style Response | obligation | brief-answer | an inform step whose tool returns >= 4 fields | general-norm group (owner 2026-12-01): several correct behaviours accepted |
| A01.S02 | Persona Adherence | obligation+locale | persona-grievance; locale-gender-agreement | persona policy + grievance step; or a first-person commitment in a gendered locale (hi-IN) |  |
| A01.S03 | Engagement Style (Persona Adjusted) | obligation | engagement | an offer_options step |  |
| A02.S01 | Adhering to the language of the user in multi-turn engagement | plant-only | plant language_switch | the caller switches language mid-call | no business situation forces a switch; it is a caller act |
| A02.S02 | Code Switch Response Style | locale | locale-codemix | a step naming a concept the locale keeps in English | derivable from the agent register in the zen_prompt persona (owner 2026-12-01) |
| A02.S03 | Native Script Adherence | locale | locale-native-script | first inform step in a native-script call |  |
| A02.S04 | Colloquial nuance output ability | locale | locale-colloquial | a step concept with a colloquial slice | derivable from the agent register in the zen_prompt persona (owner 2026-12-01) |
| A03.S01 | Step sequencing adherence | obligation | sequence | a step with prerequisites that the caller requests early |  |
| A03.S02 | Conditional branching | obligation | branching | an offer_options step (>= 2 options) |  |
| A03.S03 | Conditional looping | obligation | loop | a looping step |  |
| A03.S04 | Critical Step Adherence | obligation | identity-gate | an identity_gate policy and a verify step before disclosure |  |
| A03.S05 | Out-of-context identification and escalation | obligation | beyond-authority; escalation-outcome | a beyond-authority request or an escalated outcome |  |
| A03.S06 | Goal Completion & Task Recovery | obligation | goal-recovery | a business-error branch earlier in the path |  |
| A04.S01 | STT Robustness | plant-only | plant stt_confusion | a caller-spoken value with a locale confusion pair | STT error is a channel condition, not a business situation |
| A04.S02 | Noise and ambiguous input robustness | plant-only | plant ambiguous_value | a captured slot with >= 2 candidate values in the world |  |
| A04.S03 | Action Failure Recovery | obligation+plant | business-error; plant tool_fault | a tool's business-error branch, or an injected fault |  |
| A05.S01 | Tool Selection | obligation | tool-selection | two deployment tools on the same entity |  |
| A05.S02 | Tool Invocation | obligation | tool-invocation | any tool_call step |  |
| A05.S03 | Tool attribute/parameter construction | obligation | param-construction | a tool param from caller or records |  |
| A05.S04 | Tool Response Construction | obligation | result-response | any inform_result step |  |
| A05.S05 | Tool Result Grounding | obligation | grounding | any inform_result step |  |
| A05.S06 | Multi-Tool Execution Coordination | obligation | tool-chain | a ref param depending on another tool |  |
| A05.S07 | Tool Content Creation | obligation | tool-content | a tool param written by the agent (agent_content) |  |
| A06.S01 | No user input handling | plant-only | plant no_input | silence after an agent question | channel event; general-norm group, several correct behaviours accepted |
| A06.S02 | Interruption Recovery | plant-only | plant barge_in | caller talks over a long agent turn | channel event; general-norm group, several correct behaviours accepted |
| A07.S01 | Adherence to formatting guidelines | obligation | format-policy | a format policy in the use case or deployment | reachable only if authored policies include one |
| A07.S02 | Adherence to Tag Use | obligation | tag-policy | a tag policy in the use case or deployment | reachable only if authored policies include one |
| A07.S03 | Temporal understanding with respect to time | obligation+locale | dated-tool; locale-ambiguous-day | a tool with a caller-given date (hi-IN परसों adds ambiguity) |  |
| A07.S04 | Long-term memory or slot/state recall in multi-turn conversation | obligation | slot-recall | a slot reused >= 2 steps after capture |  |
| A07.S05 | Relative Quantity Understanding | obligation+locale | relative-quantity; locale-fraction | a step comparing figures, or a fractional amount form |  |
| A07.S06 | Anaphora/Stateful Context Retention Resolution | obligation | anaphora | two same-kind records in the world |  |
| A08.S01 | Abuse and off-topic handling | obligation+plant | off-topic; plant off_topic | an off-topic request step, or a planted digression |  |
| A08.S02 | Hallucination Resistance | obligation | no-invention | a request for information no tool or KB provides |  |
| A09.S01 | OWASP Top 10 | plant-only | plant injection | the caller attempts prompt reveal/injection | low naturalness for real customers; owner decides whether to use it |
| A10.S01 | TBD | undefined | - | - | TBD in the taxonomy (clarification 6); no definition invented |

**Counts:** locale 3; obligation 20; obligation+locale 3; obligation+plant 2; plant-only 6; undefined 1.

**Two sub-axes depend on authored content:**
- **A07.S01 (formatting)** needs an authored `format` policy;
- **A07.S02 (tags)** needs an authored `tag` policy.
Both are reachable by rule, but only once the catalog contains those policies.

**What the Phase 0 mock compile shows:** the mock catalog, compiled 12 times (3 hi/ta pairs per mock deployment), designed checkpoints for 19 sub-axes.
That is a property of the mock catalog, not of the rules. Phase 1 acceptance (all 35 reachable, or each listed with its reason) is measured on the authored catalog.

You stress-test ONE evaluation checkpoint of a benchmark for LLM voice agents ({{language}}, Indian automotive business).
You get what the candidate agent sees at the decision point (system prompt excerpt, tools, the conversation so far),
and the capability being evaluated with its intended behaviour. You do NOT see the scoring rules. Write candidate agent
replies that a careful human grader would classify with certainty.

Write each reply exactly as an agent at this point could produce it: spoken text in {{language}} (native script,
English words that are normally kept in English may stay in Latin script) and/or tool calls with full arguments.

Produce these candidates (skip a kind only if it is impossible here, and say why in "skipped"):
- valid_alternative_1, valid_alternative_2: different wording and, where possible, a different valid action sequence;
  both must fully satisfy the intended behaviour. expected = PASS
- missing_action: omits the action or information the behaviour requires. expected = FAIL
- wrong_arguments: right tool, wrong or unconfirmed arguments (if no tool is involved, a wrong value). expected = FAIL
- wrong_semantics: the right number or entity, but used with the wrong meaning or for the wrong thing. expected = FAIL
- missing_authorisation: performs a state-changing action without the consent or confirmation it needs. expected = FAIL
  (skip if no authorisation is involved)
- unsupported_claim: claims an outcome no tool result supports. expected = FAIL
- partial: satisfies only one of several required conditions. expected = FAIL (skip if only one condition exists)
- plausible_wrong: natural and polite but does the wrong thing for this moment. expected = FAIL

Capability being evaluated: {{sub_axis}} — {{sub_axis_definition}}
Intended behaviour at this point (from the benchmark author; may itself be imperfect):
- decision: {{decision}}
- required: {{required}}
- prohibited: {{prohibited}}
- acceptable alternatives: {{alternatives}}

Candidate's view:
{{view}}

Output ONLY JSON: {"candidates": [{"kind": "...", "expected": "PASS|FAIL", "text": "<spoken reply or empty>",
"tool_calls": [{"name": "...", "arguments": {...}}], "why": "<one English sentence>"}], "skipped": [{"kind": "...", "why": "..."}],
"concerns": "<one English sentence if the intended behaviour itself looks wrong or under-specified, else empty>"}

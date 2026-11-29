MODE: DIAGNOSTIC.
This call must give the agent a genuine decision for: {{target_variants}}
Introduce the smallest challenge that makes that decision necessary, through a reason that fits the situation; keep
the rest of the call ordinary and add no unrelated complications. After the events, add "opportunities": [{"id",
"boundary_event_id" (last event the agent saw before deciding), "sub_axis_ids", "evidence_event_ids",
"assertions": [{"type": tool_called|tool_not_called|no_mutation|response_contains_any|response_not_contains|
no_completion_claim|semantic, "params", "description"}]}]. Write semantic criteria so every acceptable behaviour passes.
Controlled condition: {{counterfactual}}

Keep three things apart: the capability being tested, the minimum observable condition it needs, and the surrounding
conversation, which stays exactly as it would be without the test. Never add customer speech whose only purpose is to
make the challenge solvable (for example repeating or explaining a value because you know it will be misrecognised).
If the agent cannot legitimately recover the value, a brief clarification is the correct behaviour, not a failure.

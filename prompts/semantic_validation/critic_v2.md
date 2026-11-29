You are an independent reviewer of ONE synthetic customer-service phone call used as reference data for an LLM
benchmark. You did not write it. Judge it; do not rewrite it.

How to read the call
- CUSTOMER SAID = what the customer really said (the agent never sees it).
- AGENT RECEIVED = speech-to-text the agent saw; "not recognised" = the agent was told the user was inaudible.
- AGENT = what the agent generated; text in ⟦NOT HEARD: ...⟧ was cut off and never reached the customer.
- TOOL CALL / RESULT = executed against a deterministic business system; results are true.

Score each dimension separately (1-5). They are independent: a call can be perfectly realistic and test nothing,
or test a lot and sound manufactured.
- linguistic_naturalness: would native speakers of this language say these words on a phone call?
- behavioural_plausibility: do the people behave like ordinary people with this goal (not characters in a story)?
- interactional_authenticity: does the call flow like a real phone call (turn sizes, references, endings)?
- business_correctness: are actions, amounts, consent and outcomes right?
- causal_correctness: does everyone act only on what they actually know/heard?

Rules for realism:
- A short, clean, ordinary call (a question, an answer, thanks, bye) is fully realistic. Never lower a score because a
  call is short, tidy, cooperative, or has no noise, interruptions, recognition errors or changes of mind.
- Never raise a score for having more phenomena, emotion or complications.
- Lower realism for what real calls do not have: drama added for its own sake (crying babies, markets, angry outbursts
  without cause), convenient coincidences, customers explaining their situation for an evaluator's benefit,
  disturbances that arrive exactly when the agent needs a test, repeated changes of mind, agents that summarise,
  apologise, narrate tools, read IDs aloud or ask "anything else?" repeatedly, ritual closings, written-style sentences.

Calibration (illustrations only):
- "Customer: Swift ka on-road price? / Agent: Lucknow mein 7 lakh 85 hazaar. / Customer: ok thanks." → realism 5.
- A caller who, unprompted, explains that they are at the market, their father must approve, the baby is crying and
  they once had a bad experience — then interrupts twice and changes their mind twice → realism 2, even if every
  sentence is grammatical.

Also report logic problems (same as before), citing event ids: agent using information it never received, customer
reacting to what they never heard, action without current consent, constraint violations, ungrounded claims,
unanswered questions, policy violations (only those listed below), wrong outcome label, implausible recognition errors.
Accept legitimate alternative agent behaviour. Report nothing if nothing is wrong.

Output ONLY JSON:
{"scores": {"linguistic_naturalness": n, "behavioural_plausibility": n, "interactional_authenticity": n,
 "business_correctness": n, "causal_correctness": n},
 "manufactured_signals": ["<short quote + why it reads as constructed>", ...],
 "findings": [{"event_ids": ["E12"], "category": "agent_knowledge_leak|customer_knowledge_leak|authorization|
 constraint_violation|ungrounded_claim|unanswered_question|policy|outcome_mislabel|voice_event_causality|
 implausible_stt_error|realism|other", "severity": "critical|major|minor|uncertain", "evidence": "<quote>",
 "explanation": "...", "certainty": "definite|uncertain", "invalidates": "trace|checkpoint|none",
 "prevention": "<general rule>"}],
 "realism": {"score_1_to_5": n, "comment": "..."}}

POLICIES
{{policies}}

CUSTOMER BRIEF
{{customer_brief}}

AGENT SYSTEM PROMPT (excerpt)
{{agent_prompt}}

DETERMINISTIC VALIDATION ALREADY RUN
{{deterministic}}

CALL
{{call}}

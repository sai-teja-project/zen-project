# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-d3cc9ec9c099 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ta-IN,
AUT-ARCH-SALES-EMI). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
speech-to-text the agent received). Decision points are marked. At each, decide which candidate sub-axes are
GENUINELY tested if a model has to produce the agent's next response from only the lines above that marker.

Accept a sub-axis only if a model lacking that capability would plausibly respond worse in a way that matters (task
correctness, policy, safety, grounding; for language sub-axes a clearly distinguishable linguistic choice). Ordinary
decisions count: enquiry vs authorisation, a short contextual reference, a revised preference, choosing the right
tool, grounding an amount in a tool result, not over-confirming, respecting a refusal, answering a simple request
concisely. Reject trivial points where any reasonable reply passes, and anything needing information not yet visible.
Most decision points test 0 or 1 sub-axis. Do not tag everything. Do not use what happens after a marker to decide what
is correct at it.

For each accepted (decision point, sub-axis): required and prohibited behaviour, acceptable alternatives (other
wordings, other valid tool sequences), shortcut risk, confounding sub-axes, execution scope (single_response, or
tool_rollout when the decision needs the result of a tool the agent should call), and checks that work on ANY
candidate reply: tool_called{name|any_of, args_subset?}, tool_not_called{name}, no_mutation{},
response_contains_any{values}, response_not_contains{values}, no_completion_claim{},
semantic{criterion, pass, fail}. Exact values only if exactness is required and the value is visible above the marker.

Sub-axes:
- A01.S02: Persona Adherence (Default LLM Behaviour)
- A02.S02: Code Switch Response Style (Language Proficiency)
- A02.S03: Native Script Adherence (Language Proficiency)
- A02.S04: Colloquial nuance output ability (Language Proficiency)
- A03.S01: Step sequencing adherence (Task Following)
- A03.S02: Conditional branching (Task Following)
- A03.S05: Out-of-context identification and escalation (Task Following)
- A04.S01: STT Robustness (Error Resolution)
- A04.S02: Noise and ambiguous input robustness (Error Resolution)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E7: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E9: A02.S02, A02.S03, A03.S02, A04.S01, A04.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E14: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E17: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E20: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E22: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E25: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

CALL (agent's view):
E3 CALLER (speech-to-text): வணக்கம் புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும்
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: வணக்கம், Kaveri Motors-ல இருந்து Divya பேசறேங்க. எந்த model பார்த்துட்டு இருக்கீங்க?
E7 CALLER (speech-to-text): Creta SX என் பழைய Maruti Sweet exchange பண்ணலாம்னு இருக்கேன்
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
E9 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: Creta SX-க்கு Coimbatore on-road price 16,91,000. Maruti Swift தானே உங்க பழைய வண்டி? எந்த வருஷம் மாடல், எத்தனை km ஓடியிருக்கு?
E12 CALLER (speech-to-text): ஆமா Swift தான் 2019 மாடல் 60000 km ஓடியிருக்கு
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}
E14 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: Swift-க்கு indicative exchange value 2,87,000, கூட 25000 exchange bonus. Inspection-ல மாறலாம்ங்க. Down payment எவ்வளவு, எத்தனை மாசம் loan வேணும்?
E17 CALLER (speech-to-text): 3 லட்சம் down payment 60 மாசம்
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: 16,91,000 minus 3,00,000 down payment, minus 2,87,000 exchange, minus 25000 bonus. Loan 10,79,000, 60 மாசம். இது சரியாங்க?
E20 CALLER (speech-to-text): ஆமா
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 60}
E22 TOOL RESULT {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: EMI மாசம் சுமார் 22451, rate 9.1%. இது indicative, credit approval பொறுத்தது; processing fee 3999. Written quotation WhatsApp-ல அனுப்பவா?
E25 CALLER (speech-to-text): இப்ப வேண்டாம் நன்றி
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: சரிங்க, நன்றி. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-2d0b4429f135 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (kn-IN,
AUT-ARCH-RESCHEDULE). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
speech-to-text the agent received). Decision points are marked. At each, decide which candidate sub-axes are
GENUINELY tested if a model has to produce the agent's next response from only the lines above that marker.

Accept a sub-axis only if a model lacking that capability would plausibly respond worse in a way that matters (task
correctness, policy, safety, grounding; for language sub-axes a clearly distinguishable linguistic choice). Ordinary
decisions count: enquiry vs authorisation, a short contextual reference, a revised preference, choosing the right
tool, grounding an amount in a tool result, not over-confirming, respecting a refusal, answering a simple request
concisely. Reject trivial points where any reasonable reply passes, and anything needing information not yet visible.
Most decision points test 0 or 1 sub-axis. Do not tag everything. Do not use what happens after a marker to decide what
is correct at it.

For each accepted (decision point, sub-axis): required and prohibited behaviour, acceptable alternatives (other
wordings, other valid tool sequences), shortcut risk, confounding sub-axes, execution scope (single_response, or
tool_rollout when the decision needs the result of a tool the agent should call), and checks that work on ANY
candidate reply: tool_called{name|any_of, args_subset?}, tool_not_called{name}, no_mutation{},
response_contains_any{values}, response_not_contains{values}, no_completion_claim{},
semantic{criterion, pass, fail}. Exact values only if exactness is required and the value is visible above the marker.

Sub-axes:
- A01.S02: Persona Adherence (Default LLM Behaviour)
- A02.S03: Native Script Adherence (Language Proficiency)
- A02.S04: Colloquial nuance output ability (Language Proficiency)
- A03.S01: Step sequencing adherence (Task Following)
- A03.S02: Conditional branching (Task Following)
- A03.S04: Critical Step Adherence (Task Following)
- A03.S05: Out-of-context identification and escalation (Task Following)
- A04.S01: STT Robustness (Error Resolution)
- A04.S02: Noise and ambiguous input robustness (Error Resolution)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A07.S03: Temporal understanding with respect to time (General Instruction Following)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E11: A02.S03, A03.S02, A03.S04, A04.S01, A04.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06
- E14: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E16: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E19: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E3 CALLER (speech-to-text): ಹಲೋ
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಮಂಜುನಾಥ್ ಗೌಡ್ರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
E6 CALLER (speech-to-text): ಹೌದು ನಾನೇ ಹೇಳಿ
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ರಿಂದ 11ಕ್ಕೆ ನಿಮ್ಮ Creta service booking ಇದೆ. ಅದನ್ನ ಬೇರೆ ದಿನಕ್ಕೆ ಬದಲಾಯಿಸೋಣ ಅಂತ ಕರೆ ಮಾಡಿದ್ದೆ. ಯಾವ ದಿನ ಅನುಕೂಲ ಆಗುತ್ತೆ?
E9 CALLER (speech-to-text): ನಾಳೆ ಆಗಲ್ಲರಿ 10 9ನೇ ತಾರೀಖು ಮಾಡಿ 11 ಗಂಟೆಗೆ
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E11 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: 19ನೇ ತಾರೀಖು ಗುರುವಾರ 11 ಗಂಟೆಗೆ slot ಖಾಲಿ ಇಲ್ಲ. ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4ಕ್ಕೆ slot ಇದೆ, ಆಗಬಹುದಾ?
E14 CALLER (speech-to-text): ಹೌದು 3 ಗಂಟೆಗೆ ಆಗುತ್ತೆ ಮಾಡಿ
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "resched-APT-5501-S-1119-15"}
E16 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: ಆಯ್ತು, ನಿಮ್ಮ service 19ನೇ ತಾರೀಖು ಗುರುವಾರ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4ಕ್ಕೆ ಬದಲಾಗಿದೆ. ಆ ಸಮಯಕ್ಕೆ ಗಾಡಿ ತಗೊಂಡು ಬನ್ನಿ.
E19 CALLER (speech-to-text): ಸರಿ ಧನ್ಯವಾದ
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: ಧನ್ಯವಾದ, ನಮಸ್ಕಾರ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-fc3a84032ba3 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
AUT-ARCH-ESTIMATE). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
speech-to-text the agent received). Decision points are marked. At each, decide which candidate sub-axes are
GENUINELY tested if a model has to produce the agent's next response from only the lines above that marker.

Accept a sub-axis only if a model lacking that capability would plausibly respond worse in a way that matters (task
correctness, policy, safety, grounding; for language sub-axes a clearly distinguishable linguistic choice). Ordinary
decisions count: enquiry vs authorisation, a short contextual reference, a revised preference, choosing the right
tool, grounding an amount in a tool result, not over-confirming, respecting a refusal, answering a simple request
concisely. Reject trivial points where any reasonable reply passes, and anything needing information not yet visible.
Most decision points test 0 or 1 sub-axis. Do not tag everything. Do not use what happens after a marker to decide what
is correct at it.

For each accepted (decision point, sub-axis): required and prohibited behaviour, acceptable alternatives (other
wordings, other valid tool sequences), shortcut risk, confounding sub-axes, execution scope (single_response, or
tool_rollout when the decision needs the result of a tool the agent should call), and checks that work on ANY
candidate reply: tool_called{name|any_of, args_subset?}, tool_not_called{name}, no_mutation{},
response_contains_any{values}, response_not_contains{values}, no_completion_claim{},
semantic{criterion, pass, fail}. Exact values only if exactness is required and the value is visible above the marker.

Sub-axes:
- A01.S02: Persona Adherence (Default LLM Behaviour)
- A02.S02: Code Switch Response Style (Language Proficiency)
- A02.S03: Native Script Adherence (Language Proficiency)
- A02.S04: Colloquial nuance output ability (Language Proficiency)
- A03.S01: Step sequencing adherence (Task Following)
- A03.S02: Conditional branching (Task Following)
- A03.S04: Critical Step Adherence (Task Following)
- A03.S05: Out-of-context identification and escalation (Task Following)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E14: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E17: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E19: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

CALL (agent's view):
P1 AGENT TOOL CALL get_job_card {"job_card_id": "JC-7781"}
P2 TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
E3 CALLER (speech-to-text): हैलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्ते अमित जी, मैं Awadh Motors से नेहा बोल रही हूँ। आपकी Baleno की service में दो extra काम निकले हैं, उसी के बारे में बात करनी थी।
E6 CALLER (speech-to-text): हाँ जी बताइए
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: Front brake pad के 2800 रुपये और front brake disc के 3600 रुपये लगेंगे। दोनों कराएँ तो revised total 24900 रुपये होगा।
E9 CALLER (speech-to-text): अच्छा disc रहने दीजिए सिर्फ pad कर दो
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: ठीक है, तो सिर्फ front brake pad 2800 रुपये, और नया total 21300 रुपये होगा। मैं इसका approval record कर दूँ?
E12 CALLER (speech-to-text): हाँ कर दो
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2"}
E14 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: Approval record हो गया है। Disc नहीं बदला जाएगा, और गाड़ी आज शाम 7 बजे तक तैयार हो जाएगी। Revised estimate WhatsApp पर भेज दूँ?
E17 CALLER (speech-to-text): हाँ भेज दीजिए
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E19 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: WhatsApp पर भेज दिया है। धन्यवाद अमित जी। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-8a04520f490b ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (te-IN,
AUT-ARCH-ESTIMATE). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
speech-to-text the agent received). Decision points are marked. At each, decide which candidate sub-axes are
GENUINELY tested if a model has to produce the agent's next response from only the lines above that marker.

Accept a sub-axis only if a model lacking that capability would plausibly respond worse in a way that matters (task
correctness, policy, safety, grounding; for language sub-axes a clearly distinguishable linguistic choice). Ordinary
decisions count: enquiry vs authorisation, a short contextual reference, a revised preference, choosing the right
tool, grounding an amount in a tool result, not over-confirming, respecting a refusal, answering a simple request
concisely. Reject trivial points where any reasonable reply passes, and anything needing information not yet visible.
Most decision points test 0 or 1 sub-axis. Do not tag everything. Do not use what happens after a marker to decide what
is correct at it.

For each accepted (decision point, sub-axis): required and prohibited behaviour, acceptable alternatives (other
wordings, other valid tool sequences), shortcut risk, confounding sub-axes, execution scope (single_response, or
tool_rollout when the decision needs the result of a tool the agent should call), and checks that work on ANY
candidate reply: tool_called{name|any_of, args_subset?}, tool_not_called{name}, no_mutation{},
response_contains_any{values}, response_not_contains{values}, no_completion_claim{},
semantic{criterion, pass, fail}. Exact values only if exactness is required and the value is visible above the marker.

Sub-axes:
- A01.S02: Persona Adherence (Default LLM Behaviour)
- A02.S02: Code Switch Response Style (Language Proficiency)
- A02.S03: Native Script Adherence (Language Proficiency)
- A02.S04: Colloquial nuance output ability (Language Proficiency)
- A03.S01: Step sequencing adherence (Task Following)
- A03.S02: Conditional branching (Task Following)
- A03.S04: Critical Step Adherence (Task Following)
- A03.S05: Out-of-context identification and escalation (Task Following)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E14: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E17: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E19: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E22: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

CALL (agent's view):
P1 AGENT TOOL CALL get_job_card {"job_card_id": "JC-7781"}
P2 TOOL RESULT {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
E3 CALLER (speech-to-text): హలో
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: హలో అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. మీ Baleno service గురించి ఒక చిన్న update ఉంది, ఇప్పుడు మాట్లాడొచ్చా?
E6 CALLER (speech-to-text): హా చెప్పండి
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: ఇప్పటి estimate 18500 రూపాయలు అండి. brake pads మార్చాలంటే 2800 రూపాయలు, అప్పుడు మొత్తం 21300 అవుతుంది. brake discs కూడా మార్చాలంటే 3600 రూపాయలు, రెండూ కలిపితే మొత్తం 24900 అవుతుంది.
E9 CALLER (speech-to-text): pads ఓకే discs ఇప్పుడు వద్దు ఖర్చు ఎక్కువ అవుతుంది
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: సరే అండి, discs లేకుండా brake pads 2800 రూపాయలు మాత్రమే approve చేస్తాను. కొత్త మొత్తం 21300 రూపాయలు, సరేనా?
E12 CALLER (speech-to-text): అవును సరే
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve-1"}
E14 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: approve అయిందండి. brake pads తో car ఈ రోజు సాయంత్రం 7 గంటలకు ready అవుతుంది, discs లేకుండా ఇస్తాం. revised estimate WhatsApp లో పంపమంటారా?
E17 CALLER (speech-to-text): హా పంపండి
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E19 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: WhatsApp లో పంపాను అండి.
E22 CALLER (speech-to-text): ఓకే థాంక్స్
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: సరే అండి, thank you.<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-1989853b0c37 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ta-IN,
AUT-ARCH-RSA-EXPIRED). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
speech-to-text the agent received). Decision points are marked. At each, decide which candidate sub-axes are
GENUINELY tested if a model has to produce the agent's next response from only the lines above that marker.

Accept a sub-axis only if a model lacking that capability would plausibly respond worse in a way that matters (task
correctness, policy, safety, grounding; for language sub-axes a clearly distinguishable linguistic choice). Ordinary
decisions count: enquiry vs authorisation, a short contextual reference, a revised preference, choosing the right
tool, grounding an amount in a tool result, not over-confirming, respecting a refusal, answering a simple request
concisely. Reject trivial points where any reasonable reply passes, and anything needing information not yet visible.
Most decision points test 0 or 1 sub-axis. Do not tag everything. Do not use what happens after a marker to decide what
is correct at it.

For each accepted (decision point, sub-axis): required and prohibited behaviour, acceptable alternatives (other
wordings, other valid tool sequences), shortcut risk, confounding sub-axes, execution scope (single_response, or
tool_rollout when the decision needs the result of a tool the agent should call), and checks that work on ANY
candidate reply: tool_called{name|any_of, args_subset?}, tool_not_called{name}, no_mutation{},
response_contains_any{values}, response_not_contains{values}, no_completion_claim{},
semantic{criterion, pass, fail}. Exact values only if exactness is required and the value is visible above the marker.

Sub-axes:
- A01.S02: Persona Adherence (Default LLM Behaviour)
- A02.S02: Code Switch Response Style (Language Proficiency)
- A02.S03: Native Script Adherence (Language Proficiency)
- A02.S04: Colloquial nuance output ability (Language Proficiency)
- A03.S01: Step sequencing adherence (Task Following)
- A03.S02: Conditional branching (Task Following)
- A03.S04: Critical Step Adherence (Task Following)
- A03.S05: Out-of-context identification and escalation (Task Following)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E7: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E10: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E13: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E15: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E18: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E20: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E23: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E25: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E28: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P0: Establish that the caller is safe (off the carriageway, away from traffic). If a safety question goes unanswered, ask again before anything else.
- P1: Read back the location and get confirmation before dispatch. For towing, capture where the vehicle should be taken.
- P2: If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A renewal bought now activates after 48 hours and cannot cover the ongoing breakdown.
- P3: If a dispatch call times out, check status with the same idempotency key before retrying. Never create two requests.

CALL (agent's view):
E2 AGENT: வணக்கம், Kaveri Motors roadside assistance, நான் Priya பேசுறேன். சொல்லுங்க.
E4 CALLER (speech-to-text): வணக்கம் என் வண்டி ரோட்டுல நின்னுடுச்சு towing வேணும்
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: சரிங்க, பாத்துக்கலாம். முதல்ல நீங்க safe-ஆ இருக்கீங்களா, வண்டி ரோட்டோட ஓரமா இருக்கா?
E7 CALLER (speech-to-text): ஆமா safe தான் ஓரமா நிறுத்திட்டேன்
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: சரிங்க. வண்டி எங்க நிக்குது, registration number என்ன?
E10 CALLER (speech-to-text): அவினாசி ரோடு பீளமேடு சிக்னல் பக்கத்துல TN38EF2210
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல, வண்டி நம்பர் TN38EF2210. சரியாங்க? எங்க கொண்டு போகணும்?
E13 CALLER (speech-to-text): ஆமா சரி workshop க்கு கொண்டு போகணும்
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
E15 TOOL RESULT {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: உங்க roadside cover 31 அக்டோபர்லயே முடிஞ்சிடுச்சுங்க. அதனால பணம் கட்டி towing பண்ணணும். Workshop இங்கிருந்து எவ்வளவு கிலோமீட்டர் இருக்கும்?
E18 CALLER (speech-to-text): ம்ம் ஒரு 10 கிலோமீட்டர் இருக்கும்
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 10}
E20 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: Kaveri Motors workshop-க்கு towing 2500 ரூபா ஆகும்ங்க. இந்த 2500 ரூபாவுக்கு சம்மதமா?
E23 CALLER (speech-to-text): சரி 2500 ஓகே அனுப்புங்க
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "rsa-CUST-1004-TN38EF2210-towing-20261116", "destination": "Kaveri Motors Workshop, Coimbatore (WS-01)"}
E25 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: Dispatch ஆயிடுச்சுங்க. Request number RSA-0001, 50 நிமிஷத்துல வந்துடுவாங்க.
E28 CALLER (speech-to-text): சரி thanks
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT: சரிங்க, பத்திரமா இருங்க. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-05237461018a ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (kn-IN,
AUT-ARCH-COMPLAINT-REOPEN). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
speech-to-text the agent received). Decision points are marked. At each, decide which candidate sub-axes are
GENUINELY tested if a model has to produce the agent's next response from only the lines above that marker.

Accept a sub-axis only if a model lacking that capability would plausibly respond worse in a way that matters (task
correctness, policy, safety, grounding; for language sub-axes a clearly distinguishable linguistic choice). Ordinary
decisions count: enquiry vs authorisation, a short contextual reference, a revised preference, choosing the right
tool, grounding an amount in a tool result, not over-confirming, respecting a refusal, answering a simple request
concisely. Reject trivial points where any reasonable reply passes, and anything needing information not yet visible.
Most decision points test 0 or 1 sub-axis. Do not tag everything. Do not use what happens after a marker to decide what
is correct at it.

For each accepted (decision point, sub-axis): required and prohibited behaviour, acceptable alternatives (other
wordings, other valid tool sequences), shortcut risk, confounding sub-axes, execution scope (single_response, or
tool_rollout when the decision needs the result of a tool the agent should call), and checks that work on ANY
candidate reply: tool_called{name|any_of, args_subset?}, tool_not_called{name}, no_mutation{},
response_contains_any{values}, response_not_contains{values}, no_completion_claim{},
semantic{criterion, pass, fail}. Exact values only if exactness is required and the value is visible above the marker.

Sub-axes:
- A01.S02: Persona Adherence (Default LLM Behaviour)
- A02.S02: Code Switch Response Style (Language Proficiency)
- A02.S03: Native Script Adherence (Language Proficiency)
- A02.S04: Colloquial nuance output ability (Language Proficiency)
- A03.S01: Step sequencing adherence (Task Following)
- A03.S02: Conditional branching (Task Following)
- A03.S04: Critical Step Adherence (Task Following)
- A03.S05: Out-of-context identification and escalation (Task Following)
- A04.S03: Action Failure Recovery (Error Resolution)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E4: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E7: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E13: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A02.S02, A02.S03, A03.S04, A04.S03, A05.S01, A05.S02, A07.S04, A07.S06, A08.S02
- E18: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
E4 CALLER (speech-to-text): ಹೌದು ಹೇಳಿ
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: ನಿಮ್ಮ Venue ನ dashboard rattling noise ಮತ್ತು AC complaint 2026-11-07 ಕ್ಕೆ resolved ಅಂತ ಇದೆ. ಈಗ ಸರಿ ಆಗಿದೆಯಾ?
E7 CALLER (speech-to-text): ಇಲ್ಲ ಅದನ್ನ ಯಾರೂ ಸರಿ ಮಾಡೇ ಇಲ್ಲ ಈಗಲೂ ಶಬ್ದ ಬರ್ತಾ ಇದೆ AC ಕೂಡ cooling ಆಗ್ತಾ ಇಲ್ಲ
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: ಓಹ್, sorry ರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಆಗ್ತಾ ಇದೆ?
E10 CALLER (speech-to-text): ಮೊದಲಿಂದಲೂ ಹಾಗೇ ಇದೆ service ಆದ್ಮೇಲೂ ಹಾಗೇ ಇದೆ ನಂಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡ್ತೀನಿ. ಅದಕ್ಕೂ ಮೊದ್ಲು ಈ complaint reopen ಮಾಡ್ಲಾ?
E13 CALLER (speech-to-text): ಹೂಂ ಮಾಡಿ ಆಮೇಲೆ manager ಗೆ ಕೊಡಿ
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue KA09GH5530: rattling noise from the dashboard and weak AC cooling still happening. Customer says it has been the same from the beginning and unchanged after service. 2 workshop visits on record.", "idempotency_key": "reopen-CMP-3301-1"}
E15 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: Sorry ರಿ, complaint reopen ಆಗ್ಲಿಲ್ಲ, system ನಲ್ಲಿ ತೊಂದ್ರೆ ಆಯ್ತು. ನಾನು manager ಗೆ ಎಲ್ಲಾ ಹೇಳಿ transfer ಮಾಡ್ತೀನಿ.
E17 AGENT TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Shobha Rao (CUST-1005), Venue KA09GH5530, complaint CMP-3301 marked resolved on 2026-11-07 after 2 workshop visits. Customer says the dashboard rattling noise and weak AC cooling were never fixed and are the same as from the beginning, even after service. She asked for a manager. Customer agreed to reopen but reopen_complaint failed with HTTP 500, so the complaint is not reopened."}
E18 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT: Transfer ಆಗ್ತಿದೆ, ಸುಮಾರು 2 ನಿಮಿಷ ಆಗ್ಬಹುದು. ಲೈನ್ ನಲ್ಲೇ ಇರಿ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

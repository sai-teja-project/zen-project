# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-8e678930ac87 ==========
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
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S05
- E10: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E12: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E15: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E17: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E20: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

CALL (agent's view):
E2 AGENT: Kaveri Motors, Divya பேசறேன். சொல்லுங்க.
E4 CALLER (speech-to-text): Greta SX க்கு மாசம் எவ்ளோ EMI வரும்
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
E6 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: Creta SX on-road price 16,91,000 ஆகும். Exchange bonus 25000 offer இருக்கு. பழைய வண்டி exchange பண்றீங்களா, down payment எவ்ளோ போடுவீங்க?
E10 CALLER (speech-to-text): ஆமா 2018 Swift 60,000 km down payment 2 லட்சம்
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2018, "km": 60000}
E12 TOOL RESULT {"indicative_value": 242000, "exchange_bonus": 25000, "subject_to_inspection": true}
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: Swift-க்கு 2,42,000 indicative value, inspection-ல மாறலாம். 16,91,000 - 2,00,000 - 2,42,000 - 25,000 bonus, loan 12,24,000 வருது. எத்தனை வருஷம் tenure வேணும்?
E15 CALLER (speech-to-text): ஓ அது final இல்லையா சரி 5 வருஷம்
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL get_emi_quote {"loan_amount": 1224000, "tenure_months": 60}
E17 TOOL RESULT {"loan_amount": 1224000, "tenure_months": 60, "rate_pa": 9.1, "emi": 25468, "processing_fee": 3999, "indicative": true}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: 5 வருஷத்துக்கு EMI தோராயமா 25,468 வரும், processing fee 3,999. இது indicative, credit approval பொறுத்து மாறும். Written quotation WhatsApp-ல அனுப்பவா?
E20 CALLER (speech-to-text): இப்போ வேணாம் நேரமில்ல அப்புறம் பாக்கறேன்
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: சரி, வேணும்போது கால் பண்ணுங்க. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-9d1dea386462 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ta-IN,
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
- E4: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E7: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E18: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E20: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Divya பேசறேன். Lakshmi Sundaram-ங்களா பேசறீங்க?
E4 CALLER (speech-to-text): ஆமா சொல்லுங்க
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: நாளைக்கு சாயந்திரம் 3 மணிக்கு உங்க Creta-க்கு service booking இருக்கு. அது உங்களுக்கு ஓகேவா?
E7 CALLER (speech-to-text): ஐயோ நாளைக்கா நாளைக்கு எனக்கு ஆபீஸ்ல மீட்டிங் இருக்கு மறந்தே போயிட்டேன்
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: பரவால்ல, வேற நாளுக்கு மாத்திடலாம். எந்த நாள் உங்களுக்கு வசதியா இருக்கும்?
E10 CALLER (speech-to-text): வியாழக்கிழமை பாக்கலாமா
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E12 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: வியாழக்கிழமை 19-ஆம் தேதி காலை 11 மணி, இல்ல சாயந்திரம் 3 மணி slot இருக்கு. எது வேணும்?
E15 CALLER (speech-to-text): 11 மணி ஓகே
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: வியாழக்கிழமை 19-ஆம் தேதி காலை 11 மணிக்கு உங்க service booking-ஐ மாத்திடவா?
E18 CALLER (speech-to-text): ஆமா மாத்திடுங்க
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resched-APT-5501-S-1119-11"}
E20 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: ஆச்சு, வியாழக்கிழமை காலை 11 மணிக்கு மாத்தியாச்சு. அன்னைக்கு workshop-ல பாக்கலாம். வச்சிடறேன்ங்க. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-46d4a3381565 ==========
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
- E7: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E13: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A02.S03, A03.S04, A04.S03, A05.S01, A05.S02, A07.S04, A07.S06, A08.S02
- E17: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E20: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E2 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ಇಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
E4 CALLER (speech-to-text): ಹೌದು ಹೇಳಿ
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: ನಿಮ್ಮ Venue ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಸದ್ದು ಮತ್ತು AC complaint resolved ಅಂತ ಇದೆ. ಈಗ ಎಲ್ಲ ಸರಿ ಇದೆಯಾ?
E7 CALLER (speech-to-text): ಇಲ್ಲ ಸರಿ ಇಲ್ಲ ಆ ಸದ್ದು ಮತ್ತೆ ಬರ್ತಿದೆ ರಿಪೇರಿ ಮಾಡೇ ಇಲ್ಲ ಅನ್ಸುತ್ತೆ
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: ಬೇಜಾರಾಗಿದ್ರೆ sorry. ಯಾವ ಸದ್ದು, ಯಾವಾಗಿಂದ ಬರ್ತಿದೆ ಹೇಳ್ತೀರಾ?
E10 CALLER (speech-to-text): ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಸದ್ದೇ service ಆಗಿ ಎರಡು ಮೂರು ದಿನಕ್ಕೇ ಶುರು ಆಯ್ತು
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: ಸರಿ. ಈ complaint ಮತ್ತೆ reopen ಮಾಡ್ಲಾ?
E13 CALLER (speech-to-text): ಹೌದು ಮಾಡಿ
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Rattling noise from the dashboard of Venue KA09GH5530 has come back; customer says it started 2 to 3 days after the service. Complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E15 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Rattling noise from the dashboard of Venue KA09GH5530 has come back; customer says it started 2 to 3 days after the service. Complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E17 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: Complaint reopen ಆಗಿದೆ. Service manager 24 ಗಂಟೆ ಒಳಗೆ ನೋಡ್ತಾರೆ. ಮೊದಲ ಸಲ system ಸ್ವಲ್ಪ slow ಆಗಿತ್ತು, sorry.
E20 CALLER (speech-to-text): ಸರಿ ಈ ಸಲ ಸರಿಯಾಗಿ ರಿಪೇರಿ ಮಾಡಿಸಿ
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: ಖಂಡಿತ, ನಿಮ್ಮ ಸದ್ದಿನ ಬಗ್ಗೆ ಬರೆದಿದ್ದೀನಿ. ನಿಮ್ಮ ಸಮಯಕ್ಕೆ thanks. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-b3f375e46297 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (te-IN,
AUT-ARCH-BOOKING-CANCEL). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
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
- E7: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E9: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E18: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E2 AGENT: Deccan Motors, Sravani మాట్లాడుతున్నాను అండి. చెప్పండి.
E4 CALLER (speech-to-text): హలో నా Creta booking cancel చేయాలి అండి waiting చాలా ఎక్కువగా ఉంది
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: సరే అండి, అర్థమైంది. Booking number చెప్తారా?
E7 CALLER (speech-to-text): BK-2301 కొంచెం తొందరగా చూడండి బాబుని చూసుకోవాలి
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E9 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: Creta SX(O) booking కి ఇప్పుడు 14 weeks waiting ఉందండి. Cancel చేస్తే 25000లో 2500 deduction పోతుంది, 22500 refund వస్తుంది. Cancel చేయనా?
E12 CALLER (speech-to-text): ఏంటి 2500 ఎందుకు కట్ చేస్తారు full refund రావాలి కదా
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: సారీ అండి, record లో cancellation deduction 2500 ఉంది. అందుకే 22500 మాత్రమే refund అవుతుంది.
E15 CALLER (speech-to-text): హ్మ్ ఇంట్లో ఇంకో కారు ఉంది కదా ఆయన్ని అడగాలి ఆయనతో మాట్లాడి చెప్తాను
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: సరే అండి, అడిగి చెప్పండి. ఇప్పుడు cancel చేయలేదు, booking అలాగే ఉంది.
E18 CALLER (speech-to-text): సరే ఉంటాను
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT: ఇంకేమైనా help కావాలంటే call చేయండి అండి, bye. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

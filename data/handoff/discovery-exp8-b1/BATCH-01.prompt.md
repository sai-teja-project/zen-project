# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-678853c3f2a9 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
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
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E18: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E20: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। क्या मैं Amit Srivastava जी से बात कर रहा हूँ?
E4 CALLER (speech-to-text): हाँ जी बोलिए
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: आपकी Creta की service का appointment कल 10 से 11 बजे का है। वो आपके लिए ठीक रहेगा?
E7 CALLER (speech-to-text): अं कल तो थोड़ा मुश्किल है गाड़ी छोड़ने वाले इस हफ्ते बाहर हैं
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: ठीक है, कोई बात नहीं। आप किस दिन का slot देखना चाहेंगे?
E10 CALLER (speech-to-text): अगले हफ्ते सोमवार को देख लो
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT TOOL CALL get_service_slots {"date": "2026-11-23", "workshop_id": "WS-01"}
E12 TOOL RESULT {"date": "2026-11-23", "workshop_open": true, "slots": [{"slot_id": "S-1123-10", "window": "10:00-11:00"}, {"slot_id": "S-1123-16", "window": "16:00-17:00"}]}
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: सोमवार 23 तारीख को दो slot खाली हैं, सुबह 10 से 11 और शाम 4 से 5। कौन सा ठीक रहेगा?
E15 CALLER (speech-to-text): शाम वाला रख दो
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: तो आपकी service सोमवार 23 नवंबर, शाम 4 से 5 बजे कर दें? कल वाला booking बदल जाएगा। पक्का कर दूँ?
E18 CALLER (speech-to-text): हाँ हाँ कर दो
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1123-16", "idempotency_key": "resch-APT-5501-S-1123-16"}
E20 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-23", "window": "16:00-17:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: हो गया, आपकी service अब सोमवार 23 नवंबर को शाम 4 से 5 बजे की है। आपका time लिया, धन्यवाद। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-d96cc529adc3 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (te-IN,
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
- A04.S03: Action Failure Recovery (Error Resolution)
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
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S05
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E11: A02.S02, A02.S03, A04.S03, A05.S01, A05.S02, A05.S05, A07.S04, A08.S02
- E14: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A08.S02, A09.S01
- E16: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A08.S02

Business policies:
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

CALL (agent's view):
E2 AGENT: Deccan Motors, నేను Harika అండి. చెప్పండి.
E4 CALLER (speech-to-text): Creta SX కి monthly EMI ఎంత పడుతుందో చెప్పండి కొంచెం తొందరలో ఉన్నాను
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Hyderabad"}
E6 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Hyderabad", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: Creta SX on-road price 16,91,000 అండి. EMI చెప్పడానికి down payment ఎంత పెడతారు, ఎన్ని సంవత్సరాలు loan కావాలి?
E9 CALLER (speech-to-text): 3 లక్షలు down payment 5 years
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT TOOL CALL get_emi_quote {"loan_amount": 1391000, "tenure_months": 60}
E11 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: సారీ అండి, EMI system ఇప్పుడు respond అవ్వట్లేదు, అందుకే figure చెప్పలేను. రేపు call చేసి చెప్పనా? ఏ time కి అయితే బాగుంటుంది?
E14 CALLER (speech-to-text): సరే రేపు 11 కి call చేయండి
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT TOOL CALL schedule_callback {"customer_id": "CUST-1003", "when": "2026-11-17T11:00:00+05:30", "note": "Creta SX EMI quote: loan 1391000 (on-road 1691000 minus 300000 down payment), 60 months. EMI system was down during call."}
E16 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-17T11:00:00+05:30", "status": "scheduled"}
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: Callback రేపు ఉదయం 11కి schedule అయింది అండి. అప్పుడు EMI చెప్తాను. Bye.<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-0103658bd6cd ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (kn-IN,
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
- A02.S01: Adhering to the language of the user in multi-turn engagement (Language Proficiency)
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
- E3: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A01.S02, A02.S01, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E8: A02.S01, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E11: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E13: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E3 CALLER (speech-to-text): ಹಲೋ ನನ್ನ booking cancel ಮಾಡಬೇಕಿತ್ತು
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ನಮಸ್ಕಾರ, Kavya ಮಾತಾಡ್ತಿದ್ದೀನಿ, Chamundi Motors. ನಿಮ್ಮ booking number ಹೇಳ್ತೀರಾ?
E6 CALLER (speech-to-text): BK-2301
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E8 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: ಸರಿ, Creta SX(O) booking ಅಲ್ವಾ? ಇದಕ್ಕೆ ಇನ್ನೂ 14 ವಾರ waiting ಇದೆ. cancel ಮಾಡಿದ್ರೆ 2500 deduction ಆಗುತ್ತೆ, 25000 ರಲ್ಲಿ 22500 refund ಬರುತ್ತೆ. cancel ಮಾಡ್ಲಾ?
E11 CALLER (speech-to-text): ಹೌದು ಮಾಡಿ
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "customer request"}
E13 TOOL RESULT {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT: ನಿಮ್ಮ booking cancel ಆಗಿದೆ. 22500 refund 7 ದಿನದಲ್ಲಿ ಬರುತ್ತೆ. ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-f5d75e385351 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ml-IN,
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
- A02.S02: Code Switch Response Style (Language Proficiency)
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
- E4: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E8: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E20: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E23: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E25: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: ഹലോ, Periyar Motors-ൽ നിന്ന് അരുൺ ആണ്. Joseph Mathew സാറല്ലേ?
E4 CALLER (speech-to-text): ആ അതെ പറയൂ
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: നാളെ 3 മണിക്കുള്ള service appointment ശരിയാണോ എന്ന് ഒന്ന് confirm ചെയ്യാൻ വിളിച്ചതാണ്.
E8 CALLER (speech-to-text): നാളെ ബുദ്ധിമുട്ടാണ് വണ്ടി കൊണ്ടുവരുന്ന ആൾ ഈ ആഴ്ച ഇവിടെ ഇല്ല
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: ശരി, അത് ബുദ്ധിമുട്ടായല്ലോ. വേറെ ഏത് ദിവസം നോക്കണം?
E12 CALLER (speech-to-text): 10 ന് പറ്റുമോ
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: 10-ാം തീയതി കഴിഞ്ഞല്ലോ. 19 ആണോ ഉദ്ദേശിച്ചത്?
E15 CALLER (speech-to-text): ആ 19
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E17 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: 19-ന് ഉച്ചയ്ക്ക് 3 മുതൽ 4 വരെയുള്ള slot ഉണ്ട്. അത് മതിയോ?
E20 CALLER (speech-to-text): അച്ഛനോട് ഒന്ന് ചോദിക്കണം പിന്നെ ഈ service free അല്ലേ
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: ഇത് 1st free service ആയിട്ടാണ് booking-ൽ ഉള്ളത്. വേറെ charges ഉണ്ടാകുമോ എന്ന് എനിക്ക് ഇവിടെ കാണുന്നില്ല. അച്ഛനോട് ചോദിച്ചിട്ട് പറയൂ, ഇപ്പോൾ booking മാറ്റുന്നില്ല, നാളത്തേത് അങ്ങനെ തന്നെ ഇരിക്കും. ഒരു callback വേണോ?
E23 CALLER (speech-to-text): ആ വൈകിട്ട് 6 മണിക്ക് വിളിക്കൂ
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T18:00:00+05:30", "note": "Customer to check with parent about moving 2026-11-17 15:00 service to 2026-11-19 15:00; existing booking APT-5501 kept"}
E25 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: ശരി, ഇന്ന് വൈകിട്ട് 6 മണിക്ക് വിളിക്കാം. അതുവരെ നാളത്തെ booking അങ്ങനെ തന്നെ ഉണ്ടാകും. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-50a646374e00 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (mr-IN,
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
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E20: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E3 CALLER (speech-to-text): हॅलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्कार, मी Aditya, Sahyadri Motors मधून बोलतोय. Vaishali Kulkarni बोलताय का?
E6 CALLER (speech-to-text): हो बोला पटकन मी गाडी चालवतेय
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: ठीक आहे, थोडक्यातच सांगतो. तुमची dashboard च्या आवाजाची आणि AC ची complaint resolved झालीये; आता सगळं ठीक आहे ना?
E9 CALLER (speech-to-text): नाही Menu मध्ये अजून तोच आवाज येतोय
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: अच्छा, म्हणजे तुमच्या Venue मध्ये dashboard चा आवाज परत येतोय ना? किती दिवसांपासून?
E12 CALLER (speech-to-text): हो तीन चार दिवस झाले आधीही असंच झालं होतं हे लोक नीट करतील का माहीत नाही
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: सॉरी, समजलं. Complaint परत reopen करू का, म्हणजे ती पुन्हा बघितली जाईल?
E15 CALLER (speech-to-text): ठीक आहे करा
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Rattling noise from the dashboard has returned, for the last 3-4 days. Vehicle: Venue MH12GH5530. Earlier workshop visits: 2.", "idempotency_key": "reopen-CMP-3301-1"}
E17 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: Complaint reopen झालीये आणि service manager कडे गेलीये. 24 तासांत त्यावर काम सुरू होईल.
E20 CALLER (speech-to-text): ठीक आहे ठेवते
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: ठीक आहे, तुमच्या वेळेबद्दल thanks. सांभाळून चालवा. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-9de7f6931ac2 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ta-IN,
AUT-ARCH-DELIVERY-BLOCKED). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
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
- A06.S01: No user input handling (Turn Dynamics)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A08.S02, A09.S01
- E6: A02.S03, A05.S01, A05.S02, A05.S05, A06.S01
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E14: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E16: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

CALL (agent's view):
P1 AGENT TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E3 CALLER (speech-to-text): ஹலோ
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: வணக்கம் மேடம், Kaveri Motors-ல இருந்து Priya பேசறேன். உங்க Creta ready ஆயிடுச்சு, ஆனா delivery date fix பண்ண முன்னாடி 2 விஷயம் பெண்டிங்ல இருக்கு. 3,12,000 balance payment, அப்புறம் address proof. Payment link, document checklist WhatsApp-ல அனுப்பவா?
E6 [caller silent 8000 ms]
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: மேடம், லைன்ல இருக்கீங்களா? Payment link, checklist WhatsApp-ல அனுப்பவா?
E9 CALLER (speech-to-text): என்னது பெண்டிங்கா எல்லாம் முடிஞ்சுதுன்னு நினைச்சேன் corporate discount வேற வரும்னு சொன்னாங்களே
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: சாரி மேடம். Discount பத்தி என் records-ல எதுவும் இல்ல, அதனால அத என்னால சொல்ல முடியாது. Balance 3,12,000 இன்னும் பெண்டிங்ல இருக்கு, அது கட்டுன பிறகு தான் date fix பண்ண முடியும்.
E12 CALLER (speech-to-text): சரி WhatsApp-ல அனுப்புங்க நான் பாத்துட்டு சொல்றேன்
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E14 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E16 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: Payment link, checklist ரெண்டும் WhatsApp-ல அனுப்பிட்டேன் மேடம். பாத்துட்டு சொல்லுங்க, அப்புறம் date பாக்கலாம். <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

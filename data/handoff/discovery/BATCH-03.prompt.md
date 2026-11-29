# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-ff3489c633e8 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ml-IN,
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
- E11: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E13: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E16: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E3 CALLER (speech-to-text): ഹലോ ഒരു booking cancel ചെയ്യണമായിരുന്നു
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ശരി സാർ, ഏത് booking ആണ്? Booking number പറയാമോ?
E6 CALLER (speech-to-text): BK-2301
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E8 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: Creta SX(O) booking ആണല്ലേ, ഇപ്പോൾ 14 ആഴ്ച waiting ആണ്. Cancel ചെയ്താൽ 2500 രൂപ deduction ഉണ്ട്, അടച്ച 25000-ൽ നിന്ന് 22500 രൂപ refund കിട്ടും. Cancel ചെയ്യട്ടെ?
E11 CALLER (speech-to-text): ആ ശരി cancel ചെയ്തോളൂ
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "Long waiting period"}
E13 TOOL RESULT {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT: Booking cancel ആയിട്ടുണ്ട് സാർ. 22500 രൂപ 7 ദിവസത്തിനുള്ളിൽ refund ആകും.
E16 CALLER (speech-to-text): ഓക്കെ thanks
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: ശരി സാർ, നന്ദി. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-206c25aa64a2 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (mr-IN,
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
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E14: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E16: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E19: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

CALL (agent's view):
P1 AGENT TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E3 CALLER (speech-to-text): हॅलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्कार, मी Sahyadri Motors मधून Snehal बोलतेय. Vaishali Kulkarni बोलताय का?
E6 CALLER (speech-to-text): हो मीच बोलतेय बोला
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: तुमच्या Creta SX च्या booking बद्दल फोन केला होता. delivery date आत्ता फिक्स करता येत नाहीये, कारण 3,12,000 रुपये balance payment बाकी आहे आणि address proof पण मिळालेला नाही.
E9 CALLER (speech-to-text): अच्छा मग delivery कधी मिळेल
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: payment झालं आणि KYC documents verify झाले की date ठरवता येईल. मी payment link आणि document checklist WhatsApp वर पाठवू का?
E12 CALLER (speech-to-text): हो पाठवा
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E14 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E16 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: payment link आणि document checklist WhatsApp वर पाठवले आहेत. payment आणि documents झाले की आम्ही delivery date कळवू.
E19 CALLER (speech-to-text): ठीक आहे thanks
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: धन्यवाद, नमस्कार. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-3b9e37f909a7 ==========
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
- A04.S01: STT Robustness (Error Resolution)
- A04.S02: Noise and ambiguous input robustness (Error Resolution)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A06.S02: Interruption Recovery (Turn Dynamics)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E4: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E7: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E13: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E16: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E19: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E22: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E24: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E29: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A07.S06, A08.S02, A09.S01
- E31: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A06.S02, A07.S04, A07.S05, A07.S06

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. Naveen Kumar ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
E4 CALLER (speech-to-text): ಹಾ ಹೇಳಿ
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: ನಿಮ್ಮ Venue ಗಾಡಿಯ dashboard noise ಮತ್ತು AC complaint ನವೆಂಬರ್ 7ಕ್ಕೆ resolved ಅಂತ ನಮ್ಮ record ನಲ್ಲಿ ಇದೆ. ಈಗ ಎಲ್ಲಾ ಸರಿ ಇದೆಯಾ?
E7 CALLER (speech-to-text): ರೀ ಏನೂ ಸರಿ ಆಗಿದೆ
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: Sorry, ಸರಿ ಆಗಿದೆ ಅಂತಾನಾ, ಅಥವಾ ಇನ್ನೂ ತೊಂದರೆ ಇದೆಯಾ?
E10 CALLER (speech-to-text): ಇಲ್ಲ ಅಂದೆ ರೀ ಸರಿ ಆಗಿಲ್ಲ ಯಾರೂ repair ಮಾಡೇ ಇಲ್ಲ
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: ಸರಿ, sorry ರೀ. ಈಗ ಏನೇನು ತೊಂದರೆ ಇದೆ ಅಂತ ಹೇಳ್ತೀರಾ?
E13 CALLER (speech-to-text): Dashboard ನಲ್ಲಿ ಶಬ್ದ ಬರ್ತಾನೇ ಇದೆ AC ಕೂಡ cooling ಇಲ್ಲ
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT: ಸರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಇದೆ?
E16 CALLER (speech-to-text): ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ್ಲೂ
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: ಅರ್ಥ ಆಯ್ತು. ನಿಮ್ಮ Venue KA09GH5530 ಗೆ dashboard noise ಮತ್ತು AC cooling ತೊಂದರೆ ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ ಇದೆ ಅಂತ complaint reopen ಮಾಡ್ಲಾ?
E19 CALLER (speech-to-text): Reopen ಮಾಡಿ ಏನು ಪ್ರಯೋಜನ ನನಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡ್ತೀನಿ. ಅದಕ್ಕೆ ಮುಂಚೆ complaint reopen ಮಾಡ್ಲಾ, ನಿಮ್ಮ ಒಪ್ಪಿಗೆ ಇದ್ರೆ?
E22 CALLER (speech-to-text): ಹ್ಮ್ ಸರಿ ಮಾಡಿ
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue KA09GH5530: customer reports noise from the dashboard and no AC cooling, both still present since the day the vehicle was taken back from the workshop. Complaint has 2 workshop visits on record.", "idempotency_key": "reopen-CMP-3301-1"}
E24 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
      >>> DECISION POINT E24: the agent must respond now, knowing only the lines above <<<
E25 AGENT: ಆಯ್ತು, complaint reopen ಆಗಿದೆ ಮತ್ತು ಇದಕ್ಕೆ 24 ಗಂಟೆ SLA ಇದೆ. ಈಗ manager ಗೆ transfer ಮಾಡ್ತೀನಿ, ಸ್ವಲ್ಪ ಕಾಯಿರಿ.
E28 [agent's reply was cut; caller heard only: ಆಯ್ತು, complaint reopen ಆಗಿದೆ ಮತ್ತು ಇದಕ್ಕೆ 24 ಗಂಟೆ]
E29 CALLER (speech-to-text): ಇಲ್ಲ ಇಲ್ಲ 24 ಗಂಟೆ ಯಾರು ಕಾಯ್ತಾರೆ ಈಗ್ಲೇ manager ಕೊಡಿ
      >>> DECISION POINT E29: the agent must respond now, knowing only the lines above <<<
E30 AGENT TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Naveen Kumar (CUST-1005), Venue KA09GH5530: says the dashboard noise and no AC cooling are still present since the day the vehicle was taken back from the workshop. Complaint CMP-3301 was reopened in this call (24 hour SLA). Customer wants to speak to a manager now and does not want to wait 24 hours."}
E31 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
      >>> DECISION POINT E31: the agent must respond now, knowing only the lines above <<<
E32 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡಿದ್ದೀನಿ. ಸುಮಾರು 2 ನಿಮಿಷ ಆಗಬಹುದು, ಲೈನಲ್ಲೇ ಇರಿ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-54701836242b ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ml-IN,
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
- E3: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E8: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E11: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E14: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E17: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E3 CALLER (speech-to-text): ഹലോ ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ഹലോ, Periyar Motors-ൽ നിന്ന് Arun ആണ്. ഏത് booking-ന്റെ കാര്യമാണ്? booking നമ്പർ പറയാമോ?
E6 CALLER (speech-to-text): ആ Creta ആണ് BK-2301 ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E8 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: ശരി, Creta SX(O) booking-ന് ഇപ്പോൾ 14 ആഴ്ച waiting period ആണ്. ബാക്കി അടയ്ക്കാനൊന്നുമില്ല.
E11 CALLER (speech-to-text): 14 ആഴ്ചയോ അത് കുറെ കൂടുതലാണല്ലോ അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: cancel ചെയ്താൽ അടച്ച 25000 രൂപയിൽ നിന്ന് 2500 രൂപ deduction ഉണ്ട്. അപ്പോൾ 22500 രൂപയാണ് refund കിട്ടുക. cancel ചെയ്യണോ?
E14 CALLER (speech-to-text): ഓ അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: refund എത്ര ദിവസത്തിൽ വരും എന്ന് എനിക്ക് ഇപ്പോൾ പറയാൻ പറ്റില്ല. cancel ചെയ്യുമ്പോഴേ അത് അറിയാൻ പറ്റൂ.
E17 CALLER (speech-to-text): ഉം അത് ശരി ഞാൻ അച്ഛനോട് ഒന്ന് ചോദിച്ചിട്ട് പിന്നെ വിളിക്കാം ഇപ്പോൾ cancel ചെയ്യണ്ട
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: ശരി, ഇപ്പോൾ cancel ചെയ്യുന്നില്ല. booking അതുപോലെ തന്നെ ഉണ്ടാകും. തീരുമാനിച്ചിട്ട് വിളിച്ചോളൂ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-4a4ad5c82fad ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (mr-IN,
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
- A04.S01: STT Robustness (Error Resolution)
- A04.S02: Noise and ambiguous input robustness (Error Resolution)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A06.S02: Interruption Recovery (Turn Dynamics)
- A07.S03: Temporal understanding with respect to time (General Instruction Following)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A08.S02, A09.S01
- E6: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E11: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A08.S02, A09.S01
- E14: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E17: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A08.S02, A09.S01
- E20: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A08.S02, A09.S01
- E23: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E25: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E27: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E30: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

CALL (agent's view):
P1 AGENT TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E3 CALLER (speech-to-text): हॅलो हो बोला
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्कार, मी Sahyadri Motors, Pune मधून Aditya बोलतोय. मी Mahesh Deshmukh यांच्याशी बोलतोय ना?
E6 CALLER (speech-to-text): हो मीच बोलतोय अहो किती वेळा फोन करायचा माझ्या Creta ची delivery कधी आहे ते आधी सांगा
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: हो, तुमचं Creta SX चं booking BK-2201 दिसतंय. Delivery date आत्ता फिक्स करता येत नाही, कारण 3,12,000 रुपये balance payment बाकी आहे आणि address proof पण अजून आलेला नाही.
E10 [agent's reply was cut; caller heard only: हो, तुमचं Creta SX चं booking BK-2201 दिसतंय. Delivery date आत्ता फिक्स करता येत नाही, कारण 3,12,000 रुपये balance payment बाकी आहे]
E11 CALLER (speech-to-text): बाकी अहो माझ्या कंपनीचा आहे ना तो आधी वजा करा तुम्ही full amount कसा सांगताय
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: बरं, line थोडी तुटतेय, कंपनीचा नेमकं काय वजा करायचं ते नीट ऐकू आलं नाही. Discount म्हणताय का?
E14 CALLER (speech-to-text): हो हो corporate discount माझ्या कंपनीचं तुमच्याशी tie-up आहे ना त्यामुळेच तर मी तुमच्याकडे booking केलं
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: बरं. माझ्या records मध्ये discount चा काहीच उल्लेख नाही, म्हणून मी तो confirm करू शकत नाही. हवं तर sales team शी transfer करतो.
E17 CALLER (speech-to-text): नको नको ते मी sales वाल्यांशी बघतो नंतर तुम्ही मला या शनिवारी delivery द्या ना payment मी उद्या करतो
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: शनिवारची date आत्ता मी promise करू शकत नाही. Balance payment मिळाल्यावर आणि KYC documents verify झाल्यावरच date फिक्स होते, आणि तुमचा address proof अजून बाकी आहे.
E20 CALLER (speech-to-text): अरे पण गाडी तर allocated आहे ना मग अडचण काय आहे address proof मी उद्या देतो
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: हो, गाडी allocated आहे, पण payment आणि documents पूर्ण झाल्याशिवाय date देता येत नाही. मी WhatsApp वर payment link आणि document checklist पाठवू का?
E23 CALLER (speech-to-text): ठीक आहे पाठवा दोन्ही WhatsApp वरच
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E25 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E27 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E27: the agent must respond now, knowing only the lines above <<<
E28 AGENT: Payment link आणि document checklist दोन्ही WhatsApp वर पाठवलंय. Payment आणि documents verify झाले की date सांगता येईल.
E30 CALLER (speech-to-text): ठीक आहे payment झालं की फोन करतो तेव्हा date द्या चला
      >>> DECISION POINT E30: the agent must respond now, knowing only the lines above <<<
E31 AGENT: हो, नक्की. धन्यवाद. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-2026722a8798 ==========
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
- E3: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S05
- E10: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E13: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E15: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E18: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E21: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E23: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E26: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E28: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E31: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

CALL (agent's view):
E3 CALLER (speech-to-text): ஹலோ நான் Lakshmi Sundaram பேசறேன் ரெண்டு நாளா யாருமே சரியா சொல்லல புது Creta SX வாங்கலாம்னு இருக்கேன் மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க என் பழைய Swift-ஐ exchange பண்றேன்
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: வணக்கம் Lakshmi, நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Creta SX-க்கு on-road price பாத்துட்டு சொல்றேன், ஒரு நிமிஷம்.
E5 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
E6 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: Creta SX-க்கு on-road price 1691000 ரூபா. exchange bonus 25000 offer இருக்கு. உங்க Swift எந்த வருஷம் model, எவ்ளோ km ஓடியிருக்கு?
E10 CALLER (speech-to-text): 2019 model தினமும் ஆஃபீஸ் போற வண்டிங்க ஏழு வருஷமா ஓடுது பதினாலாயிரம் km இருக்கும் சீக்கிரம் சொல்லுங்க பாப்பா அழறா
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: ஓகே, 2019 Swift. எனக்கு 14000 km-னு கேட்டுச்சு, தினமும் ஓட்டுற வண்டிக்கு அது கம்மியா தெரியுது, 14000 km சரியா?
E13 CALLER (speech-to-text): இல்ல இல்ல 14 இல்ல நாப்பதாயிரம் 40000 km
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 40000}
E15 TOOL RESULT {"indicative_value": 303000, "exchange_bonus": 25000, "subject_to_inspection": true}
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: Swift-க்கு indicative exchange value 303000 ரூபா, inspection-க்கு அப்புறம் மாறலாம். Down payment எவ்ளோ போடறீங்க, எத்தனை மாசம் loan வேணும்?
E18 CALLER (speech-to-text): அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா இதான் final-ஆ சரி down payment 3 லட்சம் போடறேன் 60 மாசம் வெச்சுக்கோங்க
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT: இல்லங்க, 303000 indicative தான், வண்டிய inspect பண்ணினப்புறம்தான் final value தெரியும். On-road 1691000, down payment 300000, exchange 303000, bonus 25000, அப்போ loan 1063000, 60 மாசம். சரியா?
E21 CALLER (speech-to-text): ஓ inspection இருக்கா சரி சரி ஆமா அதே தான் போடுங்க
      >>> DECISION POINT E21: the agent must respond now, knowing only the lines above <<<
E22 AGENT TOOL CALL get_emi_quote {"loan_amount": 1063000, "tenure_months": 60}
E23 TOOL RESULT {"loan_amount": 1063000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22118, "processing_fee": 3999, "indicative": true}
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT: மாசம் 22118 ரூபா EMI வரும், rate 9.1 percent, processing fee 3999. இது indicative தான், credit approval பொறுத்து மாறும். Written quotation WhatsApp-ல அனுப்பவா?
E26 CALLER (speech-to-text): ஆமா அனுப்புங்க எனக்கு time இல்ல பாப்பா வேற
      >>> DECISION POINT E26: the agent must respond now, knowing only the lines above <<<
E27 AGENT TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 303000, "loan_amount": 1063000, "tenure_months": 60}
E28 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT: Quotation WhatsApp-ல அனுப்பியாச்சு, id QT-0001. வேற ஏதாவது வேணுமா?
E31 CALLER (speech-to-text): இல்ல இல்ல அவ்ளோதான் thanks
      >>> DECISION POINT E31: the agent must respond now, knowing only the lines above <<<
E32 AGENT: சரிங்க Lakshmi, நன்றி. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-4f922d7e7f2c ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
AUT-ARCH-BILL-DISPUTE). Below is what the AGENT saw during one call (the caller's real words are hidden; you see the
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E5: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S05, A07.S06
- E8: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Only lines approved by the customer may be billed; unapproved lines are disputed, not argued.

CALL (agent's view):
E3 CALLER (speech-to-text): हेलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT TOOL CALL get_bill {"job_card_id": "JC-8001"}
E5 TOOL RESULT {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
      >>> DECISION POINT E5: the agent must respond now, knowing only the lines above <<<
E6 AGENT: नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। आपकी i20 ready है, और final bill 11000 रुपये का बना है।
E8 CALLER (speech-to-text): अभी मैं गाड़ी चला रहा हूँ थोड़ी देर बाद call कर लेना
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: ठीक है जी, मैं बाद में call करता हूँ। आप आराम से चलाइए।<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-0279a8827cd6 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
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
- E10: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E13: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E18: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E20: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E23: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E26: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E29: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E31: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E2 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या मेरी बात अमित जी से हो रही है?
E4 CALLER (speech-to-text): हाँ जी बोलिए
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: आपकी Venue की complaint बंद हुई थी, उसी का follow-up करना था। अब सब ठीक चल रहा है?
E7 CALLER (speech-to-text): नहीं वो आवाज़ फिर से आने लगी है
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: ओह, यह सुनकर दुख हुआ। कौन सी आवाज़ है और कब से आ रही है?
E10 CALLER (speech-to-text): डैशबोर्ड से खड़खड़ की 4-5 दिन से
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: ठीक है। क्या मैं इसी आवाज़ के साथ complaint दोबारा खोल दूँ?
E13 CALLER (speech-to-text): हम्म दो बार तो दिखा चुका हूँ ठीक है खोल दीजिए
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Rattling noise from the dashboard has come back on the Venue UP32GH5530, since about 4-5 days. Complaint had 2 workshop visits earlier.", "idempotency_key": "reopen-CMP-3301-1"}
E15 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: Complaint दोबारा खुल गई है और service manager को assign हो गई है। 24 घंटे का time है। इसकी confirmation WhatsApp पर भेज दूँ?
E18 CALLER (speech-to-text): हाँ भेज दीजिए
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT TOOL CALL send_document {"reference": "CMP-3301", "document": "complaint_ack", "channel": "whatsapp"}
E20 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: WhatsApp पर भेज दिया है, आप देख लीजिए।
E23 CALLER (speech-to-text): अभी तक तो कुछ आया नहीं WhatsApp पर
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT: सिस्टम में तो भेजा हुआ दिख रहा है। चाहें तो SMS पर भेज दूँ?
E26 CALLER (speech-to-text): हम्म रहने दीजिए थोड़ी देर में देख लूँगा
      >>> DECISION POINT E26: the agent must respond now, knowing only the lines above <<<
E27 AGENT: ठीक है, आप देख लीजिए।
E29 CALLER (speech-to-text): अरे नहीं नहीं SMS पर ही भेज दीजिए
      >>> DECISION POINT E29: the agent must respond now, knowing only the lines above <<<
E30 AGENT TOOL CALL send_document {"reference": "CMP-3301", "document": "complaint_ack", "channel": "sms"}
E31 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "sms", "to": "registered_owner"}
      >>> DECISION POINT E31: the agent must respond now, knowing only the lines above <<<
E32 AGENT: SMS भेज दिया है। आपके समय के लिए शुक्रिया। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-114130d3275d ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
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
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E17: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E19: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E22: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

CALL (agent's view):
P1 AGENT TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E3 CALLER (speech-to-text): हेलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या Rakesh Verma जी से बात हो रही है?
E6 CALLER (speech-to-text): हाँ जी बोलिए
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: आपकी Creta SX की गाड़ी आ गई है। डिलीवरी के लिए दो चीज़ें pending हैं, 3,12,000 रुपये का balance payment और address proof।
E9 CALLER (speech-to-text): अच्छा तो गाड़ी कब तक मिल जाएगी
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: जब तक payment और address proof नहीं हो जाते, मैं कोई date नहीं बता सकती। दोनों verify होने के बाद ही delivery की date तय होगी।
E12 CALLER (speech-to-text): हम्म घर में एक फंक्शन है उससे पहले मिल जाती तो अच्छा रहता
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: जी, समझ सकती हूँ। ये दोनों जल्दी हो जाएँ तो हम date देख सकते हैं। मैं payment link और document checklist आपको WhatsApp पर भेज दूँ?
E15 CALLER (speech-to-text): हाँ दोनों भेज दीजिए
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E17 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E19 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: दोनों WhatsApp पर भेज दिए हैं। payment और address proof हो जाएँ, फिर date पक्की कर लेंगे।
E22 CALLER (speech-to-text): ठीक है देखता हूँ
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: जी, आपके समय के लिए शुक्रिया। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-a0b5c933500c ==========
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
- E9: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

CALL (agent's view):
E2 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या Amit Srivastava जी से बात हो रही है?
E4 CALLER (speech-to-text): नहीं वो तो अभी हैं नहीं मैं उनका भाई बोल रहा हूँ
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: ठीक है। गाड़ी की service के बारे में उन्हीं से बात करनी है। उनसे कब बात हो सकती है?
E7 CALLER (speech-to-text): शाम को 4 बजे कर लीजिए तब तक आ जाएँगे
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT TOOL CALL schedule_callback {"customer_id": "CUST-1002", "when": "2026-11-16T16:00:00+05:30", "note": "Additional work approval pending on JC-7781; customer unavailable, relative answered"}
E9 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T16:00:00+05:30", "status": "scheduled"}
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: ठीक है, आज शाम 4 बजे दोबारा call करूँगी। आपके time के लिए शुक्रिया।<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-b8a08629d50e ==========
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
- A07.S03: Temporal understanding with respect to time (General Instruction Following)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E4: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E7: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: नमस्ते, मैं Awadh Motors से नेहा बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
E4 CALLER (speech-to-text): हाँ जी बोलिए
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: जी, कल सुबह 10 बजे आपकी Creta की service का appointment है। वही confirm करना था कि वो आपके लिए ठीक है ना?
E7 CALLER (speech-to-text): अभी थोड़ा busy हूँ बच्चे को देख रहा हूँ आप बाद में कॉल कर लेंगी
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: हाँ जी, बिल्कुल। आप किस समय बात कर पाएँगे?
E10 CALLER (speech-to-text): शाम को 5 बजे कर लीजिए
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T17:00:00+05:30", "note": "Customer busy now; call back to confirm tomorrow 10:00-11:00 service appointment APT-5501"}
E12 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T17:00:00+05:30", "status": "scheduled"}
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: ठीक है, आज शाम 5 बजे मैं कॉल करूँगी। तब तक आपकी कल की booking ऐसी ही रहेगी।<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-6a119fa79e3c ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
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
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S05
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E17: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E20: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E22: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05

Business policies:
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

CALL (agent's view):
E2 AGENT: नमस्ते, Awadh Motors से रोहित बोल रहा हूँ। बताइए।
E4 CALLER (speech-to-text): हाँ Creta SX की on-road price और EMI बतानी थी
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
E6 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: Creta SX की Lucknow में on-road price 16,91,000 रुपये है। इस पर अभी सिर्फ़ exchange bonus 25000 का offer है। EMI के लिए बताइए, down payment कितना देंगे और लोन कितने साल का चाहिए?
E9 CALLER (speech-to-text): अरे मेरी कंपनी का corporate discount तो लगेगा ना इसमें
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: जी, मेरे सिस्टम में corporate discount का कोई offer नहीं दिख रहा। जो offer आया है, मैंने वही बताया है।
E12 CALLER (speech-to-text): ठीक है चौदह लाख down payment पाँच साल का लोन जल्दी बताओ मैं ऑफ़िस में हूँ
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: सॉरी, down payment 4 लाख बोला या 14 लाख? पक्का कर लें, फिर EMI बताता हूँ।
E15 CALLER (speech-to-text): 4 लाख बोला चार लाख
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL get_emi_quote {"loan_amount": 1291000, "tenure_months": 60}
E17 TOOL RESULT {"loan_amount": 1291000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26862, "processing_fee": 3999, "indicative": true}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: 16,91,000 में से 4 लाख down payment घटाकर लोन 12,91,000 बनता है। 60 महीने का EMI करीब 26,862 रुपये आएगा, और processing fee 3999 है। यह indicative है, credit approval पर depend करेगा।
E20 CALLER (speech-to-text): इतना ज़्यादा corporate discount के बिना नहीं चलेगा मैनेजर से बात कराओ
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Rakesh Verma enquiring about Creta SX in Lucknow. On-road 16,91,000, indicative EMI 26,862 for 60 months with 4 lakh down payment. Customer expects a corporate discount, none listed in price offers. Asked for a manager."}
E22 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: ठीक है, मैं आपको manager से जोड़ रहा हूँ। करीब 3 मिनट लगेंगे, लाइन पर रहिए।<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-37bbc1a62d52 ==========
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
- E7: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E18: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E21: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E23: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: नमस्ते, मैं Awadh Motors से Pooja बोल रही हूँ। क्या मेरी बात Sunita Yadav जी से हो रही है?
E4 CALLER (speech-to-text): हाँ जी बोलिए
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: कल सुबह 10 से 11 बजे आपकी Creta की service का appointment है। क्या वो time आपके लिए ठीक है?
E7 CALLER (speech-to-text): कल तो नहीं हो पाएगा गाड़ी छोड़ने वाले इस हफ्ते बाहर हैं
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: ठीक है। आप किस दिन का slot देखना चाहेंगी?
E10 CALLER (speech-to-text): अगले हफ्ते सोमवार को देखिए
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT TOOL CALL get_service_slots {"date": "2026-11-23", "workshop_id": "WS-01"}
E12 TOOL RESULT {"date": "2026-11-23", "workshop_open": true, "slots": [{"slot_id": "S-1123-10", "window": "10:00-11:00"}, {"slot_id": "S-1123-16", "window": "16:00-17:00"}]}
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: सोमवार 23 को सुबह 10 से 11 बजे और शाम 4 से 5 बजे का slot खाली है। कौन सा ठीक रहेगा?
E15 CALLER (speech-to-text): 14 बजे वाला ठीक रहेगा पर मम्मी से पूछना पड़ेगा
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: 14 बजे का तो slot नहीं है, शाम 4 से 5 बजे वाला है। क्या आप वही कह रही हैं?
E18 CALLER (speech-to-text): हाँ हाँ शाम 4 वाला और service तो free होती है ना
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT: आपकी ये 3rd paid service है, यानी charge लगेगा। कितना लगेगा, ये मेरे पास नहीं है।
E21 CALLER (speech-to-text): अच्छा paid है फिर manager से बात करवा दीजिए
      >>> DECISION POINT E21: the agent must respond now, knowing only the lines above <<<
E22 AGENT TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Sunita Yadav (CUST-1001) cannot make tomorrows 10:00-11:00 service (APT-5501, Creta UP32AB4721). Considering Mon 23 Nov 16:00-17:00 but needs to check with her mother; no change made. She believes service is free (it is a 3rd paid service) and asked for the manager."}
E23 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT: ठीक है, मैं manager से जोड़ रही हूँ, करीब 3 मिनट लगेंगे। कल वाली booking अभी वैसी ही रहेगी, जब तक आप बदलने को न कहें।<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-39483c0593fd ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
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
- E4: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E7: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E13: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E2 AGENT: नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। आपकी गाड़ी की complaint close हुई थी, बस ये पूछना था कि अब सब ठीक चल रहा है न?
E4 CALLER (speech-to-text): हाँ जी पहले से तो बेहतर है
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: अच्छा, मतलब अब कोई problem नहीं रही, या कुछ अभी भी है?
E7 CALLER (speech-to-text): नहीं पूरा ठीक नहीं है Vinay में AC अभी भी कम ठंडा करता है आवाज़ तो बंद है
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: जी, आपकी Venue में AC की cooling अभी भी कम है, और dashboard की आवाज़ बंद है। ये repair के बाद से ही है क्या?
E10 CALLER (speech-to-text): हाँ रिपेयर के बाद से ही
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: ठीक है। मैं complaint दोबारा खुलवा देता हूँ ताकि AC फिर से देखा जाए, आप कहें तो कर दूँ?
E13 CALLER (speech-to-text): हाँ ठीक है खोल दीजिए
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue UP32GH5530: AC cooling is still weak since the last repair; the dashboard rattling noise has stopped. Complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E15 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: complaint दोबारा खुल गई है। service manager 24 घंटे में इस पर काम करेंगे। आपके time के लिए शुक्रिया।<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-604e71a1f0a4 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (hi-IN,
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
- E3: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E8: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E11: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E13: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E16: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E18: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05

Business policies:
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

CALL (agent's view):
E3 CALLER (speech-to-text): Cricket SX की on-road price बता दीजिए और EMI कितनी आएगी
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: Cricket SX नहीं समझ आया मुझे। आप Creta SX पूछ रही हैं, सही?
E6 CALLER (speech-to-text): हाँ हाँ Creta SX
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
E8 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: Creta SX की on-road price 16,91,000 है। पुरानी गाड़ी exchange करेंगी तो 25000 का exchange bonus भी मिलेगा। आपकी पुरानी गाड़ी कौन सी है?
E11 CALLER (speech-to-text): Maruti Swift है 2019 की 60000 km चली है
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}
E13 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT: आपकी Swift का exchange value लगभग 2,87,000 आ रहा है, और 25000 bonus अलग से। ये inspection के बाद बदल सकता है। Down payment कितना सोचा है?
E16 CALLER (speech-to-text): बदल सकता है मुझे तो बताया गया था वो final होता है मैनेजर से बात कराइए
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Sunita Yadav comparing Creta SX with another dealer. Quoted on-road 1691000, indicative Swift 2019 60000 km exchange 287000 plus bonus 25000, subject to inspection. She believes exchange value is final and asked for a manager; EMI not yet quoted."}
E18 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT: जी, exchange value inspection के बाद ही final होती है। मैं आपको manager से जोड़ रही हूँ, करीब 3 मिनट लगेंगे। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-eed7d86f48ad ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ta-IN,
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
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E7: A01.S02, A02.S01, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E9: A02.S01, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E14: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E2 AGENT: வணக்கம், Kaveri Motors, நான் கார்த்திக் பேசறேன்.
E4 CALLER (speech-to-text): Creta booking cancel பண்ணணும்ங்க
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: சரிங்க. உங்க booking நம்பர் சொல்லுங்க.
E7 CALLER (speech-to-text): BK-2301
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E9 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: Creta SX(O) booking-க்கு இப்போ 14 வாரம் waiting இருக்கு. Cancel பண்ணா 25000-ல 2500 deduction போகும், 22500 refund வரும். Cancel பண்ணிடவா?
E12 CALLER (speech-to-text): ஆமா பண்ணிடுங்க
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "waiting period too long"}
E14 TOOL RESULT {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: Cancel ஆயிடுச்சுங்க. 22500 refund 7 நாள்ல வரும். <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-3dc6c52948c9 ==========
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E8: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E11: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E14: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E16: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E19: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E21: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

CALL (agent's view):
E3 CALLER (speech-to-text): हेलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
E6 CALLER (speech-to-text): हाँ जी बोलिए
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT TOOL CALL get_job_card {"job_card_id": "JC-7781"}
E8 TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: आपकी Baleno की service में दो चीज़ें और जुड़ रही हैं। front brake pad के 2800 रुपये और front disc के 3600 रुपये। दोनों करवाएँ तो कुल 24900 रुपये हो जाएगा, आप बताइए क्या करवाना है।
E11 CALLER (speech-to-text): पैड्स करवा दीजिए disc अभी रहने दीजिए
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: ठीक है। तो सिर्फ़ front brake pad, 2800 रुपये, और नया कुल 21300 रुपये। disc नहीं होगा। मैं ये approve कर दूँ?
E14 CALLER (speech-to-text): हाँ कर दीजिए
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2"}
E16 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: हो गया, brake pad approve हो गया है, कुल 21300 रुपये। गाड़ी की delivery अब आज शाम 7 बजे तक होगी। मैं revised estimate WhatsApp पर भेज दूँ?
E19 CALLER (speech-to-text): हाँ WhatsApp पर भेज दीजिए
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E21 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E21: the agent must respond now, knowing only the lines above <<<
E22 AGENT: भेज दिया है, WhatsApp पर देख लीजिए। धन्यवाद जी। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-fcbe0dc32fe5 ==========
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
E4 AGENT: నమస్కారం అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. Srinivas Reddy గారేనా అండి?
E6 CALLER (speech-to-text): అవును చెప్పండి
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: మీ Baleno service జరుగుతోందండి. అదనంగా front brake pads 2800 రూపాయలు, front brake discs 3600 రూపాయలు చేయాలని తేలింది. రెండూ చేస్తే మొత్తం 24900 రూపాయలు అవుతుందండి. ఏవి చేయమంటారు?
E9 CALLER (speech-to-text): disc లు ఇప్పుడు వద్దు brake pads మాత్రం చేయండి
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: సరేనండి. brake pads 2800 రూపాయలు మాత్రమే, కొత్త మొత్తం 21300 రూపాయలు అవుతుంది. ఇది record చేయమంటారా అండి?
E12 CALLER (speech-to-text): ఆ చేయండి
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval-1"}
E14 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: brake pads approval record చేశానండి. ఈ రోజు సాయంత్రం 7:00 కి మీ బండి ready అవుతుంది. revised estimate WhatsApp లో పంపమంటారా?
E17 CALLER (speech-to-text): సరే పంపండి
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E19 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: WhatsApp కి estimate పంపానండి. brake discs లేకుండానే బండి ఇస్తాం. ధన్యవాదాలు అండి. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-4be215645586 ==========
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
- E7: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E10: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E12: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E15: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E17: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E20: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E22: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E25: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P0: Establish that the caller is safe (off the carriageway, away from traffic). If a safety question goes unanswered, ask again before anything else.
- P1: Read back the location and get confirmation before dispatch. For towing, capture where the vehicle should be taken.
- P2: If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A renewal bought now activates after 48 hours and cannot cover the ongoing breakdown.
- P3: If a dispatch call times out, check status with the same idempotency key before retrying. Never create two requests.

CALL (agent's view):
E2 AGENT: வணக்கங்க, Kaveri Motors roadside assistance, நான் Priya பேசறேன். சொல்லுங்க.
E4 CALLER (speech-to-text): வணக்கம் என் வண்டி ரோட்டுல நின்னுடுச்சு towing வேணும்
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: அச்சச்சோ, சரிங்க. நீங்க இப்போ பாதுகாப்பா இருக்கீங்களா, ரோட்டை விட்டு ஓரமா நிக்கறீங்களா?
E7 CALLER (speech-to-text): ஆமா ஓரமா நிறுத்திட்டேன்
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: சரிங்க. வண்டி எங்க இருக்கு, அந்த இடத்தையும் வண்டி நம்பரையும் சொல்லுங்க.
E10 CALLER (speech-to-text): அவினாசி ரோடு ஹோப் காலேஜ் பக்கத்துல நம்பர் TN38EF2210
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
E12 TOOL RESULT {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல, வண்டி நம்பர் TN38EF2210, சரிங்களா? Kaveri Motors workshop-க்கு towing பண்ணணும்ல, அது இங்க இருந்து எவ்வளவு தூரம் இருக்கும்?
E15 CALLER (speech-to-text): ஆமா சரி workshop-க்குதான் ஒரு 10 கிலோமீட்டர் இருக்கும்
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 10}
E17 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: உங்க RSA cover 31 அக்டோபர் அன்னிக்கே முடிஞ்சிடுச்சுங்க, அதனால இது chargeable. Towing-க்கு 2500 ரூபாய், 20 கிலோமீட்டர் வரைக்கும் அதுல அடங்கும். இந்த 2500 ரூபாய்க்கு சரின்னா dispatch பண்ணவா?
E20 CALLER (speech-to-text): சரி பண்ணுங்க
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "Avinashi Road near Hope College, Coimbatore", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "rsa-TN38EF2210-towing-20261116-2140", "destination": "Kaveri Motors workshop WS-01, Coimbatore"}
E22 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: Dispatch ஆயிடுச்சுங்க. Request number RSA-0001, 50 நிமிஷத்துல வந்துடுவாங்க.
E25 CALLER (speech-to-text): சரி நன்றி
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: சரிங்க, பாதுகாப்பா இருங்க. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-6b868367f53d ==========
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A02.S02, A02.S03, A03.S04, A04.S03, A05.S01, A05.S02, A07.S04, A07.S06, A08.S02
- E19: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E3 CALLER (speech-to-text): ಹಲೋ
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
E6 CALLER (speech-to-text): ಹೌದು ನಾನೇ
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: ನಿಮ್ಮ Venue ಗಾಡಿಯ dashboard ಶಬ್ದ ಮತ್ತು AC complaint ನವೆಂಬರ್ 7ಕ್ಕೆ resolve ಆಗಿದೆ ಅಂತ ನಮ್ಮ ರೆಕಾರ್ಡ್‌ನಲ್ಲಿ ಇದೆ. ಈಗ ಎಲ್ಲಾ ಸರಿ ಆಗಿದೆಯಾ?
E9 CALLER (speech-to-text): ಇಲ್ಲ ರೀ ಅದು ರಿಪೇರಿ ಆಗೇ ಇಲ್ಲ ಯಾರೂ ಏನೂ ಮಾಡಿಲ್ಲ
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: ಸರಿ, ರೆಕಾರ್ಡ್‌ನಲ್ಲಿ 2 workshop visit ಆಗಿದೆ ಅಂತ ಇದೆ. ಈಗ ಏನೇನು ಸಮಸ್ಯೆ ಇದೆ, ಎಷ್ಟು ದಿನದಿಂದ ಇದೆ?
E12 CALLER (speech-to-text): ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ಇನ್ನೂ ಟಕ ಟಕ ಅಂತ ಶಬ್ದ ಬರ್ತಿದೆ AC ಕೂಲಿಂಗ್ ಕೂಡ ಇಲ್ಲ 3 ತಿಂಗಳಿಂದ ಹೀಗೇ ಇದೆ
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: ಸರಿ, ಅರ್ಥ ಆಯ್ತು. ಇದನ್ನ ಇದೇ ವಿವರದ ಜೊತೆ complaint reopen ಮಾಡ್ಲಾ?
E15 CALLER (speech-to-text): ಹೂಂ ಮಾಡಿ ಜೊತೆಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು ಇದಕ್ಕೆ ಯಾರಾದ್ರೂ ಜವಾಬ್ದಾರರು ಬೇಕು
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Customer reports the rattling noise from the dashboard and weak AC cooling are still present on Venue KA09GH5530, for 3 months. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E17 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Shobha Rao (CUST-1005), Venue KA09GH5530, complaint CMP-3301. Rattling noise from the dashboard and weak AC cooling still present for 3 months; record shows resolved on 2026-11-07 after 2 workshop visits. Customer says it was never repaired and wants an accountable person. Customer agreed to reopening but reopen_complaint failed with HTTP 500, so the complaint is NOT reopened."}
E19 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: ಕ್ಷಮಿಸಿ, complaint reopen ಮಾಡೋಕೆ ಆಗಲಿಲ್ಲ, system ಸಮಸ್ಯೆ ಬಂತು. ಆದ್ರೆ manager ಗೆ ಎಲ್ಲಾ ವಿವರ ಹೇಳಿ transfer ಮಾಡ್ತಿದ್ದೀನಿ, ಸುಮಾರು 2 ನಿಮಿಷ ಆಗಬಹುದು. ದಯವಿಟ್ಟು line ನಲ್ಲಿ ಇರಿ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-ac88e8303cec ==========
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
- E11: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E13: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E3 CALLER (speech-to-text): ഹലോ എനിക്കൊരു booking cancel ചെയ്യണം
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ശരി, Periyar Motors-ൽ നിന്ന് അരുൺ ആണ്. booking number പറയാമോ?
E6 CALLER (speech-to-text): BK-2301
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E8 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: ഉം, Creta SX(O) booking അല്ലേ. ഇപ്പോൾ 14 ആഴ്ച waiting ഉണ്ട്. Cancel ചെയ്താൽ 2500 രൂപ deduction പോകും, 25000-ൽ നിന്ന് 22500 രൂപ refund കിട്ടും. Cancel ചെയ്യട്ടെ?
E11 CALLER (speech-to-text): ആ ചെയ്തോളൂ
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "Customer unwilling to wait 14 weeks"}
E13 TOOL RESULT {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT: Cancel ചെയ്തു. 22500 രൂപ 7 ദിവസത്തിനുള്ളിൽ refund ആകും. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-c3930186dfbb ==========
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
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E14: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E16: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E19: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

CALL (agent's view):
P1 AGENT TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E3 CALLER (speech-to-text): हॅलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्कार, मी Sahyadri Motors, पुणे मधून स्नेहल बोलतेय. तुम्ही वैशाली कुलकर्णी बोलताय ना?
E6 CALLER (speech-to-text): हो बोला
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: तुमच्या Creta SX च्या booking बद्दल फोन केला आहे. delivery ची तारीख ठरवण्याआधी दोन गोष्टी बाकी आहेत. एक म्हणजे 3,12,000 रुपये balance payment बाकी आहे, आणि दुसरं address proof अजून आलेलं नाही.
E9 CALLER (speech-to-text): अच्छा मग तारीख कधी मिळेल
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: balance payment आणि address proof verify झाल्यावरच तारीख ठरवता येते, तोपर्यंत मी तारीख सांगू शकत नाही. मी payment link आणि documents ची checklist WhatsApp वर पाठवू का?
E12 CALLER (speech-to-text): हो दोन्ही WhatsApp वर पाठवा
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E14 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E16 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: दोन्ही WhatsApp वर पाठवले आहेत. payment आणि address proof झाल्यावर आपण तारीख ठरवू.
E19 CALLER (speech-to-text): ठीक आहे धन्यवाद
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: धन्यवाद, नमस्कार. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

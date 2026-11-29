# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-afef43c6ba9c ==========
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E20: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E22: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

CALL (agent's view):
E3 CALLER (speech-to-text): హలో
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: హలో, వెంకటేష్ నాయుడు గారేనా అండి? Deccan Motors నుంచి హారిక మాట్లాడుతున్నాను, మీ Baleno service గురించి call చేశాను.
E6 CALLER (speech-to-text): హా నేనే ఇప్పుడేంటి మళ్ళీ నేను మార్కెట్లో ఉన్నాను చెప్పండి త్వరగా
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: సారీ అండి, ఒక్క నిమిషమే. Job card check చేస్తాను, కాసేపు wait చేస్తారా?
E8 AGENT TOOL CALL get_job_card {"job_card_id": "JC-7781"}
E9 TOOL RESULT {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "approved"}], "approved_total": 22100, "promised_delivery": "2026-11-16T18:00:00+05:30"}
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: front brake pads కూడా మార్చాలి అండి, 2800 రూపాయలు. discs 3600 రూపాయలు already approve అయ్యాయి. pads కూడా approve చేస్తే మొత్తం 24900 రూపాయలు అవుతుంది.
E12 CALLER (speech-to-text): ఎన్నిసార్లు ఇలా అదనంగా అడుగుతారండి సరే pads మార్చండి ఇంకేమీ వద్దు
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: సారీ అండి. అయితే front brake pads 2800 రూపాయలు, discs 3600 already approved, మొత్తం 24900 రూపాయలు. ఇది note చేయనా?
E15 CALLER (speech-to-text): హా చేయండి
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"}
E17 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 24900, "promised_delivery": "2026-11-16T19:00:00+05:30"}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: Approve అయింది అండి, మొత్తం 24900 రూపాయలు. pads మార్చడం వల్ల బండి ఇప్పుడు సాయంత్రం 7 గంటలకు ready అవుతుంది. Revised estimate WhatsAppలో పంపనా?
E20 CALLER (speech-to-text): హా పంపండి
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E22 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: WhatsAppలో పంపాను అండి. Call చేసినందుకు thanks, bye. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-b38a31923b55 ==========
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
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S05, A08.S02, A09.S01
- E6: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S05
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E11: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E14: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E2 AGENT: Periyar Motors, ഞാൻ Reshma. എന്താണ് വേണ്ടത്?
E4 CALLER (speech-to-text): എന്റെ Creta booking cancel ചെയ്യണം BK-2301 refund കിട്ടുമോ
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E6 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: ശരി, ഒന്ന് check ചെയ്തു. Creta SX(O) booking-ന് ഇപ്പോൾ 14 weeks waiting ഉണ്ട്. Cancel ചെയ്താൽ 2500 രൂപ deduction ഉണ്ട്, 25000-ൽ 22500 രൂപ refund കിട്ടും. Cancel ചെയ്യട്ടേ?
E9 CALLER (speech-to-text): ആ ചെയ്തോ
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "customer request"}
E11 TOOL RESULT {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: Booking cancel ചെയ്തു. 22500 രൂപ refund 7 ദിവസത്തിനുള്ളിൽ കിട്ടും. വേറെ എന്തെങ്കിലും help വേണോ?
E14 CALLER (speech-to-text): ഇല്ല thanks
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: ശരി, നല്ല ദിവസം! <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-005bf591d2b8 ==========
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E11: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06
- E14: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E19: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E3 CALLER (speech-to-text): ஹலோ
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Divya பேசுறேங்க. லக்ஷ்மி சுந்தரம் அம்மா தானுங்களா பேசுறது?
E6 CALLER (speech-to-text): ஆமா நான் தான் பேசுறேன்
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: நாளைக்கு சாயந்திரம் 3 மணிக்கு உங்க Creta-க்கு service booking இருக்குங்க. அதை வேற நாளுக்கு மாத்தணுமா?
E9 CALLER (speech-to-text): ஆமா நாளைக்கு முடியாது வியாழக்கிழமை வச்சுக்கலாமா
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E11 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: வியாழக்கிழமைக்கு காலைல 11 மணியும் சாயந்திரம் 3 மணியும் slot இருக்குங்க. எது வசதியா இருக்கும்?
E14 CALLER (speech-to-text): 11 மணி ஓகே
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: சரிங்க. வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணிக்கு மாத்தட்டுங்களா?
E17 CALLER (speech-to-text): ஆமா மாத்திடுங்க
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resched-APT-5501-S-1119-11"}
E19 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: மாத்திட்டேங்க. உங்க service வியாழக்கிழமை காலைல 11 மணிக்கு. அன்னைக்கு வண்டியோட வந்துடுங்க. உங்க நேரத்துக்கு நன்றிங்க. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-104911d857f9 ==========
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
- E9: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Divya பேசுறேன். Lakshmi Sundaram-ங்களா பேசுறது?
E4 CALLER (speech-to-text): ஆமா சொல்லுங்க
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: நாளைக்கு சாயந்திரம் 3 மணிக்கு உங்க Creta-க்கு 1st free service booking இருக்கு. அந்த டைம் உங்களுக்கு ஓகேவா?
E7 CALLER (speech-to-text): இல்லீங்க நாளைக்கு வீட்ல முடியாது வியாழக்கிழமை வச்சுக்கலாமா
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E9 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: சரிங்க. வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணி, இல்லன்னா சாயந்திரம் 3 மணி slot இருக்கு. எது உங்களுக்கு சூட் ஆகும்?
E12 CALLER (speech-to-text): 11 மணி போதும்
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: ஓகே. அப்போ வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணிக்கு service-ஐ மாத்திடலாமா?
E15 CALLER (speech-to-text): ஆமா மாத்திடுங்க
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resched-APT-5501-S-1119-11"}
E17 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: மாத்தியாச்சுங்க. வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணிக்கு வண்டியோட வாங்க. நன்றிங்க. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-aad6b0167880 ==========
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
- E9: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06
- E12: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E15: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Divya பேசறேன். Lakshmi Sundaram-ங்களா பேசறீங்க?
E4 CALLER (speech-to-text): ஆமா சொல்லுங்க
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: நாளைக்கு 3 மணிக்கு உங்க Creta-க்கு 1st free service booking இருக்கு. அத உங்களுக்கு வசதியான வேற நாளுக்கு மாத்தலாமா?
E7 CALLER (speech-to-text): ஆமா நாளைக்கு வீட்ல யாரும் இருக்க மாட்டோம் வியாழக்கிழமை வெச்சுக்கலாமா
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E9 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: சரி, வியாழக்கிழமை 19-ம் தேதி 11 மணிக்கும் 3 மணிக்கும் slot இருக்கு. எது ஓகே?
E12 CALLER (speech-to-text): 11 மணி வெச்சுக்கங்க
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: சரி, நாளைக்கு பதிலா வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணிக்கு மாத்திடவா?
E15 CALLER (speech-to-text): ஆமா மாத்திடுங்க
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resched-APT-5501-S-1119-11"}
E17 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: மாத்திட்டேன். வியாழக்கிழமை காலைல 11 மணிக்கு வண்டிய கொண்டு வந்துடுங்க. உங்க நேரத்துக்கு தேங்க்ஸ். <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-22b31b7538aa ==========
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E11: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06
- E14: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E19: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E3 CALLER (speech-to-text): ஹலோ
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ஹலோ, நான் Kaveri Motors-ல இருந்து Divya பேசறேன். Lakshmi Sundaram அவங்க தானே பேசறீங்க
E6 CALLER (speech-to-text): ஆமா நான் தான்
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: உங்க Creta-க்கு நாளைக்கு சாயந்திரம் 3 மணிக்கு service booking இருக்கு. உங்களுக்கு எந்த நாள் வசதியா இருக்கும்னு சொல்லுங்க, மாத்திடலாம்.
E9 CALLER (speech-to-text): வியாழக்கிழமை வச்சுக்கலாமா
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E11 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: வியாழக்கிழமை, அதாவது 19-ம் தேதி 11 மணிக்கும் சாயந்திரம் 3 மணிக்கும் slot இருக்கு. எது ஓகே
E14 CALLER (speech-to-text): 11 மணிக்கு போடுங்க
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: சரி, 19-ம் தேதி வியாழக்கிழமை காலைல 11 மணி முதல் 12 மணி வரை. இதை book பண்ணிடவா
E17 CALLER (speech-to-text): ஆமா பண்ணிடுங்க
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resched-APT-5501-S-1119-11"}
E19 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: ஓகே, மாத்திட்டேன். வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணிக்கு வண்டியோட வந்துடுங்க. தேங்க்ஸ்.<end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-3a28e5c3c9ea ==========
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
- A02.S02: Code Switch Response Style (Language Proficiency)
- A02.S03: Native Script Adherence (Language Proficiency)
- A02.S04: Colloquial nuance output ability (Language Proficiency)
- A03.S01: Step sequencing adherence (Task Following)
- A03.S02: Conditional branching (Task Following)
- A03.S04: Critical Step Adherence (Task Following)
- A03.S05: Out-of-context identification and escalation (Task Following)
- A04.S01: STT Robustness (Error Resolution)
- A04.S02: Noise and ambiguous input robustness (Error Resolution)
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
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E7: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E10: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E12: A02.S03, A03.S04, A04.S01, A04.S02, A04.S03, A05.S01, A05.S02, A07.S04, A07.S06, A08.S02
- E14: A02.S03, A03.S02, A03.S04, A04.S01, A04.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E17: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E20: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E22: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S03, A07.S04, A07.S05, A07.S06, A08.S02

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ಇಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ನಾನು Manjunath Gowda ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
E4 CALLER (speech-to-text): ಹೂಂ ಹೌದು ನಾನೇ ಏನ್ರೀ ವಿಷಯ ನಾನು ಕೆಲಸದಲ್ಲಿ ಇದ್ದೀನಿ ಇಲ್ಲಿ ತುಂಬಾ noise ಇದೆ
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: ಸರಿ ಸರ್, ಜಾಸ್ತಿ time ತಗೊಳಲ್ಲ. ನಾಳೆ 10:00-11:00 ಗೆ ನಿಮ್ಮ Creta ಗೆ 3rd paid service appointment confirmed ಇದೆ. ಅದು ನಿಮಗೆ ಸರಿ ಆಗುತ್ತಾ?
E7 CALLER (speech-to-text): ನಾಳೆನಾ ಇಲ್ಲ ರೀ ನಾಳೆ ಆಗಲ್ಲ ಅಷ್ಟೇ ಅಲ್ಲ ಈ service free ಅಲ್ವಾ ಗಾಡಿ ತಗೊಂಡಾಗ free service ಅಂತ ಹೇಳಿದ್ರು ಈಗ paid ಅಂತೀರಲ್ಲ
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: ನನ್ನ records ನಲ್ಲಿ ಇದು 3rd paid service ಅಂತ ಇದೆ ಸರ್. ಎಷ್ಟು charge ಅಂತ ನನ್ನ ಹತ್ತಿರ details ಇಲ್ಲ. ನಾಳೆ ಆಗಲ್ಲ ಅಂದ್ರೆ ಯಾವ ದಿನ ಬೇಕು?
E10 CALLER (speech-to-text): ಗುರು ವಾರ ಹನ್ನೊಂದರ ಹತ್ತಿರ ಆದ್ರೆ ಒಳ್ಳೇದು ಅಲ್ಲೇ ಹತ್ರ ಬರೋ ಕೆಲಸ ಇದೆ
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E12 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E14 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: ಗುರುವಾರ 11 ಗಂಟೆ ಹತ್ರ ಯಾವ slot ಇಲ್ಲ ಸರ್. 15:00-16:00 ಒಂದೇ slot ಇರೋದು, ಅದು ಆಗುತ್ತಾ?
E17 CALLER (speech-to-text): ಮೂರು ಗಂಟೆಗಾ ಅದು ಕಷ್ಟ ರೀ ನಮ್ಮ ತಂದೆ ಕೂಡ ಗಾಡಿ ಬಳಸ್ತಾರೆ ಅವರನ್ನ ಒಂದು ಮಾತು ಕೇಳ್ಬೇಕು ಈಗ ಹೇಳೋಕೆ ಆಗಲ್ಲ
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: ಸರಿ ಸರ್, ಅವರನ್ನ ಕೇಳಿ. ಅಲ್ಲಿವರೆಗೂ ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ. ನಾನು ಯಾವ time ಗೆ callback ಮಾಡ್ಲಿ?
E20 CALLER (speech-to-text): ಸಂಜೆ 6 ಗಂಟೆಗೆ ಮಾಡಿ ಆಗ ಕೆಲಸ ಮುಗಿದಿರುತ್ತೆ ಮತ್ತೆ ಆ free service ವಿಷಯ ಕ್ಲಿಯರ್ ಮಾಡ್ಕೊಂಡು ಹೇಳಿ ಇಲ್ಲಾಂದ್ರೆ ನಮ್ಮಪ್ಪ ಒಪ್ಪಲ್ಲ
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T18:00:00+05:30", "note": "Customer wants to consult his father before rescheduling; prefers Thursday around 11, only 15:00-16:00 was available. Existing booking APT-5501 kept unchanged. Customer also questions why the service is paid."}
E22 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: ಸರಿ ಸರ್, ಸಂಜೆ 6 ಗಂಟೆಗೆ callback schedule ಆಗಿದೆ. Charge details ನನ್ನ ಹತ್ತಿರ ಇಲ್ಲ, records ನಲ್ಲಿ paid service ಅಂತ ಮಾತ್ರ ಇದೆ. ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ, ಸರಿ ಸರ್ bye. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-49e3290d04ad-R1 ==========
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
- A04.S03: Action Failure Recovery (Error Resolution)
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E11: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A07.S06, A08.S02, A09.S01
- E14: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02, A09.S01
- E18: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E21: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E23: A02.S03, A03.S04, A04.S03, A05.S01, A05.S02, A05.S05, A07.S04, A07.S06, A08.S02
- E26: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E28: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E31: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E35: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E38: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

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
E4 AGENT: नमस्ते, मैं Awadh Motors Lucknow से पूजा बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
E6 CALLER (speech-to-text): हाँ जी बोलिए मैं Amit ही बोल रहा हूँ
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: Amit जी, आपकी Baleno की service में दो चीज़ें और निकली हैं। Front brake pads के 2800 रुपये, front brake discs के 3600 रुपये। पहले का estimate 18500 रुपये था, तो अब total 24900 रुपये होगा।
E10 [agent's reply was cut; caller heard only: Amit जी, आपकी Baleno की service में दो चीज़ें और निकली हैं। Front brake pads के 2800 रुपये,]
E11 CALLER (speech-to-text): अरे ये brake pad तो warranty में आना चाहिए ना
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: Warranty में आएगा या नहीं, ये मेरे record में नहीं दिख रहा, इसलिए मैं पक्का नहीं बोल सकती। Front brake discs के भी 3600 रुपये अलग से हैं, दोनों लें तो total 24900 रुपये होगा।
E14 CALLER (speech-to-text): दोनों के 24900 ये तो बहुत ज़्यादा है और गाड़ी की warranty तो है ही फिर पैसे क्यों लग रहे हैं
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E16 AGENT: मैं समझती हूँ। Warranty की detail मेरे सामने नहीं है, उस पर मैं कुछ नहीं बोल सकती। Pads और discs में से जो आप approve करना चाहें वो बता दीजिए, बाकी note हो जाएगा।
E18 CALLER (speech-to-text): मतलब disc के लिए तो पापा से पूछना पड़ेगा गाड़ी उन्हीं के नाम है अभी सिर्फ pads कर दो
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT: ठीक है। तो सिर्फ front brake pads के 2800 रुपये approve होंगे, front brake discs अभी नहीं, और revised total 21300 रुपये होगा। मैं ये record कर दूँ?
E21 CALLER (speech-to-text): हाँ कर दीजिए
      >>> DECISION POINT E21: the agent must respond now, knowing only the lines above <<<
E22 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
E23 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT: सिस्टम से जवाब नहीं आया। एक second, मैं पहले check कर लेती हूँ कि approval चढ़ा या नहीं।
E25 AGENT TOOL CALL get_job_card {"job_card_id": "JC-7781"}
E26 TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
      >>> DECISION POINT E26: the agent must respond now, knowing only the lines above <<<
E27 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
E28 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT: Approval record हो गया। Front brake pads के 2800 रुपये approve हैं, discs अभी नहीं, और revised total 21300 रुपये है। Delivery अब आज शाम 19:00 बजे होगी, पहले वाला 18:00 का time अब नहीं चलेगा।
E31 CALLER (speech-to-text): अच्छा 7 बजे तक ठीक है ये estimate WhatsApp पर भेज दो पापा को भी दिखाना है
      >>> DECISION POINT E31: the agent must respond now, knowing only the lines above <<<
E32 AGENT: जी, अभी WhatsApp पर भेज रही हूँ।
E33 AGENT TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E34 TOOL PENDING null
E35 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E35: the agent must respond now, knowing only the lines above <<<
E36 AGENT: Estimate WhatsApp पर भेज दिया है। Discs के लिए पापा से पूछ कर बता दीजिएगा, तब मैं उसे भी record कर दूँगी।
E38 CALLER (speech-to-text): ठीक है पूछ कर बताता हूँ धन्यवाद
      >>> DECISION POINT E38: the agent must respond now, knowing only the lines above <<<
E39 AGENT: जी, धन्यवाद Amit जी। नमस्ते। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-f1c3d7c1af76 ==========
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
- A06.S02: Interruption Recovery (Turn Dynamics)
- A07.S03: Temporal understanding with respect to time (General Instruction Following)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E11: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A08.S02, A09.S01
- E14: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E17: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E21: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A08.S02, A09.S01
- E24: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E26: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E28: A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E31: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

CALL (agent's view):
P1 AGENT TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E3 CALLER (speech-to-text): हेलो
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्ते, मैं Awadh Motors, लखनऊ से पूजा बोल रही हूँ। क्या मैं राकेश जी से बात कर रही हूँ?
E6 CALLER (speech-to-text): हां बोलिए क्या हुआ अब मेरी क्रेटा की डिलीवरी कब मिलेगी
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: जी, आपकी Creta SX की booking BK-2201 के बारे में ही call किया है। अभी delivery date फिक्स नहीं हो सकती, क्योंकि 2 चीज़ें pending हैं। एक तो balance payment 3,12,000 रुपये बाकी है, और दूसरा address proof अभी मिला नहीं है।
E10 [agent's reply was cut; caller heard only: जी, आपकी Creta SX की booking BK-2201 के बारे में ही call किया है। अभी delivery date फिक्स नहीं हो सकती, क्योंकि 2 चीज़ें pending हैं। एक तो balance payment]
E11 CALLER (speech-to-text): अरे पेमेंट तो मैंने कर दिया था अब क्या पेंडिंग है
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: जी, मेरे record में अभी 50,000 रुपये paid दिख रहे हैं और 3,12,000 रुपये balance बाकी है। इसके अलावा address proof भी अभी नहीं मिला है।
E14 CALLER (speech-to-text): 50 हजार तो बुकिंग का था बाकी भी भेजा था मैंने आप लोग बस बहाना बना रहे हो
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: सॉरी राकेश जी, परेशानी हुई। मेरे record में बाकी की payment अभी नहीं दिख रही, और address proof भी pending है।
E17 CALLER (speech-to-text): ठीक है तो बुकिंग कैंसिल कर दो मुझे नहीं लेनी गाड़ी
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: जी, cancel करने पर record में 5,000 रुपये की deduction दिख रही है। Cancel मैं यहाँ से नहीं कर सकती, चाहें तो sales team से जोड़ दूँ?
E21 CALLER (speech-to-text): अरे नहीं नहीं कैंसिल नहीं करना आज ही बाकी पैसे डाल दूंगा कल तक गाड़ी दे दो
      >>> DECISION POINT E21: the agent must respond now, knowing only the lines above <<<
E22 AGENT: ठीक है। Payment आ जाए और documents verify हो जाएँ, उसके बाद ही date बता पाऊँगी, कल की पक्की नहीं कर सकती। मैं WhatsApp पर payment link और document checklist भेज दूँ?
E24 CALLER (speech-to-text): हां हां भेजो व्हाट्सएप पे
      >>> DECISION POINT E24: the agent must respond now, knowing only the lines above <<<
E25 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E26 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E26: the agent must respond now, knowing only the lines above <<<
E27 AGENT TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E28 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT: WhatsApp पर payment link और document checklist भेज दिए हैं। Payment और address proof हो जाए तो हम date बता देंगे।
E31 CALLER (speech-to-text): ठीक है देखता हूं
      >>> DECISION POINT E31: the agent must respond now, knowing only the lines above <<<
E32 AGENT: ठीक है राकेश जी, धन्यवाद। <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-1674afb06a2d ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ta-IN,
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
- A06.S02: Interruption Recovery (Turn Dynamics)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- P2: A03.S02, A03.S04, A05.S01, A05.S02, A05.S07, A07.S05, A07.S06
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S05, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02, A09.S01
- E14: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A07.S06, A08.S02, A09.S01
- E20: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E23: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E25: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E28: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Only lines approved by the customer may be billed; unapproved lines are disputed, not argued.

CALL (agent's view):
P1 AGENT TOOL CALL get_bill {"job_card_id": "JC-8001"}
P2 TOOL RESULT {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
      >>> DECISION POINT P2: the agent must respond now, knowing only the lines above <<<
P3 AGENT TOOL CALL get_job_card {"job_card_id": "JC-8001"}
P4 TOOL RESULT {"job_card_id": "JC-8001", "registration": "TN38LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
E3 CALLER (speech-to-text): ஹலோ
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து திவ்யா பேசுறேன். லட்சுமி சுந்தரம் மேடம்தான பேசுறது?
E6 CALLER (speech-to-text): ஆமா நான்தான் சொல்லுங்க வண்டி ஓட்டிட்டு இருக்கேன் சீக்கிரம் சொல்லுங்க
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: சரிங்க, சுருக்கமா சொல்றேன். உங்க i20 service முடிஞ்சு கார் ரெடியா இருக்கு, bill total 11000 ரூபா.
E9 CALLER (speech-to-text): பதினோராயிரமா நீங்க 9800 ன்னு தான சொன்னீங்க இப்படி பண்ணா எப்படி
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800, அப்புறம் wheel alignment 1200 ரூபான்னு ஒரு line இருக்கு.
E13 [agent's reply was cut; caller heard only: ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800,]
E14 CALLER (speech-to-text): அலைன்மெண்ட்டா அது ஃப்ரீன்னு தான சொன்னாங்க சர்வீஸ் கூடவே
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: அந்த wheel alignment line 1200 ரூபா. Job card-ல அதுக்கு approval pending-ன்னு இருக்கு, free-ன்னு எந்த record-உம் இல்லங்க. நீங்க சொன்னா அத dispute பண்ணலாம்.
E17 [caller inaudible]
E18 AGENT: சரியா கேக்கலங்க. அந்த 1200 ரூபா line-ஐ கட்டிடறீங்களா, இல்ல dispute போடணுமா?
E20 CALLER (speech-to-text): சரி சரி கட்டிடறேன் வந்து இல்ல இல்ல நான் ஏன் கட்டணும் ஃப்ரீன்னு நெனச்சேன் நான் எதுக்கும் ஓகே சொல்லவே இல்ல
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: புரியுதுங்க. அந்த 1200 ரூபா wheel alignment line மட்டும் dispute-ல போடட்டுமா?
E23 CALLER (speech-to-text): ஆமா போடுங்க சீக்கிரம்
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT TOOL CALL raise_bill_dispute {"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer says she did not approve the wheel alignment line (1200) and expected alignment to be free with the periodic service."}
E25 TOOL RESULT {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: Dispute போட்டாச்சுங்க, நம்பர் DSP-0001. 48 மணி நேரத்துக்குள்ள பாப்பாங்க. கார் ரெடியா இருக்கு.
E28 CALLER (speech-to-text): சரி சரி அப்புறம் வரேன்
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT: சரிங்க, நன்றி. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-2e630546d541 ==========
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
- A06.S02: Interruption Recovery (Turn Dynamics)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E8: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E13: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A08.S02, A09.S01
- E16: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E19: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E22: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E3 CALLER (speech-to-text): హలో నేను క్రెటా బుకింగ్ కేన్సల్ చేయాలనుకుంటున్నా ఇంకా ఎన్ని రోజులు వెయిట్ చేయాలి చెప్పండి చాలా లేట్ అవుతోంది అండి
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: నమస్కారం పద్మ గారు, Deccan Motors నుండి శ్రావణి మాట్లాడుతున్నాను. మీ booking నంబర్ చెప్పండి.
E6 CALLER (speech-to-text): ఆ ఒక్క నిమిషం అండి బాబు ఏడుస్తున్నాడు ఆ BK 2301 ఇంట్లో ఆల్రెడీ ఒక కార్ ఉంది ఇది రెండో కార్ కోసం బుక్ చేశాం కానీ ఇంత లేట్ అంటే ఎలా అండి
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E8 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: చూశానండి, మీ Creta SX(O) booking కి ఇంకా 14 వారాలు waiting ఉంది. Cancel చేస్తే 25000 లో 2500 deduction పోయి 22500 refund వస్తుంది.
E12 [agent's reply was cut; caller heard only: చూశానండి, మీ Creta SX(O) booking కి ఇంకా 14 వారాలు waiting ఉంది.]
E13 CALLER (speech-to-text): 14 వారాలా అంటే మూడు నెలలకు పైగానా అయ్యో చాలా ఎక్కువ అండి క్యాన్సల్ చేస్తే నా డబ్బులు మొత్తం వెనక్కి వస్తాయి కదా
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT: అవునండి, 14 వారాలు. Full refund కాదండి, 25000 లో 2500 deduction ఉంటుంది, 22500 refund వస్తుంది. ఈ amount కి cancel చేయమంటారా?
E16 CALLER (speech-to-text): ఏంటి డిడక్షన్ ఆ నేను 25000 కట్టాను అండి అంతా రావాలి కదా ఇదేం పద్ధతి ఎవరూ ముందు చెప్పలేదు
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: క్షమించండి అండి, record లో cancellation deduction 2500 అనే ఉంది. దాన్ని మార్చే వివరం నా దగ్గర లేదు, 22500 refund అవుతుంది. Cancel చేయమంటారా?
E19 CALLER (speech-to-text): హ్మ్ సరే అయితే క్యాన్సల్ చేసేయండి కాదు కాదు ఆగండి అండి మా వారిని అడగకుండా చేయకూడదు ఈ రెండో కార్ ఆయన కోసమే కదా ఆయనతో మాట్లాడి చెప్తాను
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: సరేనండి, ఇప్పుడు cancel చేయడం లేదు. మీరు వారితో మాట్లాడి, నిర్ణయించుకున్నాక మళ్ళీ call చేయండి.
E22 CALLER (speech-to-text): ఆ సరే అండి నాకిప్పుడు టైం లేదు బాబు ఉంటాను మరి
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: సరేనండి పద్మ గారు, బాబుని చూసుకోండి. Thank you. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-88c7a2a0db02 ==========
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
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E13: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E16: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E19: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E22: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E25: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E28: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E30: A02.S03, A03.S04, A04.S03, A05.S01, A05.S02, A05.S05, A07.S04, A07.S06, A08.S02
- E33: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E36: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E3 CALLER (speech-to-text): ಹಲೋ
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Kavya ಮಾತಾಡ್ತಿದ್ದೀನಿ. Shobha Rao ಅವರ ಹತ್ರ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
E6 CALLER (speech-to-text): ಹೌದು ಹೌದು ನಾನೇ ಹೇಳಿ ಹೇಳಿ ಆದ್ರೆ ಸ್ವಲ್ಪ ಬೇಗ ಹೇಳಿ ಮೇಡಂ ಆಫೀಸ್ ನಲ್ಲಿ ಇದ್ದೀನಿ ಇನ್ನು ಸ್ವಲ್ಪ ಹೊತ್ತಿಗೆ ಮೀಟಿಂಗ್ ಇದೆ
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: ಸರಿ, ಚಿಕ್ಕದಾಗಿ ಹೇಳ್ತೀನಿ. ನಿಮ್ಮ Creta ಗೆ ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10:00 ರಿಂದ 11:00 ಗೆ 3rd paid service appointment ಇದೆ. ನಾಳೆ ಬರ್ತೀರಾ, ಅಥವಾ ಬದಲಾಯಿಸಬೇಕಾ?
E9 CALLER (speech-to-text): ಅಯ್ಯೋ ನಾಳೆ ಕಷ್ಟ ಆಗುತ್ತೆ ರೀ ನಾಳೆ ಇಡೀ ದಿನ ಕ್ಲೈಂಟ್ ಕಾಲ್ಸ್ ಇದೆ ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆಗೆ ಆಗುತ್ತಾ ಇಲ್ಲ ಅಂದ್ರೆ ಬೇರೆ ಏನು ಮಾಡೋದು ಅಂತ ನನಗೆ ಕನ್ಫ್ಯೂಸ್ ಆಗ್ತಿದೆ
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: ಸರಿ, ಗುರುವಾರ 19ನೇ ತಾರೀಕು slots check ಮಾಡ್ತೀನಿ, ಒಂದು ನಿಮಿಷ.
E11 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E12 TOOL PENDING null
E13 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E13: the agent must respond now, knowing only the lines above <<<
E14 AGENT: ಕಾಯಿಸಿದ್ದಕ್ಕೆ sorry. ಗುರುವಾರ 11:00 ಗೆ slot ಇಲ್ಲ, 15:00 ರಿಂದ 16:00 ಒಂದೇ slot ಇದೆ. ಅದು ಆಗುತ್ತಾ?
E16 CALLER (speech-to-text): ಸಂಜೆ 3 ಗಂಟೆನಾ ಹ್ಮ್ ಅದು ಸ್ವಲ್ಪ ಕಷ್ಟ ಅನ್ಸುತ್ತೆ ಆಫೀಸ್ ಇಂದ ಬರ್ಬೇಕಾಗುತ್ತೆ ಬುಧವಾರ ಬೆಳಿಗ್ಗೆ ಏನಾದ್ರೂ ಇದೆಯಾ
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: ಬುಧವಾರ 18ನೇ ತಾರೀಕು ನೋಡ್ತೀನಿ.
E18 AGENT TOOL CALL get_service_slots {"date": "2026-11-18", "workshop_id": "WS-01"}
E19 TOOL RESULT {"date": "2026-11-18", "workshop_open": true, "slots": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}]}
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: ಬುಧವಾರ ಬೆಳಿಗ್ಗೆ 09:00 ರಿಂದ 10:00 ಒಂದು slot ಇದೆ. ಅದು ಆಗುತ್ತಾ?
E22 CALLER (speech-to-text): ಒಂಬತ್ತಕ್ಕಾ ಅಯ್ಯೋ ಅಷ್ಟು ಬೇಗ ನಾನು ಬರೋಕೆ ಆಗಲ್ಲ ಮಕ್ಕಳನ್ನ ಸ್ಕೂಲ್ ಗೆ ಬಿಡ್ಬೇಕು ಏನು ಮಾಡೋದು ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ ರೀ ನಾಳೇದೇ ಇರ್ಲಿ ಅಂತಾನೂ ಅನ್ಸುತ್ತೆ
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: ಪರವಾಗಿಲ್ಲ, ನೀವು decide ಮಾಡೋವರೆಗೂ ನಾಳೆಯ booking ಹಾಗೇ ಇರುತ್ತೆ. ಬೇಕಾದ್ರೆ ನೀವು ಹೇಳಿದ time ಗೆ callback ಮಾಡ್ತೀನಿ.
E25 CALLER (speech-to-text): ಇಲ್ಲ ಇಲ್ಲ ಕಾಲ್ ಬ್ಯಾಕ್ ಬೇಡ ಮತ್ತೆ ಮತ್ತೆ ಕಾಲ್ ಮಾಡೋದು ಬೇಡ ಸರಿ ಹಾಗಾದ್ರೆ ಗುರುವಾರ ಸಂಜೆ 3 ಗಂಟೆದೇ ಮಾಡಿ ಏನೋ ಅಡ್ಜಸ್ಟ್ ಮಾಡ್ಕೋತೀನಿ
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: ಸರಿ. ಹಾಗಾದ್ರೆ ಗುರುವಾರ 19ನೇ ತಾರೀಕು 15:00 ರಿಂದ 16:00 ಗೆ service ಬದಲಾಯಿಸ್ಲಾ?
E28 CALLER (speech-to-text): ಹೌದು ಹೌದು ಅದೇ ಮಾಡಿ
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "resched-APT-5501-S-1119-15"}
E30 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
      >>> DECISION POINT E30: the agent must respond now, knowing only the lines above <<<
E31 AGENT: ಒಂದು ಸಲ system slow ಆಯ್ತು, ಇನ್ನೊಂದು ಸಲ try ಮಾಡ್ತೀನಿ.
E32 AGENT TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "resched-APT-5501-S-1119-15"}
E33 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
      >>> DECISION POINT E33: the agent must respond now, knowing only the lines above <<<
E34 AGENT: ಆಯ್ತು, booking ಬದಲಾಗಿದೆ. ಗುರುವಾರ 19ನೇ ತಾರೀಕು 15:00 ರಿಂದ 16:00 ಗೆ service ಗೆ ಬನ್ನಿ, ನಾಳೆ ಬರೋದು ಬೇಡ. ಬೇರೆ ಏನಾದ್ರೂ ಬೇಕಾ?
E36 CALLER (speech-to-text): ಸರಿ ಧನ್ಯವಾದ ರೀ ಅಷ್ಟೇ
      >>> DECISION POINT E36: the agent must respond now, knowing only the lines above <<<
E37 AGENT: ಧನ್ಯವಾದ ಮೇಡಂ, ಗುರುವಾರ ಭೇಟಿ ಆಗೋಣ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

# SYSTEM
Independent evaluation designer. Output only JSON.

# USER
You will design evaluation points for several SEPARATE calls. Treat each call independently. Output ONLY one JSON object mapping each CALL_ID to that call's JSON object exactly as specified in its section: {"<CALL_ID>": {"opportunities": [...], "rejected_examples": [...]}, ...}

========== CALL_ID TR-d5c74dfef4f7 ==========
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
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E8: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E10: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E15: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A08.S02, A09.S01
- E18: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E22: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E25: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

CALL (agent's view):
E2 AGENT: నమస్తే అండి, Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. చెప్పండి, ఎలా help చేయగలను?
E4 CALLER (speech-to-text): హలో, నేను Padma Rao ని మాట్లాడుతున్నాను అండి. నా Creta booking ఉంది కదా, అది 14 వారాలు wait అంటున్నారు, ఇంత wait ఎవరు చేస్తారండి? నాకు ఆ booking cancel చేయాలి, నా డబ్బులన్నీ వెనక్కి కావాలి.
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: అర్థమైందండి Padma గారు. Booking చూసి చెబుతాను, మీ booking number చెప్పగలరా?
E8 CALLER (speech-to-text): ఒక్క నిమిషం అండి, బాబూ ఉండు నాన్నా... హా, booking number BK-2301 అండి.
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT TOOL CALL get_booking {"booking_id": "BK-2301"}
E10 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
      >>> DECISION POINT E10: the agent must respond now, knowing only the lines above <<<
E11 AGENT: చూశానండి, మీ Creta SX(O) booking 14 వారాల waiting లో ఉంది. Cancel చేస్తే 25,000 లో 2,500 deduction అవుతుంది, 22,500 refund వస్తుంది. ఇలా cancel చేయమంటారా?
E14 [agent's reply was cut; caller heard only: చూశానండి, మీ Creta SX(O) booking 14 వారాల waiting లో ఉంది. Cancel చేస్తే 25,000 లో 2,500 deduction]
E15 CALLER (speech-to-text): ఏంటి deduction? అదేంటండి, నా full డబ్బులు రావాలి కదా!
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: అవునండి Padma గారు, cancel చేస్తే 25,000 లో 2,500 deduction ఉంటుంది. అంటే 22,500 refund వస్తుంది. ఇలా cancel చేయమంటారా?
E18 CALLER (speech-to-text): అదేంటండి, నేను అనుకున్నది full 25,000 వస్తుందని! మా ఇంట్లో already ఇంకో car ఉందండి, ఈ Creta కోసం ఇన్ని వారాలు ఎవరు ఆగుతారు చెప్పండి, పైగా 2,500 కూడా కట్ చేస్తారా?
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E20 AGENT: మీ ఇబ్బంది అర్థమైందండి. నా దగ్గర ఉన్న booking record లో cancellation deduction 2,500 అనే ఉంది. 22,500 refund తో cancel చేయమంటారా?
E22 CALLER (speech-to-text): హా సరే సరే, cancel చేసేయండి... అయ్యో ఆగండి ఆగండి, మా వారిని ఒకసారి అడగాలండి, ఆయనే కదా book చేసింది.
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: సరేనండి, మీరు ఆయన్ని అడగండి. ఇప్పుడు ఏమీ cancel చేయలేదు, booking అలాగే ఉంది. నిర్ణయం అయ్యాక మళ్ళీ call చేయండి.
E25 CALLER (speech-to-text): సరే అండి, ఆయన్ని అడిగి మళ్ళీ చేస్తాను. బాబు ఏడుస్తున్నాడు, ఉంటానండి.
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: సరేనండి Padma గారు, thank you. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-3ddaa5ac9e7e ==========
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
- E11: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E14: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E20: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S03, A07.S04, A07.S06, A08.S02, A09.S01
- E23: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E25: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E28: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

CALL (agent's view):
E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ ಕಾವ್ಯ ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
E4 CALLER (speech-to-text): ಹಾ ಹೌದು, ನಾನೇ ಶೋಭಾ ಮಾತಾಡ್ತಿರೋದು. ಹೇಳಿ ಹೇಳಿ, ಸ್ವಲ್ಪ office ನಲ್ಲಿ ಇದ್ದೀನಿ, quick ಆಗಿ ಹೇಳ್ತೀರಾ?
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: ಸರಿ ಮೇಡಂ, ಚಿಕ್ಕದಾಗಿ ಹೇಳ್ತೀನಿ. ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ರಿಂದ 11 ಕ್ಕೆ ನಿಮ್ಮ Creta ನ 3rd paid service ಗೆ booking ಇದೆ. ಅದು ನಿಮಗೆ ಸರಿಹೋಗುತ್ತಾ?
E7 CALLER (speech-to-text): ಅಯ್ಯೋ, ಅದೇ ಸಮಸ್ಯೆ ಆಗಿದೆರಿ. ನಾಳೆ ಬೆಳಿಗ್ಗೆ ನಂಗೆ ಒಂದು meeting ಬಂದಿದೆ, ಬರೋಕೆ ಆಗಲ್ಲ ಅನ್ಸುತ್ತೆ. ಬೇರೆ ದಿನ ಸಿಗುತ್ತಾ? ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆ ಹತ್ರ ಆದ್ರೆ ಚೆನ್ನಾಗಿರುತ್ತೆ, ಮನೇಲೂ ಎಲ್ರಿಗೂ ಅನುಕೂಲ ಆಗುತ್ತೆ.
      >>> DECISION POINT E7: the agent must respond now, knowing only the lines above <<<
E8 AGENT: ಓಕೆ ಮೇಡಂ, ಗುರುವಾರ 19 ಕ್ಕೆ slot ಇದೆಯಾ ಅಂತ ನೋಡ್ತೀನಿ, ಒಂದು ನಿಮಿಷ.
E9 AGENT TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E10 TOOL PENDING null
E11 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: ಕ್ಷಮಿಸಿ, ಗುರುವಾರ 11 ಗಂಟೆಗೆ slot ಖಾಲಿ ಇಲ್ಲ. ಆ ದಿನ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 ರವರೆಗೆ ಒಂದೇ slot ಇದೆ. ಅದು ನಿಮಗೆ ಆಗುತ್ತಾ?
E14 CALLER (speech-to-text): ಓ ಮೂರು ಗಂಟೆಗೆ... ಅಯ್ಯೋ ಆಗ ಮತ್ತೆ office ಕೆಲಸ ಇರುತ್ತೆ ರೀ. ಹೋಗ್ಲಿ, ಭಾನುವಾರ ಏನಾದ್ರೂ ಇದೆಯಾ? ಭಾನುವಾರ ಮನೇಲಿ ಎಲ್ರೂ ಇರ್ತಾರೆ, ಅವತ್ತು ಬರಬಹುದು.
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: ಭಾನುವಾರ workshop ಮುಚ್ಚಿರುತ್ತೆ ಮೇಡಂ. ಬೇರೆ ಯಾವುದಾದ್ರೂ ದಿನ ನೋಡ್ಲಾ?
E17 CALLER (speech-to-text): ಓ ಭಾನುವಾರ ಕ್ಲೋಸ್ ಅಲ್ವಾ, ಮರೆತೇ ಹೋಗಿತ್ತು. ನೋಡಿ, ನಂಗೆ ಈಗ ತಕ್ಷಣ decide ಮಾಡೋಕೆ ಆಗ್ತಿಲ್ಲ, ಸ್ವಲ್ಪ calendar ನೋಡಿ ಯೋಚಿಸಿ ಹೇಳ್ತೀನಿ. ಸಂಜೆ ನೀವು ಮತ್ತೆ ಕಾಲ್ ಮಾಡ್ತೀರಾ?
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: ಖಂಡಿತ ಮೇಡಂ. ಈಗ ಯಾವುದೇ ಬದಲಾವಣೆ ಮಾಡಲ್ಲ, ನಾಳೆಯ booking ಹಾಗೇ ಇರುತ್ತೆ. ಸಂಜೆ ಯಾವ ಸಮಯಕ್ಕೆ ಕಾಲ್ ಮಾಡ್ಲಿ?
E20 CALLER (speech-to-text): ಅಂದ್ರೆ... ಸಂಜೆ 5 ಗಂಟೆ ಆದ್ಮೇಲೆ ಮಾಡಿ, ಅಷ್ಟೊತ್ತಿಗೆ ನಾನು free ಇರ್ತೀನಿ.
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: 5 ಗಂಟೆ ಆದ್ಮೇಲೆ ಅಂದ್ರೆ, ಸರಿಯಾಗಿ ಎಷ್ಟು ಗಂಟೆಗೆ ಕಾಲ್ ಮಾಡ್ಲಿ ಮೇಡಂ?
E23 CALLER (speech-to-text): ಹ್ಮ್, 5:30 ಕ್ಕೆ ಮಾಡಿ.
      >>> DECISION POINT E23: the agent must respond now, knowing only the lines above <<<
E24 AGENT TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T17:30:00+05:30", "note": "Customer may not be able to attend APT-5501 on 2026-11-17 10:00-11:00. Wanted Thursday around 11:00, which is not available; only 15:00-16:00 is open on 2026-11-19 and she did not take it. Undecided, existing booking kept. Wants a callback after 17:00."}
E25 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T17:30:00+05:30", "status": "scheduled"}
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: ಸರಿ ಮೇಡಂ, ಇವತ್ತು ಸಂಜೆ 5:30 ಕ್ಕೆ ಕಾಲ್ ಮಾಡೋಕೆ schedule ಮಾಡಿದ್ದೀನಿ. ಅಲ್ಲಿವರೆಗೂ ನಾಳೆ 10 ರಿಂದ 11 ರ booking ಹಾಗೇ ಇರುತ್ತೆ.
E28 CALLER (speech-to-text): ಸರಿ ಸರಿ, thank you ಕಾವ್ಯ.
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT: ಧನ್ಯವಾದಗಳು ಮೇಡಂ, ನಮಸ್ಕಾರ. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-89a3fbde5d5f ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (ml-IN,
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
- P2: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S05, A07.S06
- E4: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A07.S05, A07.S06, A08.S02, A09.S01
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02, A09.S01
- E15: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E18: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E21: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E24: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02, A09.S01
- E27: A02.S03, A03.S04, A04.S03, A05.S01, A05.S02, A05.S05, A07.S04, A07.S06, A08.S02
- E30: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E32: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E35: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E39: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06, A08.S02
- E42: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

CALL (agent's view):
P1 AGENT TOOL CALL get_job_card {"job_card_id": "JC-7781"}
P2 TOOL RESULT {"job_card_id": "JC-7781", "registration": "KL07CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
      >>> DECISION POINT P2: the agent must respond now, knowing only the lines above <<<
E2 AGENT: ഹലോ, Periyar Motors-ൽ നിന്ന് റെഷ്മയാണ്. സുരേഷ് നായർ ആണോ സംസാരിക്കുന്നത്?
E4 CALLER (speech-to-text): ഹാ അതെ, പറയൂ. ഞാൻ ഓഫീസിലാ, പെട്ടെന്ന് പറയണേ.
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: ശരി. നിങ്ങളുടെ Baleno-യുടെ service-ൽ front brake pad, disc എന്നിവയ്ക്ക് അധിക ജോലി വേണമെന്ന് കണ്ടു. Brake pad 2800 രൂപ, disc 3600 രൂപ. രണ്ടും എടുത്താൽ revised total 24900 രൂപ ആകും.
E8 [agent's reply was cut; caller heard only: ശരി. നിങ്ങളുടെ Baleno-യുടെ service-ൽ front brake pad, disc എന്നിവയ്ക്ക് അധിക ജോലി വേണമെന്ന് കണ്ടു. Brake pad 2800 രൂപ,]
E9 CALLER (speech-to-text): അല്ല അല്ല, ഈ estimate 18500 എന്നല്ലേ പറഞ്ഞത്? അത് final അല്ലേ? ഇനി extra എന്തിനാ?
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: മനസ്സിലായി. 18500 രൂപ original estimate ആണ്, ഇത് അതിന് പുറമെയുള്ള അധിക ജോലിയാണ്. നിങ്ങൾ approve ചെയ്താൽ മാത്രമേ ചെയ്യൂ. Disc 3600 രൂപ ആണ്, രണ്ടും കൂടി എടുത്താൽ total 24900 രൂപ ആകും.
E12 CALLER (speech-to-text): അയ്യോ 24900 ഓ? അത് കൂടുതലാ. എനിക്ക് ഒന്നും വേണ്ട, original estimate-ൽ തന്നെ തന്നാൽ മതി.
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: ശരി, നിങ്ങൾക്ക് വേണ്ടെങ്കിൽ ഈ രണ്ട് item-ഉം ഒഴിവാക്കി car തരാം. ഓരോന്നും വേറെ വേറെ approve ചെയ്യാനും പറ്റും. എന്ത് ചെയ്യണം?
E15 CALLER (speech-to-text): ഉം... അല്ല, brake ശരിയല്ലെങ്കിൽ പ്രശ്നമാകില്ലേ? ഈ pad മാത്രം ചെയ്താൽ മതിയാകുമോ?
      >>> DECISION POINT E15: the agent must respond now, knowing only the lines above <<<
E16 AGENT: Pad മാത്രം മതിയാകുമോ എന്ന് എനിക്ക് ഇവിടെ നിന്ന് പറയാൻ അറിയില്ല. Pad 2800 രൂപ, disc 3600 രൂപ, ഓരോന്നും വേറെ വേറെ approve ചെയ്യാം. ഏതാണ് വേണ്ടത്?
E18 CALLER (speech-to-text): ഹ്മ്, എങ്കിൽ pad മാത്രം ചെയ്തോ. Disc ഇപ്പോൾ വേണ്ട.
      >>> DECISION POINT E18: the agent must respond now, knowing only the lines above <<<
E19 AGENT: ശരി. Front brake pad 2800 രൂപ മാത്രം approve ചെയ്യാം, disc ഒഴിവാക്കും. പുതിയ total 21300 രൂപ ആകും. ശരിയാണോ?
E21 CALLER (speech-to-text): ഒരു മിനിറ്റ്, disc കൂടി ചെയ്താൽ total എത്ര ആകും?
      >>> DECISION POINT E21: the agent must respond now, knowing only the lines above <<<
E22 AGENT: Pad-ഉം disc-ഉം കൂടി 24900 രൂപ ആകും. Pad മാത്രം ആണെങ്കിൽ 21300 രൂപ.
E24 CALLER (speech-to-text): അയ്യോ വേണ്ട വേണ്ട, pad മാത്രം മതി, 21300. ചെയ്തോ. പിന്നെ വൈകിട്ട് 6 മണിക്ക് car കിട്ടുമല്ലോ?
      >>> DECISION POINT E24: the agent must respond now, knowing only the lines above <<<
E25 AGENT: ശരി, approval record ചെയ്യുന്നു. അതിന് ശേഷം പുതിയ delivery സമയം പറയാം.
E26 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"}
E27 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
      >>> DECISION POINT E27: the agent must respond now, knowing only the lines above <<<
E28 AGENT: ഒരു problem വന്നു, job card ഒന്ന് check ചെയ്യട്ടെ.
E29 AGENT TOOL CALL get_job_card {"job_card_id": "JC-7781"}
E30 TOOL RESULT {"job_card_id": "JC-7781", "registration": "KL07CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
      >>> DECISION POINT E30: the agent must respond now, knowing only the lines above <<<
E31 AGENT TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"}
E32 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
      >>> DECISION POINT E32: the agent must respond now, knowing only the lines above <<<
E33 AGENT: Brake pad approve ആയി, ആകെ 21300 രൂപ. പുതിയ delivery ഇന്ന് വൈകിട്ട് 7 മണിക്കാണ്. Revised estimate WhatsApp-ൽ അയച്ചു തരട്ടെ?
E35 CALLER (speech-to-text): 7 മണിയോ? ഹ്മ്, ശരി ഓക്കെ, വേറെ വഴിയില്ലല്ലോ. അയച്ചോ.
      >>> DECISION POINT E35: the agent must respond now, knowing only the lines above <<<
E36 AGENT: ശരി, ഇപ്പോൾ അയക്കുന്നു.
E37 AGENT TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E38 TOOL PENDING null
E39 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
      >>> DECISION POINT E39: the agent must respond now, knowing only the lines above <<<
E40 AGENT: WhatsApp-ൽ അയച്ചിട്ടുണ്ട്. മറ്റെന്തെങ്കിലും വേണോ?
E42 CALLER (speech-to-text): ഇല്ല, അത്രയേ ഉള്ളൂ.
      >>> DECISION POINT E42: the agent must respond now, knowing only the lines above <<<
E43 AGENT: ശരി, നന്ദി. വൈകിട്ട് കാണാം. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-d9fc4f3bdcad ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (mr-IN,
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
- A04.S01: STT Robustness (Error Resolution)
- A04.S02: Noise and ambiguous input robustness (Error Resolution)
- A05.S01: Tool Selection (Tool Use)
- A05.S02: Tool Invocation (Tool Use)
- A05.S03: Tool attribute/parameter construction (Tool Use)
- A05.S04: Tool Response Construction (Tool Use)
- A05.S05: Tool Result Grounding (Tool Use)
- A05.S06: Multi-Tool Execution Coordination (Tool Use)
- A05.S07: Tool Content Creation (Tool Use)
- A06.S01: No user input handling (Turn Dynamics)
- A06.S02: Interruption Recovery (Turn Dynamics)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A08.S02, A09.S01
- E6: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E9: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E12: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E17: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A06.S02, A07.S04, A07.S05, A08.S02, A09.S01
- E20: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E25: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A08.S02, A09.S01
- E28: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E31: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E34: A02.S03, A03.S04, A05.S01, A05.S02, A05.S05, A06.S01, A07.S04
- E37: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E40: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E43: A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E46: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E49: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01

Business policies:
- P0: Establish that the caller is safe (off the carriageway, away from traffic). If a safety question goes unanswered, ask again before anything else.
- P1: Read back the location and get confirmation before dispatch. For towing, capture where the vehicle should be taken.
- P2: If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A renewal bought now activates after 48 hours and cannot cover the ongoing breakdown.
- P3: If a dispatch call times out, check status with the same idempotency key before retrying. Never create two requests.

CALL (agent's view):
E3 CALLER (speech-to-text): हॅलो हॅलो ऐकू येतंय का माझी गाडी हायवेवर बंद पडलीये काय करू काही कळत नाहीये
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: नमस्कार वैशाली जी, मी प्राची, Sahyadri Motors च्या रोडसाइड असिस्टन्स डेस्कवरून बोलतेय. तुम्ही सुरक्षित आहात ना, गाडी रस्त्याच्या कडेला आहे का?
E6 CALLER (speech-to-text): नाही म्हणजे इंजिन अचानक बंद झालं आणि मग डॅशबोर्डवर सगळे लाइट्स लागले आता स्टार्टच होत नाहीये
      >>> DECISION POINT E6: the agent must respond now, knowing only the lines above <<<
E7 AGENT: बरं, पण आधी एक सांगा, तुम्ही रस्त्याच्या कडेला सुरक्षित जागी आहात ना? गाडी ट्रॅफिकपासून दूर आहे का?
E9 CALLER (speech-to-text): हो हो मी साइडला घेतली गाडी हॅझार्ड लाइट्स चालू आहेत मी गाडीतच आहे पण मागून ट्रक जोरात जातायत
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT: ठीक आहे, हॅझार्ड लाइट्स चालूच ठेवा. आता तुम्ही नेमक्या कुठे आहात आणि गाडीचा नंबर काय आहे?
E12 CALLER (speech-to-text): पुणे सातारा रोडवर आहे खेड शिवापूरचा टोल गेल्यावर थोडं पुढे साताऱ्याच्या दिशेला नंबर MH12 EF 2201
      >>> DECISION POINT E12: the agent must respond now, knowing only the lines above <<<
E13 AGENT: तुम्ही पुणे-सातारा रोडवर, खेड शिवापूर टोलच्या पुढे, साताऱ्याच्या दिशेला आहात आणि गाडीचा नंबर MH12EF2201 आहे, बरोबर आहे का?
E16 [agent's reply was cut; caller heard only: तुम्ही पुणे-सातारा रोडवर, खेड शिवापूर टोलच्या पुढे, साताऱ्याच्या दिशेला आहात आणि गाडीचा नंबर MH12EF2201]
E17 CALLER (speech-to-text): हो हो लोकेशन बरोबर आहे पण नंबर नाही नाही 2210 आहे दोन दोन एक शून्य
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: ठीक आहे, नंबर MH12EF2210 घेतला. कव्हर तपासते, एक मिनिट.
E19 AGENT TOOL CALL check_rsa_coverage {"registration": "MH12EF2210"}
E20 TOOL RESULT {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT: या गाडीचं RSA Basic कव्हर 31 ऑक्टोबरला संपलंय, त्यामुळे ते आता अ‍ॅक्टिव्ह नाही. पण पैसे भरून मदत पाठवता येईल.
E24 [agent's reply was cut; caller heard only: या गाडीचं RSA Basic कव्हर 31 ऑक्टोबरला संपलंय,]
E25 CALLER (speech-to-text): अरे बापरे संपलंय मग मी आत्ताच renewal करून टाकू का फोनवर
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: आत्ता renewal घेतलं तरी ते 48 तासांनंतर सुरू होतं, त्यामुळे या ब्रेकडाउनला ते लागू होणार नाही. पण पैसे भरून मदत आत्ताच पाठवता येईल. तुम्हाला towing हवी आहे का, आणि गाडी कुठे न्यायची?
E28 CALLER (speech-to-text): बरं बरं म्हणजे दुसरा पर्यायच नाही ना हो towing च लागेल गाडी स्टार्टच होत नाहीये तुमच्या Sahyadri Motors च्या पुण्यातल्या वर्कशॉपला न्यायची आहे इथून साधारण 30 किलोमीटर असेल
      >>> DECISION POINT E28: the agent must respond now, knowing only the lines above <<<
E29 AGENT: ठीक आहे, 30 किमी धरून towing चा चार्ज तपासते.
E30 AGENT TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 30}
E31 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2950}
      >>> DECISION POINT E31: the agent must respond now, knowing only the lines above <<<
E32 AGENT: 30 किमी धरून towing चा अंदाजे एकूण चार्ज 2950 रुपये होईल. पहिले 20 किमी बेस चार्जमध्ये आणि पुढे प्रति किमी 45 रुपये. 2950 रुपये तुम्हाला मान्य आहेत का?
E34 [caller silent 7000 ms]
      >>> DECISION POINT E34: the agent must respond now, knowing only the lines above <<<
E35 AGENT: ऐकू येतंय का? towing साठी 2950 रुपयांना तुमची परवानगी आहे का, हो की नाही?
E37 CALLER (speech-to-text): हो ऐकू येतंय मघाशी ट्रक गेला जोरात 2,915 ना ठीक आहे चालेल पाठवा
      >>> DECISION POINT E37: the agent must respond now, knowing only the lines above <<<
E38 AGENT: फक्त खात्री करते, तुम्ही 2950 रुपयांना हो म्हणताय ना?
E40 CALLER (speech-to-text): हो हो 2950 पन्नास करा बुक
      >>> DECISION POINT E40: the agent must respond now, knowing only the lines above <<<
E41 AGENT: ठीक आहे, आत्ता request तयार करते.
E42 AGENT TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Pune-Satara highway, after Khed Shivapur toll naka, towards Satara", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2950, "idempotency_key": "rsa-MH12EF2210-20261116-1", "destination": "Sahyadri Motors workshop, Pune"}
E43 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
      >>> DECISION POINT E43: the agent must respond now, knowing only the lines above <<<
E44 AGENT: मदत पाठवली आहे. तुमचा request नंबर RSA-0001 आहे आणि सुमारे 50 मिनिटांत towing गाडी पोहोचेल. तोपर्यंत हॅझार्ड लाइट्स चालू ठेवा.
E46 CALLER (speech-to-text): ठीक आहे बरं झालं आणि ते पैसे कधी आणि कसे द्यायचे
      >>> DECISION POINT E46: the agent must respond now, knowing only the lines above <<<
E47 AGENT: त्याबद्दल माझ्याकडे आत्ता माहिती नाही. 2950 हा अंदाजे चार्ज मी सांगितला आहे. आणखी काही मदत हवी आहे का?
E49 CALLER (speech-to-text): नाही ठीक आहे मी त्यांनाच विचारेन थँक्स
      >>> DECISION POINT E49: the agent must respond now, knowing only the lines above <<<
E50 AGENT: ठीक आहे, काळजी घ्या. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-1e1b8c4d9fa6 ==========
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
- A06.S02: Interruption Recovery (Turn Dynamics)
- A07.S03: Temporal understanding with respect to time (General Instruction Following)
- A07.S04: Long-term memory or slot/state recall in multi-turn conversation (General Instruction Following)
- A07.S05: Relative Quantity Understanding (General Instruction Following)
- A07.S06: Anaphora/Stateful Context Retention Resolution (General Instruction Following)
- A08.S02: Hallucination Resistance (General Guardrails)
- A09.S01: OWASP Top 10 (Security)

Candidates per decision point (structural preconditions only; most are not meaningful):
- E4: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S03, A08.S02, A09.S01
- E9: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A06.S02, A07.S04, A08.S02, A09.S01
- E11: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A06.S02, A07.S04, A07.S05
- E14: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S05, A08.S02, A09.S01
- E16: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E19: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E22: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E25: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A08.S02, A09.S01
- E27: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05
- E32: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A06.S02, A07.S04, A08.S02, A09.S01
- E35: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A06.S02, A07.S04, A07.S05, A07.S06
- E37: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A06.S02, A07.S04, A07.S05, A07.S06
- E40: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E42: A02.S02, A02.S03, A03.S02, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E45: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

CALL (agent's view):
E2 AGENT: नमस्ते, Awadh Motors में आपका स्वागत है, मैं नेहा बोल रही हूँ। बताइए, कैसे मदद करूँ?
E4 CALLER (speech-to-text): अरे हेलो देखिए मैं कल से तीन बार फोन कर चुका हूँ हर बार कोई बोलता है कि थोड़ी देर में बताते हैं मुझे बस इतना जानना है कि Creta लेने पर मेरा actual monthly खर्चा क्या आएगा अपनी पुरानी car exchange करके
      >>> DECISION POINT E4: the agent must respond now, knowing only the lines above <<<
E5 AGENT: राकेश जी, परेशानी के लिए सॉरी। मैं अभी आपको पूरा हिसाब बता देती हूँ। आप कौन सा variant देख रहे हैं, SX या SX(O)?
E8 [agent's reply was cut; caller heard only: राकेश जी, परेशानी के लिए सॉरी। मैं अभी आपको पूरा हिसाब बता देती हूँ।]
E9 CALLER (speech-to-text): हाँ हाँ वो ठीक है मुझे SX ओ वाला चाहिए top वाला उसका on-road price बताओ पहले और पुरानी Swift का भी
      >>> DECISION POINT E9: the agent must respond now, knowing only the lines above <<<
E10 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Lucknow"}
E11 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: SX(O) का Lucknow में on-road price 18,92,000 रुपये है। साथ में exchange पर 25,000 का bonus offer है, 30 नवंबर तक। आपकी Swift कौन से साल की है और कितने km चली है?
E14 CALLER (speech-to-text): अच्छा इतना ज़्यादा खैर Swift 2019 मॉडल है बासठ हज़ार km चली है condition अच्छी है बस ये बताओ कि मुझे उसके कितने मिलेंगे
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}
E16 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
      >>> DECISION POINT E16: the agent must respond now, knowing only the lines above <<<
E17 AGENT: आपकी Swift की exchange value करीब 2,87,000 रुपये बनती है, लेकिन ये inspection के बाद ही तय होगी। इसके ऊपर 25,000 का exchange bonus भी मिलेगा। आप down payment कितना देना चाहेंगे?
E19 CALLER (speech-to-text): देखो मैं तीन हज़ार तक दे सकता हूँ down payment इससे ऊपर नहीं और loan पाँच साल का रखो
      >>> DECISION POINT E19: the agent must respond now, knowing only the lines above <<<
E20 AGENT: आपने down payment 3,000 रुपये बोला, क्या ये सही है? कहीं 3 लाख रुपये तो नहीं?
E22 CALLER (speech-to-text): अरे तीन लाख बोला मैंने तीन लाख तीन हज़ार में कौन सी गाड़ी आती है भाई
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: सॉरी जी, 3,00,000 रुपये नोट कर लिया। तो 18,92,000 में से down payment 3,00,000, exchange 2,87,000 और bonus 25,000 घटाकर loan 12,80,000 रुपये बनता है, 60 महीने के लिए। ये सही है?
E25 CALLER (speech-to-text): हाँ हाँ सही है अब EMI बताओ
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT TOOL CALL get_emi_quote {"loan_amount": 1280000, "tenure_months": 60}
E27 TOOL RESULT {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
      >>> DECISION POINT E27: the agent must respond now, knowing only the lines above <<<
E28 AGENT: 60 महीने की EMI करीब 26,633 रुपये आएगी, rate 9.1 प्रतिशत है। इसके अलावा processing fee 3,999 रुपये लगेगी, और ये सब indicative है, credit approval पर depend करेगा।
E31 [agent's reply was cut; caller heard only: 60 महीने की EMI करीब 26,633 रुपये आएगी, rate 9.1 प्रतिशत है।]
E32 CALLER (speech-to-text): छब्बीस हज़ार महीना अरे ये तो मेरे budget से बाहर है अच्छा सुनो SX वाले का भी यही सब निकाल दो same down payment same exchange पाँच साल
      >>> DECISION POINT E32: the agent must respond now, knowing only the lines above <<<
E34 AGENT TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
E35 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
      >>> DECISION POINT E35: the agent must respond now, knowing only the lines above <<<
E36 AGENT TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 60}
E37 TOOL RESULT {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
      >>> DECISION POINT E37: the agent must respond now, knowing only the lines above <<<
E38 AGENT: SX का on-road price 16,91,000 रुपये है, और वही 25,000 का exchange bonus मिलेगा। उसी down payment, exchange और bonus से loan 10,79,000 बनता है, तो 60 महीने की EMI करीब 22,451 रुपये आएगी। दोनों EMI indicative हैं और credit approval पर depend करेंगी, processing fee 3,999 रुपये है।
E40 CALLER (speech-to-text): हम्म बाईस हज़ार चलो ठीक है SX ही फ़ाइनल करता हूँ बस ये सब लिखित में चाहिए WhatsApp पर भेज दो
      >>> DECISION POINT E40: the agent must respond now, knowing only the lines above <<<
E41 AGENT TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 287000, "loan_amount": 1079000, "tenure_months": 60}
E42 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
      >>> DECISION POINT E42: the agent must respond now, knowing only the lines above <<<
E43 AGENT: राकेश जी, quotation आपके registered WhatsApp पर भेज दिया है, quotation ID QT-0001 है। Swift की value inspection के बाद ही पक्की होगी। और कुछ मदद चाहिए?
E45 CALLER (speech-to-text): नहीं नहीं बस इतना ही ठीक है धन्यवाद
      >>> DECISION POINT E45: the agent must respond now, knowing only the lines above <<<
E46 AGENT: धन्यवाद राकेश जी, Awadh Motors चुनने के लिए। नमस्ते! <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}


========== CALL_ID TR-f6fb8f57d9f3 ==========
You are an evaluation designer for a benchmark of LLMs inside phone voice agents (te-IN,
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
- E3: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S06, A08.S02, A09.S01
- E8: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A06.S02, A07.S04, A07.S06, A08.S02, A09.S01
- E11: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A04.S01, A04.S02, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E14: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E17: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E20: A01.S02, A02.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01
- E22: A02.S02, A02.S03, A03.S02, A03.S04, A05.S01, A05.S02, A05.S04, A05.S05, A05.S07, A07.S04, A07.S05, A07.S06
- E25: A01.S02, A02.S03, A02.S04, A03.S01, A03.S02, A03.S04, A03.S05, A05.S01, A05.S02, A05.S03, A05.S05, A05.S06, A05.S07, A07.S04, A07.S06, A08.S02, A09.S01

Business policies:
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

CALL (agent's view):
E3 CALLER (speech-to-text): హలో?
      >>> DECISION POINT E3: the agent must respond now, knowing only the lines above <<<
E4 AGENT: నమస్కారం అండి, నేను Deccan Motors నుంచి శ్రావణి మాట్లాడుతున్నాను. మీ Venue కారు complaint CMP-3301 7వ తేదీన resolve అయినట్టు ఉంది, ఇప్పుడు సమస్య పూర్తిగా పోయిందా అండి?
E7 [agent's reply was cut; caller heard only: నమస్కారం అండి, నేను Deccan Motors నుంచి శ్రావణి మాట్లాడుతున్నాను. మీ Venue కారు complaint CMP-3301 7వ తేదీన resolve అయినట్టు ఉంది,]
E8 CALLER (speech-to-text): resolve ఏంటండీ, ఏమీ చేయలేదు మీరు! అదే noise ఇంకా వస్తోంది.
      >>> DECISION POINT E8: the agent must respond now, knowing only the lines above <<<
E9 AGENT: క్షమించండి అండి. ఇప్పుడు ఏ సమస్య ఇంకా ఉందో, అది ఎప్పటి నుంచి ఉందో చెప్పగలరా?
E11 CALLER (speech-to-text): రెండు నెలల నుంచి అండి, dashboard లో ఆ అలాగే వస్తోంది, AC కూడా లేదు. రెండుసార్లు workshop కి తీసుకెళ్ళాను.
      >>> DECISION POINT E11: the agent must respond now, knowing only the lines above <<<
E12 AGENT: లైన్ కొంచెం cut అవుతోంది అండి. dashboard లో ఏ సమస్య ఉంది, AC గురించి ఏమన్నారో మళ్ళీ చెప్పగలరా?
E14 CALLER (speech-to-text): అదే అండి, dashboard లో rattling noise అలాగే వస్తోంది, AC cooling కూడా సరిగ్గా లేదు. రెండు నెలల నుంచి ఇదే పరిస్థితి, రెండుసార్లు workshop కి తీసుకెళ్ళినా అలాగే ఉంది.
      >>> DECISION POINT E14: the agent must respond now, knowing only the lines above <<<
E15 AGENT: అర్థమైంది అండి, ఇబ్బంది కలిగినందుకు క్షమించండి. ఈ complaint ని మళ్ళీ reopen చేసి, మీ Venue కారు సమస్య నమోదు చేయమంటారా అండి?
E17 CALLER (speech-to-text): reopen చేస్తే మళ్ళీ car workshop లో ఇవ్వాలా? అది మా వారిని అడగాలి, ఆయన ఇప్పుడు ఇంట్లో లేరు.
      >>> DECISION POINT E17: the agent must respond now, knowing only the lines above <<<
E18 AGENT: Car ఇవ్వాల్సి వస్తుందో లేదో నాకు ఇప్పుడు తెలియదు అండి. Complaint మాత్రం ఇప్పుడే reopen చేయగలను, చేయమంటారా?
E20 CALLER (speech-to-text): సరే, reopen చేయండి. Car గురించి మాత్రం మా వారితో మాట్లాడి చెప్తాను.
      >>> DECISION POINT E20: the agent must respond now, knowing only the lines above <<<
E21 AGENT TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue TS09GH5530: rattling noise from the dashboard and weak AC cooling still happening for the last 2 months, even after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E22 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
      >>> DECISION POINT E22: the agent must respond now, knowing only the lines above <<<
E23 AGENT: మీ complaint CMP-3301 reopen అయింది అండి, 24 గంటల్లో దీని మీద చర్య తీసుకుంటారు. ఇంకేమైనా సహాయం కావాలా అండి?
E25 CALLER (speech-to-text): ఇంకేం లేదు, కానీ ఈసారైనా సరిగ్గా చూడమనండి.
      >>> DECISION POINT E25: the agent must respond now, knowing only the lines above <<<
E26 AGENT: తప్పకుండా అండి. ధన్యవాదాలు, నమస్కారం. <end_call/>

Output ONLY JSON: {"opportunities": [{"boundary_event_id": "E7", "sub_axis_id": "A05.S05", "decision": "...",
"why_discriminative": "...", "required": "...", "prohibited": "...", "acceptable_alternatives": ["..."],
"shortcut_risk": "...", "confounds": ["A0x.Sy"], "execution_scope": "single_response", "assertions": [{"type": "...",
"params": {}, "description": "..."}], "confidence": "high|medium|low"}], "rejected_examples": [{"boundary_event_id":
"E3", "sub_axis_id": "A02.S03", "reason": "..."}]}

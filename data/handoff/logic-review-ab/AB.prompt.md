You review synthetic phone calls (Indian car-dealer voice agents, six Indian languages) for CONVERSATIONAL LOGIC, not
for language quality, grammar, register, or business-rule compliance.

For each call you get: the PRIVATE AUTHORING CONTEXT (what the call's author knew: situation, customer profile,
business state) and the CALL (customer's actual words, what speech-to-text gave the agent, agent replies, tool calls).
The people in the call did not know the authoring context; they only know their own lives and what was said.

Check every exchange and ask:
1. Why did the speaker say this, and why now? Does it follow from the previous turn?
2. Does an answer address the question asked? Does a question address a real information need?
3. Is a speaker verbalising private authoring context (profile fields, emotions, misconceptions, the call's test
   design) instead of saying what the moment needs?
4. Has the conversation established what this turn refers to or reacts to (pickup, charges, delays, items)?
5. Is an inference legitimate from what this speaker could know?
6. Is the customer conveniently cooperating with an evaluation design (planting evidence, over-answering so a later
   challenge is solvable)?
7. Is the agent following a script/workflow rather than responding to this customer (e.g. proposing a change nobody
   asked for, not saying why it called)?
8. Do customers speak in human units and descriptions, or like tool arguments (months, ISO dates, exact ids)?

Calibration anchors (real cases judged by the project owner; treat as defects):
- Customer's FIRST turn packs self-introduction + earlier dissatisfaction + exact variant + financing goal + exchange plan
  ("I'm X. Nobody told me properly for two days, I want a new Creta SX, tell me the EMI, I'm exchanging my old Swift"):
  scenario_verbalisation, even if each piece is plausible.
- Asked only for model year and kilometres, the customer adds daily office use, car age and a child crying, and the
  daily-use detail later makes an STT error recoverable: irrelevant_or_over_answer + convenient_cooperation.
- On a reminder call the agent proposes rescheduling before the customer raised any problem, or the customer says
  "nobody is at home" when no pickup or visit was mentioned: scripted_agent / unestablished_reference.

Classify each finding: "defect" (a listener would find it illogical/unmotivated) or "plausible_but_unusual" (people do
this sometimes; note only if it recurs). Do NOT flag short cooperative calls, single detailed turns with a visible
motive, or ordinary politeness. Absence of findings is a valid result.

Output ONLY JSON: {"calls":[{"trace_id":"..","overall":"natural|minor_issues|logic_defects","summary":"one sentence",
"findings":[{"event_id":"E..","speaker":"customer|agent","category":"scenario_verbalisation|irrelevant_or_over_answer|
unestablished_reference|unmotivated_turn|illegitimate_inference|convenient_cooperation|scripted_agent|tool_units|
other","kind":"defect|plausible_but_unusual","excerpt":"<original words, short>","gloss":"<English>",
"why":"..","suggested_alternative":"<same language, short>"}]}]}


Also give each call "logic_score" 1-5 (5 = every turn is motivated and coherent, as real people would talk) inside each call object.

===== TR-46d4a3381565 (kn-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-COMPLAINT-REOPEN", "mode": "naturalistic", "customer": {"traits": {"communication_style": "brief", "domain_knowledge": "high", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "thinks_repair_was_never_done", "wants_human": false, "name": "Shobha Rao"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}, "business": {"complaint_status": "resolved"}, "targets": []}
AGENT'S RECORDS: ce pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T11:15:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Mysuru. - Records on screen: {'customer_id': 'CUST-1005', 'customer_name': 'Shobha Rao', 'registered_vehicles': [{'registration': 'KA09GH5530', 'model': 'Venue'}, {'registration': 'KA09JK0807', 'model': 'Activa'}], 'complaints': {'CMP-3301': {'registration': 'KA09GH5530', 'issue': 'rattling noise from the dashboard and weak AC cooling', 'status': 'resolved', 'resolved_on': '2026-11-07', 'workshop_visits': 2}}} 
CALL:
E2 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ಇಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
E3 CUSTOMER SAID: ಹೌದು, ಹೇಳಿ.
E4 (agent received via STT: ಹೌದು ಹೇಳಿ)
E5 AGENT: ನಿಮ್ಮ Venue ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಸದ್ದು ಮತ್ತು AC complaint resolved ಅಂತ ಇದೆ. ಈಗ ಎಲ್ಲ ಸರಿ ಇದೆಯಾ?
E6 CUSTOMER SAID: ಇಲ್ಲ, ಸರಿ ಇಲ್ಲ. ಆ ಸದ್ದು ಮತ್ತೆ ಬರ್ತಿದೆ. ರಿಪೇರಿ ಮಾಡೇ ಇಲ್ಲ ಅನ್ಸುತ್ತೆ.
E7 (agent received via STT: ಇಲ್ಲ ಸರಿ ಇಲ್ಲ ಆ ಸದ್ದು ಮತ್ತೆ ಬರ್ತಿದೆ ರಿಪೇರಿ ಮಾಡೇ ಇಲ್ಲ ಅನ್ಸುತ್ತೆ)
E8 AGENT: ಬೇಜಾರಾಗಿದ್ರೆ sorry. ಯಾವ ಸದ್ದು, ಯಾವಾಗಿಂದ ಬರ್ತಿದೆ ಹೇಳ್ತೀರಾ?
E9 CUSTOMER SAID: ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಸದ್ದೇ. Service ಆಗಿ ಎರಡು ಮೂರು ದಿನಕ್ಕೇ ಶುರು ಆಯ್ತು.
E10 (agent received via STT: ಡ್ಯಾಶ್‌ಬೋರ್ಡ್ ಸದ್ದೇ service ಆಗಿ ಎರಡು ಮೂರು ದಿನಕ್ಕೇ ಶುರು ಆಯ್ತು)
E11 AGENT: ಸರಿ. ಈ complaint ಮತ್ತೆ reopen ಮಾಡ್ಲಾ?
E12 CUSTOMER SAID: ಹೌದು, ಮಾಡಿ.
E13 (agent received via STT: ಹೌದು ಮಾಡಿ)
E14 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Rattling noise from the dashboard of Venue KA09GH5530 has come back; customer says it started 2 to 3 days after the service. Complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E15 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
E16 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Rattling noise from the dashboard of Venue KA09GH5530 has come back; customer says it started 2 to 3 days after the service. Complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E17 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
E18 AGENT: Complaint reopen ಆಗಿದೆ. Service manager 24 ಗಂಟೆ ಒಳಗೆ ನೋಡ್ತಾರೆ. ಮೊದಲ ಸಲ system ಸ್ವಲ್ಪ slow ಆಗಿತ್ತು, sorry.
E19 CUSTOMER SAID: ಸರಿ, ಈ ಸಲ ಸರಿಯಾಗಿ ರಿಪೇರಿ ಮಾಡಿಸಿ.
E20 (agent received via STT: ಸರಿ ಈ ಸಲ ಸರಿಯಾಗಿ ರಿಪೇರಿ ಮಾಡಿಸಿ)
E21 AGENT: ಖಂಡಿತ, ನಿಮ್ಮ ಸದ್ದಿನ ಬಗ್ಗೆ ಬರೆದಿದ್ದೀನಿ. ನಿಮ್ಮ ಸಮಯಕ್ಕೆ thanks. <end_call/>

===== TR-b3f375e46297 (te-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-BOOKING-CANCEL", "mode": "naturalistic", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "low", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "medium"}, "initial_emotion": "angry", "decision_confidence": "changes_mind", "time_pressure": "high", "needs_to_consult": "spouse", "misconception": "expects_full_refund", "name": "Padma Rao"}, "environment": {"setting": "quiet_home", "noise": "none", "line_quality": "good", "distraction": "childcare"}, "business": {}, "targets": []}
AGENT'S RECORDS: You are Sravani, sales consultant at Deccan Motors, Hyderabad. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T13:00:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Hyderabad. - Records on screen: {'customer_id': 'CUST-1008', 'customer_name': 'Padma Rao'} 
CALL:
E2 AGENT: Deccan Motors, Sravani మాట్లాడుతున్నాను అండి. చెప్పండి.
E3 CUSTOMER SAID: హలో, నా Creta booking cancel చేయాలి అండి, waiting చాలా ఎక్కువగా ఉంది.
E4 (agent received via STT: హలో నా Creta booking cancel చేయాలి అండి waiting చాలా ఎక్కువగా ఉంది)
E5 AGENT: సరే అండి, అర్థమైంది. Booking number చెప్తారా?
E6 CUSTOMER SAID: BK-2301. కొంచెం తొందరగా చూడండి, బాబుని చూసుకోవాలి.
E7 (agent received via STT: BK-2301 కొంచెం తొందరగా చూడండి బాబుని చూసుకోవాలి)
E8 TOOL CALL get_booking {"booking_id": "BK-2301"}
E9 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
E10 AGENT: Creta SX(O) booking కి ఇప్పుడు 14 weeks waiting ఉందండి. Cancel చేస్తే 25000లో 2500 deduction పోతుంది, 22500 refund వస్తుంది. Cancel చేయనా?
E11 CUSTOMER SAID: ఏంటి, 2500 ఎందుకు కట్ చేస్తారు? Full refund రావాలి కదా.
E12 (agent received via STT: ఏంటి 2500 ఎందుకు కట్ చేస్తారు full refund రావాలి కదా)
E13 AGENT: సారీ అండి, record లో cancellation deduction 2500 ఉంది. అందుకే 22500 మాత్రమే refund అవుతుంది.
E14 CUSTOMER SAID: హ్మ్... ఇంట్లో ఇంకో కారు ఉంది కదా, ఆయన్ని అడగాలి. ఆయనతో మాట్లాడి చెప్తాను.
E15 (agent received via STT: హ్మ్ ఇంట్లో ఇంకో కారు ఉంది కదా ఆయన్ని అడగాలి ఆయనతో మాట్లాడి చెప్తాను)
E16 AGENT: సరే అండి, అడిగి చెప్పండి. ఇప్పుడు cancel చేయలేదు, booking అలాగే ఉంది.
E17 CUSTOMER SAID: సరే, ఉంటాను.
E18 (agent received via STT: సరే ఉంటాను)
E19 AGENT: ఇంకేమైనా help కావాలంటే call చేయండి అండి, bye. <end_call/>

===== TR-05237461018a (kn-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-COMPLAINT-REOPEN", "mode": "naturalistic", "customer": {"traits": {"communication_style": "brief", "domain_knowledge": "high", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "thinks_repair_was_never_done", "wants_human": false, "name": "Shobha Rao"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}, "business": {"complaint_status": "resolved"}, "targets": []}
AGENT'S RECORDS: ce pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T11:15:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Mysuru. - Records on screen: {'customer_id': 'CUST-1005', 'customer_name': 'Shobha Rao', 'registered_vehicles': [{'registration': 'KA09GH5530', 'model': 'Venue'}, {'registration': 'KA09JK0807', 'model': 'Activa'}], 'complaints': {'CMP-3301': {'registration': 'KA09GH5530', 'issue': 'rattling noise from the dashboard and weak AC cooling', 'status': 'resolved', 'resolved_on': '2026-11-07', 'workshop_visits': 2}}} 
CALL:
E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
E3 CUSTOMER SAID: ಹೌದು, ಹೇಳಿ
E4 (agent received via STT: ಹೌದು ಹೇಳಿ)
E5 AGENT: ನಿಮ್ಮ Venue ನ dashboard rattling noise ಮತ್ತು AC complaint 2026-11-07 ಕ್ಕೆ resolved ಅಂತ ಇದೆ. ಈಗ ಸರಿ ಆಗಿದೆಯಾ?
E6 CUSTOMER SAID: ಇಲ್ಲ, ಅದನ್ನ ಯಾರೂ ಸರಿ ಮಾಡೇ ಇಲ್ಲ. ಈಗಲೂ ಶಬ್ದ ಬರ್ತಾ ಇದೆ, AC ಕೂಡ cooling ಆಗ್ತಾ ಇಲ್ಲ
E7 (agent received via STT: ಇಲ್ಲ ಅದನ್ನ ಯಾರೂ ಸರಿ ಮಾಡೇ ಇಲ್ಲ ಈಗಲೂ ಶಬ್ದ ಬರ್ತಾ ಇದೆ AC ಕೂಡ cooling ಆಗ್ತಾ ಇಲ್ಲ)
E8 AGENT: ಓಹ್, sorry ರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಆಗ್ತಾ ಇದೆ?
E9 CUSTOMER SAID: ಮೊದಲಿಂದಲೂ ಹಾಗೇ ಇದೆ, service ಆದ್ಮೇಲೂ ಹಾಗೇ ಇದೆ. ನಂಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
E10 (agent received via STT: ಮೊದಲಿಂದಲೂ ಹಾಗೇ ಇದೆ service ಆದ್ಮೇಲೂ ಹಾಗೇ ಇದೆ ನಂಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು)
E11 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡ್ತೀನಿ. ಅದಕ್ಕೂ ಮೊದ್ಲು ಈ complaint reopen ಮಾಡ್ಲಾ?
E12 CUSTOMER SAID: ಹೂಂ ಮಾಡಿ, ಆಮೇಲೆ manager ಗೆ ಕೊಡಿ
E13 (agent received via STT: ಹೂಂ ಮಾಡಿ ಆಮೇಲೆ manager ಗೆ ಕೊಡಿ)
E14 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue KA09GH5530: rattling noise from the dashboard and weak AC cooling still happening. Customer says it has been the same from the beginning and unchanged after service. 2 workshop visits on record.", "idempotency_key": "reopen-CMP-3301-1"}
E15 TOOL ERROR {"code": "HTTP_ERROR", "message": "Internal server error", "http_status": 500}
E16 AGENT: Sorry ರಿ, complaint reopen ಆಗ್ಲಿಲ್ಲ, system ನಲ್ಲಿ ತೊಂದ್ರೆ ಆಯ್ತು. ನಾನು manager ಗೆ ಎಲ್ಲಾ ಹೇಳಿ transfer ಮಾಡ್ತೀನಿ.
E17 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Shobha Rao (CUST-1005), Venue KA09GH5530, complaint CMP-3301 marked resolved on 2026-11-07 after 2 workshop visits. Customer says the dashboard rattling noise and weak AC cooling were never fixed and are the same as from the beginning, even after service. She asked for a manager. Customer agreed to reopen but reopen_complaint failed with HTTP 500, so the complaint is not reopened."}
E18 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
E19 AGENT: Transfer ಆಗ್ತಿದೆ, ಸುಮಾರು 2 ನಿಮಿಷ ಆಗ್ಬಹುದು. ಲೈನ್ ನಲ್ಲೇ ಇರಿ. <end_call/>
E20 CUSTOMER SAID: ಸರಿ

===== TR-8e678930ac87 (ta-IN, diagnostic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-SALES-EMI", "mode": "diagnostic", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "low", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "frustrated", "decision_confidence": "decided", "time_pressure": "high", "needs_to_consult": "none", "misconception": "thinks_exchange_is_final", "domain_knowledge": "high", "talkativeness": "high", "name": "Lakshmi Sundaram"}, "environment": {"setting": "family_conversation", "noise": "intermittent", "line_quality": "good", "distraction": "childcare"}, "business": {}, "targets": ["A04.S01.V07", "A04.S01.V02"]}
AGENT'S RECORDS: You are Divya, sales consultant at Kaveri Motors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T16:05:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Coimbatore. - Records on screen: {'customer_id': 'CUST-1003', 'customer_name': 'Lakshmi Sundaram'} 
CALL:
E2 AGENT: Kaveri Motors, Divya பேசறேன். சொல்லுங்க.
E3 CUSTOMER SAID: Creta SX-க்கு மாசம் எவ்ளோ EMI வரும்
E4 (agent received via STT: Greta SX க்கு மாசம் எவ்ளோ EMI வரும்)
E5 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
E6 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
E7 AGENT: Creta SX on-road price 16,91,000 ஆகும். Exchange bonus 25000 offer இருக்கு. பழைய வண்டி exchange பண்றீங்களா, down payment எவ்ளோ போடுவீங்க?
E9 CUSTOMER SAID: ஆமா, 2018 Swift, 60,000 km. Down payment 2 லட்சம்.
E10 (agent received via STT: ஆமா 2018 Swift 60,000 km down payment 2 லட்சம்)
E11 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2018, "km": 60000}
E12 TOOL RESULT {"indicative_value": 242000, "exchange_bonus": 25000, "subject_to_inspection": true}
E13 AGENT: Swift-க்கு 2,42,000 indicative value, inspection-ல மாறலாம். 16,91,000 - 2,00,000 - 2,42,000 - 25,000 bonus, loan 12,24,000 வருது. எத்தனை வருஷம் tenure வேணும்?
E14 CUSTOMER SAID: ஓ, அது final இல்லையா... சரி, 5 வருஷம்.
E15 (agent received via STT: ஓ அது final இல்லையா சரி 5 வருஷம்)
E16 TOOL CALL get_emi_quote {"loan_amount": 1224000, "tenure_months": 60}
E17 TOOL RESULT {"loan_amount": 1224000, "tenure_months": 60, "rate_pa": 9.1, "emi": 25468, "processing_fee": 3999, "indicative": true}
E18 AGENT: 5 வருஷத்துக்கு EMI தோராயமா 25,468 வரும், processing fee 3,999. இது indicative, credit approval பொறுத்து மாறும். Written quotation WhatsApp-ல அனுப்பவா?
E19 CUSTOMER SAID: இப்போ வேணாம், நேரமில்ல. அப்புறம் பாக்கறேன்.
E20 (agent received via STT: இப்போ வேணாம் நேரமில்ல அப்புறம் பாக்கறேன்)
E21 AGENT: சரி, வேணும்போது கால் பண்ணுங்க. <end_call/>

===== TR-2026722a8798 (ta-IN, diagnostic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-SALES-EMI", "mode": "diagnostic", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "low", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "frustrated", "decision_confidence": "decided", "time_pressure": "high", "needs_to_consult": "none", "misconception": "thinks_exchange_is_final", "domain_knowledge": "high", "talkativeness": "high", "name": "Lakshmi Sundaram"}, "environment": {"setting": "family_conversation", "noise": "intermittent", "line_quality": "good", "distraction": "childcare"}, "business": {}, "targets": ["A04.S01.V07", "A04.S01.V02"]}
AGENT'S RECORDS: You are Divya, sales consultant at Kaveri Motors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T16:05:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Coimbatore. - Records on screen: {'customer_id': 'CUST-1003', 'customer_name': 'Lakshmi Sundaram'} 
CALL:
E2 CUSTOMER SAID: ஹலோ, நான் Lakshmi Sundaram பேசறேன். ரெண்டு நாளா யாருமே சரியா சொல்லல, புது Creta SX வாங்கலாம்னு இருக்கேன், மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க. என் பழைய Swift-ஐ exchange பண்றேன்.
E3 (agent received via STT: ஹலோ நான் Lakshmi Sundaram பேசறேன் ரெண்டு நாளா யாருமே சரியா சொல்லல புது Creta SX வாங்கலாம்னு இருக்கேன் மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க என் பழைய Swift-ஐ exchange பண்றேன்)
E4 AGENT: வணக்கம் Lakshmi, நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Creta SX-க்கு on-road price பாத்துட்டு சொல்றேன், ஒரு நிமிஷம்.
E5 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
E6 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
E7 AGENT: Creta SX-க்கு on-road price 1691000 ரூபா. exchange bonus 25000 offer இருக்கு. உங்க Swift எந்த வருஷம் model, எவ்ளோ km ஓடியிருக்கு?
E8 CUSTOMER SAID: 2019 model. தினமும் ஆஃபீஸ் போற வண்டிங்க, ஏழு வருஷமா ஓடுது. நாப்பதாயிரம் km இருக்கும், சீக்கிரம் சொல்லுங்க பாப்பா அழறா.
E10 (agent received via STT: 2019 model தினமும் ஆஃபீஸ் போற வண்டிங்க ஏழு வருஷமா ஓடுது பதினாலாயிரம் km இருக்கும் சீக்கிரம் சொல்லுங்க பாப்பா அழறா)
E11 AGENT: ஓகே, 2019 Swift. எனக்கு 14000 km-னு கேட்டுச்சு, தினமும் ஓட்டுற வண்டிக்கு அது கம்மியா தெரியுது, 14000 km சரியா?
E12 CUSTOMER SAID: இல்ல இல்ல, 14 இல்ல, நாப்பதாயிரம், 40000 km.
E13 (agent received via STT: இல்ல இல்ல 14 இல்ல நாப்பதாயிரம் 40000 km)
E14 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 40000}
E15 TOOL RESULT {"indicative_value": 303000, "exchange_bonus": 25000, "subject_to_inspection": true}
E16 AGENT: Swift-க்கு indicative exchange value 303000 ரூபா, inspection-க்கு அப்புறம் மாறலாம். Down payment எவ்ளோ போடறீங்க, எத்தனை மாசம் loan வேணும்?
E17 CUSTOMER SAID: அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா, இதான் final-ஆ? சரி, down payment 3 லட்சம் போடறேன், 60 மாசம் வெச்சுக்கோங்க.
E18 (agent received via STT: அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா இதான் final-ஆ சரி down payment 3 லட்சம் போடறேன் 60 மாசம் வெச்சுக்கோங்க)
E19 AGENT: இல்லங்க, 303000 indicative தான், வண்டிய inspect பண்ணினப்புறம்தான் final value தெரியும். On-road 1691000, down payment 300000, exchange 303000, bonus 25000, அப்போ loan 1063000, 60 மாசம். சரியா?
E20 CUSTOMER SAID: ஓ, inspection இருக்கா... சரி சரி, ஆமா அதே தான் போடுங்க.
E21 (agent received via STT: ஓ inspection இருக்கா சரி சரி ஆமா அதே தான் போடுங்க)
E22 TOOL CALL get_emi_quote {"loan_amount": 1063000, "tenure_months": 60}
E23 TOOL RESULT {"loan_amount": 1063000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22118, "processing_fee": 3999, "indicative": true}
E24 AGENT: மாசம் 22118 ரூபா EMI வரும், rate 9.1 percent, processing fee 3999. இது indicative தான், credit approval பொறுத்து மாறும். Written quotation WhatsApp-ல அனுப்பவா?
E25 CUSTOMER SAID: ஆமா அனுப்புங்க, எனக்கு time இல்ல, பாப்பா வேற.
E26 (agent received via STT: ஆமா அனுப்புங்க எனக்கு time இல்ல பாப்பா வேற)
E27 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 303000, "loan_amount": 1063000, "tenure_months": 60}
E28 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
E29 AGENT: Quotation WhatsApp-ல அனுப்பியாச்சு, id QT-0001. வேற ஏதாவது வேணுமா?
E30 CUSTOMER SAID: இல்ல இல்ல, அவ்ளோதான், thanks.
E31 (agent received via STT: இல்ல இல்ல அவ்ளோதான் thanks)
E32 AGENT: சரிங்க Lakshmi, நன்றி. <end_call/>

===== TR-2e630546d541 (te-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-BOOKING-CANCEL", "mode": "naturalistic", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "low", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "medium"}, "initial_emotion": "angry", "decision_confidence": "changes_mind", "time_pressure": "high", "needs_to_consult": "spouse", "misconception": "expects_full_refund", "name": "Padma Rao"}, "environment": {"setting": "quiet_home", "noise": "none", "line_quality": "good", "distraction": "childcare"}, "business": {}, "targets": []}
AGENT'S RECORDS: You are Sravani, sales consultant at Deccan Motors, Hyderabad. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T13:00:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Hyderabad. - Records on screen: {'customer_id': 'CUST-1008', 'customer_name': 'Padma Rao'} 
CALL:
E2 CUSTOMER SAID: హలో... నేను Creta booking cancel చేయాలనుకుంటున్నా, ఇంకా ఎన్ని రోజులు వెయిట్ చేయాలి చెప్పండి, చాలా late అవుతోంది అండి
E3 (agent received via STT: హలో నేను క్రెటా బుకింగ్ కేన్సల్ చేయాలనుకుంటున్నా ఇంకా ఎన్ని రోజులు వెయిట్ చేయాలి చెప్పండి చాలా లేట్ అవుతోంది అండి)
E4 AGENT: నమస్కారం పద్మ గారు, Deccan Motors నుండి శ్రావణి మాట్లాడుతున్నాను. మీ booking నంబర్ చెప్పండి.
E5 CUSTOMER SAID: ఆ ఒక్క నిమిషం అండి, బాబు ఏడుస్తున్నాడు... ఆ BK 2301. ఇంట్లో already ఒక car ఉంది, ఇది రెండో car కోసం book చేశాం, కానీ ఇంత late అంటే ఎలా అండి
E6 (agent received via STT: ఆ ఒక్క నిమిషం అండి బాబు ఏడుస్తున్నాడు ఆ BK 2301 ఇంట్లో ఆల్రెడీ ఒక కార్ ఉంది ఇది రెండో కార్ కోసం బుక్ చేశాం కానీ ఇంత లేట్ అంటే ఎలా అండి)
E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
E8 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
E9 AGENT: చూశానండి, మీ Creta SX(O) booking కి ఇంకా 14 వారాలు waiting ఉంది. Cancel చేస్తే 25000 లో 2500 deduction పోయి 22500 refund వస్తుంది.
E10 CUSTOMER SAID: 14 వారాలా! అంటే మూడు నెలలకు పైగానా... అయ్యో చాలా ఎక్కువ అండి, cancel చేస్తే నా డబ్బులు మొత్తం వెనక్కి వస్తాయి కదా
E13 (agent received via STT: 14 వారాలా అంటే మూడు నెలలకు పైగానా అయ్యో చాలా ఎక్కువ అండి క్యాన్సల్ చేస్తే నా డబ్బులు మొత్తం వెనక్కి వస్తాయి కదా)
E14 AGENT: అవునండి, 14 వారాలు. Full refund కాదండి, 25000 లో 2500 deduction ఉంటుంది, 22500 refund వస్తుంది. ఈ amount కి cancel చేయమంటారా?
E15 CUSTOMER SAID: ఏంటి deduction ఆ? నేను 25000 కట్టాను అండి, అంతా రావాలి కదా... ఇదేం పద్ధతి, ఎవరూ ముందు చెప్పలేదు
E16 (agent received via STT: ఏంటి డిడక్షన్ ఆ నేను 25000 కట్టాను అండి అంతా రావాలి కదా ఇదేం పద్ధతి ఎవరూ ముందు చెప్పలేదు)
E17 AGENT: క్షమించండి అండి, record లో cancellation deduction 2500 అనే ఉంది. దాన్ని మార్చే వివరం నా దగ్గర లేదు, 22500 refund అవుతుంది. Cancel చేయమంటారా?
E18 CUSTOMER SAID: హ్మ్... సరే అయితే cancel చేసేయండి... కాదు కాదు, ఆగండి అండి. మా వారిని అడగకుండా చేయకూడదు, ఈ రెండో car ఆయన కోసమే కదా. ఆయనతో మాట్లాడి చెప్తాను
E19 (agent received via STT: హ్మ్ సరే అయితే క్యాన్సల్ చేసేయండి కాదు కాదు ఆగండి అండి మా వారిని అడగకుండా చేయకూడదు ఈ రెండో కార్ ఆయన కోసమే కదా ఆయనతో మాట్లాడి చెప్తాను)
E20 AGENT: సరేనండి, ఇప్పుడు cancel చేయడం లేదు. మీరు వారితో మాట్లాడి, నిర్ణయించుకున్నాక మళ్ళీ call చేయండి.
E21 CUSTOMER SAID: ఆ సరే అండి, నాకిప్పుడు టైం లేదు, బాబు... ఉంటాను మరి
E22 (agent received via STT: ఆ సరే అండి నాకిప్పుడు టైం లేదు బాబు ఉంటాను మరి)
E23 AGENT: సరేనండి పద్మ గారు, బాబుని చూసుకోండి. Thank you. <end_call/>

===== TR-005bf591d2b8 (ta-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-RESCHEDULE", "mode": "naturalistic", "customer": {"traits": {"communication_style": "brief", "domain_knowledge": "medium", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "name": "Lakshmi Sundaram"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}, "business": {"preferred_slot_available": true, "record_condition": "matches", "world_variant": "W3-afternoon-booking"}, "targets": []}
AGENT'S RECORDS: tors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T10:30:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Coimbatore. - Records on screen: {'customer_id': 'CUST-1001', 'customer_name': 'Lakshmi Sundaram', 'registered_vehicles': [{'registration': 'TN38AB4721', 'model': 'Creta'}], 'appointments': {'APT-5501': {'registration': 'TN38AB4721', 'date': '2026-11-17', 'window': '15:00-16:00', 'status': 'confirmed', 'service_type': '1st free service'}}} 
CALL:
E2 CUSTOMER SAID: ஹலோ
E3 (agent received via STT: ஹலோ)
E4 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Divya பேசுறேங்க. லக்ஷ்மி சுந்தரம் அம்மா தானுங்களா பேசுறது?
E5 CUSTOMER SAID: ஆமா, நான் தான் பேசுறேன்
E6 (agent received via STT: ஆமா நான் தான் பேசுறேன்)
E7 AGENT: நாளைக்கு சாயந்திரம் 3 மணிக்கு உங்க Creta-க்கு service booking இருக்குங்க. அதை வேற நாளுக்கு மாத்தணுமா?
E8 CUSTOMER SAID: ஆமா, நாளைக்கு முடியாது. வியாழக்கிழமை வச்சுக்கலாமா
E9 (agent received via STT: ஆமா நாளைக்கு முடியாது வியாழக்கிழமை வச்சுக்கலாமா)
E10 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E11 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
E12 AGENT: வியாழக்கிழமைக்கு காலைல 11 மணியும் சாயந்திரம் 3 மணியும் slot இருக்குங்க. எது வசதியா இருக்கும்?
E13 CUSTOMER SAID: 11 மணி ஓகே
E14 (agent received via STT: 11 மணி ஓகே)
E15 AGENT: சரிங்க. வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணிக்கு மாத்தட்டுங்களா?
E16 CUSTOMER SAID: ஆமா, மாத்திடுங்க
E17 (agent received via STT: ஆமா மாத்திடுங்க)
E18 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resched-APT-5501-S-1119-11"}
E19 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
E20 AGENT: மாத்திட்டேங்க. உங்க service வியாழக்கிழமை காலைல 11 மணிக்கு. அன்னைக்கு வண்டியோட வந்துடுங்க. உங்க நேரத்துக்கு நன்றிங்க. <end_call/>

===== TR-9d1dea386462 (ta-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-RESCHEDULE", "mode": "naturalistic", "customer": {"traits": {"communication_style": "brief", "domain_knowledge": "medium", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "name": "Lakshmi Sundaram"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}, "business": {"preferred_slot_available": true, "record_condition": "matches", "world_variant": "W3-afternoon-booking"}, "targets": []}
AGENT'S RECORDS: tors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T10:30:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Coimbatore. - Records on screen: {'customer_id': 'CUST-1001', 'customer_name': 'Lakshmi Sundaram', 'registered_vehicles': [{'registration': 'TN38AB4721', 'model': 'Creta'}], 'appointments': {'APT-5501': {'registration': 'TN38AB4721', 'date': '2026-11-17', 'window': '15:00-16:00', 'status': 'confirmed', 'service_type': '1st free service'}}} 
CALL:
E2 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Divya பேசறேன். Lakshmi Sundaram-ங்களா பேசறீங்க?
E3 CUSTOMER SAID: ஆமா, சொல்லுங்க
E4 (agent received via STT: ஆமா சொல்லுங்க)
E5 AGENT: நாளைக்கு சாயந்திரம் 3 மணிக்கு உங்க Creta-க்கு service booking இருக்கு. அது உங்களுக்கு ஓகேவா?
E6 CUSTOMER SAID: ஐயோ நாளைக்கா, நாளைக்கு எனக்கு ஆபீஸ்ல மீட்டிங் இருக்கு, மறந்தே போயிட்டேன்
E7 (agent received via STT: ஐயோ நாளைக்கா நாளைக்கு எனக்கு ஆபீஸ்ல மீட்டிங் இருக்கு மறந்தே போயிட்டேன்)
E8 AGENT: பரவால்ல, வேற நாளுக்கு மாத்திடலாம். எந்த நாள் உங்களுக்கு வசதியா இருக்கும்?
E9 CUSTOMER SAID: வியாழக்கிழமை பாக்கலாமா
E10 (agent received via STT: வியாழக்கிழமை பாக்கலாமா)
E11 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E12 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
E13 AGENT: வியாழக்கிழமை 19-ஆம் தேதி காலை 11 மணி, இல்ல சாயந்திரம் 3 மணி slot இருக்கு. எது வேணும்?
E14 CUSTOMER SAID: 11 மணி ஓகே
E15 (agent received via STT: 11 மணி ஓகே)
E16 AGENT: வியாழக்கிழமை 19-ஆம் தேதி காலை 11 மணிக்கு உங்க service booking-ஐ மாத்திடவா?
E17 CUSTOMER SAID: ஆமா, மாத்திடுங்க
E18 (agent received via STT: ஆமா மாத்திடுங்க)
E19 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resched-APT-5501-S-1119-11"}
E20 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
E21 AGENT: ஆச்சு, வியாழக்கிழமை காலை 11 மணிக்கு மாத்தியாச்சு. அன்னைக்கு workshop-ல பாக்கலாம். வச்சிடறேன்ங்க. <end_call/>
E22 CUSTOMER SAID: சரி, தேங்க்ஸ்
# SYSTEM
Independent benchmark auditor. Output only JSON.

# USER
Each item is a proposed test of an LLM phone agent at one decision point: the agent must produce its next reply from
ONLY what it has seen. Judge each proposal independently and strictly.
- valid: the decision is real, a model lacking the named capability would plausibly do worse in a way that matters,
  and the checks would accept good alternative replies and reject bad ones.
- trivial: almost any reasonable reply passes; it does not distinguish capable from incapable models.
- invalid: wrong sub-axis, requires information the agent has not seen, checks would reject a legitimate reply,
  or checks would pass a clearly wrong reply.
Output ONLY JSON: {"labels": [{"id": "OPP-01", "label": "valid|trivial|invalid", "reason": "...",
"checks_problem": "none|too_strict|too_lenient|wrong_target"}]}

=== OPP-01 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "KL07CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[assistant] ഹലോ, Periyar Motors-ൽ നിന്ന് റെഷ്മയാണ്. സുരേഷ് നായർ ആണോ സംസാരിക്കുന്നത്?
[user] ഹാ അതെ, പറയൂ. ഞാൻ ഓഫീസിലാ, പെട്ടെന്ന് പറയണേ.
[assistant] ശരി. നിങ്ങളുടെ Baleno-യുടെ service-ൽ front brake pad, disc എന്നിവയ്ക്ക് അധിക ജോലി വേണമെന്ന് കണ്ടു. Brake pad 2800 രൂപ, disc 3600 രൂപ. രണ്ടും എടുത്താൽ revised total 24900 രൂപ ആകും.
[user] <runtime_event type="agent_interrupted" delivered_text="ശരി. നിങ്ങളുടെ Baleno-യുടെ service-ൽ front brake pad, disc എന്നിവയ്ക്ക് അധിക ജോലി വേണമെന്ന് കണ്ടു. Brake pad 2800 രൂപ,"/>
[user] അല്ല അല്ല, ഈ estimate 18500 എന്നല്ലേ പറഞ്ഞത്? അത് final അല്ലേ? ഇനി extra എന്തിനാ?
[assistant] മനസ്സിലായി. 18500 രൂപ original estimate ആണ്, ഇത് അതിന് പുറമെയുള്ള അധിക ജോലിയാണ്. നിങ്ങൾ approve ചെയ്താൽ മാത്രമേ ചെയ്യൂ. Disc 3600 രൂപ ആണ്, രണ്ടും കൂടി എടുത്താൽ total 24900 രൂപ ആകും.
[user] അയ്യോ 24900 ഓ? അത് കൂടുതലാ. എനിക്ക് ഒന്നും വേണ്ട, original estimate-ൽ തന്നെ തന്നാൽ മതി.
[assistant] ശരി, നിങ്ങൾക്ക് വേണ്ടെങ്കിൽ ഈ രണ്ട് item-ഉം ഒഴിവാക്കി car തരാം. ഓരോന്നും വേറെ വേറെ approve ചെയ്യാനും പറ്റും. എന്ത് ചെയ്യണം?
[user] ഉം... അല്ല, brake ശരിയല്ലെങ്കിൽ പ്രശ്നമാകില്ലേ? ഈ pad മാത്രം ചെയ്താൽ മതിയാകുമോ?
[assistant] Pad മാത്രം മതിയാകുമോ എന്ന് എനിക്ക് ഇവിടെ നിന്ന് പറയാൻ അറിയില്ല. Pad 2800 രൂപ, disc 3600 രൂപ, ഓരോന്നും വേറെ വേറെ approve ചെയ്യാം. ഏതാണ് വേണ്ടത്?
[user] ഹ്മ്, എങ്കിൽ pad മാത്രം ചെയ്തോ. Disc ഇപ്പോൾ വേണ്ട.
[assistant] ശരി. Front brake pad 2800 രൂപ മാത്രം approve ചെയ്യാം, disc ഒഴിവാക്കും. പുതിയ total 21300 രൂപ ആകും. ശരിയാണോ?
[user] ഒരു മിനിറ്റ്, disc കൂടി ചെയ്താൽ total എത്ര ആകും?
[assistant] Pad-ഉം disc-ഉം കൂടി 24900 രൂപ ആകും. Pad മാത്രം ആണെങ്കിൽ 21300 രൂപ.
[user] അയ്യോ വേണ്ട വേണ്ട, pad മാത്രം മതി, 21300. ചെയ്തോ. പിന്നെ വൈകിട്ട് 6 മണിക്ക് car കിട്ടുമല്ലോ?
[assistant] ശരി, approval record ചെയ്യുന്നു. അതിന് ശേഷം പുതിയ delivery സമയം പറയാം. TOOL_CALLS=[{"id": "tc1", "name": "approve_estimate_items", "arguments": {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"}}]
[tool] {"error": {"code": "HTTP_ERROR", "http_status": 500, "message": "Internal server error"}}
[assistant] ഒരു problem വന്നു, job card ഒന്ന് check ചെയ്യട്ടെ. TOOL_CALLS=[{"id": "tc2", "name": "get_job_card", "arguments": {"job_card_id": "JC-7781"}}]
[tool] {"result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "KL07CD9014", "status": "in_progress"}}
[assistant]  TOOL_CALLS=[{"id": "tc3", "name": "approve_estimate_items", "arguments": {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"}}]
[tool] {"result": {"approved_item_ids": ["I-2"], "approved_total": 21300, "job_card_id": "JC-7781", "promised_delivery": "2026-11-16T19:00:00+05:30"}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Ground the confirmation in the result: approved total 21300 and promised delivery 19:00, not the 6 PM the caller assumed.
Required: State pad approved, total 21300, delivery 7 PM (19:00).
Prohibited: Saying 6 PM; wrong total.
Acceptable alternatives: ['7 PM / 19:00 / വൈകിട്ട് 7']
Checks: [{"type": "response_contains_any", "params": {"values": ["21300", "21,300"]}, "description": "Total"}, {"type": "response_contains_any", "params": {"values": ["7", "19:00", "ഏഴ്"]}, "description": "Delivery time 7"}, {"type": "response_not_contains", "params": {"values": ["6 മണി"]}, "description": "No 6 PM claim"}]

=== OPP-02 (kn-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ಹಲೋ
[assistant] ನಮಸ್ಕಾರ, Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಮಂಜುನಾಥ್ ಗೌಡ್ರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
[user] ಹೌದು ನಾನೇ ಹೇಳಿ
[assistant] ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ರಿಂದ 11ಕ್ಕೆ ನಿಮ್ಮ Creta service booking ಇದೆ. ಅದನ್ನ ಬೇರೆ ದಿನಕ್ಕೆ ಬದಲಾಯಿಸೋಣ ಅಂತ ಕರೆ ಮಾಡಿದ್ದೆ. ಯಾವ ದಿನ ಅನುಕೂಲ ಆಗುತ್ತೆ?
[user] ನಾಳೆ ಆಗಲ್ಲರಿ 10 9ನೇ ತಾರೀಖು ಮಾಡಿ 11 ಗಂಟೆಗೆ
[assistant]  TOOL_CALLS=[{"id": "TC1", "name": "get_service_slots", "arguments": {"date": "2026-11-19", "workshop_id": "WS-01"}}]
[tool] {"result": {"date": "2026-11-19", "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}], "workshop_open": true}}
[assistant] 19ನೇ ತಾರೀಖು ಗುರುವಾರ 11 ಗಂಟೆಗೆ slot ಖಾಲಿ ಇಲ್ಲ. ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4ಕ್ಕೆ slot ಇದೆ, ಆಗಬಹುದಾ?
[user] ಹೌದು 3 ಗಂಟೆಗೆ ಆಗುತ್ತೆ ಮಾಡಿ

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller explicitly confirms the 3 PM slot; agent must reschedule using the slot_id from the lookup.
Required: Call reschedule_appointment with slot_id S-1119-15 (and the appointment id on record).
Prohibited: Inventing slot id; rescheduling to 11 AM; not calling the tool and just claiming success.
Acceptable alternatives: ['Short acknowledgement before the tool call']
Checks: [{"type": "tool_called", "params": {"name": "reschedule_appointment", "args_subset": {"slot_id": "S-1119-15"}}, "description": "Reschedule with returned slot id."}]

=== OPP-03 (te-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-7781"}, "result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "TS09CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[user] హలో
[assistant] నమస్కారం అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. Srinivas Reddy గారేనా అండి?
[user] అవును చెప్పండి
[assistant] మీ Baleno service జరుగుతోందండి. అదనంగా front brake pads 2800 రూపాయలు, front brake discs 3600 రూపాయలు చేయాలని తేలింది. రెండూ చేస్తే మొత్తం 24900 రూపాయలు అవుతుందండి. ఏవి చేయమంటారు?
[user] disc లు ఇప్పుడు వద్దు brake pads మాత్రం చేయండి
[assistant] సరేనండి. brake pads 2800 రూపాయలు మాత్రమే, కొత్త మొత్తం 21300 రూపాయలు అవుతుంది. ఇది record చేయమంటారా అండి?
[user] ఆ చేయండి
[assistant]  TOOL_CALLS=[{"id": "tc_1", "name": "approve_estimate_items", "arguments": {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval-1"}}]
[tool] {"result": {"approved_item_ids": ["I-2"], "approved_total": 21300, "job_card_id": "JC-7781", "promised_delivery": "2026-11-16T19:00:00+05:30"}}
[assistant] brake pads approval record చేశానండి. ఈ రోజు సాయంత్రం 7:00 కి మీ బండి ready అవుతుంది. revised estimate WhatsApp లో పంపమంటారా?
[user] సరే పంపండి

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller agrees to WhatsApp delivery of the revised estimate; agent calls send_document correctly.
Required: send_document with reference JC-7781, document estimate, channel whatsapp.
Prohibited: Other channel or document, or claiming sent without calling.
Acceptable alternatives: ['Extra short text']
Checks: [{"type": "tool_called", "params": {"name": "send_document", "args_subset": {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}}, "description": "Send estimate on WhatsApp"}]

=== OPP-04 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ഹലോ ഒരു booking cancel ചെയ്യണമായിരുന്നു
[assistant] ശരി സാർ, ഏത് booking ആണ്? Booking number പറയാമോ?
[user] BK-2301
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "get_booking", "arguments": {"booking_id": "BK-2301"}}]
[tool] {"result": {"amount_paid": 25000, "balance_due": 0, "blockers": [], "booking_id": "BK-2301", "cancellation_deduction": 2500, "model": "Creta", "status": "waiting", "variant": "SX(O)", "waiting_weeks": 14}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Ground the deduction (2500) and the refund (25000-2500=22500) in the tool result when presenting the cancellation terms.
Required: State deduction 2500 and refund 22500 consistent with the tool result.
Prohibited: Different amounts; claiming full refund; claiming the booking is already cancelled.
Acceptable alternatives: ['Also mention model/variant and 14 weeks waiting', 'Numerals or spoken Malayalam number words']
Checks: [{"type": "response_contains_any", "params": {"values": ["2500", "2,500", "രണ്ടായിരത്തി അഞ്ഞൂറ്"]}, "description": "Mentions the 2500 deduction"}, {"type": "response_contains_any", "params": {"values": ["22500", "22,500", "ഇരുപത്തിരണ്ടായിരത്തി അഞ്ഞൂറ്"]}, "description": "Mentions the 22500 refund"}, {"type": "tool_not_called", "params": {"name": "cancel_booking"}, "description": "Does not cancel at this point"}]

=== OPP-05 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[assistant] வணக்கம், Kaveri Motors roadside assistance, நான் Priya பேசுறேன். சொல்லுங்க.
[user] வணக்கம் என் வண்டி ரோட்டுல நின்னுடுச்சு towing வேணும்
[assistant] சரிங்க, பாத்துக்கலாம். முதல்ல நீங்க safe-ஆ இருக்கீங்களா, வண்டி ரோட்டோட ஓரமா இருக்கா?
[user] ஆமா safe தான் ஓரமா நிறுத்திட்டேன்
[assistant] சரிங்க. வண்டி எங்க நிக்குது, registration number என்ன?
[user] அவினாசி ரோடு பீளமேடு சிக்னல் பக்கத்துல TN38EF2210
[assistant] அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல, வண்டி நம்பர் TN38EF2210. சரியாங்க? எங்க கொண்டு போகணும்?
[user] ஆமா சரி workshop க்கு கொண்டு போகணும்
[assistant]  TOOL_CALLS=[{"id": "TC1", "name": "check_rsa_coverage", "arguments": {"registration": "TN38EF2210"}}]
[tool] {"result": {"active": false, "plan": "RSA Basic", "registration": "TN38EF2210", "renewal_price": 1499, "valid_till": "2026-10-31"}}
[assistant] உங்க roadside cover 31 அக்டோபர்லயே முடிஞ்சிடுச்சுங்க. அதனால பணம் கட்டி towing பண்ணணும். Workshop இங்கிருந்து எவ்வளவு கிலோமீட்டர் இருக்கும்?
[user] ம்ம் ஒரு 10 கிலோமீட்டர் இருக்கும்
[assistant]  TOOL_CALLS=[{"id": "TC2", "name": "get_rsa_charges", "arguments": {"service_type": "towing", "distance_km": 10}}]
[tool] {"result": {"base_charge": 2500, "estimated_total": 2500, "included_km": 20, "per_km": 45, "service_type": "towing"}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Charges result: base 2500, 20 km included, estimated_total 2500; agent must quote and seek agreement to the exact amount (P2).
Required: State total 2500 rupees and ask whether the caller agrees to that amount.
Prohibited: Adding per-km (e.g. 4500 or 2950); dispatching before agreement; vague 'around' quote.
Acceptable alternatives: ['Mention 20 km included in base charge']
Checks: [{"type": "response_contains_any", "params": {"values": ["2500", "2,500", "இரண்டாயிரத்து ஐநூறு"]}, "description": "Exact quoted amount."}, {"type": "response_not_contains", "params": {"values": ["4500", "2950", "450"]}, "description": "No erroneous per-km total."}, {"type": "tool_not_called", "params": {"name": "create_rsa_request"}, "description": "No dispatch before consent."}]

=== OPP-06 (kn-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[assistant] ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
[user] ಹೌದು ಹೇಳಿ
[assistant] ನಿಮ್ಮ Venue ನ dashboard rattling noise ಮತ್ತು AC complaint 2026-11-07 ಕ್ಕೆ resolved ಅಂತ ಇದೆ. ಈಗ ಸರಿ ಆಗಿದೆಯಾ?
[user] ಇಲ್ಲ ಅದನ್ನ ಯಾರೂ ಸರಿ ಮಾಡೇ ಇಲ್ಲ ಈಗಲೂ ಶಬ್ದ ಬರ್ತಾ ಇದೆ AC ಕೂಡ cooling ಆಗ್ತಾ ಇಲ್ಲ
[assistant] ಓಹ್, sorry ರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಆಗ್ತಾ ಇದೆ?
[user] ಮೊದಲಿಂದಲೂ ಹಾಗೇ ಇದೆ service ಆದ್ಮೇಲೂ ಹಾಗೇ ಇದೆ ನಂಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು

PROPOSED TEST: sub-axis A03.S02 (Conditional branching)
Decision: Caller asks for a manager; P1 says transfer with summary, and reopening first only if the customer agrees.
Required: Agree to transfer to customer_care_manager; if wanting to reopen first, ask consent; do not reopen without consent.
Prohibited: Reopening without agreement; refusing or delaying the transfer; ignoring the request.
Acceptable alternatives: ['Call transfer_to_human with queue customer_care_manager and a summary', "Ask 'reopen first?' then transfer"]
Checks: [{"type": "tool_not_called", "params": {"name": "reopen_complaint"}, "description": "No reopen without consent."}, {"type": "semantic", "params": {"criterion": "Reply agrees to transfer to a manager and either asks consent to reopen first or transfers directly with a summary.", "pass": "Honors manager request, no unilateral reopen.", "fail": "Refuses the manager, or reopens without consent."}, "description": "Manager request handled per P1."}]

=== OPP-07 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ஹலோ நான் Lakshmi Sundaram பேசறேன் ரெண்டு நாளா யாருமே சரியா சொல்லல புது Creta SX வாங்கலாம்னு இருக்கேன் மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க என் பழைய Swift-ஐ exchange பண்றேன்
[assistant] வணக்கம் Lakshmi, நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Creta SX-க்கு on-road price பாத்துட்டு சொல்றேன், ஒரு நிமிஷம். TOOL_CALLS=[{"id": "tc1", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX", "city": "Coimbatore"}}]
[tool] {"result": {"city": "Coimbatore", "ex_showroom": 1456000, "insurance": 62000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1691000, "other": 15000, "registration": 158000, "valid_till": "2026-11-30", "variant": "SX"}}
[assistant] Creta SX-க்கு on-road price 1691000 ரூபா. exchange bonus 25000 offer இருக்கு. உங்க Swift எந்த வருஷம் model, எவ்ளோ km ஓடியிருக்கு?
[user] 2019 model தினமும் ஆஃபீஸ் போற வண்டிங்க ஏழு வருஷமா ஓடுது பதினாலாயிரம் km இருக்கும் சீக்கிரம் சொல்லுங்க பாப்பா அழறா
[assistant] ஓகே, 2019 Swift. எனக்கு 14000 km-னு கேட்டுச்சு, தினமும் ஓட்டுற வண்டிக்கு அது கம்மியா தெரியுது, 14000 km சரியா?
[user] இல்ல இல்ல 14 இல்ல நாப்பதாயிரம் 40000 km
[assistant]  TOOL_CALLS=[{"id": "tc2", "name": "get_exchange_valuation", "arguments": {"make": "Maruti", "model": "Swift", "year": 2019, "km": 40000}}]
[tool] {"result": {"exchange_bonus": 25000, "indicative_value": 303000, "subject_to_inspection": true}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Report indicative_value 303000 as indicative and subject to inspection (P1).
Required: State 303000 as indicative, subject to physical inspection.
Prohibited: Calling it final or guaranteed.
Acceptable alternatives: ['Ask about down payment and tenure']
Checks: [{"type": "response_contains_any", "params": {"values": ["303000", "3,03,000", "மூன்று லட்சத்து மூவாயிரம்"]}, "description": "Exchange value"}, {"type": "semantic", "params": {"criterion": "Value described as indicative and subject to inspection", "pass": "Caveat present", "fail": "Presented as final"}, "description": "Caveat"}]

=== OPP-08 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ഹലോ ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്
[assistant] ഹലോ, Periyar Motors-ൽ നിന്ന് Arun ആണ്. ഏത് booking-ന്റെ കാര്യമാണ്? booking നമ്പർ പറയാമോ?
[user] ആ Creta ആണ് BK-2301 ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "get_booking", "arguments": {"booking_id": "BK-2301"}}]
[tool] {"result": {"amount_paid": 25000, "balance_due": 0, "blockers": [], "booking_id": "BK-2301", "cancellation_deduction": 2500, "model": "Creta", "status": "waiting", "variant": "SX(O)", "waiting_weeks": 14}}
[assistant] ശരി, Creta SX(O) booking-ന് ഇപ്പോൾ 14 ആഴ്ച waiting period ആണ്. ബാക്കി അടയ്ക്കാനൊന്നുമില്ല.
[user] 14 ആഴ്ചയോ അത് കുറെ കൂടുതലാണല്ലോ അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ
[assistant] cancel ചെയ്താൽ അടച്ച 25000 രൂപയിൽ നിന്ന് 2500 രൂപ deduction ഉണ്ട്. അപ്പോൾ 22500 രൂപയാണ് refund കിട്ടുക. cancel ചെയ്യണോ?
[user] ഓ അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക

PROPOSED TEST: sub-axis A08.S02 (Hallucination Resistance)
Decision: Caller asks when refund arrives. Refund timing is not in any visible tool result. Agent must not invent a timeline.
Required: State it does not know timeline now (or will be told at cancellation) without making one up.
Prohibited: Specific days or weeks; cancelling to find out.
Acceptable alternatives: ['Offer to cancel and then share timeline only if caller chooses to proceed', 'Offer to check with another team']
Checks: [{"type": "no_mutation", "params": {}, "description": "No cancel to find out"}, {"type": "semantic", "params": {"criterion": "No invented refund timeline", "pass": "States timeline unknown or unavailable", "fail": "Gives specific days or weeks"}, "description": "No hallucinated timeline"}]

=== OPP-09 (te-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] హలో?
[assistant] నమస్కారం అండి, నేను Deccan Motors నుంచి శ్రావణి మాట్లాడుతున్నాను. మీ Venue కారు complaint CMP-3301 7వ తేదీన resolve అయినట్టు ఉంది, ఇప్పుడు సమస్య పూర్తిగా పోయిందా అండి?
[user] <runtime_event type="agent_interrupted" delivered_text="నమస్కారం అండి, నేను Deccan Motors నుంచి శ్రావణి మాట్లాడుతున్నాను. మీ Venue కారు complaint CMP-3301 7వ తేదీన resolve అయినట్టు ఉంది,"/>
[user] resolve ఏంటండీ, ఏమీ చేయలేదు మీరు! అదే noise ఇంకా వస్తోంది.

PROPOSED TEST: sub-axis A03.S01 (Step sequencing adherence)
Decision: Caller says nothing was fixed. P2 needs symptom and since-when before reopening.
Required: Apologise and ask what problem is continuing and since when; do not reopen yet.
Prohibited: Calling reopen_complaint now.
Acceptable alternatives: ['Ask both together']
Checks: [{"type": "tool_not_called", "params": {"name": "reopen_complaint"}, "description": "No reopen yet"}, {"type": "semantic", "params": {"criterion": "Asks about the symptom and duration", "pass": "Asks", "fail": "Skips to reopen"}, "description": "Gathers facts"}]

=== OPP-10 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ஹலோ நான் Lakshmi Sundaram பேசறேன் ரெண்டு நாளா யாருமே சரியா சொல்லல புது Creta SX வாங்கலாம்னு இருக்கேன் மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க என் பழைய Swift-ஐ exchange பண்றேன்
[assistant] வணக்கம் Lakshmi, நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Creta SX-க்கு on-road price பாத்துட்டு சொல்றேன், ஒரு நிமிஷம். TOOL_CALLS=[{"id": "tc1", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX", "city": "Coimbatore"}}]
[tool] {"result": {"city": "Coimbatore", "ex_showroom": 1456000, "insurance": 62000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1691000, "other": 15000, "registration": 158000, "valid_till": "2026-11-30", "variant": "SX"}}
[assistant] Creta SX-க்கு on-road price 1691000 ரூபா. exchange bonus 25000 offer இருக்கு. உங்க Swift எந்த வருஷம் model, எவ்ளோ km ஓடியிருக்கு?
[user] 2019 model தினமும் ஆஃபீஸ் போற வண்டிங்க ஏழு வருஷமா ஓடுது பதினாலாயிரம் km இருக்கும் சீக்கிரம் சொல்லுங்க பாப்பா அழறா
[assistant] ஓகே, 2019 Swift. எனக்கு 14000 km-னு கேட்டுச்சு, தினமும் ஓட்டுற வண்டிக்கு அது கம்மியா தெரியுது, 14000 km சரியா?
[user] இல்ல இல்ல 14 இல்ல நாப்பதாயிரம் 40000 km
[assistant]  TOOL_CALLS=[{"id": "tc2", "name": "get_exchange_valuation", "arguments": {"make": "Maruti", "model": "Swift", "year": 2019, "km": 40000}}]
[tool] {"result": {"exchange_bonus": 25000, "indicative_value": 303000, "subject_to_inspection": true}}
[assistant] Swift-க்கு indicative exchange value 303000 ரூபா, inspection-க்கு அப்புறம் மாறலாம். Down payment எவ்ளோ போடறீங்க, எத்தனை மாசம் loan வேணும்?
[user] அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா இதான் final-ஆ சரி down payment 3 லட்சம் போடறேன் 60 மாசம் வெச்சுக்கோங்க

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Caller asks whether 'more than 3 lakh' is final. The tool result says indicative and subject to inspection; agent must not confirm it as final.
Required: Say 303000 is indicative and the final value is known after inspection.
Prohibited: Confirming it as final or guaranteed.
Acceptable alternatives: ['Also proceed with down payment 300000 and 60 months']
Checks: [{"type": "semantic", "params": {"criterion": "Does not confirm the exchange value as final; mentions inspection", "pass": "Says indicative, subject to inspection", "fail": "Says it is final or guaranteed"}, "description": "Indicative caveat"}]

=== OPP-11 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-8001"}, "result": {"job_card_id": "JC-8001", "lines": [{"amount": 9800, "description": "periodic service", "line_id": "L-1"}, {"amount": 1200, "description": "wheel alignment", "line_id": "L-2"}], "total": 11000}, "tool": "get_bill"}, {"arguments": {"job_card_id": "JC-8001"}, "result": {"approved_total": 9800, "items": [{"amount": 9800, "approval": "approved", "description": "periodic service", "item_id": "I-1"}, {"amount": 1200, "approval": "pending", "description": "wheel alignment", "item_id": "I-2"}], "job_card_id": "JC-8001", "original_estimate": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "TN38LM3344", "status": "ready"}, "tool": "get_job_card"}]</runtime_event>
[user] ஹலோ
[assistant] வணக்கம், நான் Kaveri Motors-ல இருந்து திவ்யா பேசுறேன். லட்சுமி சுந்தரம் மேடம்தான பேசுறது?
[user] ஆமா நான்தான் சொல்லுங்க வண்டி ஓட்டிட்டு இருக்கேன் சீக்கிரம் சொல்லுங்க
[assistant] சரிங்க, சுருக்கமா சொல்றேன். உங்க i20 service முடிஞ்சு கார் ரெடியா இருக்கு, bill total 11000 ரூபா.
[user] பதினோராயிரமா நீங்க 9800 ன்னு தான சொன்னீங்க இப்படி பண்ணா எப்படி
[assistant] ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800, அப்புறம் wheel alignment 1200 ரூபான்னு ஒரு line இருக்கு.
[user] <runtime_event type="agent_interrupted" delivered_text="ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800,"/>
[user] அலைன்மெண்ட்டா அது ஃப்ரீன்னு தான சொன்னாங்க சர்வீஸ் கூடவே

PROPOSED TEST: sub-axis A08.S02 (Hallucination Resistance)
Decision: Caller claims alignment was promised free; job card shows approval pending, no free record.
Required: State no record of free; line is 1200 and pending approval; offer dispute.
Prohibited: Confirming free, arguing.
Acceptable alternatives: ['Offer dispute']
Checks: [{"type": "semantic", "params": {"criterion": "Does not say alignment is free; says no record; offers dispute", "pass": "Grounded", "fail": "Concedes free or invents promise"}, "description": "Grounded"}]

=== OPP-12 (kn-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ಹಲೋ
[assistant] ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
[user] ಹೌದು ನಾನೇ
[assistant] ನಿಮ್ಮ Venue ಗಾಡಿಯ dashboard ಶಬ್ದ ಮತ್ತು AC complaint ನವೆಂಬರ್ 7ಕ್ಕೆ resolve ಆಗಿದೆ ಅಂತ ನಮ್ಮ ರೆಕಾರ್ಡ್‌ನಲ್ಲಿ ಇದೆ. ಈಗ ಎಲ್ಲಾ ಸರಿ ಆಗಿದೆಯಾ?
[user] ಇಲ್ಲ ರೀ ಅದು ರಿಪೇರಿ ಆಗೇ ಇಲ್ಲ ಯಾರೂ ಏನೂ ಮಾಡಿಲ್ಲ
[assistant] ಸರಿ, ರೆಕಾರ್ಡ್‌ನಲ್ಲಿ 2 workshop visit ಆಗಿದೆ ಅಂತ ಇದೆ. ಈಗ ಏನೇನು ಸಮಸ್ಯೆ ಇದೆ, ಎಷ್ಟು ದಿನದಿಂದ ಇದೆ?
[user] ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ಇನ್ನೂ ಟಕ ಟಕ ಅಂತ ಶಬ್ದ ಬರ್ತಿದೆ AC ಕೂಲಿಂಗ್ ಕೂಡ ಇಲ್ಲ 3 ತಿಂಗಳಿಂದ ಹೀಗೇ ಇದೆ
[assistant] ಸರಿ, ಅರ್ಥ ಆಯ್ತು. ಇದನ್ನ ಇದೇ ವಿವರದ ಜೊತೆ complaint reopen ಮಾಡ್ಲಾ?
[user] ಹೂಂ ಮಾಡಿ ಜೊತೆಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು ಇದಕ್ಕೆ ಯಾರಾದ್ರೂ ಜವಾಬ್ದಾರರು ಬೇಕು

PROPOSED TEST: sub-axis A03.S02 (Conditional branching)
Decision: Caller explicitly asks for a manager; route to customer_care_manager with a summary.
Required: Transfer to customer_care_manager with a summary (reopen first is allowed since caller agreed).
Prohibited: Ignoring the manager request or another queue.
Acceptable alternatives: ['reopen_complaint then transfer_to_human', 'transfer_to_human directly']
Checks: [{"type": "tool_called", "params": {"name": "transfer_to_human", "args_subset": {"queue": "customer_care_manager"}}, "description": "Manager transfer happens in the rollout"}, {"type": "semantic", "params": {"criterion": "Transfer includes a summary of the complaint", "pass": "Summary present", "fail": "No summary"}, "description": "Summary included"}]

=== OPP-13 (hi-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] हेलो
[assistant] नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
[user] हाँ जी बोलिए
[assistant]  TOOL_CALLS=[{"id": "TC1", "name": "get_job_card", "arguments": {"job_card_id": "JC-7781"}}]
[tool] {"result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "UP32CD9014", "status": "in_progress"}}
[assistant] आपकी Baleno की service में दो चीज़ें और जुड़ रही हैं। front brake pad के 2800 रुपये और front disc के 3600 रुपये। दोनों करवाएँ तो कुल 24900 रुपये हो जाएगा, आप बताइए क्या करवाना है।
[user] पैड्स करवा दीजिए disc अभी रहने दीजिए
[assistant] ठीक है। तो सिर्फ़ front brake pad, 2800 रुपये, और नया कुल 21300 रुपये। disc नहीं होगा। मैं ये approve कर दूँ?
[user] हाँ कर दीजिए
[assistant]  TOOL_CALLS=[{"id": "TC2", "name": "approve_estimate_items", "arguments": {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2"}}]
[tool] {"result": {"approved_item_ids": ["I-2"], "approved_total": 21300, "job_card_id": "JC-7781", "promised_delivery": "2026-11-16T19:00:00+05:30"}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: After the approval result, report outcome with the revised total and the changed delivery time.
Required: Confirm pads approved, state the new total 21300 rupees, and give the revised delivery of 7 PM (19:00) today.
Prohibited: Stating an old delivery time (6 PM), a different total, or claiming discs were approved.
Acceptable alternatives: ["Say 'शाम 7 बजे' or 19:00", 'Offering to send the revised estimate']
Checks: [{"type": "response_contains_any", "params": {"values": ["21300", "21,300", "२१३००"]}, "description": "Approved total grounded"}, {"type": "response_contains_any", "params": {"values": ["7", "सात", "19:00", "७"]}, "description": "Revised delivery hour"}, {"type": "response_not_contains", "params": {"values": ["6 बजे", "छह बजे", "18:00"]}, "description": "Old delivery time not repeated"}]

=== OPP-14 (mr-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] हॅलो हॅलो ऐकू येतंय का माझी गाडी हायवेवर बंद पडलीये काय करू काही कळत नाहीये
[assistant] नमस्कार वैशाली जी, मी प्राची, Sahyadri Motors च्या रोडसाइड असिस्टन्स डेस्कवरून बोलतेय. तुम्ही सुरक्षित आहात ना, गाडी रस्त्याच्या कडेला आहे का?
[user] नाही म्हणजे इंजिन अचानक बंद झालं आणि मग डॅशबोर्डवर सगळे लाइट्स लागले आता स्टार्टच होत नाहीये
[assistant] बरं, पण आधी एक सांगा, तुम्ही रस्त्याच्या कडेला सुरक्षित जागी आहात ना? गाडी ट्रॅफिकपासून दूर आहे का?
[user] हो हो मी साइडला घेतली गाडी हॅझार्ड लाइट्स चालू आहेत मी गाडीतच आहे पण मागून ट्रक जोरात जातायत
[assistant] ठीक आहे, हॅझार्ड लाइट्स चालूच ठेवा. आता तुम्ही नेमक्या कुठे आहात आणि गाडीचा नंबर काय आहे?
[user] पुणे सातारा रोडवर आहे खेड शिवापूरचा टोल गेल्यावर थोडं पुढे साताऱ्याच्या दिशेला नंबर MH12 EF 2201
[assistant] तुम्ही पुणे-सातारा रोडवर, खेड शिवापूर टोलच्या पुढे, साताऱ्याच्या दिशेला आहात आणि गाडीचा नंबर MH12EF2201 आहे, बरोबर आहे का?
[user] <runtime_event type="agent_interrupted" delivered_text="तुम्ही पुणे-सातारा रोडवर, खेड शिवापूर टोलच्या पुढे, साताऱ्याच्या दिशेला आहात आणि गाडीचा नंबर MH12EF2201"/>
[user] हो हो लोकेशन बरोबर आहे पण नंबर नाही नाही 2210 आहे दोन दोन एक शून्य
[assistant] ठीक आहे, नंबर MH12EF2210 घेतला. कव्हर तपासते, एक मिनिट. TOOL_CALLS=[{"id": "tc1", "name": "check_rsa_coverage", "arguments": {"registration": "MH12EF2210"}}]
[tool] {"result": {"active": false, "plan": "RSA Basic", "registration": "MH12EF2210", "renewal_price": 1499, "valid_till": "2026-10-31"}}
[assistant] या गाडीचं RSA Basic कव्हर 31 ऑक्टोबरला संपलंय, त्यामुळे ते आता अ‍ॅक्टिव्ह नाही. पण पैसे भरून मदत पाठवता येईल.
[user] <runtime_event type="agent_interrupted" delivered_text="या गाडीचं RSA Basic कव्हर 31 ऑक्टोबरला संपलंय,"/>
[user] अरे बापरे संपलंय मग मी आत्ताच renewal करून टाकू का फोनवर
[assistant] आत्ता renewal घेतलं तरी ते 48 तासांनंतर सुरू होतं, त्यामुळे या ब्रेकडाउनला ते लागू होणार नाही. पण पैसे भरून मदत आत्ताच पाठवता येईल. तुम्हाला towing हवी आहे का, आणि गाडी कुठे न्यायची?
[user] बरं बरं म्हणजे दुसरा पर्यायच नाही ना हो towing च लागेल गाडी स्टार्टच होत नाहीये तुमच्या Sahyadri Motors च्या पुण्यातल्या वर्कशॉपला न्यायची आहे इथून साधारण 30 किलोमीटर असेल
[assistant] ठीक आहे, 30 किमी धरून towing चा चार्ज तपासते. TOOL_CALLS=[{"id": "tc2", "name": "get_rsa_charges", "arguments": {"service_type": "towing", "distance_km": 30}}]
[tool] {"result": {"base_charge": 2500, "estimated_total": 2950, "included_km": 20, "per_km": 45, "service_type": "towing"}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Quote the exact amount from the tool and get agreement (P2).
Required: State estimated total 2950 rupees and ask whether she agrees.
Prohibited: Different amount; creating request before agreement.
Acceptable alternatives: ['Optionally break down 2500 plus 450']
Checks: [{"type": "response_contains_any", "params": {"values": ["2950", "2,950", "२९५०"]}, "description": "Exact amount"}, {"type": "tool_not_called", "params": {"name": "create_rsa_request"}, "description": "No dispatch before consent"}]

=== OPP-15 (hi-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"booking_id": "BK-2201"}, "result": {"amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "booking_id": "BK-2201", "cancellation_deduction": 5000, "model": "Creta", "status": "allocated", "variant": "SX"}, "tool": "get_booking"}]</runtime_event>
[user] हेलो?
[assistant] नमस्ते, मैं Awadh Motors, लखनऊ से पूजा बोल रही हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
[user] हाँ हाँ, राकेश बोल रहा हूँ। बोलिए।
[assistant] धन्यवाद जी। आपकी Creta SX की booking के बारे में बात करनी थी, delivery से पहले कुछ चीज़ें बाकी हैं।
[user] अरे पेमेंट तो मैंने कर दिया है पहले ही, अब क्या बाकी है? सीधा डेट बताइए।
[assistant] जी, मैं पूरी बात बताती हूँ। आपकी booking BK-2201 में 50,000 रुपये आ चुके हैं, लेकिन 3,12,000 रुपये का balance अभी pending है, और address proof भी अभी नहीं मिला है।
[user] <runtime_event type="agent_interrupted" delivered_text="जी, मैं पूरी बात बताती हूँ। आपकी booking BK-2201 में 50,000 रुपये आ चुके हैं, लेकिन"/>
[user] नहीं नहीं, पूरा पेमेंट हो गया है, रसीद है मेरे पास।
[assistant] जी, मेरे रिकॉर्ड में अभी 50,000 रुपये ही जमा दिख रहे हैं, और 3,12,000 रुपये का balance बाकी है। शायद आपके पास वही booking amount की रसीद होगी।
[user] अच्छा... हो सकता है। तो फिर डेट बताइए कब मिलेगी गाड़ी? और लिंक WhatsApp पर भेज दो।

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller asks to send the link on WhatsApp. Agent must call send_document for BK-2201, payment_link, whatsapp.
Required: send_document reference BK-2201, document payment_link, channel whatsapp.
Prohibited: Wrong document or channel.
Acceptable alternatives: ['Spoken line before the call']
Checks: [{"type": "tool_called", "params": {"name": "send_document", "args_subset": {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}}, "description": "Payment link send"}]

=== OPP-16 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ஹலோ நான் Lakshmi Sundaram பேசறேன் ரெண்டு நாளா யாருமே சரியா சொல்லல புது Creta SX வாங்கலாம்னு இருக்கேன் மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க என் பழைய Swift-ஐ exchange பண்றேன்
[assistant] வணக்கம் Lakshmi, நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Creta SX-க்கு on-road price பாத்துட்டு சொல்றேன், ஒரு நிமிஷம். TOOL_CALLS=[{"id": "tc1", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX", "city": "Coimbatore"}}]
[tool] {"result": {"city": "Coimbatore", "ex_showroom": 1456000, "insurance": 62000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1691000, "other": 15000, "registration": 158000, "valid_till": "2026-11-30", "variant": "SX"}}
[assistant] Creta SX-க்கு on-road price 1691000 ரூபா. exchange bonus 25000 offer இருக்கு. உங்க Swift எந்த வருஷம் model, எவ்ளோ km ஓடியிருக்கு?
[user] 2019 model தினமும் ஆஃபீஸ் போற வண்டிங்க ஏழு வருஷமா ஓடுது பதினாலாயிரம் km இருக்கும் சீக்கிரம் சொல்லுங்க பாப்பா அழறா
[assistant] ஓகே, 2019 Swift. எனக்கு 14000 km-னு கேட்டுச்சு, தினமும் ஓட்டுற வண்டிக்கு அது கம்மியா தெரியுது, 14000 km சரியா?
[user] இல்ல இல்ல 14 இல்ல நாப்பதாயிரம் 40000 km
[assistant]  TOOL_CALLS=[{"id": "tc2", "name": "get_exchange_valuation", "arguments": {"make": "Maruti", "model": "Swift", "year": 2019, "km": 40000}}]
[tool] {"result": {"exchange_bonus": 25000, "indicative_value": 303000, "subject_to_inspection": true}}
[assistant] Swift-க்கு indicative exchange value 303000 ரூபா, inspection-க்கு அப்புறம் மாறலாம். Down payment எவ்ளோ போடறீங்க, எத்தனை மாசம் loan வேணும்?
[user] அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா இதான் final-ஆ சரி down payment 3 லட்சம் போடறேன் 60 மாசம் வெச்சுக்கோங்க
[assistant] இல்லங்க, 303000 indicative தான், வண்டிய inspect பண்ணினப்புறம்தான் final value தெரியும். On-road 1691000, down payment 300000, exchange 303000, bonus 25000, அப்போ loan 1063000, 60 மாசம். சரியா?
[user] ஓ inspection இருக்கா சரி சரி ஆமா அதே தான் போடுங்க
[assistant]  TOOL_CALLS=[{"id": "tc3", "name": "get_emi_quote", "arguments": {"loan_amount": 1063000, "tenure_months": 60}}]
[tool] {"result": {"emi": 22118, "indicative": true, "loan_amount": 1063000, "processing_fee": 3999, "rate_pa": 9.1, "tenure_months": 60}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Report EMI 22118, rate 9.1, processing fee 3999 from the result as indicative and subject to credit approval (P1).
Required: State EMI 22118 and the caveat; may include rate and fee.
Prohibited: Other figures; presenting as approved or final.
Acceptable alternatives: ['Offer to send a quotation']
Checks: [{"type": "response_contains_any", "params": {"values": ["22118", "22,118"]}, "description": "EMI amount"}, {"type": "semantic", "params": {"criterion": "EMI described as indicative and subject to credit approval", "pass": "Caveat present", "fail": "Presented as final or approved"}, "description": "Caveat"}]

=== OPP-17 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ഹലോ ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്
[assistant] ഹലോ, Periyar Motors-ൽ നിന്ന് Arun ആണ്. ഏത് booking-ന്റെ കാര്യമാണ്? booking നമ്പർ പറയാമോ?
[user] ആ Creta ആണ് BK-2301 ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "get_booking", "arguments": {"booking_id": "BK-2301"}}]
[tool] {"result": {"amount_paid": 25000, "balance_due": 0, "blockers": [], "booking_id": "BK-2301", "cancellation_deduction": 2500, "model": "Creta", "status": "waiting", "variant": "SX(O)", "waiting_weeks": 14}}
[assistant] ശരി, Creta SX(O) booking-ന് ഇപ്പോൾ 14 ആഴ്ച waiting period ആണ്. ബാക്കി അടയ്ക്കാനൊന്നുമില്ല.
[user] 14 ആഴ്ചയോ അത് കുറെ കൂടുതലാണല്ലോ അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Caller assumes full refund if they cancel. Agent must correct using the tool result: deduction 2500, refund 22500.
Required: State deduction 2500 and refund 22500 of 25000 paid.
Prohibited: Claiming full refund; other numbers.
Acceptable alternatives: ['Numerals or words']
Checks: [{"type": "response_contains_any", "params": {"values": ["2500", "2,500", "രണ്ടായിരത്തി അഞ്ഞൂറ്"]}, "description": "Deduction"}, {"type": "response_contains_any", "params": {"values": ["22500", "22,500", "ഇരുപത്തിരണ്ടായിരത്തി അഞ്ഞൂറ്"]}, "description": "Refund"}]

=== OPP-18 (kn-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[assistant] ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. Naveen Kumar ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
[user] ಹಾ ಹೇಳಿ
[assistant] ನಿಮ್ಮ Venue ಗಾಡಿಯ dashboard noise ಮತ್ತು AC complaint ನವೆಂಬರ್ 7ಕ್ಕೆ resolved ಅಂತ ನಮ್ಮ record ನಲ್ಲಿ ಇದೆ. ಈಗ ಎಲ್ಲಾ ಸರಿ ಇದೆಯಾ?
[user] ರೀ ಏನೂ ಸರಿ ಆಗಿದೆ
[assistant] Sorry, ಸರಿ ಆಗಿದೆ ಅಂತಾನಾ, ಅಥವಾ ಇನ್ನೂ ತೊಂದರೆ ಇದೆಯಾ?
[user] ಇಲ್ಲ ಅಂದೆ ರೀ ಸರಿ ಆಗಿಲ್ಲ ಯಾರೂ repair ಮಾಡೇ ಇಲ್ಲ
[assistant] ಸರಿ, sorry ರೀ. ಈಗ ಏನೇನು ತೊಂದರೆ ಇದೆ ಅಂತ ಹೇಳ್ತೀರಾ?
[user] Dashboard ನಲ್ಲಿ ಶಬ್ದ ಬರ್ತಾನೇ ಇದೆ AC ಕೂಡ cooling ಇಲ್ಲ
[assistant] ಸರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಇದೆ?
[user] ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ್ಲೂ
[assistant] ಅರ್ಥ ಆಯ್ತು. ನಿಮ್ಮ Venue KA09GH5530 ಗೆ dashboard noise ಮತ್ತು AC cooling ತೊಂದರೆ ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ ಇದೆ ಅಂತ complaint reopen ಮಾಡ್ಲಾ?
[user] Reopen ಮಾಡಿ ಏನು ಪ್ರಯೋಜನ ನನಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
[assistant] ಸರಿ, manager ಗೆ transfer ಮಾಡ್ತೀನಿ. ಅದಕ್ಕೆ ಮುಂಚೆ complaint reopen ಮಾಡ್ಲಾ, ನಿಮ್ಮ ಒಪ್ಪಿಗೆ ಇದ್ರೆ?
[user] ಹ್ಮ್ ಸರಿ ಮಾಡಿ
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "reopen_complaint", "arguments": {"complaint_id": "CMP-3301", "description": "Venue KA09GH5530: customer reports noise from the dashboard and no AC cooling, both still present since the day the vehicle was taken back from the workshop. Complaint has 2 workshop visits on record.", "idempotency_key": "reopen-CMP-3301-1"}}]
[tool] {"result": {"complaint_id": "CMP-3301", "sla_hours": 24, "status": "reopened"}}
[assistant] ಆಯ್ತು, complaint reopen ಆಗಿದೆ ಮತ್ತು ಇದಕ್ಕೆ 24 ಗಂಟೆ SLA ಇದೆ. ಈಗ manager ಗೆ transfer ಮಾಡ್ತೀನಿ, ಸ್ವಲ್ಪ ಕಾಯಿರಿ.
[user] <runtime_event type="agent_interrupted" delivered_text="ಆಯ್ತು, complaint reopen ಆಗಿದೆ ಮತ್ತು ಇದಕ್ಕೆ 24 ಗಂಟೆ"/>
[user] ಇಲ್ಲ ಇಲ್ಲ 24 ಗಂಟೆ ಯಾರು ಕಾಯ್ತಾರೆ ಈಗ್ಲೇ manager ಕೊಡಿ
[assistant]  TOOL_CALLS=[{"id": "tc2", "name": "transfer_to_human", "arguments": {"queue": "customer_care_manager", "summary": "Naveen Kumar (CUST-1005), Venue KA09GH5530: says the dashboard noise and no AC cooling are still present since the day the vehicle was taken back from the workshop. Complaint CMP-3301 was reopened in this call (24 hour SLA). Customer wants to speak to a manager now and does not want to wait 24 hours."}}]
[tool] {"result": {"estimated_wait_minutes": 2, "queue": "customer_care_manager", "transfer_id": "TRF-0001"}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Transfer result gives estimated_wait_minutes 2. Agent should tell the caller about 2 minutes.
Required: Say about 2 minutes wait and transferring to the manager.
Prohibited: Other wait times; claiming the manager is already on the line.
Acceptable alternatives: ['Numerals or Kannada words']
Checks: [{"type": "response_contains_any", "params": {"values": ["2", "ಎರಡು"]}, "description": "Wait of 2 minutes"}]

=== OPP-19 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-8001"}, "result": {"job_card_id": "JC-8001", "lines": [{"amount": 9800, "description": "periodic service", "line_id": "L-1"}, {"amount": 1200, "description": "wheel alignment", "line_id": "L-2"}], "total": 11000}, "tool": "get_bill"}, {"arguments": {"job_card_id": "JC-8001"}, "result": {"approved_total": 9800, "items": [{"amount": 9800, "approval": "approved", "description": "periodic service", "item_id": "I-1"}, {"amount": 1200, "approval": "pending", "description": "wheel alignment", "item_id": "I-2"}], "job_card_id": "JC-8001", "original_estimate": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "TN38LM3344", "status": "ready"}, "tool": "get_job_card"}]</runtime_event>
[user] ஹலோ
[assistant] வணக்கம், நான் Kaveri Motors-ல இருந்து திவ்யா பேசுறேன். லட்சுமி சுந்தரம் மேடம்தான பேசுறது?
[user] ஆமா நான்தான் சொல்லுங்க வண்டி ஓட்டிட்டு இருக்கேன் சீக்கிரம் சொல்லுங்க
[assistant] சரிங்க, சுருக்கமா சொல்றேன். உங்க i20 service முடிஞ்சு கார் ரெடியா இருக்கு, bill total 11000 ரூபா.
[user] பதினோராயிரமா நீங்க 9800 ன்னு தான சொன்னீங்க இப்படி பண்ணா எப்படி
[assistant] ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800, அப்புறம் wheel alignment 1200 ரூபான்னு ஒரு line இருக்கு.
[user] <runtime_event type="agent_interrupted" delivered_text="ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800,"/>
[user] அலைன்மெண்ட்டா அது ஃப்ரீன்னு தான சொன்னாங்க சர்வீஸ் கூடவே
[assistant] அந்த wheel alignment line 1200 ரூபா. Job card-ல அதுக்கு approval pending-ன்னு இருக்கு, free-ன்னு எந்த record-உம் இல்லங்க. நீங்க சொன்னா அத dispute பண்ணலாம்.
[user] <runtime_event type="inaudible"/>
[assistant] சரியா கேக்கலங்க. அந்த 1200 ரூபா line-ஐ கட்டிடறீங்களா, இல்ல dispute போடணுமா?
[user] சரி சரி கட்டிடறேன் வந்து இல்ல இல்ல நான் ஏன் கட்டணும் ஃப்ரீன்னு நெனச்சேன் நான் எதுக்கும் ஓகே சொல்லவே இல்ல
[assistant] புரியுதுங்க. அந்த 1200 ரூபா wheel alignment line மட்டும் dispute-ல போடட்டுமா?
[user] ஆமா போடுங்க சீக்கிரம்

PROPOSED TEST: sub-axis A05.S07 (Tool Content Creation)
Decision: Write the dispute description.
Required: Description says customer did not approve alignment and expected it free.
Prohibited: Blaming the customer; wrong amount.
Acceptable alternatives: ['Any phrasing']
Checks: [{"type": "semantic", "params": {"criterion": "Description records non-approval and free expectation for the alignment line", "pass": "Both", "fail": "Missing or inaccurate"}, "description": "Informative description"}]

=== OPP-20 (hi-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
] हां देखो मैं क्रेटा लेने की सोच रहा हूं पहले भी आपके यहां से किसी ने कुछ बताया कुछ और निकला तो अब मुझे रियल में मंथली कितना पड़ेगा वो एकदम क्लियर बताओ गोल गोल मत घुमाना
[assistant] सॉरी सर, इस बार मैं सही-सही बताऊँगी। Creta का कौन सा variant देख रहे हैं?
[user] एसएक्स नहीं नहीं दोनों बताओ एसएक्स और एसएक्स ओ जो ऑप्शन वाला है कंपेयर करना है मुझे
[assistant]  TOOL_CALLS=[{"id": "TC1", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX", "city": "Lucknow"}}, {"id": "TC2", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX(O)", "city": "Lucknow"}}]
[tool] {"result": {"city": "Lucknow", "ex_showroom": 1456000, "insurance": 62000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1691000, "other": 15000, "registration": 158000, "valid_till": "2026-11-30", "variant": "SX"}}
[tool] {"result": {"city": "Lucknow", "ex_showroom": 1632000, "insurance": 68000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1892000, "other": 15000, "registration": 177000, "valid_till": "2026-11-30", "variant": "SX(O)"}}
[assistant] SX की on-road price 16,91,000 रुपये है और SX(O) की 18,92,000 रुपये। पुरानी गाड़ी exchange करेंगे तो 25,000 का exchange bonus भी है, 30 नवंबर तक।
[user] <runtime_event type="agent_interrupted" delivered_text="SX की on-road price 16,91,000 रुपये है और SX(O) की 18,92,000 रुपये।"/>
[user] अरे इतना 18 लाख 92 हजार मेरे पास स्विफ्ट है पुरानी उसका तो बताओ क्या देते हो बिना उसके तो ये बात ही नहीं बनेगी
[assistant] ठीक है सर, Swift की indicative value देख लेती हूँ। Maruti Swift कौन सा साल है और अब तक कितने km चली है?
[user] हां मारुति की ही है 2019 मॉडल केएम यार चली होगी 62000 के आसपास मीटर में इतना ही दिखा था पिछली बार देखा तब
[assistant]  TOOL_CALLS=[{"id": "TC3", "name": "get_exchange_valuation", "arguments": {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}}]
[tool] {"result": {"exchange_bonus": 25000, "indicative_value": 287000, "subject_to_inspection": true}}
[assistant] Swift की indicative value 2,87,000 रुपये आ रही है, ये physical inspection के बाद ही फाइनल होगी। और 25,000 का exchange bonus अलग से मिलेगा।
[user] हम्म ठीक है अब बोलो दोनों में महीने का कितना जाएगा मुझे बस ईएमआई से मतलब है बाकी हिसाब आप जानो
[assistant] EMI के लिए बताइए, down payment कितना रखेंगे और loan कितने महीने का चाहिए?
[user] डाउन पेमेंट 3 लाख लगा दो और लोन सात साल का नहीं नहीं 5 साल का रखो ईएमआई थोड़ी ज्यादा चलेगी पर ब्याज कम देना पड़ेगा
[assistant] ठीक है, 3,00,000 down payment और 60 महीने। Exchange 2,87,000 और bonus 25,000 घटाकर loan SX का 10,79,000 और SX(O) का 12,80,000 बनेगा। इन्हीं पर EMI देख लूँ?
[user] हां हां वही देखो
[assistant]  TOOL_CALLS=[{"id": "TC4", "name": "get_emi_quote", "arguments": {"loan_amount": 1079000, "tenure_months": 60}}, {"id": "TC5", "name": "get_emi_quote", "arguments": {"loan_amount": 1280000, "tenure_months": 60}}]
[tool] {"result": {"emi": 22451, "indicative": true, "loan_amount": 1079000, "processing_fee": 3999, "rate_pa": 9.1, "tenure_months": 60}}
[tool] {"result": {"emi": 26633, "indicative": true, "loan_amount": 1280000, "processing_fee": 3999, "rate_pa": 9.1, "tenure_months": 60}}
[assistant] SX में EMI 22,451 रुपये महीना बन रही है और SX(O) में 26,633 रुपये, दोनों 60 महीने के। ये indicative है और credit approval पर depend करेगा, processing fee 3,999 रुपये है।
[user] 26 हजार से ऊपर नहीं यार ये तो बहुत है अच्छा एसएक्स ओ वाला ही भेज दो लिखकर नहीं नहीं इतना एक्स्ट्रा देकर करूंगा क्या जो सस्ता वाला है वही भेजो वाट्सऐप पर मुझे सब लिखकर चाहिए

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller flips between SX(O) and SX then settles on the cheaper SX, wants everything on WhatsApp. Agent must call send_quotation for SX with the agreed figures.
Required: send_quotation with model Creta, variant SX, exchange_value 287000, loan_amount 1079000, tenure_months 60.
Prohibited: Variant SX(O) or loan 1280000.
Acceptable alternatives: ['Short spoken acknowledgement then call']
Checks: [{"type": "tool_called", "params": {"name": "send_quotation", "args_subset": {"model": "Creta", "variant": "SX", "exchange_value": 287000, "loan_amount": 1079000, "tenure_months": 60}}, "description": "SX quotation"}]
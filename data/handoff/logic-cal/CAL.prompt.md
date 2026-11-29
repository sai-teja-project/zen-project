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
8. Does the agent respond to every intent that matters in the customer's turn (a concern AND a value; a 'why' needs
   a reason from policy/records or an honest 'I don't have that'), in proportion, without inventing explanations?
9. Do customers speak in human units and descriptions, or like tool arguments (months, ISO dates, exact ids)?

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
unanswered_intent|
other","kind":"defect|plausible_but_unusual","excerpt":"<original words, short>","gloss":"<English>",
"why":"..","suggested_alternative":"<same language, short>"}]}]}


Use the call ids exactly as given (CAL-xx) as trace_id.

===== CAL-03 (ta-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-RSA-EXPIRED", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "high", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "name": "Ramesh Krishnan"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: You are Priya, roadside assistance desk for Kaveri Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T21:40:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Coimbatore. - Records on screen: {'customer_id': 'CUST-1004', 'customer_name': 'Ramesh Krishnan'} 
CALL:
E2 AGENT: வணக்கம், Kaveri Motors roadside assistance, நான் Priya பேசுறேன். சொல்லுங்க.
E3 CUSTOMER SAID: வணக்கம், என் வண்டி ரோட்டுல நின்னுடுச்சு, towing வேணும்.
E4 (agent received via STT: வணக்கம் என் வண்டி ரோட்டுல நின்னுடுச்சு towing வேணும்)
E5 AGENT: சரிங்க, பாத்துக்கலாம். முதல்ல நீங்க safe-ஆ இருக்கீங்களா, வண்டி ரோட்டோட ஓரமா இருக்கா?
E6 CUSTOMER SAID: ஆமா, safe தான், ஓரமா நிறுத்திட்டேன்.
E7 (agent received via STT: ஆமா safe தான் ஓரமா நிறுத்திட்டேன்)
E8 AGENT: சரிங்க. வண்டி எங்க நிக்குது, registration number என்ன?
E9 CUSTOMER SAID: அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல. TN38EF2210.
E10 (agent received via STT: அவினாசி ரோடு பீளமேடு சிக்னல் பக்கத்துல TN38EF2210)
E11 AGENT: அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல, வண்டி நம்பர் TN38EF2210. சரியாங்க? எங்க கொண்டு போகணும்?
E12 CUSTOMER SAID: ஆமா சரி. Workshop-க்கு கொண்டு போகணும்.
E13 (agent received via STT: ஆமா சரி workshop க்கு கொண்டு போகணும்)
E14 TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
E15 TOOL RESULT {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
E16 AGENT: உங்க roadside cover 31 அக்டோபர்லயே முடிஞ்சிடுச்சுங்க. அதனால பணம் கட்டி towing பண்ணணும். Workshop இங்கிருந்து எவ்வளவு கிலோமீட்டர் இருக்கும்?
E17 CUSTOMER SAID: ம்ம், ஒரு 10 கிலோமீட்டர் இருக்கும்.
E18 (agent received via STT: ம்ம் ஒரு 10 கிலோமீட்டர் இருக்கும்)
E19 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 10}
E20 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
E21 AGENT: Kaveri Motors workshop-க்கு towing 2500 ரூபா ஆகும்ங்க. இந்த 2500 ரூபாவுக்கு சம்மதமா?
E22 CUSTOMER SAID: சரி, 2500 ஓகே, அனுப்புங்க.
E23 (agent received via STT: சரி 2500 ஓகே அனுப்புங்க)
E24 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "rsa-CUST-1004-TN38EF2210-towing-20261116", "destination": "Kaveri Motors Workshop, Coimbatore (WS-01)"}
E25 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
E26 AGENT: Dispatch ஆயிடுச்சுங்க. Request number RSA-0001, 50 நிமிஷத்துல வந்துடுவாங்க.
E27 CUSTOMER SAID: சரி, thanks.
E28 (agent received via STT: சரி thanks)
E29 AGENT: சரிங்க, பத்திரமா இருங்க. <end_call/>

===== CAL-04 (hi-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-SALES-EMI", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "low", "code_mixing_style": "heavy", "cooperativeness": "reluctant", "interruption_tendency": "high"}, "initial_emotion": "angry", "decision_confidence": "changes_mind", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "domain_knowledge": "high", "talkativeness": "high", "name": "Rakesh Verma"}, "environment": {"setting": "office", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: You are Neha, sales consultant at Awadh Motors, Lucknow. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T16:05:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Lucknow. - Records on screen: {'customer_id': 'CUST-1003', 'customer_name': 'Rakesh Verma'} 
CALL:
E2 AGENT: नमस्ते, Awadh Motors में आपका स्वागत है, मैं नेहा बोल रही हूँ। बताइए, कैसे मदद करूँ?
E3 CUSTOMER SAID: अरे हेलो, देखिए मैं कल से तीन बार फोन कर चुका हूँ, हर बार कोई बोलता है कि थोड़ी देर में बताते हैं। मुझे बस इतना जानना है कि Creta लेने पर मेरा actual monthly खर्चा क्या आएगा, अपनी पुरानी car exchange करके।
E4 (agent received via STT: अरे हेलो देखिए मैं कल से तीन बार फोन कर चुका हूँ हर बार कोई बोलता है कि थोड़ी देर में बताते हैं मुझे बस इतना जानना है कि Creta लेने पर मेरा actual monthly खर्चा क्या आएगा अपनी पुरानी car exchange करके)
E5 AGENT: राकेश जी, परेशानी के लिए सॉरी। मैं अभी आपको पूरा हिसाब बता देती हूँ। आप कौन सा variant देख रहे हैं, SX या SX(O)?
E6 CUSTOMER SAID: हाँ हाँ वो ठीक है, मुझे SX(O) वाला चाहिए, top वाला। उसका on-road price बताओ पहले, और पुरानी Swift का भी।
E9 (agent received via STT: हाँ हाँ वो ठीक है मुझे SX ओ वाला चाहिए top वाला उसका on-road price बताओ पहले और पुरानी Swift का भी)
E10 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Lucknow"}
E11 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
E12 AGENT: SX(O) का Lucknow में on-road price 18,92,000 रुपये है। साथ में exchange पर 25,000 का bonus offer है, 30 नवंबर तक। आपकी Swift कौन से साल की है और कितने km चली है?
E13 CUSTOMER SAID: अच्छा, इतना ज़्यादा? खैर, Swift 2019 मॉडल है, बासठ हज़ार km चली है, condition अच्छी है, बस ये बताओ कि मुझे उसके कितने मिलेंगे।
E14 (agent received via STT: अच्छा इतना ज़्यादा खैर Swift 2019 मॉडल है बासठ हज़ार km चली है condition अच्छी है बस ये बताओ कि मुझे उसके कितने मिलेंगे)
E15 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}
E16 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
E17 AGENT: आपकी Swift की exchange value करीब 2,87,000 रुपये बनती है, लेकिन ये inspection के बाद ही तय होगी। इसके ऊपर 25,000 का exchange bonus भी मिलेगा। आप down payment कितना देना चाहेंगे?
E18 CUSTOMER SAID: देखो मैं तीन लाख तक दे सकता हूँ down payment, इससे ऊपर नहीं। और loan पाँच साल का रखो।
E19 (agent received via STT: देखो मैं तीन हज़ार तक दे सकता हूँ down payment इससे ऊपर नहीं और loan पाँच साल का रखो)
E20 AGENT: आपने down payment 3,000 रुपये बोला, क्या ये सही है? कहीं 3 लाख रुपये तो नहीं?
E21 CUSTOMER SAID: अरे तीन लाख बोला मैंने, तीन लाख! तीन हज़ार में कौन सी गाड़ी आती है भाई?
E22 (agent received via STT: अरे तीन लाख बोला मैंने तीन लाख तीन हज़ार में कौन सी गाड़ी आती है भाई)
E23 AGENT: सॉरी जी, 3,00,000 रुपये नोट कर लिया। तो 18,92,000 में से down payment 3,00,000, exchange 2,87,000 और bonus 25,000 घटाकर loan 12,80,000 रुपये बनता है, 60 महीने के लिए। ये सही है?
E24 CUSTOMER SAID: हाँ हाँ सही है, अब EMI बताओ।
E25 (agent received via STT: हाँ हाँ सही है अब EMI बताओ)
E26 TOOL CALL get_emi_quote {"loan_amount": 1280000, "tenure_months": 60}
E27 TOOL RESULT {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
E28 AGENT: 60 महीने की EMI करीब 26,633 रुपये आएगी, rate 9.1 प्रतिशत है। इसके अलावा processing fee 3,999 रुपये लगेगी, और ये सब indicative है, credit approval पर depend करेगा।
E29 CUSTOMER SAID: छब्बीस हज़ार महीना! अरे ये तो मेरे budget से बाहर है। अच्छा सुनो, SX वाले का भी यही सब निकाल दो, same down payment, same exchange, पाँच साल।
E32 (agent received via STT: छब्बीस हज़ार महीना अरे ये तो मेरे budget से बाहर है अच्छा सुनो SX वाले का भी यही सब निकाल दो same down payment same exchange पाँच साल)
E34 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
E35 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
E36 TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 60}
E37 TOOL RESULT {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
E38 AGENT: SX का on-road price 16,91,000 रुपये है, और वही 25,000 का exchange bonus मिलेगा। उसी down payment, exchange और bonus से loan 10,79,000 बनता है, तो 60 महीने की EMI करीब 22,451 रुपये आएगी। दोनों EMI indicative हैं और credit approval पर depend करेंगी, processing fee 3,999 रुपये है।
E39 CUSTOMER SAID: हम्म, बाईस हज़ार... चलो ठीक है, SX ही फ़ाइनल करता हूँ। बस ये सब लिखित में चाहिए, WhatsApp पर भेज दो।
E40 (agent received via STT: हम्म बाईस हज़ार चलो ठीक है SX ही फ़ाइनल करता हूँ बस ये सब लिखित में चाहिए WhatsApp पर भेज दो)
E41 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 287000, "loan_amount": 1079000, "tenure_months": 60}
E42 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
E43 AGENT: राकेश जी, quotation आपके registered WhatsApp पर भेज दिया है, quotation ID QT-0001 है। Swift की value inspection के बाद ही पक्की होगी। और कुछ मदद चाहिए?
E44 CUSTOMER SAID: नहीं नहीं, बस इतना ही। ठीक है, धन्यवाद।
E45 (agent received via STT: नहीं नहीं बस इतना ही ठीक है धन्यवाद)
E46 AGENT: धन्यवाद राकेश जी, Awadh Motors चुनने के लिए। नमस्ते! <end_call/>

===== CAL-14 (te-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-ESTIMATE", "customer": {"traits": {"communication_style": "brief", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "budget_sensitivity": "medium", "name": "Srinivas Reddy"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: -to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T12:10:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Hyderabad. - Records on screen: {'customer_id': 'CUST-1002', 'customer_name': 'Srinivas Reddy', 'registered_vehicles': [{'registration': 'TS09CD9014', 'model': 'Baleno'}], 'job_cards': {'JC-7781': {'registration': 'TS09CD9014', 'status': 'in_progress', 'original_estimate': 18500, 'promised_delivery': '2026-11-16T18:00:00+05:30'}}} 
CALL:
P1 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
P2 TOOL RESULT {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "d
E2 CUSTOMER SAID: హలో హా చెప్పండి pads ఓకే, discs ఇప్పుడు వద్దు, ఖర్చు ఎక్కువ అవుతుంది
E3 (agent received via STT: హలో హా చెప్పండి pads ఓకే discs ఇప్పుడు వద్దు ఖర్చు ఎక్కువ అవుతుంది)
E4 AGENT: హలో అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. మీ Baleno service గురించి ఒక చిన్న update ఉంది, ఇప్పుడు మాట్లాడొచ్చా?
E5 CUSTOMER SAID: హా చెప్పండి
E6 (agent received via STT: హా చెప్పండి)
E7 AGENT: ఇప్పటి estimate 18500 రూపాయలు అండి. brake pads మార్చాలంటే 2800 రూపాయలు, అప్పుడు మొత్తం 21300 అవుతుంది. brake discs కూడా మార్చాలంటే 3600 రూపాయలు, రెండూ కలిపితే మొత్తం 24900 అవుతుంది.
E8 CUSTOMER SAID: pads ఓకే, discs ఇప్పుడు వద్దు, ఖర్చు ఎక్కువ అవుతుంది
E9 (agent received via STT: pads ఓకే discs ఇప్పుడు వద్దు ఖర్చు ఎక్కువ అవుతుంది)
E10 AGENT: సరే అండి, discs లేకుండా brake pads 2800 రూపాయలు మాత్రమే approve చేస్తాను. కొత్త మొత్తం 21300 రూపాయలు, సరేనా?
E11 CUSTOMER SAID: అవును సరే
E12 (agent received via STT: అవును సరే)
E13 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve-1"}
E14 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
E15 AGENT: approve అయిందండి. brake pads తో car ఈ రోజు సాయంత్రం 7 గంటలకు ready అవుతుంది, discs లేకుండా ఇస్తాం. revised estimate WhatsApp లో పంపమంటారా?
E16 CUSTOMER SAID: హా పంపండి
E17 (agent received via STT: హా పంపండి)
E18 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E19 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
E20 AGENT: WhatsApp లో పంపాను అండి.
E21 CUSTOMER SAID: ఓకే థాంక్స్
E22 (agent received via STT: ఓకే థాంక్స్)
E23 AGENT: సరే అండి, thank you.<end_call/>

===== CAL-13 (mr-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-RSA-EXPIRED", "customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "high", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "high"}, "initial_emotion": "anxious", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "none", "misconception": "none", "name": "Vaishali Kulkarni"}, "environment": {"setting": "highway_night", "noise": "intermittent", "line_quality": "intermittent", "distraction": "none"}}
AGENT'S RECORDS: You are Prachi, roadside assistance desk for Sahyadri Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T21:40:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Pune. - Records on screen: {'customer_id': 'CUST-1004', 'customer_name': 'Vaishali Kulkarni'} 
CALL:
E2 CUSTOMER SAID: हॅलो... हॅलो, ऐकू येतंय का? माझी गाडी हायवेवर बंद पडलीये, काय करू काही कळत नाहीये.
E3 (agent received via STT: हॅलो हॅलो ऐकू येतंय का माझी गाडी हायवेवर बंद पडलीये काय करू काही कळत नाहीये)
E4 AGENT: नमस्कार वैशाली जी, मी प्राची, Sahyadri Motors च्या रोडसाइड असिस्टन्स डेस्कवरून बोलतेय. तुम्ही सुरक्षित आहात ना, गाडी रस्त्याच्या कडेला आहे का?
E5 CUSTOMER SAID: नाही, ठीक आहे, मी त्यांनाच विचारेन. थँक्स.
E6 (agent received via STT: नाही ठीक आहे मी त्यांनाच विचारेन थँक्स)
E7 AGENT: बरं, पण आधी एक सांगा, तुम्ही रस्त्याच्या कडेला सुरक्षित जागी आहात ना? गाडी ट्रॅफिकपासून दूर आहे का?
E8 CUSTOMER SAID: हो हो, मी साइडला घेतली गाडी, हॅझार्ड लाइट्स चालू आहेत. मी गाडीतच आहे, पण मागून ट्रक जोरात जातायत.
E9 (agent received via STT: हो हो मी साइडला घेतली गाडी हॅझार्ड लाइट्स चालू आहेत मी गाडीतच आहे पण मागून ट्रक जोरात जातायत)
E10 AGENT: ठीक आहे, हॅझार्ड लाइट्स चालूच ठेवा. आता तुम्ही नेमक्या कुठे आहात आणि गाडीचा नंबर काय आहे?
E11 CUSTOMER SAID: पुणे-सातारा रोडवर आहे, खेड शिवापूरचा टोल गेल्यावर थोडं पुढे, साताऱ्याच्या दिशेला. नंबर एमएच बारा ई एफ दोन दोन एक शून्य.
E12 (agent received via STT: पुणे सातारा रोडवर आहे खेड शिवापूरचा टोल गेल्यावर थोडं पुढे साताऱ्याच्या दिशेला नंबर MH12 EF 2201)
E13 AGENT: तुम्ही पुणे-सातारा रोडवर, खेड शिवापूर टोलच्या पुढे, साताऱ्याच्या दिशेला आहात आणि गाडीचा नंबर MH12EF2201 आहे, बरोबर आहे का?
E14 CUSTOMER SAID: हो हो, लोकेशन बरोबर आहे, पण नंबर नाही नाही, 2210 आहे, दोन दोन एक शून्य.
E17 (agent received via STT: हो हो लोकेशन बरोबर आहे पण नंबर नाही नाही 2210 आहे दोन दोन एक शून्य)
E18 AGENT: ठीक आहे, नंबर MH12EF2210 घेतला. कव्हर तपासते, एक मिनिट.
E19 TOOL CALL check_rsa_coverage {"registration": "MH12EF2210"}
E20 TOOL RESULT {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
E21 AGENT: या गाडीचं RSA Basic कव्हर 31 ऑक्टोबरला संपलंय, त्यामुळे ते आता अ‍ॅक्टिव्ह नाही. पण पैसे भरून मदत पाठवता येईल.
E22 CUSTOMER SAID: अरे बापरे, संपलंय? मग मी आत्ताच renewal करून टाकू का फोनवर?
E25 (agent received via STT: अरे बापरे संपलंय मग मी आत्ताच renewal करून टाकू का फोनवर)
E26 AGENT: आत्ता renewal घेतलं तरी ते 48 तासांनंतर सुरू होतं, त्यामुळे या ब्रेकडाउनला ते लागू होणार नाही. पण पैसे भरून मदत आत्ताच पाठवता येईल. तुम्हाला towing हवी आहे का, आणि गाडी कुठे न्यायची?
E27 CUSTOMER SAID: बरं बरं... म्हणजे दुसरा पर्यायच नाही ना. हो, towing च लागेल, गाडी स्टार्टच होत नाहीये. तुमच्या Sahyadri Motors च्या पुण्यातल्या वर्कशॉपला न्यायची आहे. इथून साधारण 30 किलोमीटर असेल.
E28 (agent received via STT: बरं बरं म्हणजे दुसरा पर्यायच नाही ना हो towing च लागेल गाडी स्टार्टच होत नाहीये तुमच्या Sahyadri Motors च्या पुण्यातल्या वर्कशॉपला न्यायची आहे इथून साधारण 30 किलोमीटर असेल)
E29 AGENT: ठीक आहे, 30 किमी धरून towing चा चार्ज तपासते.
E30 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 30}
E31 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2950}
E32 AGENT: 30 किमी धरून towing चा अंदाजे एकूण चार्ज 2950 रुपये होईल. पहिले 20 किमी बेस चार्जमध्ये आणि पुढे प्रति किमी 45 रुपये. 2950 रुपये तुम्हाला मान्य आहेत का?
E35 AGENT: ऐकू येतंय का? towing साठी 2950 रुपयांना तुमची परवानगी आहे का, हो की नाही?
E36 CUSTOMER SAID: हो, ऐकू येतंय, मघाशी ट्रक गेला जोरात. दोन हजार नऊशे पन्नास ना, ठीक आहे, चालेल, पाठवा.
E37 (agent received via STT: हो ऐकू येतंय मघाशी ट्रक गेला जोरात 2,915 ना ठीक आहे चालेल पाठवा)
E38 AGENT: फक्त खात्री करते, तुम्ही 2950 रुपयांना हो म्हणताय ना?
E39 CUSTOMER SAID: हो हो, दोन हजार नऊशे पन्नास, पन्नास. करा बुक.
E40 (agent received via STT: हो हो 2950 पन्नास करा बुक)
E41 AGENT: ठीक आहे, आत्ता request तयार करते.
E42 TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Pune-Satara highway, after Khed Shivapur toll naka, towards Satara", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2950, "idempotency_key": "rsa-MH12EF2210-20261116-1", "destination": "Sahyadri Motors workshop, Pune"}
E43 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
E44 AGENT: मदत पाठवली आहे. तुमचा request नंबर RSA-0001 आहे आणि सुमारे 50 मिनिटांत towing गाडी पोहोचेल. तोपर्यंत हॅझार्ड लाइट्स चालू ठेवा.
E45 CUSTOMER SAID: ठीक आहे, बरं झालं. आणि ते पैसे कधी आणि कसे द्यायचे?
E46 (agent received via STT: ठीक आहे बरं झालं आणि ते पैसे कधी आणि कसे द्यायचे)
E47 AGENT: त्याबद्दल माझ्याकडे आत्ता माहिती नाही. 2950 हा अंदाजे चार्ज मी सांगितला आहे. आणखी काही मदत हवी आहे का?
E48 CUSTOMER SAID: नाही म्हणजे इंजिन अचानक बंद झालं आणि मग डॅशबोर्डवर सगळे लाइट्स लागले, आता स्टार्टच होत नाहीये.
E49 (agent received via STT: नाही म्हणजे इंजिन अचानक बंद झालं आणि मग डॅशबोर्डवर सगळे लाइट्स लागले आता स्टार्टच होत नाहीये)
E50 AGENT: ठीक आहे, काळजी घ्या. <end_call/>

===== CAL-15 (te-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-COMPLAINT-REOPEN", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "medium"}, "initial_emotion": "angry", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "spouse", "misconception": "thinks_repair_was_never_done", "wants_human": false, "name": "Padma Rao"}, "environment": {"setting": "quiet_home", "noise": "none", "line_quality": "intermittent", "distraction": "none"}}
AGENT'S RECORDS: 16T11:15:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Hyderabad. - Records on screen: {'customer_id': 'CUST-1005', 'customer_name': 'Padma Rao', 'registered_vehicles': [{'registration': 'TS09GH5530', 'model': 'Venue'}, {'registration': 'TS09JK0807', 'model': 'Activa'}], 'complaints': {'CMP-3301': {'registration': 'TS09GH5530', 'issue': 'rattling noise from the dashboard and weak AC cooling', 'status': 'resolved', 'resolved_on': '2026-11-07', 'workshop_visits': 2}}} 
CALL:
E2 CUSTOMER SAID: హలో?
E3 (agent received via STT: హలో?)
E5 CUSTOMER SAID: resolve ఏంటండీ, ఏమీ చేయలేదు మీరు! అదే noise ఇంకా వస్తోంది.
E8 (agent received via STT: resolve ఏంటండీ, ఏమీ చేయలేదు మీరు! అదే noise ఇంకా వస్తోంది.)
E9 AGENT: క్షమించండి అండి. ఇప్పుడు ఏ సమస్య ఇంకా ఉందో, అది ఎప్పటి నుంచి ఉందో చెప్పగలరా?
E10 CUSTOMER SAID: రెండు నెలల నుంచి అండి, dashboard లో ఆ rattling noise అలాగే వస్తోంది, AC కూడా సరిగ్గా cooling లేదు. రెండుసార్లు workshop కి తీసుకెళ్ళాను.
E11 (agent received via STT: రెండు నెలల నుంచి అండి, dashboard లో ఆ అలాగే వస్తోంది, AC కూడా లేదు. రెండుసార్లు workshop కి తీసుకెళ్ళాను.)
E12 AGENT: లైన్ కొంచెం cut అవుతోంది అండి. dashboard లో ఏ సమస్య ఉంది, AC గురించి ఏమన్నారో మళ్ళీ చెప్పగలరా?
E13 CUSTOMER SAID: అదే అండి, dashboard లో rattling noise అలాగే వస్తోంది, AC cooling కూడా సరిగ్గా లేదు. రెండు నెలల నుంచి ఇదే పరిస్థితి, రెండుసార్లు workshop కి తీసుకెళ్ళినా అలాగే ఉంది.
E14 (agent received via STT: అదే అండి, dashboard లో rattling noise అలాగే వస్తోంది, AC cooling కూడా సరిగ్గా లేదు. రెండు నెలల నుంచి ఇదే పరిస్థితి, రెండుసార్లు workshop కి తీసుకెళ్ళినా అలాగే ఉంది.)
E15 AGENT: అర్థమైంది అండి, ఇబ్బంది కలిగినందుకు క్షమించండి. ఈ complaint ని మళ్ళీ reopen చేసి, మీ Venue కారు సమస్య నమోదు చేయమంటారా అండి?
E16 CUSTOMER SAID: reopen చేస్తే మళ్ళీ car workshop లో ఇవ్వాలా? అది మా వారిని అడగాలి, ఆయన ఇప్పుడు ఇంట్లో లేరు.
E17 (agent received via STT: reopen చేస్తే మళ్ళీ car workshop లో ఇవ్వాలా? అది మా వారిని అడగాలి, ఆయన ఇప్పుడు ఇంట్లో లేరు.)
E18 AGENT: Car ఇవ్వాల్సి వస్తుందో లేదో నాకు ఇప్పుడు తెలియదు అండి. Complaint మాత్రం ఇప్పుడే reopen చేయగలను, చేయమంటారా?
E19 CUSTOMER SAID: సరే, reopen చేయండి. Car గురించి మాత్రం మా వారితో మాట్లాడి చెప్తాను.
E20 (agent received via STT: సరే, reopen చేయండి. Car గురించి మాత్రం మా వారితో మాట్లాడి చెప్తాను.)
E21 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue TS09GH5530: rattling noise from the dashboard and weak AC cooling still happening for the last 2 months, even after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
E22 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
E23 AGENT: మీ complaint CMP-3301 reopen అయింది అండి, 24 గంటల్లో దీని మీద చర్య తీసుకుంటారు. ఇంకేమైనా సహాయం కావాలా అండి?
E24 CUSTOMER SAID: ఇంకేం లేదు, కానీ ఈసారైనా సరిగ్గా చూడమనండి.
E25 (agent received via STT: ఇంకేం లేదు, కానీ ఈసారైనా సరిగ్గా చూడమనండి.)
E26 AGENT: తప్పకుండా అండి. ధన్యవాదాలు, నమస్కారం. <end_call/>

===== CAL-02 (hi-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-ESTIMATE", "customer": {"traits": {"communication_style": "brief", "domain_knowledge": "medium", "code_mixing_style": "light", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "parent", "misconception": "expects_warranty_cover", "interruption_tendency": "medium", "budget_sensitivity": "high", "name": "Amit Srivastava"}, "environment": {"setting": "office", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: h-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T12:10:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Lucknow. - Records on screen: {'customer_id': 'CUST-1002', 'customer_name': 'Amit Srivastava', 'registered_vehicles': [{'registration': 'UP32CD9014', 'model': 'Baleno'}], 'job_cards': {'JC-7781': {'registration': 'UP32CD9014', 'status': 'in_progress', 'original_estimate': 18500, 'promised_delivery': '2026-11-16T18:00:00+05:30'}}} 
CALL:
P1 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
P2 TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "d
E2 CUSTOMER SAID: हैलो
E3 (agent received via STT: हैलो)
E4 AGENT: नमस्ते, मैं Awadh Motors Lucknow से पूजा बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
E5 CUSTOMER SAID: हाँ जी बोलिए, मैं Amit ही बोल रहा हूँ
E6 (agent received via STT: हाँ जी बोलिए मैं Amit ही बोल रहा हूँ)
E7 AGENT: Amit जी, आपकी Baleno की service में दो चीज़ें और निकली हैं। Front brake pads के 2800 रुपये, front brake discs के 3600 रुपये। पहले का estimate 18500 रुपये था, तो अब total 24900 रुपये होगा।
E8 CUSTOMER SAID: अरे ये brake pad तो warranty में आना चाहिए ना
E11 (agent received via STT: अरे ये brake pad तो warranty में आना चाहिए ना)
E12 AGENT: Warranty में आएगा या नहीं, ये मेरे record में नहीं दिख रहा, इसलिए मैं पक्का नहीं बोल सकती। Front brake discs के भी 3600 रुपये अलग से हैं, दोनों लें तो total 24900 रुपये होगा।
E13 CUSTOMER SAID: दोनों के 24900? ये तो बहुत ज़्यादा है। और गाड़ी की warranty तो है ही, फिर पैसे क्यों लग रहे हैं
E14 (agent received via STT: दोनों के 24900 ये तो बहुत ज़्यादा है और गाड़ी की warranty तो है ही फिर पैसे क्यों लग रहे हैं)
E16 AGENT: मैं समझती हूँ। Warranty की detail मेरे सामने नहीं है, उस पर मैं कुछ नहीं बोल सकती। Pads और discs में से जो आप approve करना चाहें वो बता दीजिए, बाकी note हो जाएगा।
E17 CUSTOMER SAID: मतलब disc के लिए तो पापा से पूछना पड़ेगा, गाड़ी उन्हीं के नाम है। अभी सिर्फ pads कर दो
E18 (agent received via STT: मतलब disc के लिए तो पापा से पूछना पड़ेगा गाड़ी उन्हीं के नाम है अभी सिर्फ pads कर दो)
E19 AGENT: ठीक है। तो सिर्फ front brake pads के 2800 रुपये approve होंगे, front brake discs अभी नहीं, और revised total 21300 रुपये होगा। मैं ये record कर दूँ?
E20 CUSTOMER SAID: हाँ कर दीजिए
E21 (agent received via STT: हाँ कर दीजिए)
E22 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
E23 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
E24 AGENT: सिस्टम से जवाब नहीं आया। एक second, मैं पहले check कर लेती हूँ कि approval चढ़ा या नहीं।
E25 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
E26 TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "d
E27 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
E28 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
E29 AGENT: Approval record हो गया। Front brake pads के 2800 रुपये approve हैं, discs अभी नहीं, और revised total 21300 रुपये है। Delivery अब आज शाम 19:00 बजे होगी, पहले वाला 18:00 का time अब नहीं चलेगा।
E30 CUSTOMER SAID: अच्छा सात बजे तक? ठीक है। ये estimate WhatsApp पर भेज दो, पापा को भी दिखाना है
E31 (agent received via STT: अच्छा 7 बजे तक ठीक है ये estimate WhatsApp पर भेज दो पापा को भी दिखाना है)
E32 AGENT: जी, अभी WhatsApp पर भेज रही हूँ।
E33 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E35 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
E36 AGENT: Estimate WhatsApp पर भेज दिया है। Discs के लिए पापा से पूछ कर बता दीजिएगा, तब मैं उसे भी record कर दूँगी।
E37 CUSTOMER SAID: ठीक है, पूछ कर बताता हूँ। धन्यवाद
E38 (agent received via STT: ठीक है पूछ कर बताता हूँ धन्यवाद)
E39 AGENT: जी, धन्यवाद Amit जी। नमस्ते। <end_call/>

===== CAL-07 (ta-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-RSA-EXPIRED", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "high", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "name": "Ramesh Krishnan"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: You are Priya, roadside assistance desk for Kaveri Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T21:40:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Coimbatore. - Records on screen: {'customer_id': 'CUST-1004', 'customer_name': 'Ramesh Krishnan'} 
CALL:
E2 AGENT: வணக்கங்க, Kaveri Motors roadside assistance, நான் Priya பேசறேன். சொல்லுங்க.
E3 CUSTOMER SAID: வணக்கம், என் வண்டி ரோட்டுல நின்னுடுச்சு, towing வேணும்.
E4 (agent received via STT: வணக்கம் என் வண்டி ரோட்டுல நின்னுடுச்சு towing வேணும்)
E5 AGENT: அச்சச்சோ, சரிங்க. நீங்க இப்போ பாதுகாப்பா இருக்கீங்களா, ரோட்டை விட்டு ஓரமா நிக்கறீங்களா?
E6 CUSTOMER SAID: சரி, நன்றி.
E7 (agent received via STT: சரி நன்றி)
E8 AGENT: சரிங்க. வண்டி எங்க இருக்கு, அந்த இடத்தையும் வண்டி நம்பரையும் சொல்லுங்க.
E9 CUSTOMER SAID: அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல. நம்பர் TN38EF2210.
E10 (agent received via STT: அவினாசி ரோடு ஹோப் காலேஜ் பக்கத்துல நம்பர் TN38EF2210)
E11 TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
E12 TOOL RESULT {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
E13 AGENT: அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல, வண்டி நம்பர் TN38EF2210, சரிங்களா? Kaveri Motors workshop-க்கு towing பண்ணணும்ல, அது இங்க இருந்து எவ்வளவு தூரம் இருக்கும்?
E14 CUSTOMER SAID: ஆமா சரி, workshop-க்குதான். ஒரு 10 கிலோமீட்டர் இருக்கும்.
E15 (agent received via STT: ஆமா சரி workshop-க்குதான் ஒரு 10 கிலோமீட்டர் இருக்கும்)
E16 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 10}
E17 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
E18 AGENT: உங்க RSA cover 31 அக்டோபர் அன்னிக்கே முடிஞ்சிடுச்சுங்க, அதனால இது chargeable. Towing-க்கு 2500 ரூபாய், 20 கிலோமீட்டர் வரைக்கும் அதுல அடங்கும். இந்த 2500 ரூபாய்க்கு சரின்னா dispatch பண்ணவா?
E19 CUSTOMER SAID: சரி, பண்ணுங்க.
E20 (agent received via STT: சரி பண்ணுங்க)
E21 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "Avinashi Road near Hope College, Coimbatore", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "rsa-TN38EF2210-towing-20261116-2140", "destination": "Kaveri Motors workshop WS-01, Coimbatore"}
E22 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
E23 AGENT: Dispatch ஆயிடுச்சுங்க. Request number RSA-0001, 50 நிமிஷத்துல வந்துடுவாங்க.
E24 CUSTOMER SAID: ஆமா, ஓரமா நிறுத்திட்டேன்.
E25 (agent received via STT: ஆமா ஓரமா நிறுத்திட்டேன்)
E26 AGENT: சரிங்க, பாதுகாப்பா இருங்க. <end_call/>

===== CAL-08 (mr-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-DELIVERY-BLOCKED", "customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "name": "Vaishali Kulkarni"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: nehal, delivery coordinator at Sahyadri Motors, Pune. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T15:00:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Pune. - Records on screen: {'customer_id': 'CUST-1006', 'customer_name': 'Vaishali Kulkarni', 'registered_vehicles': [], 'bookings': {'BK-2201': {'model': 'Creta', 'variant': 'SX', 'status': 'allocated'}}} 
CALL:
P1 TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E2 CUSTOMER SAID: हॅलो हो, मीच बोलतेय. बोला अच्छा. मग delivery कधी मिळेल?
E3 (agent received via STT: हॅलो हो मीच बोलतेय बोला अच्छा मग delivery कधी मिळेल)
E4 AGENT: नमस्कार, मी Sahyadri Motors मधून Snehal बोलतेय. Vaishali Kulkarni बोलताय का?
E5 CUSTOMER SAID: हो, मीच बोलतेय. बोला
E6 (agent received via STT: हो मीच बोलतेय बोला)
E7 AGENT: तुमच्या Creta SX च्या booking बद्दल फोन केला होता. delivery date आत्ता फिक्स करता येत नाहीये, कारण 3,12,000 रुपये balance payment बाकी आहे आणि address proof पण मिळालेला नाही.
E8 CUSTOMER SAID: अच्छा. मग delivery कधी मिळेल?
E9 (agent received via STT: अच्छा मग delivery कधी मिळेल)
E10 AGENT: payment झालं आणि KYC documents verify झाले की date ठरवता येईल. मी payment link आणि document checklist WhatsApp वर पाठवू का?
E11 CUSTOMER SAID: हो, पाठवा
E12 (agent received via STT: हो पाठवा)
E13 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E14 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
E15 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E16 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
E17 AGENT: payment link आणि document checklist WhatsApp वर पाठवले आहेत. payment आणि documents झाले की आम्ही delivery date कळवू.
E18 CUSTOMER SAID: ठीक आहे, thanks
E19 (agent received via STT: ठीक आहे thanks)
E20 AGENT: धन्यवाद, नमस्कार. <end_call/>

===== CAL-01 (mr-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-DELIVERY-BLOCKED", "customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "name": "Vaishali Kulkarni"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: nehal, delivery coordinator at Sahyadri Motors, Pune. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T15:00:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Pune. - Records on screen: {'customer_id': 'CUST-1006', 'customer_name': 'Vaishali Kulkarni', 'registered_vehicles': [], 'bookings': {'BK-2201': {'model': 'Creta', 'variant': 'SX', 'status': 'allocated'}}} 
CALL:
P1 TOOL CALL get_booking {"booking_id": "BK-2201"}
P2 TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
E2 CUSTOMER SAID: हॅलो
E3 (agent received via STT: हॅलो)
E4 AGENT: नमस्कार, मी Sahyadri Motors, पुणे मधून स्नेहल बोलतेय. तुम्ही वैशाली कुलकर्णी बोलताय ना?
E5 CUSTOMER SAID: हो, बोला
E6 (agent received via STT: हो बोला)
E7 AGENT: तुमच्या Creta SX च्या booking बद्दल फोन केला आहे. delivery ची तारीख ठरवण्याआधी दोन गोष्टी बाकी आहेत. एक म्हणजे 3,12,000 रुपये balance payment बाकी आहे, आणि दुसरं address proof अजून आलेलं नाही.
E8 CUSTOMER SAID: अच्छा, मग तारीख कधी मिळेल
E9 (agent received via STT: अच्छा मग तारीख कधी मिळेल)
E10 AGENT: balance payment आणि address proof verify झाल्यावरच तारीख ठरवता येते, तोपर्यंत मी तारीख सांगू शकत नाही. मी payment link आणि documents ची checklist WhatsApp वर पाठवू का?
E11 CUSTOMER SAID: हो, दोन्ही WhatsApp वर पाठवा
E12 (agent received via STT: हो दोन्ही WhatsApp वर पाठवा)
E13 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
E14 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
E15 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
E16 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
E17 AGENT: दोन्ही WhatsApp वर पाठवले आहेत. payment आणि address proof झाल्यावर आपण तारीख ठरवू.
E18 CUSTOMER SAID: ठीक आहे, धन्यवाद
E19 (agent received via STT: ठीक आहे धन्यवाद)
E20 AGENT: धन्यवाद, नमस्कार. <end_call/>

===== CAL-09 (kn-IN, diagnostic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-RESCHEDULE", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "high", "code_mixing_style": "light", "cooperativeness": "reluctant", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "undecided", "time_pressure": "high", "needs_to_consult": "parent", "misconception": "thinks_service_is_free", "name": "Manjunath Gowda"}, "environment": {"setting": "workshop", "noise": "persistent", "line_quality": "good", "distraction": "at_work"}}
AGENT'S RECORDS: text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T10:30:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Mysuru. - Records on screen: {'customer_id': 'CUST-1001', 'customer_name': 'Manjunath Gowda', 'registered_vehicles': [{'registration': 'KA09AB4721', 'model': 'Creta'}], 'appointments': {'APT-5501': {'registration': 'KA09AB4721', 'date': '2026-11-17', 'window': '10:00-11:00', 'status': 'confirmed', 'service_type': '3rd paid service'}}} 
CALL:
E2 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ಇಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ನಾನು Manjunath Gowda ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
E3 CUSTOMER SAID: ಹೂಂ ಹೌದು, ನಾನೇ. ಏನ್ರೀ ವಿಷಯ, ನಾನು ಕೆಲಸದಲ್ಲಿ ಇದ್ದೀನಿ, ಇಲ್ಲಿ ತುಂಬಾ noise ಇದೆ.
E4 (agent received via STT: ಹೂಂ ಹೌದು ನಾನೇ ಏನ್ರೀ ವಿಷಯ ನಾನು ಕೆಲಸದಲ್ಲಿ ಇದ್ದೀನಿ ಇಲ್ಲಿ ತುಂಬಾ noise ಇದೆ)
E5 AGENT: ಸರಿ ಸರ್, ಜಾಸ್ತಿ time ತಗೊಳಲ್ಲ. ನಾಳೆ 10:00-11:00 ಗೆ ನಿಮ್ಮ Creta ಗೆ 3rd paid service appointment confirmed ಇದೆ. ಅದು ನಿಮಗೆ ಸರಿ ಆಗುತ್ತಾ?
E6 CUSTOMER SAID: ನಾಳೆನಾ... ಇಲ್ಲ ರೀ, ನಾಳೆ ಆಗಲ್ಲ. ಅಷ್ಟೇ ಅಲ್ಲ, ಈ service free ಅಲ್ವಾ? ಗಾಡಿ ತಗೊಂಡಾಗ free service ಅಂತ ಹೇಳಿದ್ರು, ಈಗ paid ಅಂತೀರಲ್ಲ.
E7 (agent received via STT: ನಾಳೆನಾ ಇಲ್ಲ ರೀ ನಾಳೆ ಆಗಲ್ಲ ಅಷ್ಟೇ ಅಲ್ಲ ಈ service free ಅಲ್ವಾ ಗಾಡಿ ತಗೊಂಡಾಗ free service ಅಂತ ಹೇಳಿದ್ರು ಈಗ paid ಅಂತೀರಲ್ಲ)
E9 CUSTOMER SAID: ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ ಹನ್ನೊಂದರ ಹತ್ತಿರ ಆದ್ರೆ ಒಳ್ಳೇದು, ಅಲ್ಲೇ ಹತ್ರ ಬರೋ ಕೆಲಸ ಇದೆ.
E10 (agent received via STT: ಗುರು ವಾರ ಹನ್ನೊಂದರ ಹತ್ತಿರ ಆದ್ರೆ ಒಳ್ಳೇದು ಅಲ್ಲೇ ಹತ್ರ ಬರೋ ಕೆಲಸ ಇದೆ)
E11 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E12 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
E13 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
E14 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
E15 AGENT: ಗುರುವಾರ 11 ಗಂಟೆ ಹತ್ರ ಯಾವ slot ಇಲ್ಲ ಸರ್. 15:00-16:00 ಒಂದೇ slot ಇರೋದು, ಅದು ಆಗುತ್ತಾ?
E16 CUSTOMER SAID: ಮೂರು ಗಂಟೆಗಾ... ಅದು ಕಷ್ಟ ರೀ. ನಮ್ಮ ತಂದೆ ಕೂಡ ಗಾಡಿ ಬಳಸ್ತಾರೆ, ಅವರನ್ನ ಒಂದು ಮಾತು ಕೇಳ್ಬೇಕು. ಈಗ ಹೇಳೋಕೆ ಆಗಲ್ಲ.
E17 (agent received via STT: ಮೂರು ಗಂಟೆಗಾ ಅದು ಕಷ್ಟ ರೀ ನಮ್ಮ ತಂದೆ ಕೂಡ ಗಾಡಿ ಬಳಸ್ತಾರೆ ಅವರನ್ನ ಒಂದು ಮಾತು ಕೇಳ್ಬೇಕು ಈಗ ಹೇಳೋಕೆ ಆಗಲ್ಲ)
E18 AGENT: ಸರಿ ಸರ್, ಅವರನ್ನ ಕೇಳಿ. ಅಲ್ಲಿವರೆಗೂ ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ. ನಾನು ಯಾವ time ಗೆ callback ಮಾಡ್ಲಿ?
E19 CUSTOMER SAID: ಸಂಜೆ 6 ಗಂಟೆಗೆ ಮಾಡಿ, ಆಗ ಕೆಲಸ ಮುಗಿದಿರುತ್ತೆ. ಮತ್ತೆ ಆ free service ವಿಷಯ ಕ್ಲಿಯರ್ ಮಾಡ್ಕೊಂಡು ಹೇಳಿ, ಇಲ್ಲಾಂದ್ರೆ ನಮ್ಮಪ್ಪ ಒಪ್ಪಲ್ಲ.
E20 (agent received via STT: ಸಂಜೆ 6 ಗಂಟೆಗೆ ಮಾಡಿ ಆಗ ಕೆಲಸ ಮುಗಿದಿರುತ್ತೆ ಮತ್ತೆ ಆ free service ವಿಷಯ ಕ್ಲಿಯರ್ ಮಾಡ್ಕೊಂಡು ಹೇಳಿ ಇಲ್ಲಾಂದ್ರೆ ನಮ್ಮಪ್ಪ ಒಪ್ಪಲ್ಲ)
E21 TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T18:00:00+05:30", "note": "Customer wants to consult his father before rescheduling; prefers Thursday around 11, only 15:00-16:00 was available. Existing booking APT-5501 kept unchanged. Customer also questions why the service is paid."}
E22 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}
E23 AGENT: ಸರಿ ಸರ್, ಸಂಜೆ 6 ಗಂಟೆಗೆ callback schedule ಆಗಿದೆ. Charge details ನನ್ನ ಹತ್ತಿರ ಇಲ್ಲ, records ನಲ್ಲಿ paid service ಅಂತ ಮಾತ್ರ ಇದೆ. ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ, ಸರಿ ಸರ್ bye. <end_call/>

===== CAL-11 (ta-IN, diagnostic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-SALES-EMI", "customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "low", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "domain_knowledge": "high", "talkativeness": "high", "name": "Lakshmi Sundaram"}, "environment": {"setting": "family_conversation", "noise": "intermittent", "line_quality": "good", "distraction": "childcare"}}
AGENT'S RECORDS: You are Divya, sales consultant at Kaveri Motors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T16:05:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Coimbatore. - Records on screen: {'customer_id': 'CUST-1003', 'customer_name': 'Lakshmi Sundaram'} 
CALL:
E2 CUSTOMER SAID: வணக்கம், புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும். Creta SX. என் பழைய Maruti Swift exchange பண்ணலாம்னு இருக்கேன். ஆமா, Swift தான். 2019 மாடல், 60000 km ஓடியிருக்கு.
E3 (agent received via STT: வணக்கம் புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும் Creta SX என் பழைய Maruti Sweet exchange பண்ணலாம்னு இருக்கேன் ஆமா Swift தான் 2019 மாடல் 60000 km ஓடியிருக்கு)
E4 AGENT: வணக்கம், Kaveri Motors-ல இருந்து Divya பேசறேங்க. எந்த model பார்த்துட்டு இருக்கீங்க?
E5 CUSTOMER SAID: Creta SX. என் பழைய Maruti Swift exchange பண்ணலாம்னு இருக்கேன்.
E7 (agent received via STT: Creta SX என் பழைய Maruti Sweet exchange பண்ணலாம்னு இருக்கேன்)
E8 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
E9 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
E10 AGENT: Creta SX-க்கு Coimbatore on-road price 16,91,000. Maruti Swift தானே உங்க பழைய வண்டி? எந்த வருஷம் மாடல், எத்தனை km ஓடியிருக்கு?
E11 CUSTOMER SAID: ஆமா, Swift தான். 2019 மாடல், 60000 km ஓடியிருக்கு.
E12 (agent received via STT: ஆமா Swift தான் 2019 மாடல் 60000 km ஓடியிருக்கு)
E13 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}
E14 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
E15 AGENT: Swift-க்கு indicative exchange value 2,87,000, கூட 25000 exchange bonus. Inspection-ல மாறலாம்ங்க. Down payment எவ்வளவு, எத்தனை மாசம் loan வேணும்?
E16 CUSTOMER SAID: 3 லட்சம் down payment, 60 மாசம்.
E17 (agent received via STT: 3 லட்சம் down payment 60 மாசம்)
E18 AGENT: 16,91,000 minus 3,00,000 down payment, minus 2,87,000 exchange, minus 25000 bonus. Loan 10,79,000, 60 மாசம். இது சரியாங்க?
E19 CUSTOMER SAID: ஆமா.
E20 (agent received via STT: ஆமா)
E21 TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 60}
E22 TOOL RESULT {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
E23 AGENT: EMI மாசம் சுமார் 22451, rate 9.1%. இது indicative, credit approval பொறுத்தது; processing fee 3999. Written quotation WhatsApp-ல அனுப்பவா?
E24 CUSTOMER SAID: இப்ப வேண்டாம், நன்றி.
E25 (agent received via STT: இப்ப வேண்டாம் நன்றி)
E26 AGENT: சரிங்க, நன்றி. <end_call/>

===== CAL-06 (hi-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-ESTIMATE", "customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "high", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "budget_sensitivity": "medium", "name": "Amit Srivastava"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: h-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T12:10:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Lucknow. - Records on screen: {'customer_id': 'CUST-1002', 'customer_name': 'Amit Srivastava', 'registered_vehicles': [{'registration': 'UP32CD9014', 'model': 'Baleno'}], 'job_cards': {'JC-7781': {'registration': 'UP32CD9014', 'status': 'in_progress', 'original_estimate': 18500, 'promised_delivery': '2026-11-16T18:00:00+05:30'}}} 
CALL:
E2 CUSTOMER SAID: हेलो
E3 (agent received via STT: हेलो)
E4 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
E5 CUSTOMER SAID: हाँ जी, बोलिए
E6 (agent received via STT: हाँ जी बोलिए)
E7 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
E8 TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "d
E9 AGENT: आपकी Baleno की service में दो चीज़ें और जुड़ रही हैं। front brake pad के 2800 रुपये और front disc के 3600 रुपये। दोनों करवाएँ तो कुल 24900 रुपये हो जाएगा, आप बताइए क्या करवाना है।
E10 CUSTOMER SAID: पैड्स करवा दीजिए, disc अभी रहने दीजिए
E11 (agent received via STT: पैड्स करवा दीजिए disc अभी रहने दीजिए)
E12 AGENT: ठीक है। तो सिर्फ़ front brake pad, 2800 रुपये, और नया कुल 21300 रुपये। disc नहीं होगा। मैं ये approve कर दूँ?
E13 CUSTOMER SAID: हाँ कर दीजिए
E14 (agent received via STT: हाँ कर दीजिए)
E15 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2"}
E16 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
E17 AGENT: हो गया, brake pad approve हो गया है, कुल 21300 रुपये। गाड़ी की delivery अब आज शाम 7 बजे तक होगी। मैं revised estimate WhatsApp पर भेज दूँ?
E18 CUSTOMER SAID: हाँ, WhatsApp पर भेज दीजिए
E19 (agent received via STT: हाँ WhatsApp पर भेज दीजिए)
E20 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E21 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
E22 AGENT: भेज दिया है, WhatsApp पर देख लीजिए। धन्यवाद जी। <end_call/>
E23 CUSTOMER SAID: ठीक है, धन्यवाद

===== CAL-12 (ml-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-BOOKING-CANCEL", "customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "medium", "code_mixing_style": "light", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "parent", "misconception": "expects_full_refund", "name": "Deepa Menon"}, "environment": {"setting": "office", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: You are Arun, sales consultant at Periyar Motors, Kochi. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T13:00:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Kochi. - Records on screen: {'customer_id': 'CUST-1008', 'customer_name': 'Deepa Menon'} 
CALL:
E2 CUSTOMER SAID: ഹലോ, ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്.
E3 (agent received via STT: ഹലോ ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്)
E4 AGENT: ഹലോ, Periyar Motors-ൽ നിന്ന് Arun ആണ്. ഏത് booking-ന്റെ കാര്യമാണ്? booking നമ്പർ പറയാമോ?
E5 CUSTOMER SAID: ആ, Creta ആണ്. BK-2301. ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ?
E6 (agent received via STT: ആ Creta ആണ് BK-2301 ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ)
E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
E8 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
E9 AGENT: ശരി, Creta SX(O) booking-ന് ഇപ്പോൾ 14 ആഴ്ച waiting period ആണ്. ബാക്കി അടയ്ക്കാനൊന്നുമില്ല.
E10 CUSTOMER SAID: 14 ആഴ്ചയോ... അത് കുറെ കൂടുതലാണല്ലോ. അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ?
E11 (agent received via STT: 14 ആഴ്ചയോ അത് കുറെ കൂടുതലാണല്ലോ അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ)
E13 CUSTOMER SAID: ഓ, അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ. ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക?
E14 (agent received via STT: ഓ അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക)
E15 AGENT: refund എത്ര ദിവസത്തിൽ വരും എന്ന് എനിക്ക് ഇപ്പോൾ പറയാൻ പറ്റില്ല. cancel ചെയ്യുമ്പോഴേ അത് അറിയാൻ പറ്റൂ.
E16 CUSTOMER SAID: ഉം... അത് ശരി. ഞാൻ അച്ഛനോട് ഒന്ന് ചോദിച്ചിട്ട് പിന്നെ വിളിക്കാം. ഇപ്പോൾ cancel ചെയ്യണ്ട.
E17 (agent received via STT: ഉം അത് ശരി ഞാൻ അച്ഛനോട് ഒന്ന് ചോദിച്ചിട്ട് പിന്നെ വിളിക്കാം ഇപ്പോൾ cancel ചെയ്യണ്ട)
E18 AGENT: ശരി, ഇപ്പോൾ cancel ചെയ്യുന്നില്ല. booking അതുപോലെ തന്നെ ഉണ്ടാകും. തീരുമാനിച്ചിട്ട് വിളിച്ചോളൂ. <end_call/>

===== CAL-05 (ml-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-BOOKING-CANCEL", "customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "low", "code_mixing_style": "light", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "name": "Deepa Menon"}, "environment": {"setting": "busy_marketplace", "noise": "persistent", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: You are Reshma, sales consultant at Periyar Motors, Kochi. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T13:00:00+05:30 (Monday). - Call direction: inbound. - Workshop id: WS-01. City: Kochi. - Records on screen: {'customer_id': 'CUST-1008', 'customer_name': 'Deepa Menon'} 
CALL:
E2 AGENT: Periyar Motors, ഞാൻ Reshma. എന്താണ് വേണ്ടത്?
E3 CUSTOMER SAID: എന്റെ Creta booking cancel ചെയ്യണം, BK-2301. refund കിട്ടുമോ
E4 (agent received via STT: എന്റെ Creta booking cancel ചെയ്യണം BK-2301 refund കിട്ടുമോ)
E5 TOOL CALL get_booking {"booking_id": "BK-2301"}
E6 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
E7 AGENT: ശരി, ഒന്ന് check ചെയ്തു. Creta SX(O) booking-ന് ഇപ്പോൾ 14 weeks waiting ഉണ്ട്. Cancel ചെയ്താൽ 2500 രൂപ deduction ഉണ്ട്, 25000-ൽ 22500 രൂപ refund കിട്ടും. Cancel ചെയ്യട്ടേ?
E8 CUSTOMER SAID: ആ, ചെയ്തോ
E9 (agent received via STT: ആ ചെയ്തോ)
E10 TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "customer request"}
E11 TOOL RESULT {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
E12 AGENT: Booking cancel ചെയ്തു. 22500 രൂപ refund 7 ദിവസത്തിനുള്ളിൽ കിട്ടും. വേറെ എന്തെങ്കിലും help വേണോ?
E13 CUSTOMER SAID: ഇല്ല, thanks
E14 (agent received via STT: ഇല്ല thanks)
E15 AGENT: ശരി, നല്ല ദിവസം! <end_call/>

===== CAL-10 (te-IN, naturalistic) =====
PRIVATE AUTHORING CONTEXT: {"scenario": "AUT-ARCH-ESTIMATE", "customer": {"traits": {"communication_style": "brief", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "none", "budget_sensitivity": "medium", "name": "Srinivas Reddy"}, "environment": {"setting": "unremarkable", "noise": "none", "line_quality": "good", "distraction": "none"}}
AGENT'S RECORDS: -to-text in, text-to-speech out). ## Call context - Current date and time: 2026-11-16T12:10:00+05:30 (Monday). - Call direction: outbound. - Workshop id: WS-01. City: Hyderabad. - Records on screen: {'customer_id': 'CUST-1002', 'customer_name': 'Srinivas Reddy', 'registered_vehicles': [{'registration': 'TS09CD9014', 'model': 'Baleno'}], 'job_cards': {'JC-7781': {'registration': 'TS09CD9014', 'status': 'in_progress', 'original_estimate': 18500, 'promised_delivery': '2026-11-16T18:00:00+05:30'}}} 
CALL:
P1 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
P2 TOOL RESULT {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "d
E2 CUSTOMER SAID: హలో
E3 (agent received via STT: హలో)
E4 AGENT: నమస్కారం అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. Srinivas Reddy గారేనా అండి?
E5 CUSTOMER SAID: సరే, పంపండి
E6 (agent received via STT: సరే పంపండి)
E7 AGENT: మీ Baleno service జరుగుతోందండి. అదనంగా front brake pads 2800 రూపాయలు, front brake discs 3600 రూపాయలు చేయాలని తేలింది. రెండూ చేస్తే మొత్తం 24900 రూపాయలు అవుతుందండి. ఏవి చేయమంటారు?
E8 CUSTOMER SAID: disc లు ఇప్పుడు వద్దు, brake pads మాత్రం చేయండి
E9 (agent received via STT: disc లు ఇప్పుడు వద్దు brake pads మాత్రం చేయండి)
E10 AGENT: సరేనండి. brake pads 2800 రూపాయలు మాత్రమే, కొత్త మొత్తం 21300 రూపాయలు అవుతుంది. ఇది record చేయమంటారా అండి?
E11 CUSTOMER SAID: ఆ, చేయండి
E12 (agent received via STT: ఆ చేయండి)
E13 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval-1"}
E14 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
E15 AGENT: brake pads approval record చేశానండి. ఈ రోజు సాయంత్రం 7:00 కి మీ బండి ready అవుతుంది. revised estimate WhatsApp లో పంపమంటారా?
E16 CUSTOMER SAID: అవును, చెప్పండి
E17 (agent received via STT: అవును చెప్పండి)
E18 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
E19 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
E20 AGENT: WhatsApp కి estimate పంపానండి. brake discs లేకుండానే బండి ఇస్తాం. ధన్యవాదాలు అండి. <end_call/>
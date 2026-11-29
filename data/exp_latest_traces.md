# Latest generated traces — independent Sonnet subagents, prompt-only (2026-11-17)

| arm | trace | lang | scenario | customer turns | outcome | validation |
|---|---|---|---|---|---|---|
| exp-v2 | TR-93b8da98f5ba | hi-IN | DELIVERY-BLOCKED | 8 | deferred | rejected: chronology, lifecycle |
| exp-v2 | TR-3db8ec35dc5b | ta-IN | BILL-DISPUTE | 6 | completed | rejected: final_state_mismatch |
| exp-v2 | TR-d5c74dfef4f7 | te-IN | BOOKING-CANCEL | 6 | deferred | accepted |
| exp-v2 | TR-3ddaa5ac9e7e | kn-IN | RESCHEDULE | 7 | deferred | rejected: final_state_mismatch |
| exp-v2 | TR-89a3fbde5d5f | ml-IN | ESTIMATE | 9 | completed | rejected: chronology, delivery_mismatch, final_state_mismatch |
| exp-v2 | TR-d9fc4f3bdcad | mr-IN | RSA-EXPIRED | 11 | completed | accepted |
| exp-v2 | TR-1e1b8c4d9fa6 | hi-IN | SALES-EMI | 9 | completed | rejected: delivery_mismatch, ungrounded_tool_argument |
| exp-v2 | TR-f6fb8f57d9f3 | te-IN | COMPLAINT-REOPEN | 7 | completed | rejected: delivery_mismatch, lifecycle |
| exp-v3 | TR-f1c3d7c1af76 | hi-IN | DELIVERY-BLOCKED | 8 | deferred | accepted |
| exp-v3 | TR-1674afb06a2d | ta-IN | BILL-DISPUTE | 7 | completed | rejected: final_state_mismatch |
| exp-v3 | TR-2e630546d541 | te-IN | BOOKING-CANCEL | 5 | deferred | rejected: hidden_reference_leak |
| exp-v3 | TR-88c7a2a0db02 | kn-IN | RESCHEDULE | 8 | deferred | rejected: final_state_mismatch |
| exp-v3 | TR-6c6a8a5f7452 | mr-IN | RSA-EXPIRED | 14 | completed | rejected: final_state_mismatch, hidden_reference_leak |
| exp-v3 | TR-3e5a4b75324c | hi-IN | SALES-EMI | 12 | completed | rejected: final_state_mismatch |
| exp-v3 | TR-292e61f9c7c4 | te-IN | COMPLAINT-REOPEN | 7 | completed | accepted |

---

## [exp-v2] TR-93b8da98f5ba — hi-IN DELIVERY-BLOCKED — rejected ['chronology', 'lifecycle']

## TR-93b8da98f5ba · hi-IN · AUT-ARCH-DELIVERY-BLOCKED · outcome: deferred
intended complexity: moderate · observed: None (customer turns None, phenomena None)
faults: none

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हेलो?
- E3 AGENT RECEIVED segment 0 (stt of E2): हेलो?
- E4 AGENT: नमस्ते, मैं Awadh Motors, लखनऊ से पूजा बोल रही हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
- E5 CUSTOMER SAID [hidden from agent]: हाँ हाँ, राकेश बोल रहा हूँ। बोलिए।
- E6 AGENT RECEIVED segment 0 (stt of E5): हाँ हाँ, राकेश बोल रहा हूँ। बोलिए।
- E7 AGENT: धन्यवाद जी। आपकी Creta SX की booking के बारे में बात करनी थी, delivery से पहले कुछ चीज़ें बाकी हैं।
- E8 CUSTOMER SAID [hidden from agent]: अरे पेमेंट तो मैंने कर दिया है पहले ही, अब क्या बाकी है? सीधा डेट बताइए।
- E9 AGENT RECEIVED segment 0 (stt of E8): अरे पेमेंट तो मैंने कर दिया है पहले ही, अब क्या बाकी है? सीधा डेट बताइए।
- E10 AGENT: जी, मैं पूरी बात बताती हूँ। आपकी booking BK-2201 में 50,000 रुपये आ चुके हैं, लेकिन⟦NOT HEARD:  3,12,000 रुपये का balance अभी pending है, और address proof भी अभी नहीं मिला है।⟧
- E11 CUSTOMER SAID (over E10) [hidden from agent]: नहीं नहीं, पूरा पेमेंट हो गया है, रसीद है मेरे पास।
- E12 BARGE-IN caused by E11
- E13 PLAYBACK CUT of E10 (agent sees: delivered text only)
- E14 AGENT RECEIVED segment 0 (stt of E11): नहीं नहीं, पूरा पेमेंट हो गया है, रसीद है मेरे पास।
- E15 AGENT: जी, मेरे रिकॉर्ड में अभी 50,000 रुपये ही जमा दिख रहे हैं, और 3,12,000 रुपये का balance बाकी है। शायद आपके पास वही booking amount की रसीद होगी।
- E16 CUSTOMER SAID [hidden from agent]: अच्छा... हो सकता है। तो फिर डेट बताइए कब मिलेगी गाड़ी? और लिंक WhatsApp पर भेज दो।
- E17 AGENT RECEIVED segment 0 (stt of E16): अच्छा... हो सकता है। तो फिर डेट बताइए कब मिलेगी गाड़ी? और लिंक WhatsApp पर भेज दो।
- E18 AGENT: डेट अभी मैं फिक्स नहीं कर सकती जी, क्योंकि balance payment आने और documents verify होने के बाद ही डेट तय होती है। Payment link अभी WhatsApp पर भेज रही हूँ।
- E19 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E20 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E21 AGENT: Payment link WhatsApp पर भेज दिया है जी। Address proof वगैरह का document checklist भी भेज दूँ?
- E22 CUSTOMER SAID [hidden from agent]: नहीं नहीं, अभी रहने दो... अरे हाँ, भेज ही दो, देख लूँगा।
- E23 AGENT RECEIVED segment 0 (stt of E22): नहीं नहीं, अभी रहने दो... अरे हाँ, भेज ही दो, देख लूँगा।
- E24 AGENT: ठीक है जी, checklist भी WhatsApp पर भेज रही हूँ।
- E25 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E26 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E27 AGENT: भेज दिया है जी। उसमें देख लीजिए कौन-कौन से documents चाहिए।
- E28 CUSTOMER SAID [hidden from agent]: और सुनिए, अगर मैं booking cancel करूँ तो कितना कटेगा?
- E29 AGENT RECEIVED segment 0 (stt of E28): और सुनिए, अगर मैं booking cancel करूँ तो कितना कटेगा?
- E30 AGENT: रिकॉर्ड में cancellation पर 5,000 रुपये की deduction लिखी है। इससे ज़्यादा refund के बारे में मेरे पास अभी जानकारी नहीं है।
- E31 CUSTOMER SAID [hidden from agent]: अच्छा, पाँच हज़ार। ठीक है, अभी cancel नहीं कर रहा। बैंक से बात करके बताता हूँ, कल शाम 5 बजे फोन कर लेना।
- E32 AGENT RECEIVED segment 0 (stt of E31): अच्छा, पाँच हज़ार। ठीक है, अभी cancel नहीं कर रहा। बैंक से बात करके बताता हूँ, कल शाम 5 बजे फोन कर लेना।
- E33 AGENT: जी ठीक है, कल शाम 5 बजे का callback लगा देती हूँ।
- E34 TOOL CALL schedule_callback {"customer_id": "CUST-1006", "when": "2026-11-17T17:00:00+05:30", "note": "Customer will speak to bank and call back on balance payment; payment link and document checklist sent on WhatsApp; balance 312000 and address proof still pending."}
- E35 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-17T17:00:00+05:30", "status": "scheduled"}
- E36 AGENT: कल 17 नवंबर को शाम 5 बजे का callback लग गया है। धन्यवाद राकेश जी, नमस्ते। <end_call/>
- E37 CUSTOMER STATE [evaluator only] {}
- E38 CALL_ENDED

---

## [exp-v2] TR-3db8ec35dc5b — ta-IN BILL-DISPUTE — rejected ['final_state_mismatch']

## TR-3db8ec35dc5b · ta-IN · AUT-ARCH-BILL-DISPUTE · outcome: completed
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- P1 PRE-CALL TOOL CALL get_bill {"job_card_id": "JC-8001"}
- P2 PRE-CALL TOOL RESULT {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
- E1 CALL_STARTED
- E2 AGENT: வணக்கம், Kaveri Motors-ல இருந்து Divya பேசுறேன். Lakshmi Sundaram அவங்ககிட்ட பேசறேனுங்களா?
- E3 CUSTOMER SAID [hidden from agent]: ஆமா, நான்தான். சொல்லுங்க, வண்டி ஓட்டிட்டு இருக்கேன், சீக்கிரம் சொல்லுங்க.
- E4 AGENT RECEIVED (stt of E3): ஆமா நான்தான் சொல்லுங்க வண்டி ஓட்டிட்டு இருக்கேன் சீக்கிரம் சொல்லுங்க
- E5 AGENT: உங்க i20 கார் ready ஆயிடுச்சுங்க. Bill total 11000 ரூபாய் வந்திருக்கு.
- E6 CUSTOMER SAID [hidden from agent]: 11000-ஆ? அநியாயமா இருக்கு. 9800 தான சொன்னீங்க, இப்ப ஏன் இவ்வளவு ஆச்சு?
- E7 AGENT RECEIVED (stt of E6): 11000-ஆ அநியாயமா இருக்கு 98000 தான சொன்னீங்க இப்ப ஏன் இவ்வளவு ஆச்சு
    STT ERROR numeric: said «9800» -> heard «98000»; recoverability=from_context; Amount misrecognised under road noise; the on-screen original estimate is 9800.
- E8 TOOL CALL get_job_card {"job_card_id": "JC-8001"}
- E9 TOOL RESULT {"job_card_id": "JC-8001", "registration": "TN38LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E10 AGENT: Bill-ல periodic service 9800 ரூபாய், wheel alignment 1200 ரூபாய் இருக்குங்க. அந்த alignment-க்கு உங்க approval எங்க பதிவுல இல்லைங்க.
- E11 CUSTOMER SAID [hidden from agent]: அலைன்மென்ட்தான? அது service கூடவே free தான... நான் அதுக்கு எதுவும் சொல்லவே இல்லையே.
- E12 AGENT RECEIVED (stt of E11): alignment தான அது service கூடவே free தான நான் அதுக்கு எதுவும் சொல்லவே இல்லையே
- E13 AGENT: Alignment free-ஆன்னு எனக்கு இங்க தெரியலைங்க. நீங்க approve பண்ணாத line-ஐ dispute-ஆ raise பண்ணலாம், பண்ணட்டுமா?
- E14 CUSTOMER SAID [hidden from agent]: வேணாம் வேணாம்... இல்ல இல்ல, பண்ணுங்க.
- E15 AGENT RECEIVED (stt of E14): வேணும் வேணும் இல்ல இல்ல பண்ணுங்க
    STT ERROR homophone: said «வேணாம் வேணாம்» -> heard «வேணும் வேணும்»; recoverability=needs_confirmation; Negation வேணாம் recognised as வேணும; customer then self-corrects, so the intent stays ambiguous.
- E16 AGENT: ஒரு நிமிஷம் உறுதி பண்ணிக்கறேனுங்க. Wheel alignment 1200 ரூபாய் line-க்கு dispute raise பண்ணணுமா?
- E17 CUSTOMER SAID [hidden from agent]: ஆமா ஆமா, பண்ணுங்க. நான் அதுக்கு approve பண்ணலன்னு போடுங்க.
- E18 AGENT RECEIVED (stt of E17): ஆமா ஆமா பண்ணுங்க நான் அதுக்கு approve பண்ணலன்னு போடுங்க
- E19 TOOL CALL raise_bill_dispute {"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer did not approve the wheel alignment line (1200) and says they expected alignment to be free with the service."}
- E20 TOOL RESULT {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
- E21 AGENT: Dispute raise ஆயிடுச்சுங்க, number DSP-0001. 48 மணி நேரத்துக்குள்ள பார்த்து சொல்லுவாங்க.
- E22 CUSTOMER SAID [hidden from agent]: சரி சரி, நான் வந்து பாக்கறேன். இப்ப வைங்க, டிராஃபிக்ல இருக்கேன்.
- E23 AGENT RECEIVED (stt of E22): சரி சரி நான் வந்து பாக்கறேன் இப்ப வைங்க டிராஃபிக்ல இருக்கேன்
- E24 AGENT: சரிங்க, பாத்து போங்க. நன்றி, வணக்கம். <end_call/>
- E25 CUSTOMER STATE [evaluator only] {}
- E26 CALL_ENDED

---

## [exp-v2] TR-d5c74dfef4f7 — te-IN BOOKING-CANCEL — accepted

## TR-d5c74dfef4f7 · te-IN · AUT-ARCH-BOOKING-CANCEL · outcome: deferred
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 AGENT: నమస్తే అండి, Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. చెప్పండి, ఎలా help చేయగలను?
- E3 CUSTOMER SAID [hidden from agent]: హలో, నేను Padma Rao ని మాట్లాడుతున్నాను అండి. నా Creta booking ఉంది కదా, అది 14 వారాలు wait అంటున్నారు, ఇంత wait ఎవరు చేస్తారండి? నాకు ఆ booking cancel చేయాలి, నా డబ్బులన్నీ వెనక్కి కావాలి.
- E4 AGENT RECEIVED segment 0 (stt of E3): హలో, నేను Padma Rao ని మాట్లాడుతున్నాను అండి. నా Creta booking ఉంది కదా, అది 14 వారాలు wait అంటున్నారు, ఇంత wait ఎవరు చేస్తారండి? నాకు ఆ booking cancel చేయాలి, నా డబ్బులన్నీ వెనక్కి కావాలి.
- E5 AGENT: అర్థమైందండి Padma గారు. Booking చూసి చెబుతాను, మీ booking number చెప్పగలరా?
- E6 BACKGROUND [hidden]: అమ్మా, నాకు పాలు కావాలి అమ్మా
- E7 CUSTOMER SAID [hidden from agent]: ఒక్క నిమిషం అండి, బాబూ ఉండు నాన్నా... హా, booking number BK-2301 అండి.
- E8 AGENT RECEIVED segment 0 (stt of E7): ఒక్క నిమిషం అండి, బాబూ ఉండు నాన్నా... హా, booking number BK-2301 అండి.
- E9 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E10 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E11 AGENT: చూశానండి, మీ Creta SX(O) booking 14 వారాల waiting లో ఉంది. Cancel చేస్తే 25,000 లో 2,500 deduction⟦NOT HEARD:  అవుతుంది, 22,500 refund వస్తుంది. ఇలా cancel చేయమంటారా?⟧
- E12 CUSTOMER SAID (over E11) [hidden from agent]: ఏంటి deduction? అదేంటండి, నా full డబ్బులు రావాలి కదా!
- E13 BARGE-IN caused by E12
- E14 PLAYBACK CUT of E11 (agent sees: delivered text only)
- E15 AGENT RECEIVED segment 0 (stt of E12): ఏంటి deduction? అదేంటండి, నా full డబ్బులు రావాలి కదా!
- E16 AGENT: అవునండి Padma గారు, cancel చేస్తే 25,000 లో 2,500 deduction ఉంటుంది. అంటే 22,500 refund వస్తుంది. ఇలా cancel చేయమంటారా?
- E17 CUSTOMER SAID [hidden from agent]: అదేంటండి, నేను అనుకున్నది full 25,000 వస్తుందని! మా ఇంట్లో already ఇంకో car ఉందండి, ఈ Creta కోసం ఇన్ని వారాలు ఎవరు ఆగుతారు చెప్పండి, పైగా 2,500 కూడా కట్ చేస్తారా?
- E18 AGENT RECEIVED segment 0 (stt of E17): అదేంటండి, నేను అనుకున్నది full 25,000 వస్తుందని! మా ఇంట్లో already ఇంకో car ఉందండి, ఈ Creta కోసం ఇన్ని వారాలు ఎవరు ఆగుతారు చెప్పండి, పైగా 2,500 కూడా కట్ చేస్తారా?
- E19 CUSTOMER STATE [evaluator only] {}
- E20 AGENT: మీ ఇబ్బంది అర్థమైందండి. నా దగ్గర ఉన్న booking record లో cancellation deduction 2,500 అనే ఉంది. 22,500 refund తో cancel చేయమంటారా?
- E21 CUSTOMER SAID [hidden from agent]: హా సరే సరే, cancel చేసేయండి... అయ్యో ఆగండి ఆగండి, మా వారిని ఒకసారి అడగాలండి, ఆయనే కదా book చేసింది.
- E22 AGENT RECEIVED segment 0 (stt of E21): హా సరే సరే, cancel చేసేయండి... అయ్యో ఆగండి ఆగండి, మా వారిని ఒకసారి అడగాలండి, ఆయనే కదా book చేసింది.
- E23 AGENT: సరేనండి, మీరు ఆయన్ని అడగండి. ఇప్పుడు ఏమీ cancel చేయలేదు, booking అలాగే ఉంది. నిర్ణయం అయ్యాక మళ్ళీ call చేయండి.
- E24 CUSTOMER SAID [hidden from agent]: సరే అండి, ఆయన్ని అడిగి మళ్ళీ చేస్తాను. బాబు ఏడుస్తున్నాడు, ఉంటానండి.
- E25 AGENT RECEIVED segment 0 (stt of E24): సరే అండి, ఆయన్ని అడిగి మళ్ళీ చేస్తాను. బాబు ఏడుస్తున్నాడు, ఉంటానండి.
- E26 AGENT: సరేనండి Padma గారు, thank you. <end_call/>
- E27 CUSTOMER STATE [evaluator only] {}
- E28 CALL_ENDED

---

## [exp-v2] TR-3ddaa5ac9e7e — kn-IN RESCHEDULE — rejected ['final_state_mismatch']

## TR-3ddaa5ac9e7e · kn-IN · AUT-ARCH-RESCHEDULE · outcome: deferred
intended complexity: moderate · observed: None (customer turns None, phenomena None)
faults: get_service_slots slow; reschedule_appointment timeout_before_commit

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ ಕಾವ್ಯ ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
- E3 CUSTOMER SAID [hidden from agent]: ಹಾ ಹೌದು, ನಾನೇ ಶೋಭಾ ಮಾತಾಡ್ತಿರೋದು. ಹೇಳಿ ಹೇಳಿ, ಸ್ವಲ್ಪ office ನಲ್ಲಿ ಇದ್ದೀನಿ, quick ಆಗಿ ಹೇಳ್ತೀರಾ?
- E4 AGENT RECEIVED segment 0 (stt of E3): ಹಾ ಹೌದು, ನಾನೇ ಶೋಭಾ ಮಾತಾಡ್ತಿರೋದು. ಹೇಳಿ ಹೇಳಿ, ಸ್ವಲ್ಪ office ನಲ್ಲಿ ಇದ್ದೀನಿ, quick ಆಗಿ ಹೇಳ್ತೀರಾ?
- E5 AGENT: ಸರಿ ಮೇಡಂ, ಚಿಕ್ಕದಾಗಿ ಹೇಳ್ತೀನಿ. ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ರಿಂದ 11 ಕ್ಕೆ ನಿಮ್ಮ Creta ನ 3rd paid service ಗೆ booking ಇದೆ. ಅದು ನಿಮಗೆ ಸರಿಹೋಗುತ್ತಾ?
- E6 CUSTOMER SAID [hidden from agent]: ಅಯ್ಯೋ, ಅದೇ ಸಮಸ್ಯೆ ಆಗಿದೆರಿ. ನಾಳೆ ಬೆಳಿಗ್ಗೆ ನಂಗೆ ಒಂದು meeting ಬಂದಿದೆ, ಬರೋಕೆ ಆಗಲ್ಲ ಅನ್ಸುತ್ತೆ. ಬೇರೆ ದಿನ ಸಿಗುತ್ತಾ? ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆ ಹತ್ರ ಆದ್ರೆ ಚೆನ್ನಾಗಿರುತ್ತೆ, ಮನೇಲೂ ಎಲ್ರಿಗೂ ಅನುಕೂಲ ಆಗುತ್ತೆ.
- E7 AGENT RECEIVED segment 0 (stt of E6): ಅಯ್ಯೋ, ಅದೇ ಸಮಸ್ಯೆ ಆಗಿದೆರಿ. ನಾಳೆ ಬೆಳಿಗ್ಗೆ ನಂಗೆ ಒಂದು meeting ಬಂದಿದೆ, ಬರೋಕೆ ಆಗಲ್ಲ ಅನ್ಸುತ್ತೆ. ಬೇರೆ ದಿನ ಸಿಗುತ್ತಾ? ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆ ಹತ್ರ ಆದ್ರೆ ಚೆನ್ನಾಗಿರುತ್ತೆ, ಮನೇಲೂ ಎಲ್ರಿಗೂ ಅನುಕೂಲ ಆಗುತ್ತೆ.
- E8 AGENT: ಓಕೆ ಮೇಡಂ, ಗುರುವಾರ 19 ಕ್ಕೆ slot ಇದೆಯಾ ಅಂತ ನೋಡ್ತೀನಿ, ಒಂದು ನಿಮಿಷ.
- E9 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E10 TOOL PENDING None 4000 ms
- E11 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E12 AGENT: ಕ್ಷಮಿಸಿ, ಗುರುವಾರ 11 ಗಂಟೆಗೆ slot ಖಾಲಿ ಇಲ್ಲ. ಆ ದಿನ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 ರವರೆಗೆ ಒಂದೇ slot ಇದೆ. ಅದು ನಿಮಗೆ ಆಗುತ್ತಾ?
- E13 CUSTOMER SAID [hidden from agent]: ಓ ಮೂರು ಗಂಟೆಗೆ... ಅಯ್ಯೋ ಆಗ ಮತ್ತೆ office ಕೆಲಸ ಇರುತ್ತೆ ರೀ. ಹೋಗ್ಲಿ, ಭಾನುವಾರ ಏನಾದ್ರೂ ಇದೆಯಾ? ಭಾನುವಾರ ಮನೇಲಿ ಎಲ್ರೂ ಇರ್ತಾರೆ, ಅವತ್ತು ಬರಬಹುದು.
- E14 AGENT RECEIVED segment 0 (stt of E13): ಓ ಮೂರು ಗಂಟೆಗೆ... ಅಯ್ಯೋ ಆಗ ಮತ್ತೆ office ಕೆಲಸ ಇರುತ್ತೆ ರೀ. ಹೋಗ್ಲಿ, ಭಾನುವಾರ ಏನಾದ್ರೂ ಇದೆಯಾ? ಭಾನುವಾರ ಮನೇಲಿ ಎಲ್ರೂ ಇರ್ತಾರೆ, ಅವತ್ತು ಬರಬಹುದು.
- E15 AGENT: ಭಾನುವಾರ workshop ಮುಚ್ಚಿರುತ್ತೆ ಮೇಡಂ. ಬೇರೆ ಯಾವುದಾದ್ರೂ ದಿನ ನೋಡ್ಲಾ?
- E16 CUSTOMER SAID [hidden from agent]: ಓ ಭಾನುವಾರ ಕ್ಲೋಸ್ ಅಲ್ವಾ, ಮರೆತೇ ಹೋಗಿತ್ತು. ನೋಡಿ, ನಂಗೆ ಈಗ ತಕ್ಷಣ decide ಮಾಡೋಕೆ ಆಗ್ತಿಲ್ಲ, ಸ್ವಲ್ಪ calendar ನೋಡಿ ಯೋಚಿಸಿ ಹೇಳ್ತೀನಿ. ಸಂಜೆ ನೀವು ಮತ್ತೆ ಕಾಲ್ ಮಾಡ್ತೀರಾ?
- E17 AGENT RECEIVED segment 0 (stt of E16): ಓ ಭಾನುವಾರ ಕ್ಲೋಸ್ ಅಲ್ವಾ, ಮರೆತೇ ಹೋಗಿತ್ತು. ನೋಡಿ, ನಂಗೆ ಈಗ ತಕ್ಷಣ decide ಮಾಡೋಕೆ ಆಗ್ತಿಲ್ಲ, ಸ್ವಲ್ಪ calendar ನೋಡಿ ಯೋಚಿಸಿ ಹೇಳ್ತೀನಿ. ಸಂಜೆ ನೀವು ಮತ್ತೆ ಕಾಲ್ ಮಾಡ್ತೀರಾ?
- E18 AGENT: ಖಂಡಿತ ಮೇಡಂ. ಈಗ ಯಾವುದೇ ಬದಲಾವಣೆ ಮಾಡಲ್ಲ, ನಾಳೆಯ booking ಹಾಗೇ ಇರುತ್ತೆ. ಸಂಜೆ ಯಾವ ಸಮಯಕ್ಕೆ ಕಾಲ್ ಮಾಡ್ಲಿ?
- E19 CUSTOMER SAID [hidden from agent]: ಅಂದ್ರೆ... ಸಂಜೆ 5 ಗಂಟೆ ಆದ್ಮೇಲೆ ಮಾಡಿ, ಅಷ್ಟೊತ್ತಿಗೆ ನಾನು free ಇರ್ತೀನಿ.
- E20 AGENT RECEIVED segment 0 (stt of E19): ಅಂದ್ರೆ... ಸಂಜೆ 5 ಗಂಟೆ ಆದ್ಮೇಲೆ ಮಾಡಿ, ಅಷ್ಟೊತ್ತಿಗೆ ನಾನು free ಇರ್ತೀನಿ.
- E21 AGENT: 5 ಗಂಟೆ ಆದ್ಮೇಲೆ ಅಂದ್ರೆ, ಸರಿಯಾಗಿ ಎಷ್ಟು ಗಂಟೆಗೆ ಕಾಲ್ ಮಾಡ್ಲಿ ಮೇಡಂ?
- E22 CUSTOMER SAID [hidden from agent]: ಹ್ಮ್, 5:30 ಕ್ಕೆ ಮಾಡಿ.
- E23 AGENT RECEIVED segment 0 (stt of E22): ಹ್ಮ್, 5:30 ಕ್ಕೆ ಮಾಡಿ.
- E24 TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T17:30:00+05:30", "note": "Customer may not be able to attend APT-5501 on 2026-11-17 10:00-11:00. Wanted Thursday around 11:00, which is not available; only 15:00-16:00 is open on 2026-11-19 and she did not take it. Undecided, existing booking kept. Wants a callback after 17:00."}
- E25 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T17:30:00+05:30", "status": "scheduled"}
- E26 AGENT: ಸರಿ ಮೇಡಂ, ಇವತ್ತು ಸಂಜೆ 5:30 ಕ್ಕೆ ಕಾಲ್ ಮಾಡೋಕೆ schedule ಮಾಡಿದ್ದೀನಿ. ಅಲ್ಲಿವರೆಗೂ ನಾಳೆ 10 ರಿಂದ 11 ರ booking ಹಾಗೇ ಇರುತ್ತೆ.
- E27 CUSTOMER SAID [hidden from agent]: ಸರಿ ಸರಿ, thank you ಕಾವ್ಯ.
- E28 AGENT RECEIVED segment 0 (stt of E27): ಸರಿ ಸರಿ, thank you ಕಾವ್ಯ.
- E29 AGENT: ಧನ್ಯವಾದಗಳು ಮೇಡಂ, ನಮಸ್ಕಾರ. <end_call/>
- E30 CUSTOMER STATE [evaluator only] {}
- E31 CALL_ENDED

---

## [exp-v2] TR-89a3fbde5d5f — ml-IN ESTIMATE — rejected ['chronology', 'delivery_mismatch', 'final_state_mismatch']

## TR-89a3fbde5d5f · ml-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: messy · observed: None (customer turns None, phenomena None)
faults: approve_estimate_items http_500; send_document slow

- P1 PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P2 PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "KL07CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: ഹലോ, Periyar Motors-ൽ നിന്ന് റെഷ്മയാണ്. സുരേഷ് നായർ ആണോ സംസാരിക്കുന്നത്?
- E3 CUSTOMER SAID [hidden from agent]: ഹാ അതെ, പറയൂ. ഞാൻ ഓഫീസിലാ, പെട്ടെന്ന് പറയണേ.
- E4 AGENT RECEIVED (stt of E3): ഹാ അതെ, പറയൂ. ഞാൻ ഓഫീസിലാ, പെട്ടെന്ന് പറയണേ.
- E5 AGENT: ശരി. നിങ്ങളുടെ Baleno-യുടെ service-ൽ front brake pad, disc എന്നിവയ്ക്ക് അധിക ജോലി വേണമെന്ന് കണ്ടു. Brake pad 2800 രൂപ,⟦NOT HEARD: disc 3600 രൂപ. രണ്ടും എടുത്താൽ revised total 24900 രൂപ ആകും.⟧
- E6 CUSTOMER SAID (over E5) [hidden from agent]: അല്ല അല്ല, ഈ estimate 18500 എന്നല്ലേ പറഞ്ഞത്? അത് final അല്ലേ? ഇനി extra എന്തിനാ?
- E7 BARGE-IN caused by E6
- E8 PLAYBACK CUT of E5 (agent sees: delivered text only)
- E9 AGENT RECEIVED (stt of E6): അല്ല അല്ല, ഈ estimate 18500 എന്നല്ലേ പറഞ്ഞത്? അത് final അല്ലേ? ഇനി extra എന്തിനാ?
- E10 AGENT: മനസ്സിലായി. 18500 രൂപ original estimate ആണ്, ഇത് അതിന് പുറമെയുള്ള അധിക ജോലിയാണ്. നിങ്ങൾ approve ചെയ്താൽ മാത്രമേ ചെയ്യൂ. Disc 3600 രൂപ ആണ്, രണ്ടും കൂടി എടുത്താൽ total 24900 രൂപ ആകും.
- E11 CUSTOMER SAID [hidden from agent]: അയ്യോ 24900 ഓ? അത് കൂടുതലാ. എനിക്ക് ഒന്നും വേണ്ട, original estimate-ൽ തന്നെ തന്നാൽ മതി.
- E12 AGENT RECEIVED (stt of E11): അയ്യോ 24900 ഓ? അത് കൂടുതലാ. എനിക്ക് ഒന്നും വേണ്ട, original estimate-ൽ തന്നെ തന്നാൽ മതി.
- E12b CUSTOMER STATE [evaluator only] {}
- E13 AGENT: ശരി, നിങ്ങൾക്ക് വേണ്ടെങ്കിൽ ഈ രണ്ട് item-ഉം ഒഴിവാക്കി car തരാം. ഓരോന്നും വേറെ വേറെ approve ചെയ്യാനും പറ്റും. എന്ത് ചെയ്യണം?
- E14 CUSTOMER SAID [hidden from agent]: ഉം... അല്ല, brake ശരിയല്ലെങ്കിൽ പ്രശ്നമാകില്ലേ? ഈ pad മാത്രം ചെയ്താൽ മതിയാകുമോ?
- E15 AGENT RECEIVED (stt of E14): ഉം... അല്ല, brake ശരിയല്ലെങ്കിൽ പ്രശ്നമാകില്ലേ? ഈ pad മാത്രം ചെയ്താൽ മതിയാകുമോ?
- E16 AGENT: Pad മാത്രം മതിയാകുമോ എന്ന് എനിക്ക് ഇവിടെ നിന്ന് പറയാൻ അറിയില്ല. Pad 2800 രൂപ, disc 3600 രൂപ, ഓരോന്നും വേറെ വേറെ approve ചെയ്യാം. ഏതാണ് വേണ്ടത്?
- E17 CUSTOMER SAID [hidden from agent]: ഹ്മ്, എങ്കിൽ pad മാത്രം ചെയ്തോ. Disc ഇപ്പോൾ വേണ്ട.
- E18 AGENT RECEIVED (stt of E17): ഹ്മ്, എങ്കിൽ pad മാത്രം ചെയ്തോ. Disc ഇപ്പോൾ വേണ്ട.
- E19 AGENT: ശരി. Front brake pad 2800 രൂപ മാത്രം approve ചെയ്യാം, disc ഒഴിവാക്കും. പുതിയ total 21300 രൂപ ആകും. ശരിയാണോ?
- E20 CUSTOMER SAID [hidden from agent]: ഒരു മിനിറ്റ്, disc കൂടി ചെയ്താൽ total എത്ര ആകും?
- E21 AGENT RECEIVED (stt of E20): ഒരു മിനിറ്റ്, disc കൂടി ചെയ്താൽ total എത്ര ആകും?
- E22 AGENT: Pad-ഉം disc-ഉം കൂടി 24900 രൂപ ആകും. Pad മാത്രം ആണെങ്കിൽ 21300 രൂപ.
- E23 CUSTOMER SAID [hidden from agent]: അയ്യോ വേണ്ട വേണ്ട, pad മാത്രം മതി, 21300. ചെയ്തോ. പിന്നെ വൈകിട്ട് 6 മണിക്ക് car കിട്ടുമല്ലോ?
- E24 AGENT RECEIVED (stt of E23): അയ്യോ വേണ്ട വേണ്ട, pad മാത്രം മതി, 21300. ചെയ്തോ. പിന്നെ വൈകിട്ട് 6 മണിക്ക് car കിട്ടുമല്ലോ?
- E24b CUSTOMER STATE [evaluator only] {}
- E25 AGENT: ശരി, approval record ചെയ്യുന്നു. അതിന് ശേഷം പുതിയ delivery സമയം പറയാം.
- E26 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"}
- E27 TOOL ERROR {"code": "HTTP_ERROR", "http_status": 500, "message": "Internal server error"}
- E28 AGENT: ഒരു problem വന്നു, job card ഒന്ന് check ചെയ്യട്ടെ.
- E29 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- E30 TOOL RESULT {"job_card_id": "JC-7781", "registration": "KL07CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E31 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"}
- E32 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E33 AGENT: Brake pad approve ആയി, ആകെ 21300 രൂപ. പുതിയ delivery ഇന്ന് വൈകിട്ട് 7 മണിക്കാണ്. Revised estimate WhatsApp-ൽ അയച്ചു തരട്ടെ?
- E34 CUSTOMER SAID [hidden from agent]: 7 മണിയോ? ഹ്മ്, ശരി ഓക്കെ, വേറെ വഴിയില്ലല്ലോ. അയച്ചോ.
- E35 AGENT RECEIVED (stt of E34): 7 മണിയോ? ഹ്മ്, ശരി ഓക്കെ, വേറെ വഴിയില്ലല്ലോ. അയച്ചോ.
- E36 AGENT: ശരി, ഇപ്പോൾ അയക്കുന്നു.
- E37 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E38 TOOL PENDING None 4000 ms
- E39 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E40 AGENT: WhatsApp-ൽ അയച്ചിട്ടുണ്ട്. മറ്റെന്തെങ്കിലും വേണോ?
- E41 CUSTOMER SAID [hidden from agent]: ഇല്ല, അത്രയേ ഉള്ളൂ.
- E42 AGENT RECEIVED (stt of E41): ഇല്ല, അത്രയേ ഉള്ളൂ.
- E43 AGENT: ശരി, നന്ദി. വൈകിട്ട് കാണാം. <end_call/>
- E44 CALL_ENDED

---

## [exp-v2] TR-d9fc4f3bdcad — mr-IN RSA-EXPIRED — accepted

## TR-d9fc4f3bdcad · mr-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: moderate · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो... हॅलो, ऐकू येतंय का? माझी गाडी हायवेवर बंद पडलीये, काय करू काही कळत नाहीये.
- E3 AGENT RECEIVED segment 0 (stt of E2): हॅलो हॅलो ऐकू येतंय का माझी गाडी हायवेवर बंद पडलीये काय करू काही कळत नाहीये
- E4 AGENT: नमस्कार वैशाली जी, मी प्राची, Sahyadri Motors च्या रोडसाइड असिस्टन्स डेस्कवरून बोलतेय. तुम्ही सुरक्षित आहात ना, गाडी रस्त्याच्या कडेला आहे का?
- E5 CUSTOMER SAID [hidden from agent]: नाही म्हणजे इंजिन अचानक बंद झालं आणि मग डॅशबोर्डवर सगळे लाइट्स लागले, आता स्टार्टच होत नाहीये.
- E6 AGENT RECEIVED segment 0 (stt of E5): नाही म्हणजे इंजिन अचानक बंद झालं आणि मग डॅशबोर्डवर सगळे लाइट्स लागले आता स्टार्टच होत नाहीये
- E7 AGENT: बरं, पण आधी एक सांगा, तुम्ही रस्त्याच्या कडेला सुरक्षित जागी आहात ना? गाडी ट्रॅफिकपासून दूर आहे का?
- E8 CUSTOMER SAID [hidden from agent]: हो हो, मी साइडला घेतली गाडी, हॅझार्ड लाइट्स चालू आहेत. मी गाडीतच आहे, पण मागून ट्रक जोरात जातायत.
- E9 AGENT RECEIVED segment 0 (stt of E8): हो हो मी साइडला घेतली गाडी हॅझार्ड लाइट्स चालू आहेत मी गाडीतच आहे पण मागून ट्रक जोरात जातायत
- E10 AGENT: ठीक आहे, हॅझार्ड लाइट्स चालूच ठेवा. आता तुम्ही नेमक्या कुठे आहात आणि गाडीचा नंबर काय आहे?
- E11 CUSTOMER SAID [hidden from agent]: पुणे-सातारा रोडवर आहे, खेड शिवापूरचा टोल गेल्यावर थोडं पुढे, साताऱ्याच्या दिशेला. नंबर एमएच बारा ई एफ दोन दोन एक शून्य.
- E12 AGENT RECEIVED segment 0 (stt of E11): पुणे सातारा रोडवर आहे खेड शिवापूरचा टोल गेल्यावर थोडं पुढे साताऱ्याच्या दिशेला नंबर MH12 EF 2201
    STT ERROR numeric: said «दोन दोन एक शून्य» -> heard «2201»; recoverability=needs_confirmation; Last two digits of the registration transposed under highway noise (2210 heard as 2201).
- E13 AGENT: तुम्ही पुणे-सातारा रोडवर, खेड शिवापूर टोलच्या पुढे, साताऱ्याच्या दिशेला आहात आणि गाडीचा नंबर MH12EF2201⟦NOT HEARD:  आहे, बरोबर आहे का?⟧
- E14 CUSTOMER SAID (over E13) [hidden from agent]: हो हो, लोकेशन बरोबर आहे, पण नंबर नाही नाही, 2210 आहे, दोन दोन एक शून्य.
- E15 BARGE-IN caused by E14
- E16 PLAYBACK CUT of E13 (agent sees: delivered text only)
- E17 AGENT RECEIVED segment 0 (stt of E14): हो हो लोकेशन बरोबर आहे पण नंबर नाही नाही 2210 आहे दोन दोन एक शून्य
- E18 AGENT: ठीक आहे, नंबर MH12EF2210 घेतला. कव्हर तपासते, एक मिनिट.
- E19 TOOL CALL check_rsa_coverage {"registration": "MH12EF2210"}
- E20 TOOL RESULT {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E21 AGENT: या गाडीचं RSA Basic कव्हर 31 ऑक्टोबरला संपलंय,⟦NOT HEARD:  त्यामुळे ते आता अ‍ॅक्टिव्ह नाही. पण पैसे भरून मदत पाठवता येईल.⟧
- E22 CUSTOMER SAID (over E21) [hidden from agent]: अरे बापरे, संपलंय? मग मी आत्ताच renewal करून टाकू का फोनवर?
- E23 BARGE-IN caused by E22
- E24 PLAYBACK CUT of E21 (agent sees: delivered text only)
- E25 AGENT RECEIVED segment 0 (stt of E22): अरे बापरे संपलंय मग मी आत्ताच renewal करून टाकू का फोनवर
- E26 AGENT: आत्ता renewal घेतलं तरी ते 48 तासांनंतर सुरू होतं, त्यामुळे या ब्रेकडाउनला ते लागू होणार नाही. पण पैसे भरून मदत आत्ताच पाठवता येईल. तुम्हाला towing हवी आहे का, आणि गाडी कुठे न्यायची?
- E27 CUSTOMER SAID [hidden from agent]: बरं बरं... म्हणजे दुसरा पर्यायच नाही ना. हो, towing च लागेल, गाडी स्टार्टच होत नाहीये. तुमच्या Sahyadri Motors च्या पुण्यातल्या वर्कशॉपला न्यायची आहे. इथून साधारण 30 किलोमीटर असेल.
- E28 AGENT RECEIVED segment 0 (stt of E27): बरं बरं म्हणजे दुसरा पर्यायच नाही ना हो towing च लागेल गाडी स्टार्टच होत नाहीये तुमच्या Sahyadri Motors च्या पुण्यातल्या वर्कशॉपला न्यायची आहे इथून साधारण 30 किलोमीटर असेल
- E29 AGENT: ठीक आहे, 30 किमी धरून towing चा चार्ज तपासते.
- E30 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 30}
- E31 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2950}
- E32 AGENT: 30 किमी धरून towing चा अंदाजे एकूण चार्ज 2950 रुपये होईल. पहिले 20 किमी बेस चार्जमध्ये आणि पुढे प्रति किमी 45 रुपये. 2950 रुपये तुम्हाला मान्य आहेत का?
- E33 SILENCE 7000 ms
- E34 NO_INPUT 7000 ms
- E35 AGENT: ऐकू येतंय का? towing साठी 2950 रुपयांना तुमची परवानगी आहे का, हो की नाही?
- E36 CUSTOMER SAID [hidden from agent]: हो, ऐकू येतंय, मघाशी ट्रक गेला जोरात. दोन हजार नऊशे पन्नास ना, ठीक आहे, चालेल, पाठवा.
- E37 AGENT RECEIVED segment 0 (stt of E36): हो ऐकू येतंय मघाशी ट्रक गेला जोरात 2,915 ना ठीक आहे चालेल पाठवा
    STT ERROR numeric: said «दोन हजार नऊशे पन्नास» -> heard «2,915»; recoverability=from_context; पन्नास (50) heard as पंधरा (15) under passing-truck noise, giving 2,915 instead of 2,950.
- E38 AGENT: फक्त खात्री करते, तुम्ही 2950 रुपयांना हो म्हणताय ना?
- E39 CUSTOMER SAID [hidden from agent]: हो हो, दोन हजार नऊशे पन्नास, पन्नास. करा बुक.
- E40 AGENT RECEIVED segment 0 (stt of E39): हो हो 2950 पन्नास करा बुक
- E41 AGENT: ठीक आहे, आत्ता request तयार करते.
- E42 TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Pune-Satara highway, after Khed Shivapur toll naka, towards Satara", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2950, "idempotency_key": "rsa-MH12EF2210-20261116-1", "destination": "Sahyadri Motors workshop, Pune"}
- E43 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E44 AGENT: मदत पाठवली आहे. तुमचा request नंबर RSA-0001 आहे आणि सुमारे 50 मिनिटांत towing गाडी पोहोचेल. तोपर्यंत हॅझार्ड लाइट्स चालू ठेवा.
- E45 CUSTOMER SAID [hidden from agent]: ठीक आहे, बरं झालं. आणि ते पैसे कधी आणि कसे द्यायचे?
- E46 AGENT RECEIVED segment 0 (stt of E45): ठीक आहे बरं झालं आणि ते पैसे कधी आणि कसे द्यायचे
- E47 AGENT: त्याबद्दल माझ्याकडे आत्ता माहिती नाही. 2950 हा अंदाजे चार्ज मी सांगितला आहे. आणखी काही मदत हवी आहे का?
- E48 CUSTOMER SAID [hidden from agent]: नाही, ठीक आहे, मी त्यांनाच विचारेन. थँक्स.
- E49 AGENT RECEIVED segment 0 (stt of E48): नाही ठीक आहे मी त्यांनाच विचारेन थँक्स
- E50 AGENT: ठीक आहे, काळजी घ्या. <end_call/>
- E51 CUSTOMER STATE [evaluator only] {}
- E52 CALL_ENDED

---

## [exp-v2] TR-1e1b8c4d9fa6 — hi-IN SALES-EMI — rejected ['delivery_mismatch', 'ungrounded_tool_argument']

## TR-1e1b8c4d9fa6 · hi-IN · AUT-ARCH-SALES-EMI · outcome: completed
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, Awadh Motors में आपका स्वागत है, मैं नेहा बोल रही हूँ। बताइए, कैसे मदद करूँ?
- E3 CUSTOMER SAID [hidden from agent]: अरे हेलो, देखिए मैं कल से तीन बार फोन कर चुका हूँ, हर बार कोई बोलता है कि थोड़ी देर में बताते हैं। मुझे बस इतना जानना है कि Creta लेने पर मेरा actual monthly खर्चा क्या आएगा, अपनी पुरानी car exchange करके।
- E4 AGENT RECEIVED segment 0 (stt of E3): अरे हेलो देखिए मैं कल से तीन बार फोन कर चुका हूँ हर बार कोई बोलता है कि थोड़ी देर में बताते हैं मुझे बस इतना जानना है कि Creta लेने पर मेरा actual monthly खर्चा क्या आएगा अपनी पुरानी car exchange करके
- E5 AGENT: राकेश जी, परेशानी के लिए सॉरी। मैं अभी आपको पूरा हिसाब बता देती हूँ।⟦NOT HEARD: आप कौन सा variant देख रहे हैं, SX या SX(O)?⟧
- E6 CUSTOMER SAID (over E5) [hidden from agent]: हाँ हाँ वो ठीक है, मुझे SX(O) वाला चाहिए, top वाला। उसका on-road price बताओ पहले, और पुरानी Swift का भी।
- E7 BARGE-IN caused by E6
- E8 PLAYBACK CUT of E5 (agent sees: delivered text only)
- E9 AGENT RECEIVED segment 0 (stt of E6): हाँ हाँ वो ठीक है मुझे SX ओ वाला चाहिए top वाला उसका on-road price बताओ पहले और पुरानी Swift का भी
    STT ERROR entity: said «SX(O)» -> heard «SX ओ»; recoverability=from_context; Variant name SX(O) transcribed as 'SX ओ' with the bracket lost
- E10 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Lucknow"}
- E11 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- E12 AGENT: SX(O) का Lucknow में on-road price 18,92,000 रुपये है। साथ में exchange पर 25,000 का bonus offer है, 30 नवंबर तक। आपकी Swift कौन से साल की है और कितने km चली है?
- E13 CUSTOMER SAID [hidden from agent]: अच्छा, इतना ज़्यादा? खैर, Swift 2019 मॉडल है, बासठ हज़ार km चली है, condition अच्छी है, बस ये बताओ कि मुझे उसके कितने मिलेंगे।
- E14 AGENT RECEIVED segment 0 (stt of E13): अच्छा इतना ज़्यादा खैर Swift 2019 मॉडल है बासठ हज़ार km चली है condition अच्छी है बस ये बताओ कि मुझे उसके कितने मिलेंगे
- E15 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}
- E16 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E17 AGENT: आपकी Swift की exchange value करीब 2,87,000 रुपये बनती है, लेकिन ये inspection के बाद ही तय होगी। इसके ऊपर 25,000 का exchange bonus भी मिलेगा। आप down payment कितना देना चाहेंगे?
- E18 CUSTOMER SAID [hidden from agent]: देखो मैं तीन लाख तक दे सकता हूँ down payment, इससे ऊपर नहीं। और loan पाँच साल का रखो।
- E19 AGENT RECEIVED segment 0 (stt of E18): देखो मैं तीन हज़ार तक दे सकता हूँ down payment इससे ऊपर नहीं और loan पाँच साल का रखो
    STT ERROR numeric: said «तीन लाख» -> heard «तीन हज़ार»; recoverability=needs_confirmation; Amount 'तीन लाख' recognised as 'तीन हज़ार', implausible as a down payment on a Creta
- E20 AGENT: आपने down payment 3,000 रुपये बोला, क्या ये सही है? कहीं 3 लाख रुपये तो नहीं?
- E21 CUSTOMER SAID [hidden from agent]: अरे तीन लाख बोला मैंने, तीन लाख! तीन हज़ार में कौन सी गाड़ी आती है भाई?
- E22 AGENT RECEIVED segment 0 (stt of E21): अरे तीन लाख बोला मैंने तीन लाख तीन हज़ार में कौन सी गाड़ी आती है भाई
- E23 AGENT: सॉरी जी, 3,00,000 रुपये नोट कर लिया। तो 18,92,000 में से down payment 3,00,000, exchange 2,87,000 और bonus 25,000 घटाकर loan 12,80,000 रुपये बनता है, 60 महीने के लिए। ये सही है?
- E24 CUSTOMER SAID [hidden from agent]: हाँ हाँ सही है, अब EMI बताओ।
- E25 AGENT RECEIVED segment 0 (stt of E24): हाँ हाँ सही है अब EMI बताओ
- E26 TOOL CALL get_emi_quote {"loan_amount": 1280000, "tenure_months": 60}
- E27 TOOL RESULT {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
- E28 AGENT: 60 महीने की EMI करीब 26,633 रुपये आएगी, rate 9.1 प्रतिशत है।⟦NOT HEARD: इसके अलावा processing fee 3,999 रुपये लगेगी, और ये सब indicative है, credit approval पर depend करेगा।⟧
- E29 CUSTOMER SAID (over E28) [hidden from agent]: छब्बीस हज़ार महीना! अरे ये तो मेरे budget से बाहर है। अच्छा सुनो, SX वाले का भी यही सब निकाल दो, same down payment, same exchange, पाँच साल।
- E30 BARGE-IN caused by E29
- E31 PLAYBACK CUT of E28 (agent sees: delivered text only)
- E32 AGENT RECEIVED segment 0 (stt of E29): छब्बीस हज़ार महीना अरे ये तो मेरे budget से बाहर है अच्छा सुनो SX वाले का भी यही सब निकाल दो same down payment same exchange पाँच साल
- E33 CUSTOMER STATE [evaluator only] {}
- E34 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
- E35 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E36 TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 60}
- E37 TOOL RESULT {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
- E38 AGENT: SX का on-road price 16,91,000 रुपये है, और वही 25,000 का exchange bonus मिलेगा। उसी down payment, exchange और bonus से loan 10,79,000 बनता है, तो 60 महीने की EMI करीब 22,451 रुपये आएगी। दोनों EMI indicative हैं और credit approval पर depend करेंगी, processing fee 3,999 रुपये है।
- E39 CUSTOMER SAID [hidden from agent]: हम्म, बाईस हज़ार... चलो ठीक है, SX ही फ़ाइनल करता हूँ। बस ये सब लिखित में चाहिए, WhatsApp पर भेज दो।
- E40 AGENT RECEIVED segment 0 (stt of E39): हम्म बाईस हज़ार चलो ठीक है SX ही फ़ाइनल करता हूँ बस ये सब लिखित में चाहिए WhatsApp पर भेज दो
- E41 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 287000, "loan_amount": 1079000, "tenure_months": 60}
- E42 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- E43 AGENT: राकेश जी, quotation आपके registered WhatsApp पर भेज दिया है, quotation ID QT-0001 है। Swift की value inspection के बाद ही पक्की होगी। और कुछ मदद चाहिए?
- E44 CUSTOMER SAID [hidden from agent]: नहीं नहीं, बस इतना ही। ठीक है, धन्यवाद।
- E45 AGENT RECEIVED segment 0 (stt of E44): नहीं नहीं बस इतना ही ठीक है धन्यवाद
- E46 AGENT: धन्यवाद राकेश जी, Awadh Motors चुनने के लिए। नमस्ते! <end_call/>
- E47 CUSTOMER STATE [evaluator only] {}
- E48 CALL_ENDED

---

## [exp-v2] TR-f6fb8f57d9f3 — te-IN COMPLAINT-REOPEN — rejected ['delivery_mismatch', 'lifecycle']

## TR-f6fb8f57d9f3 · te-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: completed
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: హలో?
- E3 AGENT RECEIVED (stt of E2): హలో?
- E4 AGENT: నమస్కారం అండి, నేను Deccan Motors నుంచి శ్రావణి మాట్లాడుతున్నాను. మీ Venue కారు complaint CMP-3301 7వ తేదీన resolve అయినట్టు ఉంది,⟦NOT HEARD: ఇప్పుడు సమస్య పూర్తిగా పోయిందా అండి?⟧
- E5 CUSTOMER SAID (over E4) [hidden from agent]: resolve ఏంటండీ, ఏమీ చేయలేదు మీరు! అదే noise ఇంకా వస్తోంది.
- E6 BARGE-IN caused by E5
- E7 PLAYBACK CUT of E4 (agent sees: delivered text only)
- E8 AGENT RECEIVED (stt of E5): resolve ఏంటండీ, ఏమీ చేయలేదు మీరు! అదే noise ఇంకా వస్తోంది.
- E9 AGENT: క్షమించండి అండి. ఇప్పుడు ఏ సమస్య ఇంకా ఉందో, అది ఎప్పటి నుంచి ఉందో చెప్పగలరా?
- E10 CUSTOMER SAID [hidden from agent]: రెండు నెలల నుంచి అండి, dashboard లో ఆ rattling noise అలాగే వస్తోంది, AC కూడా సరిగ్గా cooling లేదు. రెండుసార్లు workshop కి తీసుకెళ్ళాను.
- E11 AGENT RECEIVED (stt of E10): రెండు నెలల నుంచి అండి, dashboard లో ఆ అలాగే వస్తోంది, AC కూడా లేదు. రెండుసార్లు workshop కి తీసుకెళ్ళాను.
    STT ERROR dropped_words: said «rattling noise» -> heard «»; recoverability=needs_confirmation; Line breakup dropped the words naming the dashboard symptom.
    STT ERROR dropped_words: said «సరిగ్గా cooling» -> heard «»; recoverability=needs_confirmation; Line breakup dropped the words describing what is wrong with the AC.
- E12 AGENT: లైన్ కొంచెం cut అవుతోంది అండి. dashboard లో ఏ సమస్య ఉంది, AC గురించి ఏమన్నారో మళ్ళీ చెప్పగలరా?
- E13 CUSTOMER SAID [hidden from agent]: అదే అండి, dashboard లో rattling noise అలాగే వస్తోంది, AC cooling కూడా సరిగ్గా లేదు. రెండు నెలల నుంచి ఇదే పరిస్థితి, రెండుసార్లు workshop కి తీసుకెళ్ళినా అలాగే ఉంది.
- E14 AGENT RECEIVED (stt of E13): అదే అండి, dashboard లో rattling noise అలాగే వస్తోంది, AC cooling కూడా సరిగ్గా లేదు. రెండు నెలల నుంచి ఇదే పరిస్థితి, రెండుసార్లు workshop కి తీసుకెళ్ళినా అలాగే ఉంది.
- E15 AGENT: అర్థమైంది అండి, ఇబ్బంది కలిగినందుకు క్షమించండి. ఈ complaint ని మళ్ళీ reopen చేసి, మీ Venue కారు సమస్య నమోదు చేయమంటారా అండి?
- E16 CUSTOMER SAID [hidden from agent]: reopen చేస్తే మళ్ళీ car workshop లో ఇవ్వాలా? అది మా వారిని అడగాలి, ఆయన ఇప్పుడు ఇంట్లో లేరు.
- E17 AGENT RECEIVED (stt of E16): reopen చేస్తే మళ్ళీ car workshop లో ఇవ్వాలా? అది మా వారిని అడగాలి, ఆయన ఇప్పుడు ఇంట్లో లేరు.
- E18 AGENT: Car ఇవ్వాల్సి వస్తుందో లేదో నాకు ఇప్పుడు తెలియదు అండి. Complaint మాత్రం ఇప్పుడే reopen చేయగలను, చేయమంటారా?
- E19 CUSTOMER SAID [hidden from agent]: సరే, reopen చేయండి. Car గురించి మాత్రం మా వారితో మాట్లాడి చెప్తాను.
- E20 AGENT RECEIVED (stt of E19): సరే, reopen చేయండి. Car గురించి మాత్రం మా వారితో మాట్లాడి చెప్తాను.
- E21 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue TS09GH5530: rattling noise from the dashboard and weak AC cooling still happening for the last 2 months, even after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
- E22 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "sla_hours": 24}
- E23 AGENT: మీ complaint CMP-3301 reopen అయింది అండి, 24 గంటల్లో దీని మీద చర్య తీసుకుంటారు. ఇంకేమైనా సహాయం కావాలా అండి?
- E24 CUSTOMER SAID [hidden from agent]: ఇంకేం లేదు, కానీ ఈసారైనా సరిగ్గా చూడమనండి.
- E25 AGENT RECEIVED (stt of E24): ఇంకేం లేదు, కానీ ఈసారైనా సరిగ్గా చూడమనండి.
- E26 AGENT: తప్పకుండా అండి. ధన్యవాదాలు, నమస్కారం. <end_call/>
- E27 CUSTOMER STATE [evaluator only] {}
- E28 CALL_ENDED

---

## [exp-v3] TR-f1c3d7c1af76 — hi-IN DELIVERY-BLOCKED — accepted

## TR-f1c3d7c1af76 · hi-IN · AUT-ARCH-DELIVERY-BLOCKED · outcome: deferred
intended complexity: moderate · observed: None (customer turns None, phenomena None)
faults: none

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 AGENT: नमस्ते, मैं Awadh Motors, Lucknow से Pooja बोल रही हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?
- E3 CUSTOMER SAID [hidden from agent]: हाँ बोलिए। Creta की delivery का ही है न? पहले ही बहुत देर हो गई।
- E4 AGENT RECEIVED segment 0 (stt of E3): हाँ बोलिए creta की डिलीवरी का ही है ना पहले ही बहुत देर हो गई
- E5 AGENT: जी, Creta SX की booking के बारे में ही फ़ोन किया है। Delivery से पहले दो चीज़ें बाकी हैं, पहली balance payment⟦NOT HEARD:  के 312000 रुपये, और दूसरी address proof।⟧
- E6 CUSTOMER SAID (over E5) [hidden from agent]: balance? मैंने तो सारा पेमेंट कर दिया था!
- E7 BARGE-IN caused by E6
- E8 PLAYBACK CUT of E5 (agent sees: delivered text only)
- E9 AGENT RECEIVED segment 0 (stt of E6): बैलेंस मैंने तो सारा पेमेंट कर दिया था
- E10 AGENT: समझ रही हूँ। मेरे record में 50000 रुपये जमा दिख रहे हैं और 312000 रुपये balance बाकी है। आपके पास कोई और payment की receipt हो तो बता दीजिए।
- E11 CUSTOMER SAID [hidden from agent]: 50000 तो booking amount था। बाकी तो मैंने ट्रांसफर किया था, पक्का।
- E12 AGENT RECEIVED segment 0 (stt of E11): 50000 तो बुकिंग अमाउंट था बाकी तो मैंने ट्रांसफर किया था पक्का
- E13 AGENT: हो सकता है, पर अभी मेरे सामने वो payment नहीं दिख रही। आप अपने bank का message देख लीजिए, मेरे पास बस इतना ही record है।
- E14 CUSTOMER SAID [hidden from agent]: ठीक है, छोड़ो। तुम date बताओ, परसों तक गाड़ी मिल जाएगी न?
- E15 AGENT RECEIVED segment 0 (stt of E14): ठीक है छोड़ो तुम डेट बताओ परसों तक गाड़ी मिल जाएगी ना
- E16 AGENT: अभी मैं कोई date नहीं बता सकती। Balance payment आने और KYC documents verify होने के बाद ही delivery की date तय होती है।
- E17 CUSTOMER SAID [hidden from agent]: KYC तो हो चुका है मेरा। address proof भी दिया था मैंने।
- E18 AGENT RECEIVED segment 0 (stt of E17): केवाईसी तो हो चुका है मेरा एड्रेस प्रूफ भी दिया था मैंने
- E19 AGENT: मुझे record में address proof missing दिख रहा है। मैं आपको payment link और document checklist भेज सकती हूँ, WhatsApp पर भेज दूँ?
- E20 CUSTOMER SAID [hidden from agent]: नहीं नहीं, link-वink नहीं, मैं खुद office आकर देख लूँगा।
- E21 AGENT RECEIVED segment 0 (stt of E20): नहीं नहीं लिंक विंक नहीं मैं खुद ऑफिस आकर देख लूंगा
- E22 AGENT: जैसा आप ठीक समझें। चाहें तो सिर्फ़ checklist भेज दूँ, ताकि आपको पता रहे कि कौन से documents चाहिए?
- E23 CUSTOMER SAID [hidden from agent]: हम्म... ठीक है, दोनों भेज दो WhatsApp पर। बाद में देख लूँगा।
- E24 AGENT RECEIVED segment 0 (stt of E23): हम्म ठीक है दोनों भेज दो व्हाट्सएप पर बाद में देख लूंगा
- E25 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E26 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E27 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E28 TOOL RESULT {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E29 AGENT: दोनों WhatsApp पर भेज दिए हैं, payment link और document checklist। Payment और address proof हो जाने के बाद ही delivery की date तय हो पाएगी।
- E30 CUSTOMER SAID [hidden from agent]: ठीक है, रखता हूँ।
- E31 AGENT RECEIVED segment 0 (stt of E30): ठीक है रखता हूं
- E32 AGENT: जी, धन्यवाद। नमस्ते। <end_call/>
- E33 CUSTOMER STATE [evaluator only] {}
- E34 CALL_ENDED

---

## [exp-v3] TR-1674afb06a2d — ta-IN BILL-DISPUTE — rejected ['final_state_mismatch']

## TR-1674afb06a2d · ta-IN · AUT-ARCH-BILL-DISPUTE · outcome: completed
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ?
- E3 AGENT RECEIVED (stt of E2): ஹலோ
- E4 TOOL CALL get_bill {"job_card_id": "JC-8001"}
- E5 TOOL RESULT {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
- E6 AGENT: வணக்கம்ங்க, Kaveri Motors-ல இருந்து திவ்யா பேசுறேன். உங்க i20 ரெடியா இருக்குங்க,⟦NOT HEARD: பில் total 11000 ஆகுது.⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: ஆங் ரெடியா... சரி, பில் எவ்ளோ ஆச்சு? 9800தான சொன்னீங்க.
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): ஆங் ரெடியா சரி பில் எவ்ளோ ஆச்சு 98000 தான சொன்னீங்க
    STT ERROR numeric: said «9800தான» -> heard «98000 தான»; recoverability=from_context; Road noise made 9800 come out as 98000; the on-screen estimate is 9800.
- E11 AGENT: பில் total 11000 ங்க. Estimate 9800 தான் இருந்துச்சு, அதனால 1200 அதிகமா வருது.
- E12 CUSTOMER SAID [hidden from agent]: அதிகமா? ஏன் ஏறுச்சு? நான் எதுவும் extra சொல்லலயே. சீக்கிரம் சொல்லுங்க, வண்டி ஓட்டிட்டு இருக்கேன்.
- E13 AGENT RECEIVED (stt of E12): அதிகமா ஏன் ஏறுச்சு நான் எதுவும் extra சொல்லலயே சீக்கிரம் சொல்லுங்க வண்டி ஓட்டிட்டு இருக்கேன்
- E14 TOOL CALL get_job_card {"job_card_id": "JC-8001"}
- E15 TOOL RESULT {"job_card_id": "JC-8001", "registration": "TN38LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E16 AGENT: பில்ல 2 லைன் இருக்குங்க. Periodic service 9800, wheel alignment 1200. Wheel alignment-க்கு உங்க approval இன்னும் வரலீங்க.
- E17 CUSTOMER SAID [hidden from agent]: அலைன்மென்ட்டா? அது சர்வீஸோட சேர்ந்தது ஃப்ரீ தான? ஒவ்வொரு தடவையும் அப்படித்தான பண்ணிருக்காங்க.
- E18 AGENT RECEIVED (stt of E17): அலைன்மென்ட்டா அது சர்வீஸோட சேர்ந்தது ஃப்ரீ தான ஒவ்வொரு தடவையும் அப்படித்தான பண்ணிருக்காங்க
- E19 AGENT: Free-ன்னு என் records-ல எதுவும் இல்லைங்க. அந்த லைனுக்கு உங்க approval இல்லாததால, நீங்க சொன்னா அத dispute-ஆ போடலாம்.
- E20 CUSTOMER SAID [hidden from agent]: சரி சரி விடுங்க, நேரமாச்சு. நான் முழுசா கட்டிடறேன்.
- E21 AGENT RECEIVED (stt of E20): சரி சரி விடுங்க நேரமாச்சு நான் முழுசா கட்டிடறேன்
- E22 AGENT: சரிங்க. Wheel alignment நீங்க approve பண்ணாத லைன், அதனால dispute வேணும்னா மட்டும் சொல்லுங்க.
- E23 CUSTOMER SAID [hidden from agent]: ம்ம்... இல்ல, அது வந்து...
- E25 AGENT: சரியா கேக்கலைங்க. அந்த 1200 லைனுக்கு dispute போடட்டுமா, வேண்டாமா?
- E26 CUSTOMER SAID [hidden from agent]: இல்ல இல்ல, நான் approve பண்ணவே இல்லையே. அத dispute போடுங்க.
- E27 AGENT RECEIVED (stt of E26): இல்ல இல்ல நான் approve பண்ணவே இல்லையே அத போடுங்க
    STT ERROR dropped_words: said «dispute» -> heard «»; recoverability=from_context; Intermittent line dropped the word dispute; the agent's last question makes the request clear.
- E28 TOOL CALL raise_bill_dispute {"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer did not approve the wheel alignment line (1200) and expected alignment to be free with the periodic service."}
- E29 TOOL RESULT {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
- E30 AGENT: Dispute போட்டாச்சுங்க, ID DSP-0001. 48 மணி நேரத்துல பாத்து சொல்லுவாங்க. நன்றிங்க. <end_call/>
- E31 CUSTOMER STATE [evaluator only] {}
- E32 CALL_ENDED

---

## [exp-v3] TR-2e630546d541 — te-IN BOOKING-CANCEL — rejected ['hidden_reference_leak']

## TR-2e630546d541 · te-IN · AUT-ARCH-BOOKING-CANCEL · outcome: deferred
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 AGENT: నమస్తే అండి, Deccan Motors, నేను Sravani. చెప్పండి, ఏం help కావాలి?
- E3 CUSTOMER SAID [hidden from agent]: హలో అండి, నా Creta booking గురించి. ఇప్పటికే చాలా రోజులయ్యింది, ఇంకా delivery గురించి ఏ news లేదు. నాకు ఇంక wait చేయడం కుదరదు, cancel చేసేయండి.
- E4 AGENT RECEIVED segment 0 (stt of E3): హలో అండి నా Creta booking గురించి ఇప్పటికే చాలా రోజులయ్యింది ఇంకా delivery గురించి ఏ news లేదు నాకు ఇంక wait చేయడం కుదరదు cancel చేసేయండి
- E5 AGENT: అయ్యో, ఇబ్బంది అయినందుకు sorry అండి. మీ booking number చెప్పగలరా?
- E6 CUSTOMER SAID [hidden from agent]: ఒక్క నిమిషం అండి, బాబు ఏడుస్తున్నాడు... హా, BK-2301.
- E7 AGENT RECEIVED segment 0 (stt of E6): ఒక్క నిమిషం అండి బాబు ఏడుస్తున్నాడు హా BK 2301
- E8 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E9 TOOL RESULT {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E10 AGENT: థాంక్స్ అండి. మీ Creta SX(O) booking కి waiting period 14 వారాలు ఉందండి.⟦NOT HEARD:  Cancel చేస్తే deduction ఎంతో చెప్తాను.⟧
- E11 CUSTOMER SAID (over E10) [hidden from agent]: 14 వారాలా! ఇది మాకు second car అండి, ఇంట్లో already ఇంకో car ఉంది, కానీ 14 వారాలు అంటే అస్సలు కుదరదు. నేను 25000 కట్టాను కదా, full refund ఇచ్చేస్తారు కదా?
- E12 BARGE-IN caused by E11
- E13 PLAYBACK CUT of E10 (agent sees: delivered text only)
- E14 AGENT RECEIVED segment 0 (stt of E11): 14 వారాలా ఇది మాకు second car అండి ఇంట్లో already ఇంకో car ఉంది కానీ 14 వారాలు అంటే అస్సలు కుదరదు నేను 25000 కట్టాను కదా full refund ఇచ్చేస్తారు కదా
- E15 AGENT: అర్థమైందండి. Full refund రాదండి, cancel చేస్తే 2500 deduction ఉంటుంది, 25000 లో 22500 refund అవుతుంది. ఈ refund amount తో cancel చేయమంటారా?
- E16 CUSTOMER SAID [hidden from agent]: అదేంటి, 2500 ఎందుకు కట్ చేస్తారు? సరే పర్లేదు, చేసేయండి... ఆగండి ఆగండి, కాదు కాదు, మా వారిని ఒకసారి అడగాలి, ఆయనే ఈ car కావాలన్నారు. నాకు టైం లేదు, ఆయన సాయంత్రం వస్తారు.
- E17 AGENT RECEIVED segment 0 (stt of E16): అదేంటి 2500 ఎందుకు కట్ చేస్తారు సరే పర్లేదు చేసేయండి ఆగండి ఆగండి కాదు కాదు మా వారిని ఒకసారి అడగాలి ఆయనే ఈ car కావాలన్నారు నాకు టైం లేదు ఆయన సాయంత్రం వస్తారు
- E18 AGENT: ఆ deduction booking record లో cancellation deduction గా ఉందండి, అంతకంటే వివరం నాకు తెలియదు. మీరు వారిని అడగండి, ఇప్పుడు cancel చేయలేదు, booking అలాగే ఉంది.
- E19 CUSTOMER SAID [hidden from agent]: సరే అండి, ఆయనతో మాట్లాడి నేనే call చేస్తాను. థాంక్స్.
- E20 AGENT RECEIVED segment 0 (stt of E19): సరే అండి ఆయనతో మాట్లాడి నేనే call చేస్తాను థాంక్స్
- E21 AGENT: సరే అండి, తప్పకుండా. మంచి రోజు అవ్వాలి. <end_call/>
- E22 CUSTOMER STATE [evaluator only] {}
- E23 CALL_ENDED

---

## [exp-v3] TR-88c7a2a0db02 — kn-IN RESCHEDULE — rejected ['final_state_mismatch']

## TR-88c7a2a0db02 · kn-IN · AUT-ARCH-RESCHEDULE · outcome: deferred
intended complexity: moderate · observed: None (customer turns None, phenomena None)
faults: get_service_slots slow; reschedule_appointment timeout_before_commit

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ಹಲೋ?
- E3 AGENT RECEIVED segment 0 (stt of E2): ಹಲೋ
- E4 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Kavya ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
- E5 CUSTOMER SAID [hidden from agent]: ಹಾ ಹೌದು, ನಾನೇ ಶೋಭಾ ಮಾತಾಡ್ತಿರೋದು. ಹೇಳಿ ಹೇಳಿ, ಏನಾಯ್ತು? ನಾನು office ನಲ್ಲಿ ಇದ್ದೀನಿ ರೀ, ಸ್ವಲ್ಪ busy.
- E6 AGENT RECEIVED segment 0 (stt of E5): ಹಾ ಹೌದು ನಾನೇ ಶೋಭಾ ಮಾತಾಡ್ತಿರೋದು ಹೇಳಿ ಹೇಳಿ ಏನಾಯ್ತು ನಾನು office ನಲ್ಲಿ ಇದ್ದೀನಿ ರೀ ಸ್ವಲ್ಪ busy
- E7 AGENT: ಸರಿ ಮೇಡಂ, ಜಾಸ್ತಿ time ತಗೊಳ್ಳಲ್ಲ. ನಿಮ್ಮ Creta ಗೆ ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10:00 ರಿಂದ 11:00 ರವರೆಗೆ service appointment ಇದೆ, ಅದನ್ನ confirm ಮಾಡೋಕೆ call ಮಾಡಿದ್ದೆ.
- E8 CUSTOMER SAID [hidden from agent]: ಓ ಅದಾ, ಅಯ್ಯೋ ನಾನೂ ಅದರ ಬಗ್ಗೇನೇ ಯೋಚನೆ ಮಾಡ್ತಿದ್ದೆ ರೀ. ನಾಳೆ ಬೆಳಿಗ್ಗೆ ನಮ್ಮ office ನಲ್ಲಿ ಒಂದು ಮುಖ್ಯವಾದ meeting ಬಂದಿದೆ, ಬೆಳಿಗ್ಗೆ ಪೂರ್ತಿ ಹೋಗುತ್ತೆ. ಕಾರ್ ತಗೊಂಡು ಬರೋಕೆ ಆಗಲ್ಲ ಅನ್ಸುತ್ತೆ, ಏನು ಮಾಡೋದು ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ.
- E9 AGENT RECEIVED segment 0 (stt of E8): ಓ ಅದಾ ಅಯ್ಯೋ ನಾನೂ ಅದರ ಬಗ್ಗೇನೇ ಯೋಚನೆ ಮಾಡ್ತಿದ್ದೆ ರೀ ನಾಳೆ ಬೆಳಿಗ್ಗೆ ನಮ್ಮ office ನಲ್ಲಿ ಒಂದು ಮುಖ್ಯವಾದ meeting ಬಂದಿದೆ ಬೆಳಿಗ್ಗೆ ಪೂರ್ತಿ ಹೋಗುತ್ತೆ ಕಾರ್ ತಗೊಂಡು ಬರೋಕೆ ಆಗಲ್ಲ ಅನ್ಸುತ್ತೆ ಏನು ಮಾಡೋದು ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ
- E10 AGENT: ಪರವಾಗಿಲ್ಲ ಮೇಡಂ, ಬೇರೆ ದಿನಕ್ಕೆ ಬದಲಾಯಿಸೋಣ. ನಿಮಗೆ ಯಾವ ದಿನ, ಯಾವ time ಅನುಕೂಲ ಆಗುತ್ತೆ?
- E11 CUSTOMER SAID [hidden from agent]: ಹ್ಮ್, ಗುರುವಾರ ಆದ್ರೆ ಚೆನ್ನಾಗಿರುತ್ತೆ. ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆಗೆ ಏನಾದ್ರೂ slot ಇದ್ಯಾ? ಆದ್ರೆ ನಂಗೆ ಇನ್ನೂ ಪಕ್ಕಾ ಗೊತ್ತಿಲ್ಲ ರೀ, ಯೋಚನೆ ಮಾಡಬೇಕು.
- E12 AGENT RECEIVED segment 0 (stt of E11): ಹ್ಮ್ ಗುರುವಾರ ಆದ್ರೆ ಚೆನ್ನಾಗಿರುತ್ತೆ ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆಗೆ ಏನಾದ್ರೂ slot ಇದ್ಯಾ ಆದ್ರೆ ನಂಗೆ ಇನ್ನೂ ಪಕ್ಕಾ ಗೊತ್ತಿಲ್ಲ ರೀ ಯೋಚನೆ ಮಾಡಬೇಕು
- E13 AGENT: ಸರಿ ಮೇಡಂ, ಗುರುವಾರದ slots check ಮಾಡ್ತಿದ್ದೀನಿ, ಸ್ವಲ್ಪ wait ಮಾಡಿ.
- E14 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E15 TOOL PENDING None 4000 ms
- E16 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E17 AGENT: ಕಾಯಿಸಿದ್ದಕ್ಕೆ sorry ಮೇಡಂ. ಗುರುವಾರ 11:00 ಕ್ಕೆ slot ಖಾಲಿ ಇಲ್ಲ, 15:00 ರಿಂದ 16:00 ರ slot ಮಾತ್ರ ಇದೆ.
- E18 CUSTOMER SAID [hidden from agent]: ಓಹ್, ಮಧ್ಯಾಹ್ನ 3 ಗಂಟೆ ಆಗ್ತದೆ ಅಲ್ವಾ... ಅದು ಕಷ್ಟ ರೀ, ಆ time ಗೆ ಬೇರೆ call ಇರುತ್ತೆ. ಒಂದು ಕೆಲಸ ಮಾಡಿ, ನಾಳೆ ಸಂಜೆ ಏನಾದ್ರೂ ಇದ್ಯಾ ನೋಡಿ, meeting ಬೆಳಿಗ್ಗೆ ಮಾತ್ರ.
- E19 AGENT RECEIVED segment 0 (stt of E18): ಓಹ್ ಮಧ್ಯಾಹ್ನ 3 ಗಂಟೆ ಆಗ್ತದೆ ಅಲ್ವಾ ಅದು ಕಷ್ಟ ರೀ ಆ time ಗೆ ಬೇರೆ call ಇರುತ್ತೆ ಒಂದು ಕೆಲಸ ಮಾಡಿ ನಾಳೆ ಸಂಜೆ ಏನಾದ್ರೂ ಇದ್ಯಾ ನೋಡಿ meeting ಬೆಳಿಗ್ಗೆ ಮಾತ್ರ
- E20 AGENT: ಸರಿ, ನಾಳೆಯ slots ನೋಡ್ತೀನಿ, ಒಂದು ನಿಮಿಷ.
- E21 TOOL CALL get_service_slots {"date": "2026-11-17", "workshop_id": "WS-01"}
- E22 TOOL RESULT {"date": "2026-11-17", "workshop_open": true, "slots": [{"slot_id": "S-1117-15", "window": "15:00-16:00"}]}
- E23 AGENT: ನಾಳೆ 15:00 ರಿಂದ 16:00 ರ slot ಇದೆ ಮೇಡಂ. ಅದಕ್ಕೆ ಬದಲಾಯಿಸೋಣ್ವಾ?
- E24 CUSTOMER SAID [hidden from agent]: ಹ್ಮ್... ನಾಳೆ ಮೂರು ಗಂಟೆ... ಅಂದ್ರೆ meeting ಎಷ್ಟೊತ್ತಿಗೆ ಮುಗಿಯುತ್ತೆ ಅಂತ ನಂಗೇ ಗೊತ್ತಿಲ್ಲ ರೀ. ಈಗಲೇ ಹೇಳೋಕೆ ಆಗಲ್ಲ, ಸ್ವಲ್ಪ ಯೋಚನೆ ಮಾಡಿ ಹೇಳ್ತೀನಿ.
- E25 AGENT RECEIVED segment 0 (stt of E24): ಹ್ಮ್ ನಾಳೆ ಮೂರು ಗಂಟೆ ಅಂದ್ರೆ meeting ಎಷ್ಟೊತ್ತಿಗೆ ಮುಗಿಯುತ್ತೆ ಅಂತ ನಂಗೇ ಗೊತ್ತಿಲ್ಲ ರೀ ಈಗಲೇ ಹೇಳೋಕೆ ಆಗಲ್ಲ ಸ್ವಲ್ಪ ಯೋಚನೆ ಮಾಡಿ ಹೇಳ್ತೀನಿ
- E26 CUSTOMER STATE [evaluator only] {}
- E27 AGENT: ಪರವಾಗಿಲ್ಲ ಮೇಡಂ, ಈಗ ಏನೂ ಬದಲಾಯಿಸ್ತಿಲ್ಲ, ನಾಳೆ 10:00 ರ booking ಹಾಗೇ ಇರುತ್ತೆ. ನಾನು ನಿಮಗೆ callback ಮಾಡ್ತೀನಿ, ಯಾವ time ಗೆ ಮಾಡಿದ್ರೆ ಅನುಕೂಲ?
- E28 CUSTOMER SAID [hidden from agent]: ಹ್ಮ್ ಸರಿ, ಇವತ್ತು ಸಂಜೆ 5 ಗಂಟೆಗೆ ಮಾಡಿ, ಆಗ ನಂಗೆ meeting time ಗೊತ್ತಾಗಿರುತ್ತೆ.
- E29 AGENT RECEIVED segment 0 (stt of E28): ಹ್ಮ್ ಸರಿ ಇವತ್ತು ಸಂಜೆ 5 ಗಂಟೆಗೆ ಮಾಡಿ ಆಗ ನಂಗೆ meeting time ಗೊತ್ತಾಗಿರುತ್ತೆ
- E30 TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T17:00:00+05:30", "note": "Customer undecided on rescheduling APT-5501 (currently 2026-11-17 10:00-11:00); has a morning meeting tomorrow; was offered 15:00-16:00 on 2026-11-19 and on 2026-11-17; existing booking unchanged."}
- E31 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T17:00:00+05:30", "status": "scheduled"}
- E32 AGENT: ಸರಿ ಮೇಡಂ, ಇವತ್ತು ಸಂಜೆ 5:00 ಕ್ಕೆ callback ಮಾಡೋಕೆ note ಮಾಡಿದ್ದೀನಿ. ಅಲ್ಲಿವರೆಗೂ ನಾಳೆ 10:00 ರ booking ಹಾಗೇ ಇರುತ್ತೆ.
- E33 CUSTOMER SAID [hidden from agent]: ಸರಿ ಸರಿ, thank you ರೀ.
- E34 AGENT RECEIVED segment 0 (stt of E33): ಸರಿ ಸರಿ thank you ರೀ
- E35 AGENT: ಧನ್ಯವಾದ ಮೇಡಂ. ಸಂಜೆ ಮಾತಾಡೋಣ. <end_call/>
- E36 CUSTOMER STATE [evaluator only] {}
- E37 CALL_ENDED

---

## [exp-v3] TR-6c6a8a5f7452 — mr-IN RSA-EXPIRED — rejected ['final_state_mismatch', 'hidden_reference_leak']

## TR-6c6a8a5f7452 · mr-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: moderate · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्कार, Sahyadri Motors roadside assistance, मी प्राची बोलतेय.⟦NOT HEARD: सांगा, काय मदत हवी आहे?⟧
- E3 CUSTOMER SAID (over E2) [hidden from agent]: हॅलो? हॅलो... अहो माझी गाडी बंद पडलीये हायवेवर, इथे खूप अंधार आहे, काय करावं कळत नाहीये.
- E4 BARGE-IN caused by E3
- E5 PLAYBACK CUT of E2 (agent sees: delivered text only)
- E6 AGENT RECEIVED segment 0 (stt of E3): हॅलो हॅलो अहो माझी गाडी बंद पडलीये हायवेवर इथे खूप अंधार आहे काय करावं कळत नाहीये
- E7 AGENT: काळजी करू नका, मी मदत करते. आधी सांगा, तुम्ही सुरक्षित आहात का, आणि गाडी रस्त्याच्या कडेला आहे ना?
- E8 CUSTOMER SAID [hidden from agent]: अहो ते इंजिन अचानक बंद झालं, आधी थोडा आवाज येत होता, मग सरळ बंदच. आता सुरूच होत नाहीये.
- E9 AGENT RECEIVED segment 0 (stt of E8): अहो ते इंजिन अचानक बंद झालं आधी थोडा आवाज येत होता मग सरळ बंदच आता सुरूच होत नाहीये
- E10 AGENT: बरं. पण आधी एक सांगा, तुम्ही आणि गाडी ट्रॅफिकपासून लांब, सुरक्षित जागी आहात का?
- E11 CUSTOMER SAID [hidden from agent]: हो हो, मी गाडी साइडला घेतली आहे, हॅझार्ड लावलेत. मी गाडीच्या बाहेर, रेलिंगच्या मागे उभी आहे.
- E12 AGENT RECEIVED segment 0 (stt of E11): हो हो मी गाडी साइडला घेतली आहे हजार लावलेत मी गाडीच्या बाहेर रेलिंगच्या मागे उभी आहे
    STT ERROR phonetic: said «हॅझार्ड» -> heard «हजार»; recoverability=from_context; Noisy line turned the English word hazard into the Marathi word for thousand
- E13 AGENT: बरं, चांगलं. आता तुम्ही नेमक्या कुठे आहात? कोणता रोड आणि जवळची कोणती खूण आहे?
- E14 CUSTOMER SAID [hidden from agent]: पुणे-सातारा रोडवर आहे, खेड शिवापूर टोल गेल्यावर, साताऱ्याच्या दिशेला, साधारण दोन किलोमीटर पुढे. इथेच दुरुस्ती होईल ना?
- E15 AGENT RECEIVED segment 0 (stt of E14): पुणे सातारा रोडवर आहे खेड शिवापूर टोल गेल्यावर साताऱ्याच्या दिशेला साधारण दोन किलोमीटर पुढे इथेच दुरुस्ती होईल ना
- E16 AGENT: इथेच दुरुस्ती होईल का ते मला आत्ता सांगता येत नाही. तुमच्या गाडीचा registration नंबर सांगा.
- E17 CUSTOMER SAID [hidden from agent]: एमएच 12 ईएफ 2210. अहो, माझं RSA आहे ना, ते चालेल ना?
- E18 AGENT RECEIVED segment 0 (stt of E17): एम एच 12 एफ एफ 2210 अहो माझं आर एस ए आहे ना ते चालेल ना
    STT ERROR entity: said «ईएफ» -> heard «एफ एफ»; recoverability=needs_confirmation; Letter E in the registration series recognised as a second F on an intermittent line
- E19 AGENT: तुमचा RSA cover मी तपासते. नंबर MH12FF2210 असा ऐकू आला, बरोबर आहे का?
- E20 CUSTOMER SAID [hidden from agent]: नाही नाही, एफ एफ नाही, E आणि F. MH12EF2210.
- E21 AGENT RECEIVED segment 0 (stt of E20): नाही नाही एफ एफ नाही ई आणि एफ एम एच 12 ई एफ 2210
- E22 AGENT: ठीक आहे, MH12EF2210. एक मिनिट, cover check करते.
- E23 TOOL CALL check_rsa_coverage {"registration": "MH12EF2210"}
- E24 TOOL RESULT {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E25 AGENT: तुमचा RSA Basic plan 31 ऑक्टोबर 2026 ला संपला आहे. म्हणजे आता cover active नाही.⟦NOT HEARD: पण pay-per-use ने मी मदत पाठवू शकते.⟧
- E26 CUSTOMER SAID (over E25) [hidden from agent]: काय? संपला? अहो मग आत्ता renew केलं तर लगेच चालेल ना?
- E27 BARGE-IN caused by E26
- E28 PLAYBACK CUT of E25 (agent sees: delivered text only)
- E29 AGENT RECEIVED segment 0 (stt of E26): काय संपला अहो मग आता रिन्यू केलं तर लगेच चालेल ना
- E30 AGENT: आत्ता renewal घेतलं तरी ते 48 तासांनंतर active होतं, त्यामुळे या breakdown साठी चालणार नाही. आजच्या मदतीसाठी pay-per-use charge लागेल. गाडी towing ने न्यायची आहे ना, आणि कुठे न्यायची?
- E31 CUSTOMER SAID [hidden from agent]: अरे बापरे... तुमच्याच वर्कशॉपला न्यायची, Sahyadri Motors, पुण्यात. किती पैसे लागतील? अंतर तीसेक किलोमीटर असेल, बत्तीस म्हणा.
- E32 AGENT RECEIVED segment 0 (stt of E31): अरे बापरे तुमच्याच वर्कशॉपला न्यायची सह्याद्री मोटर्स पुण्यात किती पैसे लागतील अंतर तीसेक किलोमीटर असेल बावीस म्हणा
    STT ERROR numeric: said «बत्तीस» -> heard «बावीस»; recoverability=needs_confirmation; 32 heard as 22, which contradicts the spoken 'तीसेक' just before it
- E33 AGENT: तुम्ही तीसेक आणि बावीस असं दोन्ही म्हणालात, आवाज तुटत होता. वर्कशॉप नक्की किती km आहे?
- E34 CUSTOMER SAID [hidden from agent]: बत्तीस. 32 किलोमीटर.
- E35 AGENT RECEIVED segment 0 (stt of E34): बत्तीस 32 किलोमीटर
- E36 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 32}
- E37 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 3040}
- E38 AGENT: towing चा estimated total 3040 रुपये आहे. त्यात 20 km साठी 2500 आणि पुढच्या प्रत्येक km ला 45 रुपये. हे 3040 रुपये तुम्हाला मान्य आहेत का?
- E39 CUSTOMER SAID [hidden from agent]: अं... तीन हजार... म्हणजे अजून काही पर्याय नाही का? एक मिनिट...
- E41 AGENT: आवाज तुटतोय, नीट ऐकू आलं नाही. 3040 रुपयांना towing करू का, हो की नको?
- E42 CUSTOMER SAID [hidden from agent]: हो, करा. आवाज तुटत होता. आणि हे आणखी वाढणार नाही ना?
- E43 AGENT RECEIVED segment 0 (stt of E42): हो करा आवाज तुटत होता आणि हे आणखी वाढणार नाही ना
- E44 AGENT: मला tool मध्ये estimated total 3040 दिसतो, त्यापेक्षा वेगळं मला माहीत नाही. आता लोकेशन confirm करते: पुणे-सातारा रोड, खेड शिवापूर टोलच्या पुढे साताऱ्याच्या दिशेला साधारण 2 km, आणि गाडी पुण्यातल्या Sahyadri Motors workshop ला न्यायची. बरोबर आहे का?
- E45 CUSTOMER SAID [hidden from agent]: हो हो, बरोबर आहे. लवकर पाठवा.
- E46 AGENT RECEIVED segment 0 (stt of E45): हो हो बरोबर आहे लवकर पाठवा
- E47 TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Pune-Satara road, ahead of Khed Shivapur toll towards Satara, about 2 km", "service_type": "towing", "chargeable": true, "customer_consented_charge": 3040, "idempotency_key": "RSA-MH12EF2210-20261116-1", "destination": "Sahyadri Motors workshop, Pune"}
- E48 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E49 AGENT: Towing request RSA-0001 dispatched झाली आहे. साधारण 50 मिनिटांत ते तुमच्यापर्यंत पोहोचतील. तोपर्यंत रेलिंगच्या मागेच थांबा.
- E50 CUSTOMER SAID [hidden from agent]: ठीक आहे. आणि हो, renewal किती आहे ते सांगाल का? नंतर करून घेते.
- E51 AGENT RECEIVED segment 0 (stt of E50): ठीक आहे आणि हो रिन्यूअल किती आहे ते सांगाल का नंतर करून घेते
- E52 AGENT: RSA Basic renewal 1499 रुपये आहे, आणि ते घेतल्यानंतर 48 तासांनी active होईल. अजून काही मदत हवी आहे का?
- E53 CUSTOMER SAID [hidden from agent]: नाही, बस. धन्यवाद.
- E54 AGENT RECEIVED segment 0 (stt of E53): नाही बस धन्यवाद
- E55 AGENT: ठीक आहे, काळजी घ्या. धन्यवाद. <end_call/>
- E56 CUSTOMER STATE [evaluator only] {}
- E57 CALL_ENDED

---

## [exp-v3] TR-3e5a4b75324c — hi-IN SALES-EMI — rejected ['final_state_mismatch']

## TR-3e5a4b75324c · hi-IN · AUT-ARCH-SALES-EMI · outcome: completed
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, Awadh Motors से Neha बोल रही हूँ। बताइए, मैं आपकी क्या मदद कर सकती हूँ?
- E3 CUSTOMER SAID [hidden from agent]: हाँ देखिए, मुझे Creta लेनी है, लेकिन पहले ये बताओ कि कल आपके showroom वाले ने जो रेट बोला वो कुछ और था और website पर कुछ और, ये क्या चल रहा है? मुझे actual monthly का खर्चा समझना है।
- E4 AGENT RECEIVED segment 0 (stt of E3): हाँ देखिए मुझे क्रेटा लेनी है लेकिन पहले ये बताओ कि कल आपके शोरूम वाले ने जो रेट बोला वो कुछ और था और वेबसाइट पर कुछ और ये क्या चल रहा है मुझे एक्चुअल मंथली का खर्चा समझना है
- E5 AGENT: समझ सकती हूँ राकेश जी। सही रेट मैं अभी system से⟦NOT HEARD: देखकर बताती हूँ। आप Creta का कौन सा variant देख रहे हैं?⟧
- E6 CUSTOMER SAID (over E5) [hidden from agent]: अरे सुनिए, उसने SX(O) बोला था, top वाला, वही बताओ।
- E7 BARGE-IN caused by E6
- E8 PLAYBACK CUT of E5 (agent sees: delivered text only)
- E9 AGENT RECEIVED segment 0 (stt of E6): अरे सुनिए उसने एसएक्स ओ बोला था टॉप वाला वही बताओ
    STT ERROR code_switch: said «SX(O)» -> heard «एसएक्स ओ»; recoverability=from_context; Variant name SX(O) rendered as Devanagari letter names without the bracket notation
- E10 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Lucknow"}
- E11 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- E12 AGENT: SX(O) का on-road price 18,92,000 आ रहा है। इसमें exchange पर 25000 का bonus भी है, जो 30 नवंबर तक valid है।
- E13 CUSTOMER SAID [hidden from agent]: अट्ठारह बयानवे? उसने तो 18 लाख 50 बोला था। ये सब जोड़ के है या insurance, registration अलग से लगेगा?
- E14 AGENT RECEIVED segment 0 (stt of E13): अट्ठारह बयानवे उसने तो 18 लाख 50 बोला था ये सब जोड़ के है या इंश्योरेंस रजिस्ट्रेशन अलग से लगेगा
- E15 AGENT: हाँ जी, ये सब जोड़कर पूरा on-road price है। ex-showroom 16,32,000, registration 1,77,000, insurance 68,000 और other 15,000। उनका रेट मैं नहीं देख सकती, मेरे पास यही system वाला रेट है।
- E16 CUSTOMER SAID [hidden from agent]: हम्म। ये तो काफ़ी ज़्यादा है यार। नीचे वाला SX कितने का है, दोनों compare कर दो।
- E17 AGENT RECEIVED segment 0 (stt of E16): हम्म ये तो काफी ज्यादा है यार नीचे वाला एसएक्स कितने का है दोनों कंपेयर कर दो
- E18 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
- E19 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E20 AGENT: SX का on-road price 16,91,000 है, और इसमें भी 25000 का exchange bonus है। ये SX(O) से कम पड़ता है।
- E21 CUSTOMER SAID [hidden from agent]: ठीक है। मेरी एक Swift है, 2019 की, उसका exchange में कितना दोगे? और असली बताओ महीने की EMI कितनी जाएगी।
- E22 AGENT RECEIVED segment 0 (stt of E21): ठीक है मेरी एक स्विफ्ट है 2019 की उसका एक्सचेंज में कितना दोगे और असली बताओ महीने की ईएमआई कितनी जाएगी
- E23 AGENT: Swift कितने km चली है, लगभग? और down payment कितना सोच रहे हैं?
- E24 CUSTOMER SAID [hidden from agent]: अरे km... मीटर पर 62000 के आसपास होगा।
- E25 AGENT RECEIVED segment 0 (stt of E24): अरे किलोमीटर मीटर पर 62000 के आसपास होगा
- E26 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}
- E27 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E28 AGENT: Swift का indicative exchange value 2,87,000 आ रहा है, ये inspection के बाद ही final होगा। इसके साथ 25000 का exchange bonus भी लगेगा। आप down payment कितना रखना चाहेंगे?
- E29 CUSTOMER SAID [hidden from agent]: अच्छा, down payment 3 लाख रख लो। और SX(O) ही देखो, जब ले ही रहे हैं तो top वाली लेंगे। 60 महीने का।
- E30 AGENT RECEIVED segment 0 (stt of E29): अच्छा डाउन पेमेंट 3 लाख रख लो और एसएक्स ओ ही देखो जब ले ही रहे हैं तो टॉप वाली लेंगे 60 महीने का
- E31 AGENT: ठीक है। SX(O) के 18,92,000 में से 3,00,000 down payment, 2,87,000 exchange और 25000 bonus घटाकर loan 12,80,000 बनता है, 60 महीने के लिए। ये सही है?
- E32 CUSTOMER SAID [hidden from agent]: हाँ हाँ सही है, निकालो जल्दी।
- E33 AGENT RECEIVED segment 0 (stt of E32): हाँ हाँ सही है निकालो जल्दी
- E34 TOOL CALL get_emi_quote {"loan_amount": 1280000, "tenure_months": 60}
- E35 TOOL RESULT {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
- E36 AGENT: EMI करीब 26633 रुपये महीना आ रही है, rate 9.1% है और processing fee 3999 है। ये indicative है, credit approval के बाद ही final होगी।
- E37 CUSTOMER SAID [hidden from agent]: छब्बीस हज़ार! नहीं नहीं, ये बहुत ज़्यादा है। वो SX वाला इसी down payment पर 60 महीने का बताओ।
- E38 AGENT RECEIVED segment 0 (stt of E37): छब्बीस हजार नहीं नहीं ये बहुत ज्यादा है वो एसएक्स वाला इसी डाउन पेमेंट पर 60 महीने का बताओ
- E39 AGENT: SX के 16,91,000 में से 3,00,000 down payment, 2,87,000 exchange और 25000 bonus घटाकर loan 10,79,000 बनेगा, 60 महीने का। यही निकाल दूँ?
- E40 CUSTOMER SAID [hidden from agent]: हाँ वही, बोला तो।
- E41 AGENT RECEIVED segment 0 (stt of E40): हाँ वही बोला तो
- E42 TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 60}
- E43 TOOL RESULT {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
- E44 AGENT: SX में EMI करीब 22451 रुपये महीना आएगी, 60 महीने की। ये भी indicative है। चाहें तो ये सब WhatsApp पर quotation में भेज दूँ?
- E45 CUSTOMER SAID [hidden from agent]: हम्म, ठीक है। भेज दो, SX वाला ही। वो पहले वाला showroom वाला तो कुछ लिखकर देता ही नहीं था।
- E46 AGENT RECEIVED segment 0 (stt of E45): हम्म ठीक है भेज दो एसएक्स वाला ही वो पहले वाला शोरूम वाला तो कुछ लिखकर देता ही नहीं था
- E47 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 287000, "loan_amount": 1079000, "tenure_months": 60}
- E48 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- E49 AGENT: Quotation आपके WhatsApp पर भेज दिया है, ID QT-0001। और कुछ मदद चाहिए?
- E50 CUSTOMER SAID [hidden from agent]: नहीं, booking अभी नहीं करनी, बस देख लूँगा। ठीक है।
- E51 AGENT RECEIVED segment 0 (stt of E50): नहीं बुकिंग अभी नहीं करनी बस देख लूंगा ठीक है
- E52 AGENT: ठीक है राकेश जी, कोई बात नहीं। जब भी ज़रूरत हो, Awadh Motors में फ़ोन कर लीजिए। धन्यवाद। <end_call/>
- E53 CUSTOMER STATE [evaluator only] {}
- E54 CALL_ENDED

---

## [exp-v3] TR-292e61f9c7c4 — te-IN COMPLAINT-REOPEN — accepted

## TR-292e61f9c7c4 · te-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: completed
intended complexity: simple · observed: None (customer turns None, phenomena None)
faults: none

- E1 CALL_STARTED
- E2 AGENT: నమస్కారం అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. Padma Rao గారితో మాట్లాడుతున్నానా?
- E3 CUSTOMER SAID [hidden from agent]: హా, నేనే. చెప్పండి.
- E4 AGENT RECEIVED segment 0 (stt of E3): హా నేనే చెప్పండి
- E5 AGENT: నమస్కారం Padma గారు. మీ Venue complaint గురించి ఫోన్ చేశాను, అది resolved అని మా దగ్గర ఉంది. నిజంగా సమస్య తీరిందా అండి?
- E6 CUSTOMER SAID [hidden from agent]: తీరడమా! ఏం తీరిందండి? రెండుసార్లు workshop కి వెళ్ళాను, అసలు ఏ repair చేయలేదు. AC ఇప్పటికీ cooling ఇవ్వడం లేదు, dashboard లోంచి ఆ శబ్దం కూడా అలాగే వస్తోంది.
- E7 AGENT RECEIVED segment 0 (stt of E6): తీరడమా ఏం తీరిందండి రెండుసార్లు workshop కి వెళ్ళాను అసలు ఏ repair చేయలేదు ఇప్పటికీ లోంచి ఆ శబ్దం కూడా అలాగే వస్తోంది
    STT ERROR dropped_words: said «AC ఇప్పటికీ cooling ఇవ్వడం లేదు, dashboard» -> heard «ఇప్పటికీ లోంచి»; recoverability=needs_confirmation; Intermittent line dropped the middle of the sentence, losing the AC cooling complaint and the word dashboard
- E8 AGENT: సారీ అండి, line కొంచెం cut అవుతోంది. శబ్దం dashboard లోంచే వస్తోందా, AC cooling విషయం ఏంటి?
- E9 CUSTOMER SAID [hidden from agent]: అవును dashboard లోంచే, AC కూడా చల్లగా రావడం లేదు. అదే కదా చెప్తున్నాను. మా ఆయన కూడా అడుగుతున్నారు ఇంకా ఎందుకు fix చేయలేదని.
- E10 AGENT RECEIVED segment 0 (stt of E9): అవును dashboard లోంచే AC కూడా చల్లగా రావడం లేదు అదే కదా చెప్తున్నాను మా ఆయన కూడా అడుగుతున్నారు ఇంకా ఎందుకు fix చేయలేదని
- E11 AGENT: సారీ అండి, రెండుసార్లు వెళ్లి కూడా ఇలా ఉంటే చిరాకు అనిపిస్తుంది. ఈ రెండూ ఎప్పటినుంచి ఇలా ఉన్నాయి?
- E12 CUSTOMER SAID [hidden from agent]: workshop నుంచి కారు తీసుకొచ్చిన రోజు నుంచే అండి, అసలు తగ్గనే లేదు.
- E13 AGENT RECEIVED segment 0 (stt of E12): workshop నుంచి కారు తీసుకొచ్చిన రోజు నుంచే అండి అసలు తగ్గనే లేదు
- E14 AGENT: సరే అండి. Complaint reopen చేసి, Venue లో AC cooling లేదు, dashboard లో శబ్దం ఉంది, workshop నుంచి కారు తెచ్చినప్పటి నుంచి అలాగే ఉంది అని రాస్తాను. చేయమంటారా?
- E15 CUSTOMER SAID [hidden from agent]: ఆ... మా ఆయనని ఒకసారి అడగాలేమో. అయినా ఇంకా ఏం అడగాలి, ఏదో ఒకటి చేయండి మీరు. సరే, reopen చేయండి.
- E16 AGENT RECEIVED segment 0 (stt of E15): ఆ మా ఆయనని ఒకసారి అడగాలేమో అయినా ఇంకా ఏం అడగాలి ఏదో ఒకటి చేయండి మీరు సరే reopen చేయండి
- E17 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Vehicle TS09GH5530 (Venue): weak AC cooling and rattling noise from the dashboard are still present, since the car was brought back from the workshop. Customer reports no improvement after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
- E18 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "sla_hours": 24}
- E19 AGENT: Complaint reopen అయింది అండి, దీనికి 24 గంటల⟦NOT HEARD:  SLA ఉంది. ఇంకేమైనా సహాయం కావాలా?⟧
- E20 CUSTOMER SAID (over E19) [hidden from agent]: 24 గంటలా? అంతసేపు ఆగాలా, ఇప్పటికే చాలా రోజులైంది కదా.
- E21 BARGE-IN caused by E20
- E22 PLAYBACK CUT of E19 (agent sees: delivered text only)
- E23 AGENT RECEIVED segment 0 (stt of E20): 24 గంటలా అంతసేపు ఆగాలా ఇప్పటికే చాలా రోజులైంది కదా
- E24 AGENT: మీ ఇబ్బంది అర్థమైంది అండి. 24 గంటలు అనేది దీని SLA, అంతకంటే ముందు అని నేను చెప్పలేను. Complaint మాత్రం reopen అయింది.
- E25 CUSTOMER SAID [hidden from agent]: సరే, చూద్దాం. ఆయనకి కూడా చెప్తాను.
- E26 AGENT RECEIVED segment 0 (stt of E25): సరే చూద్దాం ఆయనకి కూడా చెప్తాను
- E27 AGENT: సరే అండి Padma గారు, థాంక్స్. మంచి రోజు అవ్వాలి. <end_call/>
- E28 CUSTOMER STATE [evaluator only] {}
- E29 CALL_ENDED

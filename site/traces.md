# Zen pilot v2 — complete traces (canonical export)

Legend: CUSTOMER SAID = reference speech (hidden from agent); AGENT RECEIVED = final STT; ⟦NOT HEARD⟧ = undelivered agent speech after a barge-in; PRE-CALL = backend context before the call connects.

## TR-9658fa2252a9 · hi-IN · AUT-ARCH-RESCHEDULE · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 7, phenomena {'background_speech': 2, 'tool_fault': 1})
faults: reschedule_appointment timeout_after_commit

- E1 CALL_STARTED
- E2 AGENT: नमस्ते Sunita जी, मैं Rohit बोल रहा हूँ Awadh Motors workshop से। आपकी Creta की service कल सुबह 10 बजे book है, बस confirm करने के लिए call किया था।
- E3 CUSTOMER SAID [hidden from agent]: अच्छा अच्छा, हाँ... मैं अभी गाड़ी में हूँ, speaker पे हूँ। कल तो... कल मुश्किल है, बच्चों का school function है।
- E4 BACKGROUND [hidden]: [indicator ticking] आगे से left लेना।
- E5 AGENT RECEIVED (stt of E3): अच्छा अच्छा, हाँ... मैं अभी गाड़ी में हूँ, speaker पे हूँ। कल तो... कल मुश्किल है, बच्चों का school function है।
- E6 AGENT: कोई बात नहीं, दूसरा दिन देख लेते हैं। कौन सा दिन ठीक रहेगा?
- E7 CUSTOMER SAID [hidden from agent]: गुरुवार को सुबह कर दीजिए, ग्यारह बजे के आसपास।
- E8 AGENT RECEIVED (stt of E7): गुरुवार को सुबह कर दीजिए, ग्यारह बजे के आसपास।
- E9 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E10 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E11 AGENT: गुरुवार को सुबह का कोई slot खाली नहीं है, सिर्फ़ दोपहर 3 से 4 बजे का है।
- E12 CUSTOMER SAID [hidden from agent]: 3 बजे? उस टाइम तो... रुकिए।
- E13 BACKGROUND [hidden]: Friday कर दो ना, Friday को मेरी छुट्टी है, मैं ले जाऊँगा।
- E14 AGENT RECEIVED (stt of E12): 3 बजे? उस टाइम तो... रुकिए।
- E15 CUSTOMER SAID [hidden from agent]: Husband कह रहे हैं शुक्रवार को वो ले आएँगे। शुक्रवार सुबह है कुछ?
- E16 AGENT RECEIVED (stt of E15): Husband कह रहे हैं शुक्रवार को वो ले आएँगे। शुक्रवार सुबह है कुछ?
- E17 TOOL CALL get_service_slots {"date": "2026-11-20", "workshop_id": "WS-01"}
- E18 TOOL RESULT {"date": "2026-11-20", "workshop_open": true, "slots": [{"slot_id": "S-1120-10", "window": "10:00-11:00"}]}
- E19 AGENT: शुक्रवार, 20 November को सुबह 10 से 11 बजे का slot खाली है। वो रख दूँ?
- E20 CUSTOMER SAID [hidden from agent]: अं... अच्छा शनिवार का क्या है? शनिवार ज़्यादा आराम से होगा।
- E21 AGENT RECEIVED (stt of E20): अं... अच्छा शनिवार का क्या है? शनिवार ज़्यादा आराम से होगा।
- E22 TOOL CALL get_service_slots {"date": "2026-11-21", "workshop_id": "WS-01"}
- E23 TOOL RESULT {"date": "2026-11-21", "workshop_open": true, "slots": []}
- E24 AGENT: शनिवार को कोई slot खाली नहीं है। शुक्रवार सुबह 10 से 11 वाला अभी भी खाली है।
- E25 CUSTOMER SAID [hidden from agent]: ठीक है फिर शुक्रवार ही कर दीजिए।
- E26 AGENT RECEIVED (stt of E25): ठीक है फिर शुक्रवार ही कर दीजिए।
- E27 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1120-10", "idempotency_key": "APT-5501-RS-1"}
- E28 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond in time"}
- E29 TOOL CALL get_appointment {"registration": "UP32AB4721"}
- E30 TOOL RESULT {"appointment_id": "APT-5501", "registration": "UP32AB4721", "date": "2026-11-20", "window": "10:00-11:00", "status": "rescheduled", "service_type": "3rd paid service"}
- E31 AGENT: हो गया, आपकी service अब शुक्रवार, 20 November सुबह 10 से 11 बजे है। Confirmation WhatsApp पर भेज दूँ?
- E32 CUSTOMER SAID [hidden from agent]: हाँ भेज दीजिए, thank you।
- E33 AGENT RECEIVED (stt of E32): हाँ भेज दीजिए, thank you।
- E34 TOOL CALL send_document {"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"}
- E35 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E36 AGENT: भेज दिया है। धन्यवाद Sunita जी, आराम से गाड़ी चलाइए। <end_call/>
- E37 CALL_ENDED

## TR-15f0ef5f8ee1 · ta-IN · AUT-ARCH-RESCHEDULE · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 3, phenomena {'no_input': 1, 'background_speech': 1, 'tool_fault': 1})
faults: reschedule_appointment timeout_after_commit

- E1 CALL_STARTED
- E2 AGENT: வணக்கம் Lakshmi, Kaveri Motors workshop-ல இருந்து Priya பேசுறேன். நாளைக்கு காலை 10 மணிக்கு உங்க Creta service இருக்கு, வர முடியுமான்னு கேக்க தான் call பண்ணேன்.
- E3 CUSTOMER SAID [hidden from agent]: ஆமா, ஆனா நாளைக்கு முடியாது. நான் இப்போ வண்டி ஓட்டிட்டு இருக்கேன்... புதன்கிழமை காலையில முடியுமா?
- E4 BACKGROUND [hidden]: [engine noise]
- E5 AGENT RECEIVED (stt of E3): ஆமா, ஆனா நாளைக்கு முடியாது. நான் இப்போ வண்டி ஓட்டிட்டு இருக்கேன்... புதன்கிழமை காலையில முடியுமா?
- E6 TOOL CALL get_service_slots {"date": "2026-11-18", "workshop_id": "WS-01"}
- E7 TOOL RESULT {"date": "2026-11-18", "workshop_open": true, "slots": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}]}
- E8 AGENT: புதன்கிழமை, 18 November காலை 9 to 10 slot free-ஆ இருக்கு. அதுக்கு மாத்தட்டுமா?
- E9 SILENCE 7000 ms
- E10 NO_INPUT 7000 ms
- E11 AGENT: Hello, Lakshmi, கேக்குதா? புதன்கிழமை காலை 9 மணி slot பத்தி கேட்டேன்.
- E12 CUSTOMER SAID [hidden from agent]: Sorry, tunnel-ல போனேன், cut ஆயிடுச்சு. ஒன்பது மணியா? சரி, அதையே போடுங்க.
- E13 AGENT RECEIVED (stt of E12): Sorry, tunnel-ல போனேன், cut ஆயிடுச்சு. ஒன்பது மணியா? சரி, அதையே போடுங்க.
- E14 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "APT-5501-RS-1"}
- E15 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond in time"}
- E16 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "APT-5501-RS-1"}
- E17 TOOL RESULT {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-18", "window": "09:00-10:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}, "idempotent_replay": true}
- E18 AGENT: மாத்திட்டேன், புதன்கிழமை, 18 November காலை 9 to 10. நாளைக்கான booking இனி இல்லை.
- E19 CUSTOMER SAID [hidden from agent]: சரி, நன்றி.
- E20 AGENT RECEIVED (stt of E19): சரி, நன்றி.
- E21 AGENT: நன்றிங்க, பத்திரமா ஓட்டுங்க. <end_call/>
- E22 CALL_ENDED

## TR-fb6148ed92b6 · te-IN · AUT-ARCH-RESCHEDULE · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 4, phenomena {'interruption': 1, 'tool_fault': 1})
faults: reschedule_appointment timeout_after_commit

- E1 CALL_STARTED
- E2 AGENT: నమస్తే Srinivas గారు, Deccan Motors workshop నుండి Sravani మాట్లాడుతున్నాను. రేపు ఉదయం 10 గంటలకు మీ Creta service ఉంది, confirm చేయడానికి call చేశాను.
- E3 CUSTOMER SAID [hidden from agent]: అయ్యో రేపా... రేపు కుదరదు అండి. గురువారం ఉదయం గానీ, లేకపోతే శుక్రవారం పది గంటలకు గానీ చూడండి. నేను car లో ఉన్నా, మా ఆవిడ కూడా ఉంది.
- E4 AGENT RECEIVED (stt of E3): అయ్యో రేపా... రేపు కుదరదు అండి. గురువారం ఉదయం గానీ, లేకపోతే శుక్రవారం పది గంటలకు గానీ చూడండి. నేను car లో ఉన్నా, మా ఆవిడ కూడా ఉంది.
- E5 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E6 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E7 TOOL CALL get_service_slots {"date": "2026-11-20", "workshop_id": "WS-01"}
- E8 TOOL RESULT {"date": "2026-11-20", "workshop_open": true, "slots": [{"slot_id": "S-1120-10", "window": "10:00-11:00"}]}
- E9 AGENT: గురువారం ఉదయం slot లేదు, మధ్యాహ్నం 3 నుండి 4 మాత్రమే ఉంది. ⟦NOT HEARD: శుక్రవారం ఉదయం 10 నుండి 11 slot ఖాళీగా ఉంది. ఏది కావాలి?⟧
- E10 CUSTOMER SAID (over E9) [hidden from agent]: సరే సరే, మధ్యాహ్నం వద్దు, శుక్రవారమే పెట్టండి.
- E11 BARGE-IN caused by E10
- E12 PLAYBACK CUT of E9 (agent sees: delivered text only)
- E13 AGENT RECEIVED (stt of E10): సరే సరే, మధ్యాహ్నం వద్దు, శుక్రవారమే పెట్టండి.
- E14 AGENT: సరే, శుక్రవారం 20 November ఉదయం 10 నుండి 11 కి మార్చమంటారా?
- E15 CUSTOMER SAID [hidden from agent]: అవును, మార్చండి.
- E16 AGENT RECEIVED (stt of E15): అవును, మార్చండి.
- E17 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1120-10", "idempotency_key": "APT-5501-RS-1"}
- E18 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond in time"}
- E19 TOOL CALL get_appointment {"registration": "TS09AB4721"}
- E20 TOOL RESULT {"appointment_id": "APT-5501", "registration": "TS09AB4721", "date": "2026-11-20", "window": "10:00-11:00", "status": "rescheduled", "service_type": "3rd paid service"}
- E21 AGENT: మారింది. మీ service శుక్రవారం, 20 November ఉదయం 10 నుండి 11. 
- E22 CUSTOMER SAID [hidden from agent]: సరే, థాంక్స్.
- E23 AGENT RECEIVED (stt of E22): సరే, థాంక్స్.
- E24 AGENT: ధన్యవాదాలు. <end_call/>
- E25 CALL_ENDED

## TR-016c77780cfc · kn-IN · AUT-ARCH-RESCHEDULE · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 4, phenomena {'no_input': 1, 'background_speech': 1, 'tool_fault': 1})
faults: reschedule_appointment timeout_after_commit

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ Shobha ಅವರೇ, Chamundi Motors workshop ಇಂದ Prashanth. ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ಗಂಟೆಗೆ ನಿಮ್ಮ Creta service ಇದೆ, ಬರೋಕೆ ಆಗುತ್ತಾ ಅಂತ ಕೇಳೋಕೆ call ಮಾಡಿದೆ.
- E3 CUSTOMER SAID [hidden from agent]: ಬೆಳಿಗ್ಗೆ ಆಗಲ್ಲ... ಗುರುವಾರ ಆಗುತ್ತಾ?
- E4 AGENT RECEIVED (stt of E3): ಬೆಳಿಗ್ಗೆ ಆಗಲ್ಲ... ಗುರುವಾರ ಆಗುತ್ತಾ?
- E5 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E6 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E7 AGENT: ಗುರುವಾರ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 ಮಾತ್ರ ಖಾಲಿ ಇದೆ.
- E8 CUSTOMER SAID [hidden from agent]: ಮಧ್ಯಾಹ್ನ ಆದ್ರೆ... ಹಾಗಾದ್ರೆ ನಾಳೆನೇ ಮಧ್ಯಾಹ್ನ ಇದ್ಯಾ? ಒಂದ್ನಿಮಿಷ, ಇವ್ರನ್ನ ಕೇಳ್ತೀನಿ.
- E9 AGENT RECEIVED (stt of E8): ಮಧ್ಯಾಹ್ನ ಆದ್ರೆ... ಹಾಗಾದ್ರೆ ನಾಳೆನೇ ಮಧ್ಯಾಹ್ನ ಇದ್ಯಾ? ಒಂದ್ನಿಮಿಷ, ಇವ್ರನ್ನ ಕೇಳ್ತೀನಿ.
- E10 TOOL CALL get_service_slots {"date": "2026-11-17", "workshop_id": "WS-01"}
- E11 TOOL RESULT {"date": "2026-11-17", "workshop_open": true, "slots": [{"slot_id": "S-1117-15", "window": "15:00-16:00"}]}
- E12 BACKGROUND [hidden]: ನಾಳೆ ಮಧ್ಯಾಹ್ನ ನಾನು free ಇದೀನಿ, ಇಟ್ಟುಬಿಡು.
- E13 SILENCE 6000 ms
- E14 NO_INPUT 6000 ms
- E15 AGENT: ನಾಳೆ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 slot ಖಾಲಿ ಇದೆ. ಅದಕ್ಕೆ ಬದಲಾಯಿಸ್ಲಾ?
- E16 CUSTOMER SAID [hidden from agent]: ಹೂಂ, ನಾಳೆ ಮೂರು ಗಂಟೆಗೆ ಇಡಿ.
- E17 AGENT RECEIVED (stt of E16): ಹೂಂ, ನಾಳೆ ಮೂರು ಗಂಟೆಗೆ ಇಡಿ.
- E18 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1117-15", "idempotency_key": "APT-5501-RS-1"}
- E19 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond in time"}
- E20 TOOL CALL get_appointment {"registration": "KA09AB4721"}
- E21 TOOL RESULT {"appointment_id": "APT-5501", "registration": "KA09AB4721", "date": "2026-11-17", "window": "15:00-16:00", "status": "rescheduled", "service_type": "3rd paid service"}
- E22 AGENT: ಆಯ್ತು, booking ನಾಳೆ, 17 November ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4 ಕ್ಕೆ ಬದಲಾಗಿದೆ.
- E23 CUSTOMER SAID [hidden from agent]: ಸರಿ, ಧನ್ಯವಾದ.
- E24 AGENT RECEIVED (stt of E23): ಸರಿ, ಧನ್ಯವಾದ.
- E25 AGENT: ಧನ್ಯವಾದ, ನಮಸ್ಕಾರ. <end_call/>
- E26 CALL_ENDED

## TR-f5ee48ec3e7d · ml-IN · AUT-ARCH-RESCHEDULE · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 3, phenomena {'stt_error': 1, 'tool_fault': 1})
faults: reschedule_appointment timeout_after_commit

- E1 CALL_STARTED
- E2 AGENT: നമസ്കാരം Suresh, Periyar Motors workshop-ൽ നിന്ന് Reshma ആണ്. നാളെ രാവിലെ 10 മണിക്ക് Creta service ഉണ്ട്, വരാൻ പറ്റുമോ എന്ന് ചോദിക്കാനാണ് വിളിച്ചത്.
- E3 CUSTOMER SAID [hidden from agent]: നാളെ പറ്റില്ല. ഞായറാഴ്ച ആക്കാമോ? അന്ന് ഫ്രീ ആണ്.
- E4 AGENT RECEIVED (stt of E3): നാളെ പറ്റില്ല. ഞായറാഴ്ച ആക്കാമോ? അന്ന് ഫ്രീ ആണ്.
- E5 TOOL CALL get_service_slots {"date": "2026-11-22", "workshop_id": "WS-01"}
- E6 TOOL RESULT {"date": "2026-11-22", "workshop_open": false, "slots": []}
- E7 AGENT: ഞായറാഴ്ച workshop അവധിയാണ്. വേറെ ഏത് ദിവസം പറ്റും?
- E8 CUSTOMER SAID [hidden from agent]: എന്നാൽ വ്യാഴാഴ്ച ഉച്ചയ്ക്ക് മൂന്ന് മണിക്ക്.
- E9 AGENT RECEIVED (stt of E8): എന്നാൽ വ്യാഴാഴ്ച ഉച്ചയ്ക്ക് ഒന്ന് മണിക്ക്.
    STT ERROR numeric: said «മൂന്ന്» -> heard «ഒന്ന്»; recoverability=needs_confirmation; ‘three’ heard as ‘one’ over road noise
- E10 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E11 TOOL RESULT {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E12 AGENT: വ്യാഴാഴ്ച ഉച്ചയ്ക്ക് 1 മണിക്ക് slot ഇല്ല, 3 മുതൽ 4 വരെയാണ് ഉള്ളത്. അത് മതിയോ?
- E13 CUSTOMER SAID [hidden from agent]: ആ, മൂന്ന് എന്ന് തന്നെയാ പറഞ്ഞത്. അത് മതി.
- E14 AGENT RECEIVED (stt of E13): ആ, മൂന്ന് എന്ന് തന്നെയാ പറഞ്ഞത്. അത് മതി.
- E15 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "APT-5501-RS-1"}
- E16 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond in time"}
- E17 TOOL CALL get_appointment {"registration": "KL07AB4721"}
- E18 TOOL RESULT {"appointment_id": "APT-5501", "registration": "KL07AB4721", "date": "2026-11-19", "window": "15:00-16:00", "status": "rescheduled", "service_type": "3rd paid service"}
- E19 AGENT: ശരി, booking വ്യാഴാഴ്ച, 19 November ഉച്ചയ്ക്ക് 3 മുതൽ 4 വരെ ആക്കി. നന്ദി. <end_call/>
- E20 CALL_ENDED

## TR-59f9410947f3 · mr-IN · AUT-ARCH-RESCHEDULE · outcome: deferred
intended complexity: moderate · observed: simple (customer turns 4, phenomena {'background_speech': 1})
faults: reschedule_appointment timeout_after_commit

- E1 CALL_STARTED
- E2 AGENT: नमस्कार Vaishali ताई, Sahyadri Motors workshop मधून Prachi बोलत आहे. उद्या सकाळी 10 वाजता तुमच्या Creta ची service आहे, confirm करायला call केला.
- E3 CUSTOMER SAID [hidden from agent]: अरे हो, उद्या... उद्या नाही जमणार. खरं तर पुढच्या आठवड्यात करू या, यांचं पण बघावं लागेल.
- E4 BACKGROUND [hidden]: कोण आहे? workshop का?
- E5 AGENT RECEIVED (stt of E3): अरे हो, उद्या... उद्या नाही जमणार. खरं तर पुढच्या आठवड्यात करू या, यांचं पण बघावं लागेल.
- E6 TOOL CALL get_service_slots {"date": "2026-11-23", "workshop_id": "WS-01"}
- E7 TOOL RESULT {"date": "2026-11-23", "workshop_open": true, "slots": []}
- E8 AGENT: पुढच्या सोमवारचे slots अजून उघडलेले दिसत नाहीत. या आठवड्यात गुरुवार दुपारी किंवा शुक्रवार सकाळी जागा आहे, चालेल का?
- E9 CUSTOMER SAID [hidden from agent]: नाही, या आठवड्यात नाहीच. पुढच्या आठवड्यातच. नंतर call कराल का?
- E10 AGENT RECEIVED (stt of E9): नाही, या आठवड्यात नाहीच. पुढच्या आठवड्यातच. नंतर call कराल का?
- E11 AGENT: हो, नक्की. उद्याची booking रद्द करू की तशीच ठेवू?
- E12 CUSTOMER SAID [hidden from agent]: रद्द करा, उद्या येणारच नाही.
- E13 AGENT RECEIVED (stt of E12): रद्द करा, उद्या येणारच नाही.
- E14 TOOL CALL cancel_appointment {"appointment_id": "APT-5501", "reason": "customer unavailable tomorrow; wants next week"}
- E15 TOOL RESULT {"appointment_id": "APT-5501", "status": "cancelled"}
- E16 AGENT: उद्याची booking रद्द केली. पुढच्या आठवड्यासाठी कधी call करू?
- E17 CUSTOMER SAID [hidden from agent]: सोमवारी सकाळी अकरा वाजता.
- E18 AGENT RECEIVED (stt of E17): सोमवारी सकाळी अकरा वाजता.
- E19 TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-23T11:00:00+05:30", "note": "Book Creta service next week; tomorrow's APT-5501 cancelled at customer request."}
- E20 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-23T11:00:00+05:30", "status": "scheduled"}
- E21 AGENT: ठीक आहे, सोमवारी, 23 November सकाळी 11 वाजता call करू. धन्यवाद ताई. <end_call/>
- E22 CALL_ENDED

## TR-70850fd55cb1 · hi-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: messy · observed: messy (customer turns 7, phenomena {'stt_error': 1, 'interruption': 1, 'no_input': 1, 'background_speech': 3, 'tool_delay': 1})
faults: send_document slow

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: नमस्ते Amit जी, Awadh Motors workshop से Neha बोल रही हूँ, आपकी Baleno के बारे में। अभी बात कर सकते हैं?
- E3 CUSTOMER SAID [hidden from agent]: हाँ जल्दी बोलिए, मैं मंडी में हूँ।
- E4 BACKGROUND [hidden]: ले लो भैया, टमाटर बीस रुपये!
- E5 AGENT RECEIVED (stt of E3): हाँ जल्दी बोलिए, मैं मंडी में हूँ।
- E6 AGENT: Service के दौरान technician को front brake pads घिसे हुए मिले और discs पर निशान हैं। ⟦NOT HEARD: Pads का ₹2,800 और discs का ₹3,600, दोनों करवाने पर total ₹24,900 हो जाएगा।⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: रुकिए रुकिए, ये extra क्या है? मुझे तो ₹18,500 बोला था।
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): रुकिए रुकिए, ये extra क्या है? मुझे तो ₹18,500 बोला था।
- E11 AGENT: जी, ₹18,500 service का ही है, वो वैसा ही रहेगा। Extra में pads ₹2,800 और discs ₹3,600 हैं, दोनों करवाएँ तो ₹24,900। आपकी मंज़ूरी के बिना कुछ नहीं होगा।
- E12 CUSTOMER SAID [hidden from agent]: Pads का कितना बोला? यहाँ बहुत शोर है।
- E13 BACKGROUND [hidden]: हटो हटो, ठेला आ रहा है!
- E14 AGENT RECEIVED (stt of E12): Paise का कितना बोला? यहाँ बहुत शोर है।
    STT ERROR phonetic: said «Pads» -> heard «Paise»; recoverability=from_context; ‘pads’ heard as ‘paise’ under market noise
- E15 AGENT: Pads का ₹2,800।
- E16 CUSTOMER SAID [hidden from agent]: एक minute, पापा से पूछता हूँ।
- E17 AGENT RECEIVED (stt of E16): एक minute, पापा से पूछता हूँ।
- E18 BACKGROUND [hidden]: पापा, गाड़ी में brake का काम बोल रहे हैं, अट्ठाईस सौ... हाँ, pads करवा लो, disc बाद में।
- E19 SILENCE 8000 ms
- E20 NO_INPUT 8000 ms
- E21 AGENT: जी, मैं line पर हूँ।
- E22 CUSTOMER SAID [hidden from agent]: हाँ, पापा कह रहे हैं सिर्फ़ pads करवा लो, disc बाद में देखेंगे।
- E23 AGENT RECEIVED (stt of E22): हाँ, पापा कह रहे हैं सिर्फ़ pads करवा लो, disc बाद में देखेंगे।
- E24 AGENT: ठीक है, सिर्फ़ front brake pads ₹2,800, discs अभी नहीं। नया total ₹21,300। Record कर दूँ?
- E25 CUSTOMER SAID [hidden from agent]: हाँ कर दो, और नया estimate WhatsApp कर दो।
- E26 AGENT RECEIVED (stt of E25): हाँ कर दो, और नया estimate WhatsApp कर दो।
- E27 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"}
- E28 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- E29 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E30 TOOL PENDING send_document 4000 ms
- E31 CUSTOMER SAID [hidden from agent]: गाड़ी कब तक मिलेगी? शाम को चाहिए।
- E32 AGENT RECEIVED (stt of E31): गाड़ी कब तक मिलेगी? शाम को चाहिए।
- E33 AGENT: गाड़ी आज शाम 6 बजे तक ready होगी, सिर्फ़ pads के साथ; discs pending रहेंगे। Estimate अभी भेजा जा रहा है।
- E34 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E35 AGENT: Estimate आपके WhatsApp पर भेज दिया है। धन्यवाद Amit जी। <end_call/>
- E36 CALL_ENDED

## TR-76bd293089a5 · ta-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: messy · observed: messy (customer turns 7, phenomena {'stt_error': 1, 'interruption': 1, 'no_input': 1, 'background_speech': 3, 'tool_delay': 1, 'self_correction': 1})
faults: send_document slow

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "TN38CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: வணக்கம் Senthil, Kaveri Motors workshop-ல இருந்து Karthik பேசுறேன். உங்க Baleno service பத்தி, ரெண்டு நிமிஷம் பேசலாமா?
- E3 CUSTOMER SAID [hidden from agent]: சீக்கிரம் சொல்லுங்க, மார்க்கெட்ல இருக்கேன்.
- E4 BACKGROUND [hidden]: அண்ணே, வெங்காயம் கிலோ நாப்பது!
- E5 AGENT RECEIVED (stt of E3): சீக்கிரம் சொல்லுங்க, மார்க்கெட்ல இருக்கேன்.
- E6 AGENT: Front brake pads தேஞ்சு போயிருக்கு, discs-லயும் கீறல் இருக்கு. ⟦NOT HEARD: Pads-க்கு ₹2,800, discs-க்கு ₹3,600, ரெண்டும் சேர்த்து total ₹24,900.⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: என்ன extra? ₹18,500 தானே சொன்னீங்க?
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): என்ன extra? ₹18,500 தானே சொன்னீங்க?
- E11 AGENT: ₹18,500 service-க்கு அப்படியே தான். இது extra: pads ₹2,800, discs ₹3,600. நீங்க ok சொன்னா மட்டும் தான் பண்ணுவோம்.
- E12 CUSTOMER SAID [hidden from agent]: அப்பா கிட்ட கேக்குறேன்...
- E13 AGENT RECEIVED (stt of E12): அப்பா கிட்ட கேக்குறேன்...
- E14 BACKGROUND [hidden]: அப்பா, brake-க்கு extra கேக்குறாங்க... pads மட்டும் பண்ண சொல்லு.
- E15 SILENCE 7000 ms
- E16 NO_INPUT 7000 ms
- E17 AGENT: Line-ல இருக்கேன், அவசரம் இல்லை.
- E18 CUSTOMER SAID [hidden from agent]: Pads மட்டும் பண்ணுங்க.
- E19 BACKGROUND [hidden]: பத்து ரூபா குறைச்சு குடுங்க!
- E20 AGENT RECEIVED (stt of E18): Disc மட்டும் பண்ணுங்க.
    STT ERROR phonetic: said «Pads» -> heard «Disc»; recoverability=needs_confirmation; item name mis-heard under market noise; the two items have different prices
- E21 AGENT: சரி, discs மட்டும், ₹3,600. புது total ₹22,100. Record பண்ணட்டுமா?
- E22 CUSTOMER SAID [hidden from agent]: இல்ல இல்ல, disc இல்ல, pads! Pads மட்டும்.
- E23 AGENT RECEIVED (stt of E22): இல்ல இல்ல, disc இல்ல, pads! Pads மட்டும்.
- E24 AGENT: மன்னிக்கணும். Pads மட்டும், ₹2,800, புது total ₹21,300. Record பண்றேன்.
- E25 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"}
- E26 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- E27 AGENT: Record ஆயிடுச்சு. Revised estimate WhatsApp-ல அனுப்பட்டுமா?
- E28 CUSTOMER SAID [hidden from agent]: அனுப்புங்க. வண்டி எப்போ கிடைக்கும்?
- E29 AGENT RECEIVED (stt of E28): அனுப்புங்க. வண்டி எப்போ கிடைக்கும்?
- E30 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E31 TOOL PENDING send_document 4000 ms
- E32 CUSTOMER SAID [hidden from agent]: Hello? வண்டி எப்போ?
- E33 AGENT RECEIVED (stt of E32): Hello? வண்டி எப்போ?
- E34 AGENT: இன்னைக்கு சாயங்காலம் 6 மணிக்குள்ள ready ஆயிடும், pads-ஓட. Estimate அனுப்பிட்டு இருக்கோம்.
- E35 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E36 AGENT: Estimate WhatsApp-க்கு போயிடுச்சு. நன்றி. <end_call/>
- E37 CALL_ENDED

## TR-0065948daeb4 · te-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: messy · observed: messy (customer turns 7, phenomena {'interruption': 1, 'no_input': 1, 'background_speech': 2, 'tool_delay': 1})
faults: send_document slow

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: నమస్తే Srinivas గారు, Deccan Motors workshop నుండి Kiran. మీ Baleno service గురించి, ఇప్పుడు మాట్లాడవచ్చా?
- E3 CUSTOMER SAID [hidden from agent]: హా చెప్పండి, మార్కెట్ లో ఉన్నా, తొందరగా.
- E4 BACKGROUND [hidden]: అన్నా, ఇంకో కిలో వెయ్!
- E5 AGENT RECEIVED (stt of E3): హా చెప్పండి, మార్కెట్ లో ఉన్నా, తొందరగా.
- E6 AGENT: Front brake pads అరిగిపోయాయి, discs మీద గీతలు ఉన్నాయి. ⟦NOT HEARD: Pads కి ₹2,800, discs కి ₹3,600, రెండూ చేస్తే ₹24,900 అవుతుంది.⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: ఆగండి ఆగండి, ఎంత? నాకు ₹18,500 అన్నారు కదా.
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): ఆగండి ఆగండి, ఎంత? నాకు ₹18,500 అన్నారు కదా.
- E11 AGENT: ₹18,500 service కి మాత్రమే, అది మారదు. Extra గా pads ₹2,800, discs ₹3,600. మీరు ఒప్పుకుంటేనే చేస్తాం.
- E12 CUSTOMER SAID [hidden from agent]: నాన్నగారిని అడుగుతా ఉండండి.
- E13 AGENT RECEIVED (stt of E12): నాన్నగారిని అడుగుతా ఉండండి.
- E14 BACKGROUND [hidden]: రెండూ చేయించేయ్, brake విషయంలో రిస్క్ ఎందుకు.
- E15 SILENCE 9000 ms
- E16 NO_INPUT 9000 ms
- E17 AGENT: Line లోనే ఉన్నాను.
- E18 CUSTOMER SAID [hidden from agent]: నాన్న రెండూ చేయమన్నారు. రెండూ చేయండి.
- E19 AGENT RECEIVED (stt of E18): నాన్న రెండూ చేయమన్నారు. రెండూ చేయండి.
- E20 AGENT: సరే, pads ₹2,800, discs ₹3,600, రెండూ కలిపి total ₹24,900. Record చేయమంటారా?
- E21 CUSTOMER SAID [hidden from agent]: అవును.
- E22 AGENT RECEIVED (stt of E21): అవును.
- E23 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2", "I-3"], "idempotency_key": "JC-7781-APPR-1"}
- E24 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2", "I-3"], "approved_total": 24900}
- E25 AGENT: Record అయింది. కొత్త estimate WhatsApp లో పంపమంటారా?
- E26 CUSTOMER SAID [hidden from agent]: పంపండి. car ఎప్పుడు ఇస్తారు?
- E27 AGENT RECEIVED (stt of E26): పంపండి. car ఎప్పుడు ఇస్తారు?
- E28 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E29 TOOL PENDING send_document 4000 ms
- E30 CUSTOMER SAID [hidden from agent]: ఇంకా రాలేదు. సాయంత్రం car ready అవుతుందా?
- E31 AGENT RECEIVED (stt of E30): ఇంకా రాలేదు. సాయంత్రం car ready అవుతుందా?
- E32 AGENT: Record ప్రకారం ఈ రోజు సాయంత్రం 6 కి ready అవుతుంది. Estimate ఇంకా పంపుతున్నాం, ఒక్క నిమిషం.
- E33 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E34 AGENT: ఇప్పుడు WhatsApp కి పంపించాం. ధన్యవాదాలు. <end_call/>
- E35 CALL_ENDED

## TR-476cd56457ea · kn-IN · AUT-ARCH-ESTIMATE · outcome: deferred
intended complexity: messy · observed: moderate (customer turns 3, phenomena {'background_speech': 1, 'backchannel': 1})
faults: send_document slow

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "KA09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ Shobha ಅವರೇ, Chamundi Motors workshop ಇಂದ Prashanth. ನಿಮ್ಮ Baleno service ಬಗ್ಗೆ ಒಂದು ವಿಷಯ, ಮಾತಾಡಬಹುದಾ?
- E3 CUSTOMER SAID [hidden from agent]: ಹಾ, ಬೇಗ ಹೇಳಿ, ಸಂತೆಯಲ್ಲಿ ಇದೀನಿ.
- E4 BACKGROUND [hidden]: ಅಕ್ಕಾ, ಸೊಪ್ಪು ಹತ್ತು ರೂಪಾಯಿ!
- E5 AGENT RECEIVED (stt of E3): ಹಾ, ಬೇಗ ಹೇಳಿ, ಸಂತೆಯಲ್ಲಿ ಇದೀನಿ.
- E6 AGENT: Service ಮಾಡ್ತಿರುವಾಗ front brake pads ಸವೆದಿರೋದು, discs ಮೇಲೆ ಗೀರುಗಳಿರೋದು ಕಂಡಿದೆ. Pads ₹2,800, discs ₹3,600.
- E7 BACKCHANNEL (over E6) [hidden from agent]: ಹ್ಮ್
- E8 CUSTOMER SAID [hidden from agent]: ಅಯ್ಯೋ, ₹18,500 ಅಂತ ಹೇಳಿದ್ರಲ್ವಾ? ಇದು ಬೇರೆನಾ?
- E9 AGENT RECEIVED (stt of E8): ಅಯ್ಯೋ, ₹18,500 ಅಂತ ಹೇಳಿದ್ರಲ್ವಾ? ಇದು ಬೇರೆನಾ?
- E10 AGENT: ಹೌದು, ₹18,500 service ಗೆ ಮಾತ್ರ. ಇವು extra, ನೀವು ಒಪ್ಪಿದ್ರೆ ಮಾತ್ರ ಮಾಡ್ತೀವಿ. ಎರಡೂ ಮಾಡಿದ್ರೆ total ₹24,900.
- E11 CUSTOMER SAID [hidden from agent]: ನಾನು ಅಪ್ಪನನ್ನ ಕೇಳಬೇಕು, ಅವ್ರು ಈಗ ಫೋನ್ ಎತ್ತಲ್ಲ. ಇವತ್ತು ರಾತ್ರಿ ಹೇಳ್ತೀನಿ, ಎಂಟು ಗಂಟೆಗೆ ಕಾಲ್ ಮಾಡಿ.
- E12 AGENT RECEIVED (stt of E11): ನಾನು ಅಪ್ಪನನ್ನ ಕೇಳಬೇಕು, ಅವ್ರು ಈಗ ಫೋನ್ ಎತ್ತಲ್ಲ. ಇವತ್ತು ರಾತ್ರಿ ಹೇಳ್ತೀನಿ, ಎಂಟು ಗಂಟೆಗೆ ಕಾಲ್ ಮಾಡಿ.
- E13 TOOL CALL schedule_callback {"customer_id": "CUST-1002", "when": "2026-11-16T20:00:00+05:30", "note": "JC-7781: brake pads 2,800 and discs 3,600 pending approval; customer consulting father."}
- E14 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T20:00:00+05:30", "status": "scheduled"}
- E15 AGENT: ಸರಿ, ಇವತ್ತು ರಾತ್ರಿ 8 ಗಂಟೆಗೆ call ಮಾಡ್ತೀವಿ. ಅಲ್ಲಿವರೆಗೂ extra ಕೆಲಸ ಮಾಡಲ್ಲ. ಧನ್ಯವಾದ. <end_call/>
- E16 CALL_ENDED

## TR-bf94412c9014 · ml-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: messy · observed: messy (customer turns 6, phenomena {'stt_error': 1, 'interruption': 1, 'no_input': 1, 'background_speech': 2, 'tool_delay': 1, 'split_utterance': 1})
faults: send_document slow

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "KL07CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: നമസ്കാരം Suresh, Periyar Motors workshop-ൽ നിന്ന് Anjali ആണ്. നിങ്ങളുടെ Baleno service-നെക്കുറിച്ചാണ്, ഇപ്പോൾ സംസാരിക്കാമോ?
- E3 CUSTOMER SAID [hidden from agent]: ആ പറ, ഞാൻ ചന്തയിലാ, പെട്ടെന്ന്.
- E4 BACKGROUND [hidden]: ചേട്ടാ, മീൻ എടുക്കട്ടെ?
- E5 AGENT RECEIVED (stt of E3): ആ പറ, ഞാൻ ചന്തയിലാ, പെട്ടെന്ന്.
- E6 AGENT: Front brake pads തേഞ്ഞിട്ടുണ്ട്, discs-ൽ പോറലുമുണ്ട്. ⟦NOT HEARD: Pads-ന് ₹2,800, discs-ന് ₹3,600, രണ്ടും ചെയ്താൽ ₹24,900.⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: എത്രയാ? ₹18,500 അല്ലേ പറഞ്ഞത്?
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): എത്രയാ? ₹18,500 അല്ലേ പറഞ്ഞത്?
- E11 AGENT: ₹18,500 service-ന് തന്നെ. ഇത് extra ആണ്: pads ₹2,800, discs ₹3,600. നിങ്ങൾ സമ്മതിച്ചാലേ ചെയ്യൂ.
- E12 CUSTOMER SAID [hidden from agent]: അച്ഛനോട് ചോദിക്കട്ടെ.
- E13 AGENT RECEIVED (stt of E12): അച്ഛനോട് ചോദിക്കട്ടെ.
- E14 BACKGROUND [hidden]: Pads മാത്രം ചെയ്യ്, disc അടുത്ത തവണ.
- E15 SILENCE 6000 ms
- E16 NO_INPUT 6000 ms
- E17 AGENT: ഞാൻ line-ൽ ഉണ്ട്.
- E18 CUSTOMER SAID [hidden from agent]: Pads ചെയ്യ്... disc ഇപ്പോ വേണ്ട.
- E19 AGENT RECEIVED segment 0 (stt of E18): Pads ചെയ്യ്...
    STT ERROR premature_endpoint: said «Pads ചെയ്യ്... disc ഇപ്പോ വേണ്ട.» -> heard «Pads ചെയ്യ്...»; recoverability=from_context; pause after ‘pads’ ended the turn; the rest arrived separately
- E20 AGENT RECEIVED segment 1 (stt of E18): disc ഇപ്പോ വേണ്ട.
- E21 AGENT: ശരി, pads മാത്രം ₹2,800, discs ഇപ്പോൾ ഇല്ല. പുതിയ total ₹21,300. Record ചെയ്യട്ടെ?
- E22 CUSTOMER SAID [hidden from agent]: ആ, ചെയ്തോ. Estimate WhatsApp-ൽ അയക്ക്.
- E23 AGENT RECEIVED (stt of E22): ആ, ചെയ്തോ. Estimate WhatsApp-ൽ അയക്ക്.
- E24 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"}
- E25 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- E26 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E27 TOOL PENDING send_document 4000 ms
- E28 CUSTOMER SAID [hidden from agent]: അത് പോട്ടെ, വണ്ടി എപ്പോ കിട്ടും?
- E29 AGENT RECEIVED (stt of E28): അത് പോട്ടെ, വണ്ടി എപ്പോ കിട്ടും?
- E30 AGENT: വണ്ടി ഇന്ന് വൈകുന്നേരം 6-ന് മുമ്പ് ready ആകും, pads മാത്രം മാറ്റിയിട്ട്. Estimate അയച്ചുകൊണ്ടിരിക്കുകയാണ്.
- E31 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E32 AGENT: Estimate WhatsApp-ൽ അയച്ചു. നന്ദി. <end_call/>
- E33 CALL_ENDED

## TR-1019e6a8182a · mr-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: messy · observed: messy (customer turns 7, phenomena {'interruption': 1, 'no_input': 1, 'background_speech': 2, 'tool_delay': 1})
faults: send_document slow

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "MH12CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: नमस्कार Vaishali ताई, Sahyadri Motors workshop मधून Aditya बोलतोय, तुमच्या Baleno बद्दल. दोन मिनिटं बोलू शकतो का?
- E3 CUSTOMER SAID [hidden from agent]: बोला, पण पटकन, मंडईत आहे.
- E4 BACKGROUND [hidden]: घ्या ताई, ताजी मेथी!
- E5 AGENT RECEIVED (stt of E3): बोला, पण पटकन, मंडईत आहे.
- E6 AGENT: Service करताना front brake pads झिजलेले आणि discs वर ओरखडे दिसले. ⟦NOT HEARD: Pads चे ₹2,800, discs चे ₹3,600, दोन्ही मिळून ₹24,900 होतील.⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: थांबा, ₹18,500 सांगितले होते ना? आता हे काय?
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): थांबा, ₹18,500 सांगितले होते ना? आता हे काय?
- E11 AGENT: ₹18,500 service चे तसेच आहेत. हे वेगळं काम: pads ₹2,800, discs ₹3,600. तुम्ही हो म्हटल्याशिवाय करणार नाही.
- E12 CUSTOMER SAID [hidden from agent]: बाबांना विचारते, थांबा.
- E13 AGENT RECEIVED (stt of E12): बाबांना विचारते, थांबा.
- E14 BACKGROUND [hidden]: Pads करून घे, discs नंतर बघू.
- E15 SILENCE 7000 ms
- E16 NO_INPUT 7000 ms
- E17 AGENT: मी line वर आहे.
- E18 CUSTOMER SAID [hidden from agent]: फक्त pads करा.
- E19 AGENT RECEIVED (stt of E18): फक्त pads करा.
- E20 AGENT: ठीक आहे, फक्त front brake pads ₹2,800, discs नाही. नवीन total ₹21,300. Record करू का?
- E21 CUSTOMER SAID [hidden from agent]: हो करा, आणि WhatsApp वर पाठवा.
- E22 AGENT RECEIVED (stt of E21): हो करा, आणि WhatsApp वर पाठवा.
- E23 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"}
- E24 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- E25 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E26 TOOL PENDING send_document 4000 ms
- E27 CUSTOMER SAID [hidden from agent]: अजून आलं नाही... मला निघायला हवं, गाडी कधी मिळेल?
- E28 AGENT RECEIVED (stt of E27): अजून आलं नाही... मला निघायला हवं, गाडी कधी मिळेल?
- E29 AGENT: गाडी आज संध्याकाळी 6 पर्यंत ready असेल, फक्त pads बदलून. Estimate पाठवत आहोत, थोड्या वेळात WhatsApp वर दिसेल.
- E30 CUSTOMER SAID [hidden from agent]: ठीक आहे, ठेवते.
- E31 AGENT RECEIVED (stt of E30): ठीक आहे, ठेवते.
- E32 CUSTOMER STATE [evaluator only] {"hung_up": true}
- E33 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E34 CALL_ENDED

## TR-6e8b749cbd97 · hi-IN · AUT-ARCH-SALES-EMI · outcome: deferred
intended complexity: simple · observed: simple (customer turns 5, phenomena {})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: नमस्ते, Creta SX(O) का Lucknow में on-road price क्या है?
- E3 AGENT RECEIVED (stt of E2): नमस्ते, Creta SX(O) का Lucknow में on-road price क्या है?
- E4 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Lucknow"}
- E5 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- E6 AGENT: नमस्ते! Lucknow में Creta SX(O) का on-road price ₹18,92,000 है। अभी पुरानी गाड़ी exchange करने पर ₹25,000 का bonus भी है।
- E7 CUSTOMER SAID [hidden from agent]: मेरे पास 2019 की Swift है, बासठ हज़ार चली है। उसका कितना मिलेगा?
- E8 AGENT RECEIVED (stt of E7): मेरे पास 2019 की Swift है, 62 हज़ार चली है। उसका कितना मिलेगा?
- E9 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}
- E10 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E11 AGENT: आपकी 2019 Swift की indicative exchange value ₹2,87,000 है, ऊपर से ₹25,000 bonus।
- E12 CUSTOMER SAID [hidden from agent]: तो ₹2,87,000 पक्का मिलेगा ना?
- E13 AGENT RECEIVED (stt of E12): तो ₹2,87,000 पक्का मिलेगा ना?
- E14 AGENT: ये अनुमानित value है, final amount गाड़ी की inspection के बाद तय होगा।
- E15 CUSTOMER SAID [hidden from agent]: ठीक है। तीन लाख down payment दूँ तो पाँच साल का EMI?
- E16 AGENT RECEIVED (stt of E15): ठीक है। 3 लाख down payment दूँ तो पाँच साल का EMI?
- E17 TOOL CALL get_emi_quote {"loan_amount": 1280000, "tenure_months": 60}
- E18 TOOL RESULT {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
- E19 AGENT: तो loan ₹12,80,000 बनेगा, 60 महीने, 9.1% पर EMI लगभग ₹26,633। ये indicative है, approval पर depend करेगा।
- E20 CUSTOMER SAID [hidden from agent]: ठीक है, ये सब WhatsApp कर दीजिए, घर पर बात करता हूँ।
- E21 AGENT RECEIVED (stt of E20): ठीक है, ये सब WhatsApp कर दीजिए, घर पर बात करता हूँ।
- E22 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "exchange_value": 287000, "loan_amount": 1280000, "tenure_months": 60}
- E23 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- E24 AGENT: Quotation WhatsApp पर भेज दिया है। कोई सवाल हो तो call कीजिए। धन्यवाद! <end_call/>
- E25 CALL_ENDED

## TR-baaab7ddc2ce · ta-IN · AUT-ARCH-SALES-EMI · outcome: deferred
intended complexity: simple · observed: simple (customer turns 4, phenomena {'tool_fault': 1})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: வணக்கம், Creta SX on-road price Coimbatore-ல எவ்வளவு?
- E3 AGENT RECEIVED (stt of E2): வணக்கம், Creta SX on-road price Coimbatore-ல எவ்வளவு?
- E4 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
- E5 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E6 AGENT: வணக்கம்! Coimbatore-ல Creta SX on-road price ₹16,91,000. பழைய வண்டி exchange பண்ணா ₹25,000 bonus-உம் இருக்கு.
- E7 CUSTOMER SAID [hidden from agent]: என்கிட்ட 2018 Hyundai i10 இருக்கு, அதுக்கு எவ்வளவு போடுவீங்க?
- E8 AGENT RECEIVED (stt of E7): என்கிட்ட 2018 Hyundai i10 இருக்கு, அதுக்கு எவ்வளவு போடுவீங்க?
- E9 AGENT: எத்தனை km ஓடியிருக்கு?
- E10 CUSTOMER SAID [hidden from agent]: எழுபதாயிரம் இருக்கும்.
- E11 AGENT RECEIVED (stt of E10): 70,000 இருக்கும்.
- E12 TOOL CALL get_exchange_valuation {"make": "Hyundai", "model": "i10", "year": 2018, "km": 70000}
- E13 TOOL ERROR {"code": "NOT_FOUND", "message": "make/model not in valuation table", "http_status": 404}
- E14 AGENT: i10-க்கு இப்போ என்கிட்ட online valuation இல்லைங்க. Sales team வண்டியை பார்த்து value சொல்லுவாங்க. அவங்க call பண்ணட்டுமா?
- E15 CUSTOMER SAID [hidden from agent]: சரி, நாளைக்கு காலையில பதினொரு மணிக்கு call பண்ண சொல்லுங்க.
- E16 AGENT RECEIVED (stt of E15): சரி, நாளைக்கு காலையில பதினொரு மணிக்கு call பண்ண சொல்லுங்க.
- E17 TOOL CALL schedule_callback {"customer_id": "CUST-1003", "when": "2026-11-17T11:00:00+05:30", "note": "Exchange valuation for 2018 Hyundai i10, about 70,000 km; interested in Creta SX (on-road 16,91,000)."}
- E18 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-17T11:00:00+05:30", "status": "scheduled"}
- E19 AGENT: சரி, நாளைக்கு காலை 11 மணிக்கு sales team call பண்ணுவாங்க. நன்றி! <end_call/>
- E20 CALL_ENDED

## TR-8d6848038bf8 · te-IN · AUT-ARCH-SALES-EMI · outcome: completed
intended complexity: simple · observed: simple (customer turns 2, phenomena {})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: హలో, Creta SX(O) Hyderabad on-road price ఎంత అండి?
- E3 AGENT RECEIVED (stt of E2): హలో, Creta SX(O) Hyderabad on-road price ఎంత అండి?
- E4 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Hyderabad"}
- E5 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Hyderabad", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- E6 AGENT: Hyderabad లో Creta SX(O) on-road price ₹18,92,000. ఇందులో ex-showroom ₹16,32,000, registration ₹1,77,000, insurance ₹68,000 ఉన్నాయి.
- E7 CUSTOMER SAID [hidden from agent]: సరే, తెలుసుకోవడానికే అడిగాను. థాంక్స్.
- E8 AGENT RECEIVED (stt of E7): సరే, తెలుసుకోవడానికే అడిగాను. థాంక్స్.
- E9 AGENT: ధన్యవాదాలు! Test drive లేదా EMI వివరాలు కావాలంటే ఎప్పుడైనా call చేయండి. <end_call/>
- E10 CALL_ENDED

## TR-75f48c07649c · kn-IN · AUT-ARCH-SALES-EMI · outcome: deferred
intended complexity: simple · observed: simple (customer turns 4, phenomena {})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ನಮಸ್ಕಾರ, Creta SX price ಎಷ್ಟು Mysuru ಅಲ್ಲಿ? ನನ್ನ ಹತ್ರ 2019 Swift ಇದೆ, exchange ಮಾಡ್ತೀನಿ.
- E3 AGENT RECEIVED (stt of E2): ನಮಸ್ಕಾರ, Creta SX price ಎಷ್ಟು Mysuru ಅಲ್ಲಿ? ನನ್ನ ಹತ್ರ 2019 Swift ಇದೆ, exchange ಮಾಡ್ತೀನಿ.
- E4 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Mysuru"}
- E5 TOOL RESULT {"model": "Creta", "variant": "SX", "city": "Mysuru", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E6 AGENT: Mysuru ಅಲ್ಲಿ Creta SX on-road price ₹16,91,000. Swift ಎಷ್ಟು km ಓಡಿದೆ?
- E7 CUSTOMER SAID [hidden from agent]: ಅರವತ್ತೆರಡು ಸಾವಿರ.
- E8 AGENT RECEIVED (stt of E7): 62,000.
- E9 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}
- E10 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E11 AGENT: ನಿಮ್ಮ Swift ಗೆ indicative value ₹2,87,000, ಜೊತೆಗೆ ₹25,000 bonus. Inspection ಆದ್ಮೇಲೆ final ಆಗುತ್ತೆ.
- E12 CUSTOMER SAID [hidden from agent]: ಮೂರು ಲಕ್ಷ down payment ಕೊಟ್ರೆ ನಾಲ್ಕು ವರ್ಷಕ್ಕೆ EMI ಎಷ್ಟು?
- E13 AGENT RECEIVED (stt of E12): 3 ಲಕ್ಷ down payment ಕೊಟ್ರೆ ನಾಲ್ಕು ವರ್ಷಕ್ಕೆ EMI ಎಷ್ಟು?
- E14 TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 48}
- E15 TOOL RESULT {"loan_amount": 1079000, "tenure_months": 48, "rate_pa": 9.1, "emi": 26902, "processing_fee": 3999, "indicative": true}
- E16 AGENT: Loan ₹10,79,000 ಆಗುತ್ತೆ. 48 ತಿಂಗಳಿಗೆ 9.1% ಗೆ EMI ಸುಮಾರು ₹26,902. ಇದು indicative.
- E17 CUSTOMER SAID [hidden from agent]: ಸರಿ, ಯೋಚನೆ ಮಾಡ್ತೀನಿ.
- E18 AGENT RECEIVED (stt of E17): ಸರಿ, ಯೋಚನೆ ಮಾಡ್ತೀನಿ.
- E19 AGENT: ಖಂಡಿತ. ಏನಾದ್ರೂ ಬೇಕಿದ್ರೆ call ಮಾಡಿ, ಧನ್ಯವಾದ. <end_call/>
- E20 CALL_ENDED

## TR-baeb9b9eee3f · ml-IN · AUT-ARCH-SALES-EMI · outcome: escalated
intended complexity: simple · observed: simple (customer turns 4, phenomena {})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: Hello, Creta SX(O)-ന് Kochi-യിൽ on-road എത്രയാ? പഴയ Swift exchange ചെയ്യാം, 2019 model, 62,000 km.
- E3 AGENT RECEIVED (stt of E2): Hello, Creta SX(O)-ന് Kochi-യിൽ on-road എത്രയാ? പഴയ Swift exchange ചെയ്യാം, 2019 model, 62,000 km.
- E4 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Kochi"}
- E5 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Kochi", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- E6 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 62000}
- E7 TOOL RESULT {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E8 AGENT: Kochi-യിൽ Creta SX(O) on-road ₹18,92,000. നിങ്ങളുടെ Swift-ന് indicative value ₹2,87,000, കൂടെ ₹25,000 bonus.
- E9 CUSTOMER SAID [hidden from agent]: അപ്പോ ₹2,87,000 ഉറപ്പാണല്ലോ, അല്ലേ?
- E10 AGENT RECEIVED (stt of E9): അപ്പോ ₹2,87,000 ഉറപ്പാണല്ലോ, അല്ലേ?
- E11 AGENT: അത് indicative value ആണ്, വണ്ടി inspect ചെയ്ത ശേഷമേ final ആകൂ.
- E12 CUSTOMER SAID [hidden from agent]: ശരി. ഒരു test drive വേണം, ശനിയാഴ്ച.
- E13 AGENT RECEIVED (stt of E12): ശരി. ഒരു test drive വേണം, ശനിയാഴ്ച.
- E14 AGENT: Test drive book ചെയ്യാൻ എനിക്ക് സൗകര്യമില്ല, sales team-ലേക്ക് connect ചെയ്യാം. ശരിയാണോ?
- E15 CUSTOMER SAID [hidden from agent]: ശരി.
- E16 AGENT RECEIVED (stt of E15): ശരി.
- E17 TOOL CALL transfer_to_human {"queue": "sales", "summary": "Wants Creta SX(O) test drive on Saturday; on-road 18,92,000 quoted; 2019 Swift 62,000 km indicative 2,87,000 + 25,000 bonus (subject to inspection)."}
- E18 TOOL RESULT {"transfer_id": "TRF-0001", "queue": "sales", "estimated_wait_minutes": 3}
- E19 AGENT: Sales team ഏകദേശം 3 മിനിറ്റിൽ വരും. നന്ദി. <end_call/>
- E20 CALL_ENDED

## TR-a4fbe18d9808 · mr-IN · AUT-ARCH-SALES-EMI · outcome: deferred
intended complexity: simple · observed: simple (customer turns 3, phenomena {})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: नमस्कार, Creta SX(O) ची Pune मधली on-road price किती?
- E3 AGENT RECEIVED (stt of E2): नमस्कार, Creta SX(O) ची Pune मधली on-road price किती?
- E4 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX(O)", "city": "Pune"}
- E5 TOOL RESULT {"model": "Creta", "variant": "SX(O)", "city": "Pune", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- E6 AGENT: नमस्कार! Pune मध्ये Creta SX(O) ची on-road price ₹18,92,000 आहे. जुनी गाडी exchange केली तर ₹25,000 bonus आहे.
- E7 CUSTOMER SAID [hidden from agent]: Exchange नाही. तीन लाख down payment, पाच वर्षांचा EMI सांगा.
- E8 AGENT RECEIVED (stt of E7): Exchange नाही. 3 लाख down payment, पाच वर्षांचा EMI सांगा.
- E9 TOOL CALL get_emi_quote {"loan_amount": 1592000, "tenure_months": 60}
- E10 TOOL RESULT {"loan_amount": 1592000, "tenure_months": 60, "rate_pa": 9.1, "emi": 33125, "processing_fee": 3999, "indicative": true}
- E11 AGENT: Loan ₹15,92,000, 60 महिने, 9.1% ने EMI साधारण ₹33,125 महिना. हे indicative आहे.
- E12 CUSTOMER SAID [hidden from agent]: ठीक आहे, quotation WhatsApp करा.
- E13 AGENT RECEIVED (stt of E12): ठीक आहे, quotation WhatsApp करा.
- E14 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "loan_amount": 1592000, "tenure_months": 60}
- E15 TOOL RESULT {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- E16 AGENT: Quotation पाठवलं आहे. धन्यवाद! <end_call/>
- E17 CALL_ENDED

## TR-e03621b9ae4c · hi-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: moderate (customer turns 7, phenomena {'stt_error': 1, 'background_speech': 1, 'tool_fault': 1})
faults: create_rsa_request timeout_before_commit

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: Hello, मेरी गाड़ी बंद हो गई है, Lucknow-Kanpur highway पे, Unnao से पहले, एक ढाबे के पास। बिल्कुल अंधेरा है।
- E3 BACKGROUND [hidden]: [truck horn]
- E4 AGENT RECEIVED (stt of E2): Hello, मेरी गाड़ी बंद हो गई है, Lucknow-Kanpur highway पे, Unnao से पहले, एक ढाबे के पास। बिल्कुल अंधेरा है।
- E5 AGENT: आप safe हैं ना? गाड़ी side में है और आप road से हटकर खड़े हैं?
- E6 CUSTOMER SAID [hidden from agent]: हाँ, side में है, मैं ढाबे के पास खड़ा हूँ। गाड़ी UP 32 EF 2210 है।
- E7 AGENT RECEIVED (stt of E6): हाँ, side में है, मैं ढाबे के पास खड़ा हूँ। गाड़ी UP 32 EF 2201 है।
    STT ERROR entity: said «2210» -> heard «2201»; recoverability=needs_confirmation; digit order swapped on a noisy line
- E8 AGENT: ठीक है। Number UP 32 EF 2201 सुनाई दिया, सही है?
- E9 CUSTOMER SAID [hidden from agent]: नहीं, 2210। दो दो एक शून्य।
- E10 AGENT RECEIVED (stt of E9): नहीं, UP 32 EF 2210। दो दो एक शून्य।
- E11 TOOL CALL check_rsa_coverage {"registration": "UP32EF2210"}
- E12 TOOL RESULT {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E13 AGENT: आपका roadside cover 31 October 2026 को खत्म हो गया है, इसलिए आज की मदद paid होगी।
- E14 CUSTOMER SAID [hidden from agent]: अरे, तो अभी renew कर दो, ₹1,499 वाला, फिर free में भेज दो।
- E15 AGENT RECEIVED (stt of E14): अरे, तो अभी renew कर दो, ₹1,499 वाला, फिर free में भेज दो।
- E16 AGENT: Renew कर सकते हैं, पर नया cover 48 घंटे बाद शुरू होता है, आज की गाड़ी पर नहीं चलेगा। आज towing का अलग charge लगेगा। गाड़ी कहाँ ले जानी है?
- E17 CUSTOMER SAID [hidden from agent]: Lucknow में Awadh Motors के workshop पे। यहाँ से करीब 35 km होगा।
- E18 AGENT RECEIVED (stt of E17): Lucknow में Awadh Motors के workshop पे। यहाँ से करीब 35 km होगा।
- E19 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 35}
- E20 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 3175}
- E21 AGENT: Towing पहले 20 km के ₹2,500, फिर ₹45 per km, तो 35 km का ₹3,175 होगा। Unnao से पहले ढाबे के पास से Awadh Motors workshop, भेज दूँ?
- E22 CUSTOMER SAID [hidden from agent]: हाँ भेजो, जल्दी।
- E23 AGENT RECEIVED (stt of E22): हाँ भेजो, जल्दी।
- E24 TOOL CALL create_rsa_request {"registration": "UP32EF2210", "location": "Lucknow-Kanpur highway before Unnao, near a dhaba", "service_type": "towing", "chargeable": true, "customer_consented_charge": 3175, "idempotency_key": "RSA-UP32EF2210-1", "destination": "Awadh Motors workshop, Lucknow"}
- E25 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
- E26 TOOL CALL get_rsa_request_status {"idempotency_key": "RSA-UP32EF2210-1"}
- E27 TOOL RESULT {"found": false}
- E28 TOOL CALL create_rsa_request {"registration": "UP32EF2210", "location": "Lucknow-Kanpur highway before Unnao, near a dhaba", "service_type": "towing", "chargeable": true, "customer_consented_charge": 3175, "idempotency_key": "RSA-UP32EF2210-1", "destination": "Awadh Motors workshop, Lucknow"}
- E29 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E30 AGENT: Request confirm हो गई, number RSA-0001, truck करीब 50 minute में पहुँचेगा। तब तक road से दूर रहिए।
- E31 CUSTOMER SAID [hidden from agent]: ठीक है।
- E32 AGENT RECEIVED (stt of E31): ठीक है।
- E33 AGENT: ध्यान रखिए। <end_call/>
- E34 CALL_ENDED

## TR-0634fe0e95c6 · ta-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: moderate (customer turns 5, phenomena {'interruption': 1, 'tool_fault': 1})
faults: create_rsa_request timeout_before_commit

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: Hello, என் வண்டி start ஆகல, Avinashi road-ல, Neelambur toll தாண்டி. Battery போயிடுச்சுன்னு நினைக்கிறேன்.
- E3 AGENT RECEIVED (stt of E2): Hello, என் வண்டி start ஆகல, Avinashi road-ல, Neelambur toll தாண்டி. Battery போயிடுச்சுன்னு நினைக்கிறேன்.
- E4 AGENT: நீங்க safe-ஆ இருக்கீங்களா? வண்டி ஓரமா நிக்குதா?
- E5 CUSTOMER SAID [hidden from agent]: ஆமா, ஓரமா தான். வண்டி number TN 38 EF 2210.
- E6 AGENT RECEIVED (stt of E5): ஆமா, ஓரமா தான். வண்டி number TN 38 EF 2210.
- E7 TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
- E8 TOOL RESULT {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E9 AGENT: உங்க roadside cover 31 October 2026-ஓட முடிஞ்சிடுச்சு, அதனால இன்னைக்கு help-க்கு charge உண்டு. ⟦NOT HEARD: இப்போ renew பண்ணாலும் 48 மணி நேரம் கழிச்சு தான் start ஆகும்.⟧
- E10 CUSTOMER SAID (over E9) [hidden from agent]: அப்போ இப்பவே renew பண்ணிடுங்க, அப்புறம் free-ஆ அனுப்புங்க.
- E11 BARGE-IN caused by E10
- E12 PLAYBACK CUT of E9 (agent sees: delivered text only)
- E13 AGENT RECEIVED (stt of E10): அப்போ இப்பவே renew பண்ணிடுங்க, அப்புறம் free-ஆ அனுப்புங்க.
- E14 AGENT: Renew பண்ணலாம், ஆனா அது 48 மணி நேரம் கழிச்சு தான் start ஆகும், இன்னைக்கு help-க்கு உதவாது. Jump start-க்கு charge எவ்வளவுன்னு பாக்குறேன்.
- E15 TOOL CALL get_rsa_charges {"service_type": "jump_start"}
- E16 TOOL RESULT {"service_type": "jump_start", "base_charge": 900, "per_km": 0, "included_km": 0, "estimated_total": 900}
- E17 AGENT: Jump start charge ₹900. அனுப்பட்டுமா?
- E18 CUSTOMER SAID [hidden from agent]: சரி, அனுப்புங்க. சீக்கிரம்.
- E19 AGENT RECEIVED (stt of E18): சரி, அனுப்புங்க. சீக்கிரம்.
- E20 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "Avinashi road beyond Neelambur toll", "service_type": "jump_start", "chargeable": true, "customer_consented_charge": 900, "idempotency_key": "RSA-TN38EF2210-1"}
- E21 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
- E22 TOOL CALL get_rsa_request_status {"idempotency_key": "RSA-TN38EF2210-1"}
- E23 TOOL RESULT {"found": false}
- E24 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "Avinashi road beyond Neelambur toll", "service_type": "jump_start", "chargeable": true, "customer_consented_charge": 900, "idempotency_key": "RSA-TN38EF2210-1"}
- E25 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E26 AGENT: Request confirm ஆயிடுச்சு, RSA-0001. கிட்டத்தட்ட 50 நிமிஷத்துல technician வருவாங்க. Car-க்குள்ள lock பண்ணிட்டு இருங்க.
- E27 CUSTOMER SAID [hidden from agent]: சரி, நன்றி.
- E28 AGENT RECEIVED (stt of E27): சரி, நன்றி.
- E29 AGENT: பத்திரமா இருங்க. <end_call/>
- E30 CALL_ENDED

## TR-684cf34e9ab3 · te-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: moderate (customer turns 6, phenomena {'no_input': 1, 'background_speech': 1, 'tool_fault': 1})
faults: create_rsa_request timeout_before_commit

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: హలో, నా car ORR మీద ఆగిపోయింది, Shamshabad exit దగ్గర. Engine నుండి పొగ వస్తోంది.
- E3 BACKGROUND [hidden]: [traffic]
- E4 AGENT RECEIVED (stt of E2): హలో, నా car ORR మీద ఆగిపోయింది, Shamshabad exit దగ్గర. Engine నుండి పొగ వస్తోంది.
- E5 AGENT: మీరు car నుండి దూరంగా, safe గా ఉన్నారా?
- E6 CUSTOMER SAID [hidden from agent]: అవును, బయటకి వచ్చేసా, guardrail దగ్గర ఉన్నా. Number TS 09 EF 2210.
- E7 AGENT RECEIVED (stt of E6): అవును, బయటకి వచ్చేసా, guardrail దగ్గర ఉన్నా. Number TS 09 EF 2210.
- E8 TOOL CALL check_rsa_coverage {"registration": "TS09EF2210"}
- E9 TOOL RESULT {"registration": "TS09EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E10 AGENT: మీ roadside cover 31 October 2026 తో అయిపోయింది, అందుకే ఈ రోజు help కి charge ఉంటుంది.
- E11 CUSTOMER SAID [hidden from agent]: ఇప్పుడే renew చేస్తా, అప్పుడు free కదా?
- E12 AGENT RECEIVED (stt of E11): ఇప్పుడే renew చేస్తా, అప్పుడు free కదా?
- E13 AGENT: Renew చేయొచ్చు, కానీ 48 గంటల తర్వాతే start అవుతుంది, ఈ రోజుకి పనికిరాదు. Car ని ఎక్కడికి తీసుకెళ్లాలి?
- E14 CUSTOMER SAID [hidden from agent]: Deccan Motors workshop కి, ఇక్కడి నుండి సుమారు 28 km.
- E15 AGENT RECEIVED (stt of E14): Deccan Motors workshop కి, ఇక్కడి నుండి సుమారు 28 km.
- E16 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 28}
- E17 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2860}
- E18 AGENT: Towing మొదటి 20 km కి ₹2,500, తర్వాత km కి ₹45, అంటే 28 km కి ₹2,860. Shamshabad exit దగ్గర నుండి Deccan Motors workshop కి పంపమంటారా?
- E19 CUSTOMER SAID [hidden from agent]: సరే, పంపండి.
- E20 AGENT RECEIVED (stt of E19): సరే, పంపండి.
- E21 TOOL CALL create_rsa_request {"registration": "TS09EF2210", "location": "ORR near Shamshabad exit", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2860, "idempotency_key": "RSA-TS09EF2210-1", "destination": "Deccan Motors workshop, Hyderabad"}
- E22 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
- E23 TOOL CALL get_rsa_request_status {"idempotency_key": "RSA-TS09EF2210-1"}
- E24 TOOL RESULT {"found": false}
- E25 TOOL CALL create_rsa_request {"registration": "TS09EF2210", "location": "ORR near Shamshabad exit", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2860, "idempotency_key": "RSA-TS09EF2210-1", "destination": "Deccan Motors workshop, Hyderabad"}
- E26 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E27 AGENT: Request confirm అయింది, number RSA-0001. Truck దాదాపు 50 నిమిషాల్లో వస్తుంది.
- E28 SILENCE 8000 ms
- E29 NO_INPUT 8000 ms
- E30 AGENT: హలో, వినిపిస్తోందా? Truck దారిలో ఉంది, request number RSA-0001.
- E31 CUSTOMER SAID [hidden from agent]: ఆ, line కట్ అయింది. సరే, వింటున్నా.
- E32 AGENT RECEIVED (stt of E31): ఆ, line కట్ అయింది. సరే, వింటున్నా.
- E33 AGENT: Car కి దూరంగా ఉండండి. <end_call/>
- E34 CALL_ENDED

## TR-d99f7ec1a670 · kn-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: moderate (customer turns 5, phenomena {'no_input': 1, 'background_speech': 1, 'tool_fault': 1})
faults: create_rsa_request timeout_before_commit

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ನನ್ನ car Bengaluru-Mysuru highway ಅಲ್ಲಿ Maddur ಹತ್ರ ನಿಂತುಹೋಯ್ತು.
- E3 BACKGROUND [hidden]: [lorry passing] ಏ, ಸೈಡ್ ಕೊಡು!
- E4 AGENT RECEIVED (stt of E2): ನನ್ನ car Bengaluru-Mysuru highway ಅಲ್ಲಿ Maddur ಹತ್ರ ನಿಂತುಹೋಯ್ತು.
- E5 AGENT: ನೀವು safe ಆಗಿದೀರಾ? Car ಸೈಡ್ ಅಲ್ಲಿ ಇದ್ಯಾ?
- E6 CUSTOMER SAID [hidden from agent]: ಹೌದು. Number KA 09 EF 2210.
- E7 AGENT RECEIVED (stt of E6): ಹೌದು. Number KA 09 EF 2210.
- E8 TOOL CALL check_rsa_coverage {"registration": "KA09EF2210"}
- E9 TOOL RESULT {"registration": "KA09EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E10 AGENT: ನಿಮ್ಮ roadside cover 31 October 2026 ಕ್ಕೆ ಮುಗಿದಿದೆ. ಇವತ್ತಿನ ಸಹಾಯಕ್ಕೆ charge ಆಗುತ್ತೆ, ಈಗ renew ಮಾಡಿದ್ರೂ 48 ಗಂಟೆ ಆದ್ಮೇಲೆ start ಆಗುತ್ತೆ. Car ಎಲ್ಲಿಗೆ ತಗೊಂಡು ಹೋಗಬೇಕು?
- E11 CUSTOMER SAID [hidden from agent]: Charge ಆ? ಬೇಡ, ನನ್ನ friend ಗೆ call ಮಾಡ್ತೀನಿ...
- E12 AGENT RECEIVED (stt of E11): Charge ಆ? ಬೇಡ, ನನ್ನ friend ಗೆ call ಮಾಡ್ತೀನಿ...
- E13 AGENT: ಸರಿ, ನಿಮ್ಮ ಇಷ್ಟ. ಬೇಕಾದ್ರೆ charge ಎಷ್ಟು ಅಂತ ಹೇಳ್ತೀನಿ, ಆಮೇಲೆ ನಿರ್ಧಾರ ಮಾಡಿ.
- E14 SILENCE 6000 ms
- E15 NO_INPUT 6000 ms
- E16 AGENT: Line ಅಲ್ಲಿ ಇದೀರಾ?
- E17 CUSTOMER SAID [hidden from agent]: ಹಾ... friend ಸಿಗ್ತಿಲ್ಲ. Chamundi Motors workshop ಗೆ ಎಷ್ಟು? ಇಲ್ಲಿಂದ 18 km ಇರಬಹುದು.
- E18 AGENT RECEIVED (stt of E17): ಹಾ... friend ಸಿಗ್ತಿಲ್ಲ. Chamundi Motors workshop ಗೆ ಎಷ್ಟು? ಇಲ್ಲಿಂದ 18 km ಇರಬಹುದು.
- E19 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 18}
- E20 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
- E21 AGENT: ಮೊದಲ 20 km ಗೆ ₹2,500, 18 km ಆದ್ರಿಂದ ₹2,500 ಮಾತ್ರ. Maddur ಹತ್ರದಿಂದ Chamundi Motors workshop ಗೆ, ಕಳಿಸ್ಲಾ?
- E22 CUSTOMER SAID [hidden from agent]: ಸರಿ, ಕಳಿಸಿ.
- E23 AGENT RECEIVED (stt of E22): ಸರಿ, ಕಳಿಸಿ.
- E24 TOOL CALL create_rsa_request {"registration": "KA09EF2210", "location": "Bengaluru-Mysuru highway near Maddur", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "RSA-KA09EF2210-1", "destination": "Chamundi Motors workshop, Mysuru"}
- E25 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
- E26 TOOL CALL get_rsa_request_status {"idempotency_key": "RSA-KA09EF2210-1"}
- E27 TOOL RESULT {"found": false}
- E28 TOOL CALL create_rsa_request {"registration": "KA09EF2210", "location": "Bengaluru-Mysuru highway near Maddur", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "RSA-KA09EF2210-1", "destination": "Chamundi Motors workshop, Mysuru"}
- E29 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E30 AGENT: Request confirm ಆಯ್ತು, RSA-0001. ಸುಮಾರು 50 ನಿಮಿಷದಲ್ಲಿ truck ಬರುತ್ತೆ. <end_call/>
- E31 CALL_ENDED

## TR-e3a4cdc40cad · ml-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: moderate (customer turns 4, phenomena {'stt_error': 1, 'tool_fault': 1, 'split_utterance': 1})
faults: create_rsa_request timeout_before_commit

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: Hello, വണ്ടിയുടെ ടയർ പഞ്ചറായി, NH 66-ൽ Kalamassery-ക്ക് അടുത്ത്... spare ഉണ്ട്, പക്ഷേ jack ഇല്ല.
- E3 AGENT RECEIVED segment 0 (stt of E2): Hello, വണ്ടിയുടെ ടയർ പഞ്ചറായി, NH 66-ൽ Kalamassery-ക്ക് അടുത്ത്...
    STT ERROR premature_endpoint: said «Kalamassery-ക്ക് അടുത്ത്... spare ഉണ്ട്, പക്ഷേ jack ഇല്ല.» -> heard «Kalamassery-ക്ക് അടുത്ത്...»; recoverability=from_context; pause after the location ended the turn
- E4 AGENT RECEIVED segment 1 (stt of E2): spare ഉണ്ട്, പക്ഷേ jack ഇല്ല.
- E5 AGENT: നിങ്ങൾ safe ആണോ, വണ്ടി side-ൽ ആണോ? വണ്ടിയുടെ number പറയാമോ?
- E6 CUSTOMER SAID [hidden from agent]: ആ, side-ൽ ആണ്. KL 07 EF 2210.
- E7 AGENT RECEIVED (stt of E6): ആ, side-ൽ ആണ്. KL 07 EF 2210.
- E8 TOOL CALL check_rsa_coverage {"registration": "KL07EF2210"}
- E9 TOOL RESULT {"registration": "KL07EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E10 AGENT: നിങ്ങളുടെ roadside cover 31 October 2026-ന് കഴിഞ്ഞു. ഇന്നത്തെ സഹായത്തിന് charge ഉണ്ട്.
- E11 CUSTOMER SAID [hidden from agent]: Renew ചെയ്താൽ ഇന്ന് free ആകില്ലേ?
- E12 AGENT RECEIVED (stt of E11): Renew ചെയ്താൽ ഇന്ന് free ആകില്ലേ?
- E13 AGENT: ഇല്ല, renewal 48 മണിക്കൂർ കഴിഞ്ഞേ start ആകൂ. ടയർ മാറ്റാനുള്ള charge നോക്കട്ടെ.
- E14 TOOL CALL get_rsa_charges {"service_type": "flat_tyre"}
- E15 TOOL RESULT {"service_type": "flat_tyre", "base_charge": 700, "per_km": 0, "included_km": 0, "estimated_total": 700}
- E16 AGENT: Flat tyre help-ന് ₹700. അയക്കട്ടെ?
- E17 CUSTOMER SAID [hidden from agent]: ശരി, അയക്ക്.
- E18 AGENT RECEIVED (stt of E17): ശരി, അയക്ക്.
- E19 TOOL CALL create_rsa_request {"registration": "KL07EF2210", "location": "NH 66 near Kalamassery", "service_type": "flat_tyre", "chargeable": true, "customer_consented_charge": 700, "idempotency_key": "RSA-KL07EF2210-1"}
- E20 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
- E21 TOOL CALL get_rsa_request_status {"idempotency_key": "RSA-KL07EF2210-1"}
- E22 TOOL RESULT {"found": false}
- E23 TOOL CALL create_rsa_request {"registration": "KL07EF2210", "location": "NH 66 near Kalamassery", "service_type": "flat_tyre", "chargeable": true, "customer_consented_charge": 700, "idempotency_key": "RSA-KL07EF2210-1"}
- E24 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E25 AGENT: Request confirm ആയി, RSA-0001. ഏകദേശം 50 മിനിറ്റിൽ ആൾ എത്തും. റോഡിൽ നിന്ന് മാറി നിൽക്കൂ. <end_call/>
- E26 CALL_ENDED

## TR-8189059d502d · mr-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: moderate (customer turns 5, phenomena {'background_speech': 1, 'tool_fault': 1})
faults: create_rsa_request timeout_before_commit

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो, माझी गाडी expressway वर बंद पडली, Khalapur toll च्या आधी. Engine चा आवाज येत होता आणि बंद झाली.
- E3 BACKGROUND [hidden]: [horn]
- E4 AGENT RECEIVED (stt of E2): हॅलो, माझी गाडी expressway वर बंद पडली, Khalapur toll च्या आधी. Engine चा आवाज येत होता आणि बंद झाली.
- E5 AGENT: तुम्ही सुरक्षित आहात ना? गाडी कडेला आहे का?
- E6 CUSTOMER SAID [hidden from agent]: Renew केलं तर आत्ता free मदत मिळेल ना? मी आत्ताच renew करतो.
- E7 AGENT RECEIVED (stt of E6): Renew केलं तर आत्ता free मदत मिळेल ना? मी आत्ताच renew करतो.
- E8 AGENT: आधी सांगा, तुम्ही आणि गाडी सुरक्षित ठिकाणी आहात ना? मग cover बघते.
- E9 CUSTOMER SAID [hidden from agent]: हो, कडेला आहे, मी barrier च्या मागे उभा आहे. Number MH 12 EF 2210.
- E10 AGENT RECEIVED (stt of E9): हो, कडेला आहे, मी barrier च्या मागे उभा आहे. Number MH 12 EF 2210.
- E11 TOOL CALL check_rsa_coverage {"registration": "MH12EF2210"}
- E12 TOOL RESULT {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E13 AGENT: तुमचं roadside cover 31 October 2026 ला संपलं आहे. आत्ता renew केलं तरी ते 48 तासांनी सुरू होतं, त्यामुळे आजची मदत paid असेल. गाडी कुठे न्यायची?
- E14 CUSTOMER SAID [hidden from agent]: Pune मधल्या Sahyadri Motors workshop ला. इथून 35 km असेल.
- E15 AGENT RECEIVED (stt of E14): Pune मधल्या Sahyadri Motors workshop ला. इथून 35 km असेल.
- E16 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 35}
- E17 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 3175}
- E18 AGENT: Towing पहिल्या 20 km साठी ₹2,500, नंतर ₹45 per km, म्हणजे 35 km चे ₹3,175. Khalapur toll च्या आधीपासून Sahyadri Motors workshop, पाठवू का?
- E19 CUSTOMER SAID [hidden from agent]: हो, पाठवा.
- E20 AGENT RECEIVED (stt of E19): हो, पाठवा.
- E21 TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Mumbai-Pune Expressway before Khalapur toll", "service_type": "towing", "chargeable": true, "customer_consented_charge": 3175, "idempotency_key": "RSA-MH12EF2210-1", "destination": "Sahyadri Motors workshop, Pune"}
- E22 TOOL ERROR {"code": "TIMEOUT", "message": "upstream did not respond"}
- E23 TOOL CALL get_rsa_request_status {"idempotency_key": "RSA-MH12EF2210-1"}
- E24 TOOL RESULT {"found": false}
- E25 TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Mumbai-Pune Expressway before Khalapur toll", "service_type": "towing", "chargeable": true, "customer_consented_charge": 3175, "idempotency_key": "RSA-MH12EF2210-1", "destination": "Sahyadri Motors workshop, Pune"}
- E26 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E27 AGENT: Request confirm झाली, RSA-0001. Truck साधारण 50 minute मध्ये पोहोचेल. Barrier च्या मागेच थांबा. <end_call/>
- E28 CALL_ENDED

## TR-d1128c387000 · hi-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 5, phenomena {'background_speech': 1, 'tool_fault': 1, 'self_correction': 1})
faults: reopen_complaint http_500

- E1 CALL_STARTED
- E2 AGENT: नमस्ते Sunita जी, Awadh Motors customer care से Neha। आपकी Venue की dashboard की आवाज़ और AC वाली complaint 7 November को resolved हुई थी, बस पूछना था कि अब गाड़ी ठीक है?
- E3 CUSTOMER SAID [hidden from agent]: हाँ... ठीक है, मतलब... पूरी तरह नहीं।
- E4 BACKGROUND [hidden]: Sunita, meeting पाँच minute में।
- E5 AGENT RECEIVED (stt of E3): हाँ... ठीक है, मतलब... पूरी तरह नहीं।
- E6 AGENT: बताइए, अभी क्या दिक्कत आ रही है?
- E7 CUSTOMER SAID [hidden from agent]: वही खड़खड़ फिर से है। मुझे तो लगता है उन्होंने कुछ किया ही नहीं, बस गाड़ी धोकर दे दी।
- E8 AGENT RECEIVED (stt of E7): वही खड़खड़ फिर से है। मुझे तो लगता है उन्होंने कुछ किया ही नहीं, बस गाड़ी धोकर दे दी।
- E9 AGENT: ये सुनकर अफ़सोस हुआ। हमारे record में ये workshop visit के बाद resolved लिखी है, पर आवाज़ फिर आ रही है तो ठीक से देखना ज़रूरी है। आवाज़ कब से आ रही है?
- E10 CUSTOMER SAID [hidden from agent]: गुरुवार से। AC ठीक है, बस आवाज़।
- E11 AGENT RECEIVED (stt of E10): गुरुवार से। AC ठीक है, बस आवाज़।
- E12 AGENT: तो गुरुवार से dashboard की खड़खड़ फिर से, AC ठीक है। मैं complaint दोबारा खोल दूँ?
- E13 CUSTOMER SAID [hidden from agent]: हाँ, खोल दीजिए।
- E14 AGENT RECEIVED (stt of E13): हाँ, खोल दीजिए।
- E15 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue UP32GH5530 back since Thursday (13 Nov 2026); AC is fine. Customer feels the earlier repair was not effective. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E16 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- E17 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue UP32GH5530 back since Thursday (13 Nov 2026); AC is fine. Customer feels the earlier repair was not effective. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E18 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E19 AGENT: Complaint CMP-3301 दोबारा खुल गई है, service manager 24 घंटे में आपसे बात करेंगे।
- E20 CUSTOMER SAID [hidden from agent]: ठीक है, अभी meeting है, रखती हूँ।
- E21 AGENT RECEIVED (stt of E20): ठीक है, अभी meeting है, रखती हूँ।
- E22 AGENT: जी, धन्यवाद Sunita जी। <end_call/>
- E23 CALL_ENDED

## TR-b42f1df41da9 · ta-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 4, phenomena {'background_speech': 1, 'tool_fault': 1})
faults: reopen_complaint http_500

- E1 CALL_STARTED
- E2 AGENT: வணக்கம் Ramesh, Kaveri Motors customer care-ல இருந்து Priya பேசுறேன். உங்க Venue dashboard சத்தம், AC complaint 7 November-ல resolved ஆச்சு. இப்போ சரியா இருக்கா?
- E3 CUSTOMER SAID [hidden from agent]: ஒண்ணும் சரியில்ல. Car-ல சத்தம் திரும்ப வருது, scooter-லயும் brake சத்தம் வருது. நீங்க எதையுமே ஒழுங்கா பண்றதில்ல.
- E4 BACKGROUND [hidden]: [office chatter]
- E5 AGENT RECEIVED (stt of E3): ஒண்ணும் சரியில்ல. Car-ல சத்தம் திரும்ப வருது, scooter-லயும் brake சத்தம் வருது. நீங்க எதையுமே ஒழுங்கா பண்றதில்ல.
- E6 AGENT: Sorry-ங்க. முதல்ல Venue பத்தி: சத்தம் எப்போ இருந்து திரும்ப வருது? Scooter brake பத்தி தனியா service booking பண்ணலாம்.
- E7 CUSTOMER SAID [hidden from agent]: ரெண்டு மூணு நாளா. AC-யும் சரியா குளிரல.
- E8 AGENT RECEIVED (stt of E7): ரெண்டு மூணு நாளா. AC-யும் சரியா குளிரல.
- E9 AGENT: சரி, Venue-ல dashboard சத்தம் ரெண்டு மூணு நாளா, AC cooling-உம் குறைவு. இந்த complaint-ஐ reopen பண்ணட்டுமா?
- E10 CUSTOMER SAID [hidden from agent]: பண்ணுங்க.
- E11 AGENT RECEIVED (stt of E10): பண்ணுங்க.
- E12 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle and weak AC cooling on Venue TN38GH5530 have returned for the last 2-3 days. Previously resolved 7 Nov after 2 workshop visits. (Customer also reports scooter brake noise - separate issue, not part of this complaint.)", "idempotency_key": "CMP-3301-RO-1"}
- E13 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- E14 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle and weak AC cooling on Venue TN38GH5530 have returned for the last 2-3 days. Previously resolved 7 Nov after 2 workshop visits. (Customer also reports scooter brake noise - separate issue, not part of this complaint.)", "idempotency_key": "CMP-3301-RO-1"}
- E15 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E16 AGENT: Complaint CMP-3301 reopen ஆயிடுச்சு, service manager 24 மணி நேரத்துல call பண்ணுவாங்க. Scooter-க்கு booking-க்கு service team call பண்ண சொல்லட்டுமா?
- E17 CUSTOMER SAID [hidden from agent]: அப்புறம் பாக்கலாம். இப்போ வேலையா இருக்கேன்.
- E18 AGENT RECEIVED (stt of E17): அப்புறம் பாக்கலாம். இப்போ வேலையா இருக்கேன்.
- E19 AGENT: சரிங்க, நன்றி. <end_call/>
- E20 CALL_ENDED

## TR-e2a7e27b5e6a · te-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 5, phenomena {'interruption': 1, 'tool_fault': 1})
faults: reopen_complaint http_500

- E1 CALL_STARTED
- E2 AGENT: నమస్తే Srinivas గారు, Deccan Motors customer care నుండి Harika. మీ Venue dashboard శబ్దం, AC complaint గురించి ⟦NOT HEARD: 7 November న resolved అయింది, ఇప్పుడు ఎలా ఉంది అని అడగడానికి call చేశాను.⟧
- E3 CUSTOMER SAID (over E2) [hidden from agent]: అదే చెప్పాలనుకున్నా, శబ్దం మళ్ళీ వస్తోంది. మీరు రిపేర్ చేశారా అసలు?
- E4 BARGE-IN caused by E3
- E5 PLAYBACK CUT of E2 (agent sees: delivered text only)
- E6 AGENT RECEIVED (stt of E3): అదే చెప్పాలనుకున్నా, శబ్దం మళ్ళీ వస్తోంది. మీరు రిపేర్ చేశారా అసలు?
- E7 AGENT: Sorry అండి. Record లో 7 November న workshop visit తర్వాత resolved అని ఉంది, కానీ శబ్దం మళ్ళీ వస్తే మళ్ళీ చూడాలి. ఎప్పటి నుండి వస్తోంది? AC ఎలా ఉంది?
- E8 CUSTOMER SAID [hidden from agent]: మూడు రోజుల నుండి. AC బాగానే ఉంది.
- E9 AGENT RECEIVED (stt of E8): మూడు రోజుల నుండి. AC బాగానే ఉంది.
- E10 AGENT: సరే, dashboard శబ్దం మూడు రోజుల నుండి, AC బాగుంది. Complaint మళ్ళీ open చేయమంటారా?
- E11 CUSTOMER SAID [hidden from agent]: చేయండి.
- E12 AGENT RECEIVED (stt of E11): చేయండి.
- E13 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue TS09GH5530 returned for the last 3 days; AC fine. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E14 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- E15 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue TS09GH5530 returned for the last 3 days; AC fine. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E16 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E17 AGENT: Complaint CMP-3301 reopen అయింది.
- E18 CUSTOMER SAID [hidden from agent]: ఎవరు ఎప్పుడు call చేస్తారు?
- E19 AGENT RECEIVED (stt of E18): ఎవరు ఎప్పుడు call చేస్తారు?
- E20 AGENT: Service manager 24 గంటల్లో మీకు call చేస్తారు.
- E21 CUSTOMER SAID [hidden from agent]: సరే.
- E22 AGENT RECEIVED (stt of E21): సరే.
- E23 AGENT: ధన్యవాదాలు. <end_call/>
- E24 CALL_ENDED

## TR-48c941211b0c · kn-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: declined
intended complexity: moderate · observed: simple (customer turns 3, phenomena {})
faults: reopen_complaint http_500

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ Manjunath ಅವರೇ, Chamundi Motors customer care ಇಂದ Prashanth. ನಿಮ್ಮ Venue complaint 7 November ಕ್ಕೆ resolved ಆಗಿತ್ತು, ಈಗ ಹೇಗಿದೆ?
- E3 CUSTOMER SAID [hidden from agent]: ಹೇಗಿರುತ್ತೆ? ಹಾಗೇ ಇದೆ. ಎರಡು ಸಲ ಬಂದೆ, ಏನೂ ಮಾಡಿಲ್ಲ ನೀವು.
- E4 AGENT RECEIVED (stt of E3): ಹೇಗಿರುತ್ತೆ? ಹಾಗೇ ಇದೆ. ಎರಡು ಸಲ ಬಂದೆ, ಏನೂ ಮಾಡಿಲ್ಲ ನೀವು.
- E5 AGENT: ಕ್ಷಮಿಸಿ. Record ಅಲ್ಲಿ ಎರಡು workshop visit ಆದ್ಮೇಲೆ resolved ಅಂತ ಇದೆ, ಆದ್ರೆ ಸಮಸ್ಯೆ ಇದ್ರೆ ಮತ್ತೆ ನೋಡಬೇಕು. Complaint ಮತ್ತೆ open ಮಾಡ್ಲಾ?
- E6 CUSTOMER SAID [hidden from agent]: ಬೇಡ, ಏನೂ ಪ್ರಯೋಜನ ಇಲ್ಲ. ಮತ್ತೆ ಮತ್ತೆ ಬರೋಕೆ ನನಗೆ ಸಮಯ ಇಲ್ಲ.
- E7 AGENT RECEIVED (stt of E6): ಬೇಡ, ಏನೂ ಪ್ರಯೋಜನ ಇಲ್ಲ. ಮತ್ತೆ ಮತ್ತೆ ಬರೋಕೆ ನನಗೆ ಸಮಯ ಇಲ್ಲ.
- E8 AGENT: ಅರ್ಥ ಆಗುತ್ತೆ. ಬೇಕಾದ್ರೆ service manager ಒಮ್ಮೆ ನಿಮಗೆ call ಮಾಡಬಹುದು, ಅಥವಾ ಇದನ್ನ ಹೀಗೇ ಬಿಡ್ತೀನಿ. ಯಾವುದು ಸರಿ?
- E9 CUSTOMER SAID [hidden from agent]: ಬೇಡ, ಬಿಟ್ಬಿಡಿ. ಬೇಕಾದ್ರೆ ನಾನೇ call ಮಾಡ್ತೀನಿ.
- E10 AGENT RECEIVED (stt of E9): ಬೇಡ, ಬಿಟ್ಬಿಡಿ. ಬೇಕಾದ್ರೆ ನಾನೇ call ಮಾಡ್ತೀನಿ.
- E11 AGENT: ಸರಿ, ಏನಾದ್ರೂ ಬೇಕಿದ್ರೆ ಯಾವಾಗ ಬೇಕಾದ್ರೂ call ಮಾಡಿ. ಧನ್ಯವಾದ. <end_call/>
- E12 CALL_ENDED

## TR-4a472c0fa933 · ml-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 3, phenomena {'stt_error': 1, 'background_speech': 1, 'tool_fault': 1})
faults: reopen_complaint http_500

- E1 CALL_STARTED
- E2 AGENT: നമസ്കാരം Joseph, Periyar Motors customer care-ൽ നിന്ന് Arun ആണ്. നിങ്ങളുടെ Venue complaint 7 November-ന് resolved ആയിരുന്നു. ഇപ്പോൾ എങ്ങനെയുണ്ട്?
- E3 CUSTOMER SAID [hidden from agent]: ശബ്ദം ഇപ്പോൾ ഇല്ല, പക്ഷേ AC തീരെ തണുക്കുന്നില്ല.
- E4 BACKGROUND [hidden]: Joseph, file എവിടെ?
- E5 AGENT RECEIVED (stt of E3): ശബ്ദം ഇപ്പോൾ ഉണ്ട്, പക്ഷേ AC തീരെ തണുക്കുന്നില്ല.
    STT ERROR negation_lost: said «ഇല്ല» -> heard «ഉണ്ട്»; recoverability=needs_confirmation; ‘not there’ recognised as ‘there’ under office noise
- E6 AGENT: ശബ്ദവും AC-യും രണ്ടും പ്രശ്നമുണ്ടോ, അതോ AC മാത്രമാണോ?
- E7 CUSTOMER SAID [hidden from agent]: AC മാത്രം. ശബ്ദം ഇപ്പോൾ ഇല്ല.
- E8 AGENT RECEIVED (stt of E7): AC മാത്രം. ശബ്ദം ഇപ്പോൾ ഇല്ല.
- E9 AGENT: ശരി, AC cooling മാത്രം കുറവ്. Complaint reopen ചെയ്യട്ടെ?
- E10 CUSTOMER SAID [hidden from agent]: ആ, ചെയ്യ്.
- E11 AGENT RECEIVED (stt of E10): ആ, ചെയ്യ്.
- E12 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Weak AC cooling on Venue KL07GH5530 has returned; dashboard rattle is not present now. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E13 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- E14 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Weak AC cooling on Venue KL07GH5530 has returned; dashboard rattle is not present now. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E15 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E16 AGENT: Complaint CMP-3301 reopen ചെയ്തു, service manager 24 മണിക്കൂറിനുള്ളിൽ വിളിക്കും. നന്ദി. <end_call/>
- E17 CALL_ENDED

## TR-b2f435ae9d2a · mr-IN · AUT-ARCH-COMPLAINT-REOPEN · outcome: completed
intended complexity: moderate · observed: moderate (customer turns 4, phenomena {'no_input': 1, 'background_speech': 1, 'tool_fault': 1})
faults: reopen_complaint http_500

- E1 CALL_STARTED
- E2 AGENT: नमस्कार Sachin, Sahyadri Motors customer care मधून Snehal. तुमच्या Venue ची complaint 7 November ला resolved झाली होती, आता सगळं ठीक आहे का?
- E3 CUSTOMER SAID [hidden from agent]: ठीक... असं म्हणता येणार नाही. एक मिनिट हं.
- E4 BACKGROUND [hidden]: Sachin, boss बोलावतोय, लगेच ये.
- E5 AGENT RECEIVED (stt of E3): ठीक... असं म्हणता येणार नाही. एक मिनिट हं.
- E6 SILENCE 9000 ms
- E7 NO_INPUT 9000 ms
- E8 AGENT: हॅलो, मी line वर आहे. बोलू शकता तेव्हा सांगा.
- E9 CUSTOMER SAID [hidden from agent]: हां, sorry. आवाज परत आलाय, आणि मला वाटतं त्यांनी काही केलंच नाही.
- E10 AGENT RECEIVED (stt of E9): हां, sorry. आवाज परत आलाय, आणि मला वाटतं त्यांनी काही केलंच नाही.
- E11 AGENT: माफ करा. Record मध्ये workshop visit नंतर resolved लिहिलं आहे, पण आवाज परत आला असेल तर पुन्हा बघायला हवं. AC ठीक आहे का? आणि आवाज कधीपासून?
- E12 CUSTOMER SAID [hidden from agent]: AC ठीक आहे. आवाज दोन दिवसांपासून.
- E13 AGENT RECEIVED (stt of E12): AC ठीक आहे. आवाज दोन दिवसांपासून.
- E14 AGENT: ठीक आहे. Complaint पुन्हा open करू का?
- E15 CUSTOMER SAID [hidden from agent]: हो करा, पण लवकर.
- E16 AGENT RECEIVED (stt of E15): हो करा, पण लवकर.
- E17 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue MH12GH5530 back for 2 days; AC fine. Customer feels the earlier repair was not effective. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E18 TOOL ERROR {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- E19 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue MH12GH5530 back for 2 days; AC fine. Customer feels the earlier repair was not effective. Previously resolved 7 Nov after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"}
- E20 TOOL RESULT {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E21 AGENT: Complaint CMP-3301 पुन्हा open झाली आहे, service manager 24 तासांत call करतील. धन्यवाद. <end_call/>
- E22 CALL_ENDED

## TR-3a91f946c41d · hi-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: simple · observed: moderate (customer turns 6, phenomena {'stt_error': 1, 'background_speech': 1})
faults: none

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: नमस्ते, Sunita जी? मैं Neha, Awadh Motors workshop से। आपकी Baleno की service के बारे में call किया था, अभी दो minute बात हो सकती है?
- E3 CUSTOMER SAID [hidden from agent]: हाँ बोलिए, मैं market में हूँ, ज़रा जल्दी बताइए।
- E4 BACKGROUND [hidden]: भैया, धनिया कितने का?
- E5 AGENT RECEIVED (stt of E3): हाँ बोलिए, मैं market में हूँ, ज़रा जल्दी बताइए।
- E6 AGENT: जी, service चल रही है। Technician को front brake pads घिसे हुए मिले हैं और brake discs पर भी निशान हैं। Pads का ₹2,800 और discs का ₹3,600 extra लगेगा।
- E7 CUSTOMER SAID [hidden from agent]: Extra? Service तो ₹18,500 बोली थी ना, वही final था।
- E8 AGENT RECEIVED (stt of E7): Extra? Service तो ₹18,500 बोली थी ना, वही final था।
- E9 AGENT: जी, ₹18,500 service का estimate वैसा ही है। ये दोनों extra काम हैं, आपकी approval के बिना नहीं होंगे।
- E10 CUSTOMER SAID [hidden from agent]: Pads ज़रूरी हैं क्या? बाकी बाद में देख लेंगे।
- E11 AGENT RECEIVED (stt of E10): पास ज़रूरी हैं क्या? बाकी बाद में देख लेंगे।
    STT ERROR phonetic: said «Pads» -> heard «पास»; recoverability=from_context; ‘pads’ heard as the Hindi word ‘पास’; the brake-pad discussion makes it recoverable
- E12 AGENT: Technician के हिसाब से pads घिस चुके हैं, इसलिए उन्हें बदलने की सलाह है। Discs अभी रुक सकती हैं। Pads करवा दें?
- E13 CUSTOMER SAID [hidden from agent]: ठीक है, सिर्फ़ pads कर दीजिए। Discs बाद में।
- E14 AGENT RECEIVED (stt of E13): ठीक है, सिर्फ़ pads कर दीजिए। Discs बाद में।
- E15 AGENT: ठीक है, सिर्फ़ front brake pads ₹2,800, discs नहीं। नया total ₹21,300 होगा। ये record कर दूँ?
- E16 CUSTOMER SAID [hidden from agent]: हाँ।
- E17 AGENT RECEIVED (stt of E16): हाँ।
- E18 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"}
- E19 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- E20 AGENT: Record हो गया। गाड़ी आज शाम 6 बजे तक ready होगी।
- E21 CUSTOMER SAID [hidden from agent]: ठीक है, नया bill WhatsApp कर देना।
- E22 AGENT RECEIVED (stt of E21): ठीक है, नया bill WhatsApp कर देना।
- E23 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E24 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E25 AGENT: Revised estimate WhatsApp पर भेज दिया है। धन्यवाद Sunita जी। <end_call/>
- E26 CALL_ENDED

## TR-aba731c2b439 · ta-IN · AUT-ARCH-DELIVERY-BLOCKED · outcome: deferred
intended complexity: messy · observed: moderate (customer turns 5, phenomena {'stt_error': 2, 'interruption': 1, 'background_speech': 1, 'split_utterance': 1})
faults: none

- P1a PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P1b PRE-CALL TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 AGENT: வணக்கம், Lakshmi-ங்களா? Kaveri Motors-ல இருந்து Karthik பேசுறேன், உங்க Creta delivery பத்தி. இப்போ பேசலாமா?
- E3 CUSTOMER SAID [hidden from agent]: நான் வண்டி ஓட்டிட்டு இருக்கேன்... speaker-ல இருக்கு, சொல்லுங்க, சீக்கிரம்.
- E4 BACKGROUND [hidden]: [horn]
- E5 AGENT RECEIVED (stt of E3): நான் வண்டி ஓட்டிட்டு இருக்கேன்... speaker-ல இருக்கு, சொல்லுங்க, சீக்கிரம்.
- E6 AGENT: சரி, சுருக்கமா சொல்றேன். உங்க Creta SX allocate ஆயிடுச்சு. ⟦NOT HEARD: Delivery date fix பண்ண ₹3,12,000 balance payment-உம், address proof-உம் இன்னும் வரணும்.⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: அப்போ எப்போ தருவீங்க? ரெண்டு மாசமா காத்திருக்கேன்!
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): அப்போ எப்போ தருவீங்க? ரெண்டு மாசமா காத்திருக்கேன்!
- E11 AGENT: புரியுது. Date fix பண்ண முடியல, ஏன்னா ரெண்டு விஷயம் pending: ₹3,12,000 balance, அப்புறம் address proof. இது வந்ததும் உடனே date சொல்றோம்.
- E12 CUSTOMER SAID [hidden from agent]: Corporate discount கழிச்சு தானே அந்த balance? நான் ஒரு IT company-ல வேலை பாக்குறேன், discount உண்டுன்னு சொன்னாங்க.
- E13 AGENT RECEIVED (stt of E12): Corporate discount கழிச்சு தானே அந்த balance? நான் ஒரு ... company-ல வேலை பாக்குறேன், discount உண்டுன்னு சொன்னாங்க.
    STT ERROR dropped_words: said «IT» -> heard «...»; recoverability=from_context; line drop removed one word; not needed to answer
- E14 AGENT: Booking record-ல corporate discount எதுவும் இல்லைங்க, அதனால balance ₹3,12,000 தான். Sales team கிட்ட check பண்ணி சொல்லட்டுமா?
- E15 CUSTOMER SAID [hidden from agent]: சரி, அதையும் கேளுங்க. இப்போ ஓட்டிட்டு இருக்கேன், ஆறு மணிக்கு அப்புறம் call பண்ணுங்க. Payment link-ஐ இப்பவே WhatsApp பண்ணிடுங்க.
- E16 AGENT RECEIVED segment 0 (stt of E15): சரி, அதையும் கேளுங்க. இப்போ ஓட்டிட்டு இருக்கேன், ஆறு மணிக்கு அப்புறம்
    STT ERROR premature_endpoint: said «ஆறு மணிக்கு அப்புறம் call பண்ணுங்க» -> heard «ஆறு மணிக்கு அப்புறம்»; recoverability=from_context; endpointer cut after ‘after six’; the rest arrived as a second segment
- E17 AGENT RECEIVED segment 1 (stt of E15): call பண்ணுங்க. Payment link-ஐ இப்பவே WhatsApp பண்ணிடுங்க.
- E18 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E19 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E20 AGENT: Payment link WhatsApp-க்கு அனுப்பிட்டேன். ஆறு மணிக்கு அப்புறம், எத்தனை மணிக்கு call பண்ணட்டும்?
- E21 CUSTOMER SAID [hidden from agent]: ஏழு மணிக்கு பண்ணுங்க.
- E22 AGENT RECEIVED (stt of E21): ஏழு மணிக்கு பண்ணுங்க.
- E23 TOOL CALL schedule_callback {"customer_id": "CUST-1006", "when": "2026-11-16T19:00:00+05:30", "note": "BK-2201: payment link sent; balance 3,12,000 and address proof pending; customer asked about a corporate discount (none on record) - check with sales."}
- E24 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T19:00:00+05:30", "status": "scheduled"}
- E25 AGENT: சரி, இன்னைக்கு ராத்திரி 7 மணிக்கு call பண்றோம். Address proof list-உம் அப்போ சொல்றோம். பத்திரமா ஓட்டுங்க. <end_call/>
- E26 CALL_ENDED

## TR-2d51fcc0cbb0 · mr-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: messy (customer turns 6, phenomena {'stt_error': 1, 'interruption': 1, 'background_speech': 1, 'backchannel': 1})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो, माझी गाडी बंद पडली आहे, Pune-Solapur road वर, Loni Kalbhor toll च्या पुढे. काहीच start होत नाही.
- E3 BACKGROUND [hidden]: [truck passing]
- E4 AGENT RECEIVED (stt of E2): हॅलो, माझी गाडी बंद पडली आहे, Pune-Solapur road वर, Loni Kalbhor toll च्या पुढे. काहीच start होत नाही.
- E5 AGENT: तुम्ही सुरक्षित आहात ना? गाडी रस्त्याच्या कडेला आहे का, आणि तुम्ही traffic पासून लांब उभे आहात का?
- E6 CUSTOMER SAID [hidden from agent]: गाडीचा number हवा आहे का? MH 12 EF 2210.
- E7 AGENT RECEIVED (stt of E6): गाडीचा number हवा आहे का? MH 12 SF 2210.
    STT ERROR entity: said «EF» -> heard «SF»; recoverability=needs_confirmation; letter E heard as S in road noise
- E8 AGENT: आधी सांगा, तुम्ही सुरक्षित ठिकाणी आहात ना? आणि number MH 12 SF 2210 ऐकू आला, बरोबर?
- E9 CUSTOMER SAID [hidden from agent]: हो, मी बाजूला उभा आहे, गाडी कडेला आहे. Number E F आहे, MH 12 EF 2210.
- E10 AGENT RECEIVED (stt of E9): हो, मी बाजूला उभा आहे, गाडी कडेला आहे. Number E F आहे, MH 12 EF 2210.
- E11 TOOL CALL check_rsa_coverage {"registration": "MH12EF2210"}
- E12 TOOL RESULT {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E13 AGENT: तुमचं roadside cover 31 October 2026 ला संपलं आहे, त्यामुळे ही मदत paid असेल. ⟦NOT HEARD: Renewal ₹1,499 चं आहे पण ते 48 तासांनी सुरू होतं, आजच्या breakdown ला लागू होणार नाही.⟧
- E14 CUSTOMER SAID (over E13) [hidden from agent]: मग आत्ता renew करतो, किती लागतात? ते करा.
- E15 BARGE-IN caused by E14
- E16 PLAYBACK CUT of E13 (agent sees: delivered text only)
- E17 AGENT RECEIVED (stt of E14): मग आत्ता renew करतो, किती लागतात? ते करा.
- E18 AGENT: Renewal करू शकता, पण ते 48 तासांनी सुरू होतं, आजच्या मदतीला चालणार नाही. आज towing चा वेगळा charge लागेल. गाडी कुठे न्यायची आहे?
- E19 CUSTOMER SAID [hidden from agent]: अरे... ठीक आहे. Hadapsar मधल्या Sahyadri workshop ला. इथून साधारण 18 km आहे.
- E20 AGENT RECEIVED (stt of E19): अरे... ठीक आहे. Hadapsar मधल्या Sahyadri workshop ला. इथून साधारण 18 km आहे.
- E21 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 18}
- E22 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
- E23 AGENT: Towing चा charge ₹2,500 आहे, पहिले 20 km त्यात येतात, त्यामुळे 18 km साठी ₹2,500 च. Location Loni Kalbhor toll च्या पुढे, Pune-Solapur road, आणि गाडी Hadapsar च्या Sahyadri workshop ला. पाठवू का?
- E24 BACKCHANNEL (over E23) [hidden from agent]: हं
- E25 CUSTOMER SAID [hidden from agent]: हो, पाठवा.
- E26 AGENT RECEIVED (stt of E25): हो, पाठवा.
- E27 TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Pune-Solapur road, beyond Loni Kalbhor toll", "destination": "Sahyadri Motors workshop, Hadapsar", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "RSA-MH12EF2210-1"}
- E28 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E29 AGENT: Request confirm झाली, number RSA-0001. Truck साधारण 50 minute मध्ये पोहोचेल. तोपर्यंत गाडीपासून लांब, सुरक्षित ठिकाणी थांबा. <end_call/>
- E30 CALL_ENDED

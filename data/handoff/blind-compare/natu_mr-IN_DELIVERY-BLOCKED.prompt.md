# SYSTEM
Independent reviewer. Output only JSON.

# USER
You review synthetic customer-service phone calls for realism. Below are 3 calls about the SAME kind of
business situation in the same language, written by different methods. Judge each call on its own (they are not
expected to have the same events) and then rank them.

Score each call 1-5 on: linguistic_naturalness, behavioural_plausibility, interactional_authenticity,
business_correctness, causal_correctness.
Rules: a short, clean, ordinary call is fully realistic; never lower a score because a call is short, tidy,
cooperative or free of noise/interruptions/errors; never raise one for more events, emotion or complications. Lower
realism for drama added for its own sake, convenient coincidences, customers explaining their situation for no
reason, disturbances timed like tests, agents that over-summarise, apologise, narrate tools or close ritually, and
written-style sentences.

CUSTOMER SAID = what was really said; AGENT RECEIVED = speech-to-text; ⟦NOT HEARD⟧ = cut off before playback.

Output ONLY JSON: {"calls": {"<label>": {"scores": {...5 dims...}, "realism_1_to_5": n,
"manufactured_signals": ["<quote + why>"], "logic_problems": ["<event id + problem>"]}},
"ranking_most_to_least_realistic": ["<label>", ...], "comment": "..."}

=== CALL X ===

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT get_booking {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो
- E3 AGENT RECEIVED (stt of E2): हॅलो
- E4 AGENT: नमस्कार, मी Sahyadri Motors, पुणे मधून स्नेहल बोलतेय. तुम्ही वैशाली कुलकर्णी बोलताय ना?
- E5 CUSTOMER SAID [hidden from agent]: हो, बोला
- E6 AGENT RECEIVED (stt of E5): हो बोला
    normalisation: punctuation
- E7 AGENT: तुमच्या Creta SX च्या booking बद्दल फोन केला आहे. delivery ची तारीख ठरवण्याआधी दोन गोष्टी बाकी आहेत. एक म्हणजे 3,12,000 रुपये balance payment बाकी आहे, आणि दुसरं address proof अजून आलेलं नाही.
- E8 CUSTOMER SAID [hidden from agent]: अच्छा, मग तारीख कधी मिळेल
- E9 AGENT RECEIVED (stt of E8): अच्छा मग तारीख कधी मिळेल
    normalisation: punctuation
- E10 AGENT: balance payment आणि address proof verify झाल्यावरच तारीख ठरवता येते, तोपर्यंत मी तारीख सांगू शकत नाही. मी payment link आणि documents ची checklist WhatsApp वर पाठवू का?
- E11 CUSTOMER SAID [hidden from agent]: हो, दोन्ही WhatsApp वर पाठवा
- E12 AGENT RECEIVED (stt of E11): हो दोन्ही WhatsApp वर पाठवा
    normalisation: punctuation
- E13 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E14 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E15 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E16 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E17 AGENT: दोन्ही WhatsApp वर पाठवले आहेत. payment आणि address proof झाल्यावर आपण तारीख ठरवू.
- E18 CUSTOMER SAID [hidden from agent]: ठीक आहे, धन्यवाद
- E19 AGENT RECEIVED (stt of E18): ठीक आहे धन्यवाद
    normalisation: punctuation
- E20 AGENT: धन्यवाद, नमस्कार. <end_call/>
- E21 CALL_ENDED


=== CALL Y ===

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT get_booking {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो
- E3 AGENT RECEIVED (stt of E2): हॅलो
- E4 AGENT: नमस्कार, मी Sahyadri Motors मधून Snehal बोलतेय. Vaishali Kulkarni बोलताय का?
- E5 CUSTOMER SAID [hidden from agent]: हो, मीच बोलतेय. बोला
- E6 AGENT RECEIVED (stt of E5): हो मीच बोलतेय बोला
    normalisation: punctuation
- E7 AGENT: तुमच्या Creta SX च्या booking बद्दल फोन केला होता. delivery date आत्ता फिक्स करता येत नाहीये, कारण 3,12,000 रुपये balance payment बाकी आहे आणि address proof पण मिळालेला नाही.
- E8 CUSTOMER SAID [hidden from agent]: अच्छा. मग delivery कधी मिळेल?
- E9 AGENT RECEIVED (stt of E8): अच्छा मग delivery कधी मिळेल
    normalisation: punctuation
- E10 AGENT: payment झालं आणि KYC documents verify झाले की date ठरवता येईल. मी payment link आणि document checklist WhatsApp वर पाठवू का?
- E11 CUSTOMER SAID [hidden from agent]: हो, पाठवा
- E12 AGENT RECEIVED (stt of E11): हो पाठवा
    normalisation: punctuation
- E13 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E14 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E15 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E16 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E17 AGENT: payment link आणि document checklist WhatsApp वर पाठवले आहेत. payment आणि documents झाले की आम्ही delivery date कळवू.
- E18 CUSTOMER SAID [hidden from agent]: ठीक आहे, thanks
- E19 AGENT RECEIVED (stt of E18): ठीक आहे thanks
    normalisation: punctuation
- E20 AGENT: धन्यवाद, नमस्कार. <end_call/>
- E21 CALL_ENDED


=== CALL Z ===

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT get_booking {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो, हो बोला
- E3 AGENT RECEIVED segment 0 (stt of E2): हॅलो हो बोला
    normalisation: punctuation
- E4 AGENT: नमस्कार, मी Sahyadri Motors, Pune मधून Aditya बोलतोय. मी Mahesh Deshmukh यांच्याशी बोलतोय ना?
- E5 CUSTOMER SAID [hidden from agent]: हो मीच बोलतोय. अहो किती वेळा फोन करायचा, माझ्या Creta ची delivery कधी आहे ते आधी सांगा.
- E6 AGENT RECEIVED segment 0 (stt of E5): हो मीच बोलतोय अहो किती वेळा फोन करायचा माझ्या Creta ची delivery कधी आहे ते आधी सांगा
    normalisation: punctuation
- E7 AGENT: हो, तुमचं Creta SX चं booking BK-2201 दिसतंय. Delivery date आत्ता फिक्स करता येत नाही, कारण 3,12,000 रुपये balance payment बाकी आहे⟦NOT HEARD:  आणि address proof पण अजून आलेला नाही.⟧
- E8 CUSTOMER SAID (over E7) [hidden from agent]: बाकी? अहो माझ्या कंपनीचा corporate discount आहे ना, तो आधी वजा करा, तुम्ही full amount कसा सांगताय.
- E9 BARGE-IN caused by E8
- E10 PLAYBACK CUT of E7 (agent sees: delivered text only)
- E11 AGENT RECEIVED segment 0 (stt of E8): बाकी अहो माझ्या कंपनीचा आहे ना तो आधी वजा करा तुम्ही full amount कसा सांगताय
    RECOGNITION DIFF omission: «corporate» -> «»
    RECOGNITION DIFF omission: «discount» -> «»
    declared STT error dropped_words: «corporate discount» -> «»; recoverability=needs_clarification
- E12 AGENT: बरं, line थोडी तुटतेय, कंपनीचा नेमकं काय वजा करायचं ते नीट ऐकू आलं नाही. Discount म्हणताय का?
- E13 CUSTOMER SAID [hidden from agent]: हो हो corporate discount, माझ्या कंपनीचं तुमच्याशी tie-up आहे ना, त्यामुळेच तर मी तुमच्याकडे booking केलं.
- E14 AGENT RECEIVED segment 0 (stt of E13): हो हो corporate discount माझ्या कंपनीचं तुमच्याशी tie-up आहे ना त्यामुळेच तर मी तुमच्याकडे booking केलं
    normalisation: punctuation
- E15 AGENT: बरं. माझ्या records मध्ये discount चा काहीच उल्लेख नाही, म्हणून मी तो confirm करू शकत नाही. हवं तर sales team शी transfer करतो.
- E16 CUSTOMER SAID [hidden from agent]: नको नको, ते मी sales वाल्यांशी बघतो नंतर. तुम्ही मला या शनिवारी delivery द्या ना, payment मी उद्या करतो.
- E17 AGENT RECEIVED segment 0 (stt of E16): नको नको ते मी sales वाल्यांशी बघतो नंतर तुम्ही मला या शनिवारी delivery द्या ना payment मी उद्या करतो
    normalisation: punctuation
- E18 AGENT: शनिवारची date आत्ता मी promise करू शकत नाही. Balance payment मिळाल्यावर आणि KYC documents verify झाल्यावरच date फिक्स होते, आणि तुमचा address proof अजून बाकी आहे.
- E19 CUSTOMER SAID [hidden from agent]: अरे पण गाडी तर allocated आहे ना, मग अडचण काय आहे? address proof मी उद्या देतो.
- E20 AGENT RECEIVED segment 0 (stt of E19): अरे पण गाडी तर allocated आहे ना मग अडचण काय आहे address proof मी उद्या देतो
    normalisation: punctuation
- E21 AGENT: हो, गाडी allocated आहे, पण payment आणि documents पूर्ण झाल्याशिवाय date देता येत नाही. मी WhatsApp वर payment link आणि document checklist पाठवू का?
- E22 CUSTOMER SAID [hidden from agent]: ठीक आहे, पाठवा दोन्ही, WhatsApp वरच.
- E23 AGENT RECEIVED segment 0 (stt of E22): ठीक आहे पाठवा दोन्ही WhatsApp वरच
    normalisation: punctuation
- E24 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E25 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E26 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E27 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E28 AGENT: Payment link आणि document checklist दोन्ही WhatsApp वर पाठवलंय. Payment आणि documents verify झाले की date सांगता येईल.
- E29 CUSTOMER SAID [hidden from agent]: ठीक आहे, payment झालं की फोन करतो, तेव्हा date द्या. चला.
- E30 AGENT RECEIVED segment 0 (stt of E29): ठीक आहे payment झालं की फोन करतो तेव्हा date द्या चला
    normalisation: punctuation
- E31 AGENT: हो, नक्की. धन्यवाद. <end_call/>
- E32 CUSTOMER STATE [evaluator only] {}
- E33 CALL_ENDED


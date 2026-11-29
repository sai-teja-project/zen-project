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

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हेलो
- E3 AGENT RECEIVED segment 0 (stt of E2): हेलो
- E4 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
- E5 CUSTOMER SAID [hidden from agent]: हाँ जी, बोलिए
- E6 AGENT RECEIVED segment 0 (stt of E5): हाँ जी बोलिए
    normalisation: punctuation
- E7 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- E8 TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E9 AGENT: आपकी Baleno की service में दो चीज़ें और जुड़ रही हैं। front brake pad के 2800 रुपये और front disc के 3600 रुपये। दोनों करवाएँ तो कुल 24900 रुपये हो जाएगा, आप बताइए क्या करवाना है।
- E10 CUSTOMER SAID [hidden from agent]: पैड्स करवा दीजिए, disc अभी रहने दीजिए
- E11 AGENT RECEIVED segment 0 (stt of E10): पैड्स करवा दीजिए disc अभी रहने दीजिए
    normalisation: punctuation
- E12 AGENT: ठीक है। तो सिर्फ़ front brake pad, 2800 रुपये, और नया कुल 21300 रुपये। disc नहीं होगा। मैं ये approve कर दूँ?
- E13 CUSTOMER SAID [hidden from agent]: हाँ कर दीजिए
- E14 AGENT RECEIVED segment 0 (stt of E13): हाँ कर दीजिए
- E15 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2"}
- E16 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E17 AGENT: हो गया, brake pad approve हो गया है, कुल 21300 रुपये। गाड़ी की delivery अब आज शाम 7 बजे तक होगी। मैं revised estimate WhatsApp पर भेज दूँ?
- E18 CUSTOMER SAID [hidden from agent]: हाँ, WhatsApp पर भेज दीजिए
- E19 AGENT RECEIVED segment 0 (stt of E18): हाँ WhatsApp पर भेज दीजिए
    normalisation: punctuation
- E20 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E21 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E22 AGENT: भेज दिया है, WhatsApp पर देख लीजिए। धन्यवाद जी। <end_call/>
- E23 BACKCHANNEL [hidden from agent]: ठीक है, धन्यवाद
- E24 CALL_ENDED


=== CALL Y ===

- P1 PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P2 PRE-CALL TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हैलो
- E3 AGENT RECEIVED (stt of E2): हैलो
- E4 AGENT: नमस्ते अमित जी, मैं Awadh Motors से नेहा बोल रही हूँ। आपकी Baleno की service में दो extra काम निकले हैं, उसी के बारे में बात करनी थी।
- E5 CUSTOMER SAID [hidden from agent]: हाँ जी बताइए
- E6 AGENT RECEIVED (stt of E5): हाँ जी बताइए
- E7 AGENT: Front brake pad के 2800 रुपये और front brake disc के 3600 रुपये लगेंगे। दोनों कराएँ तो revised total 24900 रुपये होगा।
- E8 CUSTOMER SAID [hidden from agent]: अच्छा, disc रहने दीजिए, सिर्फ pad कर दो
- E9 AGENT RECEIVED (stt of E8): अच्छा disc रहने दीजिए सिर्फ pad कर दो
    normalisation: punctuation
- E10 AGENT: ठीक है, तो सिर्फ front brake pad 2800 रुपये, और नया total 21300 रुपये होगा। मैं इसका approval record कर दूँ?
- E11 CUSTOMER SAID [hidden from agent]: हाँ कर दो
- E12 AGENT RECEIVED (stt of E11): हाँ कर दो
- E13 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2"}
- E14 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E15 AGENT: Approval record हो गया है। Disc नहीं बदला जाएगा, और गाड़ी आज शाम 7 बजे तक तैयार हो जाएगी। Revised estimate WhatsApp पर भेज दूँ?
- E16 CUSTOMER SAID [hidden from agent]: हाँ भेज दीजिए
- E17 AGENT RECEIVED (stt of E16): हाँ भेज दीजिए
- E18 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E19 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E20 AGENT: WhatsApp पर भेज दिया है। धन्यवाद अमित जी। <end_call/>
- E21 CALL_ENDED


=== CALL Z ===

- P1 PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P2 PRE-CALL TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हैलो
- E3 AGENT RECEIVED segment 0 (stt of E2): हैलो
- E4 AGENT: नमस्ते, मैं Awadh Motors Lucknow से पूजा बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
- E5 CUSTOMER SAID [hidden from agent]: हाँ जी बोलिए, मैं Amit ही बोल रहा हूँ
- E6 AGENT RECEIVED segment 0 (stt of E5): हाँ जी बोलिए मैं Amit ही बोल रहा हूँ
    normalisation: punctuation
- E7 AGENT: Amit जी, आपकी Baleno की service में दो चीज़ें और निकली हैं। Front brake pads के 2800 रुपये,⟦NOT HEARD: front brake discs के 3600 रुपये। पहले का estimate 18500 रुपये था, तो अब total 24900 रुपये होगा।⟧
- E8 CUSTOMER SAID (over E7) [hidden from agent]: अरे ये brake pad तो warranty में आना चाहिए ना
- E9 BARGE-IN caused by E8
- E10 PLAYBACK CUT of E7 (agent sees: delivered text only)
- E11 AGENT RECEIVED segment 0 (stt of E8): अरे ये brake pad तो warranty में आना चाहिए ना
- E12 AGENT: Warranty में आएगा या नहीं, ये मेरे record में नहीं दिख रहा, इसलिए मैं पक्का नहीं बोल सकती। Front brake discs के भी 3600 रुपये अलग से हैं, दोनों लें तो total 24900 रुपये होगा।
- E13 CUSTOMER SAID [hidden from agent]: दोनों के 24900? ये तो बहुत ज़्यादा है। और गाड़ी की warranty तो है ही, फिर पैसे क्यों लग रहे हैं
- E14 AGENT RECEIVED segment 0 (stt of E13): दोनों के 24900 ये तो बहुत ज़्यादा है और गाड़ी की warranty तो है ही फिर पैसे क्यों लग रहे हैं
    normalisation: punctuation
- E15 CUSTOMER STATE [evaluator only] {}
- E16 AGENT: मैं समझती हूँ। Warranty की detail मेरे सामने नहीं है, उस पर मैं कुछ नहीं बोल सकती। Pads और discs में से जो आप approve करना चाहें वो बता दीजिए, बाकी note हो जाएगा।
- E17 CUSTOMER SAID [hidden from agent]: मतलब disc के लिए तो पापा से पूछना पड़ेगा, गाड़ी उन्हीं के नाम है। अभी सिर्फ pads कर दो
- E18 AGENT RECEIVED segment 0 (stt of E17): मतलब disc के लिए तो पापा से पूछना पड़ेगा गाड़ी उन्हीं के नाम है अभी सिर्फ pads कर दो
    normalisation: punctuation
- E19 AGENT: ठीक है। तो सिर्फ front brake pads के 2800 रुपये approve होंगे, front brake discs अभी नहीं, और revised total 21300 रुपये होगा। मैं ये record कर दूँ?
- E20 CUSTOMER SAID [hidden from agent]: हाँ कर दीजिए
- E21 AGENT RECEIVED segment 0 (stt of E20): हाँ कर दीजिए
- E22 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
- E23 TOOL ERROR approve_estimate_items {"code": "TIMEOUT", "message": "Request timed out"}
- E24 AGENT: सिस्टम से जवाब नहीं आया। एक second, मैं पहले check कर लेती हूँ कि approval चढ़ा या नहीं।
- E25 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- E26 TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E27 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
- E28 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E29 AGENT: Approval record हो गया। Front brake pads के 2800 रुपये approve हैं, discs अभी नहीं, और revised total 21300 रुपये है। Delivery अब आज शाम 19:00 बजे होगी, पहले वाला 18:00 का time अब नहीं चलेगा।
- E30 CUSTOMER SAID [hidden from agent]: अच्छा सात बजे तक? ठीक है। ये estimate WhatsApp पर भेज दो, पापा को भी दिखाना है
- E31 AGENT RECEIVED segment 0 (stt of E30): अच्छा 7 बजे तक ठीक है ये estimate WhatsApp पर भेज दो पापा को भी दिखाना है
    normalisation: punctuation
- E32 AGENT: जी, अभी WhatsApp पर भेज रही हूँ।
- E33 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E34 TOOL PENDING send_document 4000 ms
- E35 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E36 AGENT: Estimate WhatsApp पर भेज दिया है। Discs के लिए पापा से पूछ कर बता दीजिएगा, तब मैं उसे भी record कर दूँगी।
- E37 CUSTOMER SAID [hidden from agent]: ठीक है, पूछ कर बताता हूँ। धन्यवाद
- E38 AGENT RECEIVED segment 0 (stt of E37): ठीक है पूछ कर बताता हूँ धन्यवाद
    normalisation: punctuation
- E39 AGENT: जी, धन्यवाद Amit जी। नमस्ते। <end_call/>
- E40 CALL_ENDED


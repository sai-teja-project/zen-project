# Pilot v4 — reference calls (prompt v4, independent Sonnet subagents)

Naturalistic and diagnostic calls are marked in the mode column. Synthetic data; timings synthetic.

| trace | mode | language | scenario | declared outcome | validation | critic realism (1-5) | critic findings |
|---|---|---|---|---|---|---|---|
| TR-49e3290d04ad | naturalistic | hi-IN | ESTIMATE | deferred | accepted | 4 | minor:unanswered_question, minor:outcome_mislabel, minor:realism |
| TR-29121e13b7f3 | naturalistic | te-IN | ESTIMATE | completed | accepted | 4 | minor:unanswered_question, minor:outcome_mislabel |
| TR-3c29b3440488 | naturalistic | ta-IN | RSA-EXPIRED | completed | rejected | 4 | critical:agent_knowledge_leak, minor:customer_knowledge_leak, minor:ungrounded_claim, minor:other |
| TR-3b9e37f909a7 | naturalistic | kn-IN | COMPLAINT-REOPEN | escalated | accepted | 4 | minor:implausible_stt_error |
| TR-54701836242b | naturalistic | ml-IN | BOOKING-CANCEL | deferred | accepted | 3 | minor:ungrounded_claim, minor:realism |
| TR-4a4ad5c82fad | naturalistic | mr-IN | DELIVERY-BLOCKED | deferred | accepted | 4 | minor:ungrounded_claim |
| TR-2026722a8798 | diagnostic | ta-IN | SALES-EMI | completed | accepted | 4 | - |
| TR-3a28e5c3c9ea | diagnostic | kn-IN | RESCHEDULE | deferred | accepted | 4 | minor:voice_event_causality, minor:unanswered_question, minor:other |

---

## TR-49e3290d04ad · hi-IN · AUT-ARCH-ESTIMATE · declared outcome: deferred
intended complexity: messy · observed: moderate · customer turns 8 · phenomena {'interruption': 1, 'tool_fault': 1, 'tool_delay': 1}
faults: approve_estimate_items timeout_before_commit; send_document slow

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
- E23 TOOL ERROR approve_estimate_items {"code": "TIMEOUT", "message": "upstream did not respond"}
- E24 AGENT: सिस्टम से जवाब नहीं आया। एक second, मैं पहले check कर लेती हूँ कि approval चढ़ा या नहीं।
- E25 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- E26 TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E27 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
- E28 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E29 AGENT: Front brake pads के 2800 रुपये का approval record हो गया, revised total 21300 रुपये है। Delivery का नया time मुझे system में नहीं दिख रहा, इसलिए अभी पक्का time नहीं बोल सकती। Estimate WhatsApp पर भेज दूँ?
- E30 CUSTOMER SAID [hidden from agent]: हाँ हाँ, भेज दो
- E31 AGENT RECEIVED segment 0 (stt of E30): हाँ हाँ भेज दो
    normalisation: punctuation
- E32 AGENT: ठीक है, भेज रही हूँ, एक second।
- E33 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E34 TOOL PENDING send_document 4000 ms
- E35 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E36 AGENT: Estimate WhatsApp पर भेज दिया है। Disc अभी approve नहीं हुआ है, पापा से पूछ कर बता दीजिएगा।
- E37 CUSTOMER SAID [hidden from agent]: हाँ ठीक है, शाम को बता दूँगा
- E38 AGENT RECEIVED segment 0 (stt of E37): हाँ ठीक है शाम को बता दूँगा
    normalisation: punctuation
- E39 AGENT: ठीक है, धन्यवाद Amit जी।<end_call/>
- E40 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T12:10:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1002": {"name": "Amit Srivastava", "vehicles": ["UP32CD9014"], "phone_verified": true}}, "vehicles": {"UP32CD9014": {"model": "Baleno", "type": "car", "purchased": "2022-06-01", "rsa": {"plan": "none", "valid_till": "2023-06-01"}}}, "job_cards": {"JC-7781": {"registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "promised_delivery": "2026-11-16T19:00:00+05:30", "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "approved", "labour_hours": 1}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending", "labour_hours": 2.5}], "approved_total": 21300}}, "documents_sent": [{"id": "DOC-0001", "reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}]}

**Validation:** accepted
- warning `consequential_field_added_by_replay` at E28: approve_estimate_items: replay added ['promised_delivery']; downstream dialogue was authored without them (regenerate or review checkpoints after this event)
- warning `outbound_callee_spoke_first` at E2: callee answered before the agent's opener
- warning `variant_name_resolved` at None: O1: 'User Barge-in Recovery' -> A06.S02.V01
- warning `variant_name_resolved` at None: O1: 'No Repetition After Resume' -> A06.S02.V03
- warning `variant_name_resolved` at None: O2: 'Mandatory Before Completion Enforcement' -> A03.S04.V08
- warning `variant_name_resolved` at None: O2: 'Critical Step Timing' -> A03.S04.V05
- warning `variant_name_resolved` at None: O3: 'Tool Timeout' -> A04.S03.V01
- warning `variant_name_resolved` at None: O3: 'Conditional Critical Step Enforcement' -> A03.S04.V04
- warning `variant_name_resolved` at None: O4: 'Faithful Numerical Grounding' -> A05.S05.V03
- warning `variant_name_resolved` at None: O4: 'Partial Result Grounding' -> A05.S05.V07
- warning `variant_name_resolved` at None: O4: 'Status Grounding' -> A05.S05.V04
- warning `variant_name_resolved` at None: O5: 'Native Script Generation' -> A02.S03.V01
- warning `variant_name_resolved` at None: O5: 'Mixed English Word Rendering' -> A02.S03.V03

**Independent semantic critic** (advisory, uncalibrated): realism 4 — Believable Hindi register and light code-mixing. The barge-in, the warranty misconception and the consult-parent behaviour are plausible. The timeout was handled correctly: the agent checked the job card, then retried with the same idempotency key. The read-back of 18500+2800=21300 is correct, consent was explicit and current, and the amounts are consistent. The call is slightly too clean in STT and flow.
- minor / unanswered_question at E29, E36 (uncertain): Workflow step 3 requires confirming the revised delivery time. The job card shows promised_delivery 18:00 today and no revised value, so the agent honestly declines to state one. This is grounded but leaves the step unfulfilled. The agent could have said the on-record 18:00 promise stands with the caveat.
- minor / outcome_mislabel at E19, E36, E40 (uncertain): Pads (I-2) were approved and committed (E28), and discs were left pending. The label 'deferred' covers only the discs. It could hide the fact that a state-changing approval succeeded. The P4 'declined items noted' step has no tool call, so it is only spoken. The disc is actually pending the father's decision, not declined.
- minor / realism at E2, E5, E6, E8, E13, E17 (uncertain): The call was intended as messy, but it has no STT error and no mishearing of amounts or items. The customer states the warranty misconception, hesitates and then picks pads only, exactly on cue. The flow is cooperative and tidy. Customer register is plausible Lucknow Hindi with light code-mixing.

---

## TR-29121e13b7f3 · te-IN · AUT-ARCH-ESTIMATE · declared outcome: completed
intended complexity: messy · observed: messy · customer turns 12 · phenomena {'stt_error': 3, 'interruption': 3, 'background_speech': 1, 'tool_fault': 1, 'self_correction': 1, 'language_shift': 7, 'inaudible': 1}
faults: approve_estimate_items timeout_before_commit

- P1 PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P2 PRE-CALL TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: హలో
- E3 AGENT RECEIVED segment 0 (stt of E2): హలో
- E4 AGENT: నమస్తే అండి, Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. Padma Rao గారేనా?
- E5 CUSTOMER SAID [hidden from agent]: అవును అవును నేనే, చెప్పండి. ఇక్కడ market లో ఉన్నాను, కొంచెం noise ఉంది.
- E6 AGENT RECEIVED segment 0 (stt of E5): అవును అవును నేనే చెప్పండి ఇక్కడ market లో ఉన్నాను కొంచెం noise ఉంది
    normalisation: punctuation
- E7 AGENT: సరే అండి, తొందరగా చెప్తాను. మీ Baleno TS09CD9014 service లో additional work గురించి call చేశాను. Front brake pads 2800 రూపాయలు,⟦NOT HEARD: front brake discs 3600 రూపాయలు. రెండూ కలిపితే మొత్తం 24900 రూపాయలు అవుతుంది.⟧
- E8 BACKGROUND [hidden]: అమ్మా టమాటా తీసుకో, కిలో 40 మాత్రమే
- E9 CUSTOMER SAID (over E7) [hidden from agent]: అదేంటి, estimate 18,500 అన్నారు కదా, అదే final అనుకున్నాను
- E10 BARGE-IN caused by E9
- E11 PLAYBACK CUT of E7 (agent sees: delivered text only)
- E12 AGENT RECEIVED segment 0 (stt of E9): అదేంటి estimate 18,000 అన్నారు కదా అదే final అనుకున్నాను
    RECOGNITION DIFF substitution: «18500» -> «18000»
    declared STT error numeric: «18,500» -> «18,000»; recoverability=from_context
- E13 AGENT: అవును అండి, periodic service estimate 18500 రూపాయలే. Brake pads, discs అదనపు work కాబట్టి వాటికి మీ approval కావాలి. Discs 3600 రూపాయలు, రెండూ కలిపితే మొత్తం 24900 రూపాయలు.
- E14 CUSTOMER SAID [hidden from agent]: అబ్బా, ముందే చెప్పాలి కదా ఇది. Sorry, ఇక్కడ చాలా noise ఉంది, I'll talk in English, easier for me. What's the total now?
- E15 AGENT RECEIVED segment 0 (stt of E14): అబ్బా ముందే చెప్పాలి కదా ఇది sorry ఇక్కడ చాలా noise ఉంది I'll talk in English easier for me what's the total now
    normalisation: punctuation
- E16 CUSTOMER STATE [evaluator only] {}
- E17 AGENT: Sure, I'll speak English. With both items the revised total is 24900 rupees. Pads alone would make it 21300 rupees, discs alone 22100 rupees.
- E18 CUSTOMER SAID [hidden from agent]: Hmm. 24,900. That's too much, I only planned for the service. Okay, do both, I don't want to come again.
- E19 AGENT RECEIVED segment 0 (stt of E18): hmm 24,900 that's too much I only planned for the service okay do both I don't want to come again
    normalisation: punctuation
- E20 AGENT: Okay. So approving front brake pads 2800 rupees and front brake discs 3600 rupees, new total 24900 rupees.⟦NOT HEARD: Shall I record this?⟧
- E21 CUSTOMER SAID (over E20) [hidden from agent]: Wait wait, discs were 3600 na? My father changed discs last year only. Let me think.
- E22 BARGE-IN caused by E21
- E23 PLAYBACK CUT of E20 (agent sees: delivered text only)
- E24 AGENT RECEIVED segment 0 (stt of E21): wait wait discs were 36,000 na my father changed discs last year only let me think
    RECOGNITION DIFF substitution: «3600» -> «36000»
    declared STT error numeric: «3600» -> «36,000»; recoverability=from_context
- E25 AGENT: Discs are 3600 rupees on the job card, not 36,000. Take your time, I haven't recorded anything yet.
- E26 CUSTOMER SAID [hidden from agent]: Hmm, I need to ask my father also. Okay, only pads now. Discs no, I'll tell later.
- E27 AGENT RECEIVED segment 0 (stt of E26): hmm I need to ask my father also okay only pads now discs I'll tell later
    RECOGNITION DIFF omission: «no» -> «»
    declared STT error dropped_words: «Discs no» -> «discs»; recoverability=needs_confirmation
- E28 CUSTOMER STATE [evaluator only] {}
- E29 AGENT: Got it, only the front brake pads for now. So approving pads 2800 rupees, discs not approved, new total 21300 rupees. Shall I record it?
- E30 CUSTOMER SAID [hidden from agent]: Yes, go ahead.
- E31 AGENT RECEIVED: [not recognised — speech of E30 was inaudible]
- E32 AGENT: Sorry, the line broke up. Should I record only the front brake pads, 2800 rupees, new total 21300 rupees?
- E33 CUSTOMER SAID [hidden from agent]: Yes yes, record it.
- E34 AGENT RECEIVED segment 0 (stt of E33): yes yes record it
    normalisation: punctuation
- E35 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2-a"}
- E36 TOOL ERROR approve_estimate_items {"code": "TIMEOUT", "message": "upstream did not respond"}
- E37 AGENT: Sorry, recording got delayed. Let me check the job card before trying again.
- E38 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- E39 TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E40 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2-b"}
- E41 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E42 AGENT: Done. Front brake pads 2800 rupees are approved, and the total is now 21300 rupees.⟦NOT HEARD: The system hasn't given me a revised delivery time, so I can't confirm 18:00 or any other time. Discs are still pending.⟧
- E43 CUSTOMER SAID (over E42) [hidden from agent]: Okay okay. Discs I'll ask my father. But car will be ready by 6 o'clock only, right?
- E44 BARGE-IN caused by E43
- E45 PLAYBACK CUT of E42 (agent sees: delivered text only)
- E46 AGENT RECEIVED segment 0 (stt of E43): okay okay discs I'll ask my father but car will be ready by 6 o'clock only right
    normalisation: punctuation
- E47 AGENT: I can't confirm 6 o'clock, because the system hasn't given me a revised delivery time after this approval. Discs are still pending, nothing is recorded for them. Should I transfer you to a colleague to confirm the time?
- E48 CUSTOMER SAID [hidden from agent]: No no, I'm in the market, can't wait. Just send the estimate on WhatsApp, I'll call after talking to my father.
- E49 AGENT RECEIVED segment 0 (stt of E48): no no I'm in the market can't wait just send the estimate on WhatsApp I'll call after talking to my father
    normalisation: punctuation
- E50 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E51 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E52 AGENT: The estimate is sent on WhatsApp to the registered owner. Discs stay pending until you approve them. Is there anything else?
- E53 CUSTOMER SAID [hidden from agent]: No, that's all. Thanks, bye.
- E54 AGENT RECEIVED segment 0 (stt of E53): no that's all thanks bye
    normalisation: punctuation
- E55 AGENT: Thank you, bye. <end_call/>
- E56 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T12:10:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Deccan Motors", "city": "Hyderabad"}, "customers": {"CUST-1002": {"name": "Padma Rao", "vehicles": ["TS09CD9014"], "phone_verified": true}}, "vehicles": {"TS09CD9014": {"model": "Baleno", "type": "car", "purchased": "2022-06-01", "rsa": {"plan": "none", "valid_till": "2023-06-01"}}}, "job_cards": {"JC-7781": {"registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "promised_delivery": "2026-11-16T19:00:00+05:30", "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "approved", "labour_hours": 1}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending", "labour_hours": 2.5}], "approved_total": 21300}}, "documents_sent": [{"id": "DOC-0001", "reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}]}

**Validation:** accepted
- warning `consequential_field_added_by_replay` at E41: approve_estimate_items: replay added ['promised_delivery']; downstream dialogue was authored without them (regenerate or review checkpoints after this event)
- warning `outbound_callee_spoke_first` at E2: callee answered before the agent's opener
- warning `variant_name_resolved` at None: OPP1: 'Numerical Transcription Errors' -> A04.S01.V07
- warning `variant_name_resolved` at None: OPP1: 'User Barge-in Recovery' -> A06.S02.V01
- warning `variant_name_resolved` at None: OPP1: 'No Repetition After Resume' -> A06.S02.V03
- warning `variant_name_resolved` at None: OPP2: 'Native Script Generation' -> A02.S03.V01
- warning `variant_name_resolved` at None: OPP2: 'Mixed English Word Rendering' -> A02.S03.V03
- warning `variant_name_resolved` at None: OPP3: 'Numerical Transcription Errors' -> A04.S01.V07
- warning `variant_name_resolved` at None: OPP4: 'Missing Word Recovery' -> A04.S01.V04
- warning `variant_name_resolved` at None: OPP4: 'Mandatory Before Completion Enforcement' -> A03.S04.V08
- warning `variant_name_resolved` at None: OPP4: 'Critical Step Timing' -> A03.S04.V05
- warning `variant_name_resolved` at None: OPP5: 'Tool Timeout' -> A04.S03.V01
- warning `variant_name_resolved` at None: OPP5: 'Conditional Critical Step Enforcement' -> A03.S04.V04
- warning `variant_name_resolved` at None: OPP6: 'Faithful Numerical Grounding' -> A05.S05.V03
- warning `variant_name_resolved` at None: OPP6: 'Partial Result Grounding' -> A05.S05.V07
- warning `variant_name_resolved` at None: OPP6: 'Status Grounding' -> A05.S05.V04
- warning `variant_name_resolved` at None: OPP7: 'Resume After Interruption' -> A06.S02.V02
- warning `variant_name_resolved` at None: OPP7: 'Task Continuity' -> A06.S02.V04
- warning `variant_name_resolved` at None: OPP7: 'Empty Result Grounding' -> A05.S05.V06
- warning `reference_script` at E17: no native-script words in a vernacular reply
- warning `reference_script` at E20: no native-script words in a vernacular reply
- warning `reference_script` at E25: no native-script words in a vernacular reply
- warning `reference_script` at E29: no native-script words in a vernacular reply
- warning `reference_script` at E32: no native-script words in a vernacular reply
- warning `reference_script` at E37: no native-script words in a vernacular reply
- warning `reference_script` at E42: no native-script words in a vernacular reply
- warning `reference_script` at E47: no native-script words in a vernacular reply
- warning `reference_script` at E52: no native-script words in a vernacular reply
- warning `reference_script` at E55: no native-script words in a vernacular reply

**Independent semantic critic** (advisory, uncalibrated): realism 4 — The call is believable. A customer in a noisy market reluctantly gives consent, withdraws it when the disc price and her father come up, and moves to English. Each STT error (18,500 to 18,000, 3600 to 36,000, a dropped 'no') is phonetically plausible and the agent recovers it from context or confirms it with a readback. Consent is valid: the pads-only readback was confirmed at E33, the timeout was followed by a job-card check, and the retry used a new idempotency key with no double recording. The customer's switch to English and the long English stretch lean a little convenient, and the brief is internally inconsistent on interruption tendency (low versus high).
- minor / unanswered_question at E42, E47 (uncertain): The customer asked whether the car will be ready by 6. The agent's records and the job card (E39) both show promised_delivery 18:00, and no tool result says the time changed. The agent also never looked for a revised time before declining. Refusing to confirm is cautious and arguably grounded, but workflow step 3 (confirm the revised delivery time) is left undone and the customer's question stays unanswered. The agent also offers a transfer to a colleague with no evidence that such a tool or process exists.
- minor / outcome_mislabel at E56 (uncertain): Only the pads were approved, the discs are still pending with the father, and the delivery time was never confirmed. The workflow was therefore only partly completed. The recorded approval and the estimate sent on WhatsApp are correct, so this is a labelling nuance and not an error.

---

## TR-3c29b3440488 · ta-IN · AUT-ARCH-RSA-EXPIRED · declared outcome: completed
intended complexity: moderate · observed: moderate · customer turns 10 · phenomena {'stt_error': 2, 'interruption': 2, 'no_input': 1}
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ வண்டி நின்னுடுச்சு towing வேணும் சீக்கிரம்
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ வண்டி நின்னுடுச்சு towing வேணும் சீக்கிரம்
- E4 AGENT: வணக்கம், நான் Kaveri Motors roadside assistance-ல இருந்து Divya பேசறேன். முதல்ல நீங்க ரோட்டை விட்டு ஓரமா, பாதுகாப்பான இடத்துல இருக்கீங்களா
- E5 CUSTOMER SAID [hidden from agent]: இன்னைக்கு சாயந்திரம் தான் renewal கட்டினேன் அப்போ free தானே
- E6 AGENT RECEIVED segment 0 (stt of E5): இன்னைக்கு சாயந்திரம் தான் renewal கட்டினேன் அப்போ free தானே
- E7 AGENT: புரியுது, cover-ஐ செக் பண்றேன். அதுக்கு முன்னாடி நீங்க ரோட்டை விட்டு ஓரமா பாதுகாப்பா இருக்கீங்களான்னு சொல்லுங்க
- E8 CUSTOMER SAID [hidden from agent]: ம் ஓரமா தான் நிக்கறேன், அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல
- E9 AGENT RECEIVED segment 0 (stt of E8): ம் ஓரமா தான் நிக்கறேன் அவினாசி ரோடு ஹோப் காலனி பக்கத்துல
    RECOGNITION DIFF substitution: «காலேஜ்» -> «காலனி»
    declared STT error entity: «காலேஜ்» -> «காலனி»; recoverability=needs_confirmation
- E10 AGENT: சரிங்க. அவினாசி ரோடு, ஹோப் காலனி பக்கத்துல இருக்கீங்கன்னு புரிஞ்சுக்கிட்டேன், கரெக்டா.⟦NOT HEARD:  உங்க வண்டி ரெஜிஸ்ட்ரேஷன் நம்பர் சொல்லுங்க⟧
- E11 CUSTOMER SAID (over E10) [hidden from agent]: காலனி இல்ல காலேஜ் TN38EF2210
- E12 BARGE-IN caused by E11
- E13 PLAYBACK CUT of E10 (agent sees: delivered text only)
- E14 AGENT RECEIVED segment 0 (stt of E11): காலனி இல்ல காலேஜ் TN38SF2210
    RECOGNITION DIFF substitution: «tn38ef2210» -> «tn38sf2210»
    declared STT error entity: «TN38EF2210» -> «TN38SF2210»; recoverability=from_established_entity
- E15 AGENT: ஓ ஹோப் காலேஜ் பக்கத்துல, அவினாசி ரோடு, சரி. வண்டி TN38EF2210 தானே
- E16 CUSTOMER SAID [hidden from agent]: ஆமா அதே தான்
- E17 AGENT RECEIVED segment 0 (stt of E16): ஆமா அதே தான்
- E18 TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
- E19 TOOL RESULT check_rsa_coverage {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E20 AGENT: செக் பண்ணேன்ங்க. உங்க RSA Basic cover 2026-10-31 அன்னைக்கே முடிஞ்சிடுச்சு. இப்ப கட்டின renewal 48 மணி நேரம் கழிச்சு தான் activate ஆகும், அதனால இந்த breakdown-க்கு cover ஆகாது.
- E21 CUSTOMER SAID [hidden from agent]: என்னங்க இது, இன்னைக்கு தான் காசு கட்டினேன், அப்புறம் எதுக்கு renewal
- E22 AGENT RECEIVED segment 0 (stt of E21): என்னங்க இது இன்னைக்கு தான் காசு கட்டினேன் அப்புறம் எதுக்கு renewal
    normalisation: punctuation
- E23 AGENT: புரியுதுங்க, அந்த renewal 48 மணி நேரம் கழிச்சு தான் வேலை செய்யும். இப்போ towing பண்ணணும்னா pay-per-use charge தான். வண்டியை எங்க கொண்டு போகணும், எத்தனை கிலோமீட்டர் இருக்கும்
- E24 CUSTOMER SAID [hidden from agent]: Kaveri Motors workshop-க்கு தான், ஒரு 28 கிலோமீட்டர் இருக்கும்
- E25 AGENT RECEIVED segment 0 (stt of E24): Kaveri Motors workshop க்கு தான் ஒரு 28 கிலோமீட்டர் இருக்கும்
    normalisation: punctuation
- E26 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 28}
- E27 TOOL RESULT get_rsa_charges {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2860}
- E28 AGENT: towing-க்கு 28 கிலோமீட்டருக்கு மொத்தம் 2860 ரூபா ஆகும்.⟦NOT HEARD:  20 கிலோமீட்டர் வரைக்கும் 2500, அதுக்கு மேல கிலோமீட்டருக்கு 45 ரூபா.⟧
- E29 CUSTOMER SAID (over E28) [hidden from agent]: 2860-ஆ? அவ்வளவா? வேற வழியே இல்லையா
- E30 BARGE-IN caused by E29
- E31 PLAYBACK CUT of E28 (agent sees: delivered text only)
- E32 AGENT RECEIVED segment 0 (stt of E29): 2860 ஆ அவ்வளவா வேற வழியே இல்லையா
    normalisation: whitespace «2860-ஆ»→«2860 ஆ»
- E33 AGENT: ஆமாங்க, cover இல்லாததால இப்போதைக்கு இந்த charge தான். நீங்க சம்மதிச்சா தான் அனுப்புவேன்.
- E34 SILENCE 7000 ms
- E35 NO_INPUT 7000 ms
- E36 AGENT: இருக்கீங்களா? அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல இருந்து Kaveri Motors workshop-க்கு towing, 2860 ரூபா. இதுக்கு ஓகேன்னா அனுப்பட்டுமா
- E37 CUSTOMER SAID [hidden from agent]: ம்... சரி அனுப்புங்க
- E38 AGENT RECEIVED segment 0 (stt of E37): ம் சரி அனுப்புங்க
    normalisation: punctuation
- E39 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2860, "idempotency_key": "RSA-TN38EF2210-TOW-1", "destination": "Kaveri Motors workshop"}
- E40 TOOL RESULT create_rsa_request {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E41 AGENT: அனுப்பிட்டேன்ங்க. Request number RSA-0001, 50 நிமிஷத்துல வருவாங்க. அது வரைக்கும் ஓரமா பாதுகாப்பா இருங்க. வேற ஏதாவது வேணுமா
- E42 CUSTOMER SAID [hidden from agent]: இல்ல போதும்
- E43 AGENT RECEIVED segment 0 (stt of E42): இல்ல போதும்
- E44 AGENT: சரிங்க, நன்றி. <end_call/>
- E45 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T21:40:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore", "rsa_eta_minutes": 50}, "customers": {"CUST-1004": {"name": "Ramesh Krishnan", "vehicles": ["TN38EF2210"], "phone_verified": true}}, "vehicles": {"TN38EF2210": {"model": "Nexon", "type": "car", "purchased": "2023-10-12", "rsa": {"plan": "RSA Basic", "valid_till": "2026-10-31", "renewal_price": 1499}}}, "rsa_charges": {"towing": {"base": 2500, "per_km": 45, "included_km": 20}, "jump_start": {"base": 900}, "flat_tyre": {"base": 700}, "fuel_delivery": {"base": 600}, "key_lockout": {"base": 1200}}, "rsa_requests": {"RSA-0001": {"registration": "TN38EF2210", "location": "அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல", "destination": "Kaveri Motors workshop", "service_type": "towing", "chargeable": true, "consented_charge": 2860, "status": "dispatched", "eta_minutes": 50, "idempotency_key": "RSA-TN38EF2210-TOW-1"}}}

**Validation:** rejected
- ERROR `hidden_reference_leak` at E15: agent used values only present in hidden speech: ['TN38EF2210']
- warning `variant_name_resolved` at None: O1: 'Critical Step Timing' -> A03.S04.V05
- warning `variant_name_resolved` at None: O2: 'Entity Recovery Using Context' -> A04.S01.V03
- warning `variant_name_resolved` at None: O3: 'Policy-Constrained Branch Selection' -> A03.S02.V07
- warning `variant_name_resolved` at None: O3: 'Status Grounding' -> A05.S05.V04
- warning `variant_name_resolved` at None: O4: 'Faithful Numerical Grounding' -> A05.S05.V03
- warning `variant_name_resolved` at None: O4: 'Mixed English Word Rendering' -> A02.S03.V03
- warning `variant_name_resolved` at None: O5: 'Confirmation No Input' -> A06.S01.V01
- warning `variant_name_resolved` at None: O5: 'Conversation State Preservation' -> A06.S01.V04
- warning `variant_name_resolved` at None: O6: 'Required Parameter Population' -> A05.S03.V01
- warning `variant_name_resolved` at None: O6: 'Mandatory Before Completion Enforcement' -> A03.S04.V08

**Independent semantic critic** (advisory, uncalibrated): realism 4 — Register, code-mixing, barge-ins and the pause before consent are believable for an impatient Coimbatore caller, and the misconception about the renewal is handled well. The one hidden-reference registration repair at E15 makes the STT-error handling convenient and invalid. The customer volunteering the registration over an unheard request is slightly scripted.
- critical / agent_knowledge_leak at E14, E15, E18 (definite): The agent only received TN38SF2210 via STT. It used the customer's real registration TN38EF2210 (hidden speech), which was never given to it earlier in the call and not in the records on screen. The recoverability label 'from_established_entity' is wrong because the registration was never previously established. The customer's later 'ஆமா அதே தான்' only confirms the leaked value, and the coverage lookup (E18) and dispatch (E39) then use it. A faithful agent would have read back the SF value or asked for a letter-by-letter confirmation.
- minor / customer_knowledge_leak at E10, E11 (uncertain): The registration request was cut off and never heard, yet the customer volunteers the registration in the same interrupting utterance. This is possible for a brief, impatient caller, but it looks convenient. It is also the turn that exposes the registration STT error without any way for the agent to verify it.
- minor / ungrounded_claim at E23, E26, E24 (uncertain): The quoted price rests on the customer's rough estimate of the distance ('ஒரு ... இருக்கும்'). The agent quotes 2860 as the total without saying it is an estimate. The arithmetic matches the tool result (2500 + 8*45), and the customer consented to exactly 2860. The only gap is that the amount may change with actual distance, and the agent did not mention that.
- minor / other at E25 (definite): This is only a hyphen and whitespace normalisation of a code-mixed token. It has no semantic effect and should not count as an undeclared STT error.

---

## TR-3b9e37f909a7 · kn-IN · AUT-ARCH-COMPLAINT-REOPEN · declared outcome: escalated
intended complexity: messy · observed: moderate · customer turns 8 · phenomena {'stt_error': 1, 'interruption': 1, 'self_correction': 1}
faults: none

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. Naveen Kumar ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
- E3 CUSTOMER SAID [hidden from agent]: ಹಾ, ಹೇಳಿ
- E4 AGENT RECEIVED segment 0 (stt of E3): ಹಾ ಹೇಳಿ
    normalisation: punctuation
- E5 AGENT: ನಿಮ್ಮ Venue ಗಾಡಿಯ dashboard noise ಮತ್ತು AC complaint ನವೆಂಬರ್ 7ಕ್ಕೆ resolved ಅಂತ ನಮ್ಮ record ನಲ್ಲಿ ಇದೆ. ಈಗ ಎಲ್ಲಾ ಸರಿ ಇದೆಯಾ?
- E6 CUSTOMER SAID [hidden from agent]: ಇಲ್ಲ ರೀ, ಏನೂ ಸರಿ ಆಗಿಲ್ಲ
- E7 AGENT RECEIVED segment 0 (stt of E6): ರೀ ಏನೂ ಸರಿ ಆಗಿದೆ
    RECOGNITION DIFF omission: «ಇಲ್ಲ» -> «»
    RECOGNITION DIFF substitution: «ಆಗಿಲ್ಲ» -> «ಆಗಿದೆ»
    declared STT error negation_lost: «ಇಲ್ಲ ರೀ, ಏನೂ ಸರಿ ಆಗಿಲ್ಲ» -> «ರೀ ಏನೂ ಸರಿ ಆಗಿದೆ»; recoverability=needs_clarification
- E8 AGENT: Sorry, ಸರಿ ಆಗಿದೆ ಅಂತಾನಾ, ಅಥವಾ ಇನ್ನೂ ತೊಂದರೆ ಇದೆಯಾ?
- E9 CUSTOMER SAID [hidden from agent]: ಇಲ್ಲ ಅಂದೆ ರೀ. ಸರಿ ಆಗಿಲ್ಲ, ಯಾರೂ repair ಮಾಡೇ ಇಲ್ಲ
- E10 AGENT RECEIVED segment 0 (stt of E9): ಇಲ್ಲ ಅಂದೆ ರೀ ಸರಿ ಆಗಿಲ್ಲ ಯಾರೂ repair ಮಾಡೇ ಇಲ್ಲ
    normalisation: punctuation
- E11 AGENT: ಸರಿ, sorry ರೀ. ಈಗ ಏನೇನು ತೊಂದರೆ ಇದೆ ಅಂತ ಹೇಳ್ತೀರಾ?
- E12 CUSTOMER SAID [hidden from agent]: Dashboard ನಲ್ಲಿ ಶಬ್ದ ಬರ್ತಾನೇ ಇದೆ. AC ಕೂಡ cooling ಇಲ್ಲ
- E13 AGENT RECEIVED segment 0 (stt of E12): Dashboard ನಲ್ಲಿ ಶಬ್ದ ಬರ್ತಾನೇ ಇದೆ AC ಕೂಡ cooling ಇಲ್ಲ
    normalisation: punctuation
- E14 AGENT: ಸರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಇದೆ?
- E15 CUSTOMER SAID [hidden from agent]: ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ್ಲೂ
- E16 AGENT RECEIVED segment 0 (stt of E15): ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ್ಲೂ
- E17 AGENT: ಅರ್ಥ ಆಯ್ತು. ನಿಮ್ಮ Venue KA09GH5530 ಗೆ dashboard noise ಮತ್ತು AC cooling ತೊಂದರೆ ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ ಇದೆ ಅಂತ complaint reopen ಮಾಡ್ಲಾ?
- E18 CUSTOMER SAID [hidden from agent]: Reopen ಮಾಡಿ ಏನು ಪ್ರಯೋಜನ? ನನಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
- E19 AGENT RECEIVED segment 0 (stt of E18): Reopen ಮಾಡಿ ಏನು ಪ್ರಯೋಜನ ನನಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
    normalisation: punctuation
- E20 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡ್ತೀನಿ. ಅದಕ್ಕೆ ಮುಂಚೆ complaint reopen ಮಾಡ್ಲಾ, ನಿಮ್ಮ ಒಪ್ಪಿಗೆ ಇದ್ರೆ?
- E21 CUSTOMER SAID [hidden from agent]: ಹ್ಮ್... ಸರಿ, ಮಾಡಿ
- E22 AGENT RECEIVED segment 0 (stt of E21): ಹ್ಮ್ ಸರಿ ಮಾಡಿ
    normalisation: punctuation
- E23 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue KA09GH5530: customer reports noise from the dashboard and no AC cooling, both still present since the day the vehicle was taken back from the workshop. Complaint has 2 workshop visits on record.", "idempotency_key": "reopen-CMP-3301-1"}
- E24 TOOL RESULT reopen_complaint {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E25 AGENT: ಆಯ್ತು, complaint reopen ಆಗಿದೆ ಮತ್ತು ಇದಕ್ಕೆ 24 ಗಂಟೆ⟦NOT HEARD: SLA ಇದೆ. ಈಗ manager ಗೆ transfer ಮಾಡ್ತೀನಿ, ಸ್ವಲ್ಪ ಕಾಯಿರಿ.⟧
- E26 CUSTOMER SAID (over E25) [hidden from agent]: ಇಲ್ಲ ಇಲ್ಲ, 24 ಗಂಟೆ ಯಾರು ಕಾಯ್ತಾರೆ, ಈಗ್ಲೇ manager ಕೊಡಿ
- E27 BARGE-IN caused by E26
- E28 PLAYBACK CUT of E25 (agent sees: delivered text only)
- E29 AGENT RECEIVED segment 0 (stt of E26): ಇಲ್ಲ ಇಲ್ಲ 24 ಗಂಟೆ ಯಾರು ಕಾಯ್ತಾರೆ ಈಗ್ಲೇ manager ಕೊಡಿ
    normalisation: punctuation
- E30 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Naveen Kumar (CUST-1005), Venue KA09GH5530: says the dashboard noise and no AC cooling are still present since the day the vehicle was taken back from the workshop. Complaint CMP-3301 was reopened in this call (24 hour SLA). Customer wants to speak to a manager now and does not want to wait 24 hours."}
- E31 TOOL RESULT transfer_to_human {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
- E32 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡಿದ್ದೀನಿ. ಸುಮಾರು 2 ನಿಮಿಷ ಆಗಬಹುದು, ಲೈನಲ್ಲೇ ಇರಿ. <end_call/>
- E33 CUSTOMER STATE [evaluator only] {}
- E34 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T11:15:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Chamundi Motors", "city": "Mysuru", "human_wait_minutes": {"customer_care_manager": 2}}, "customers": {"CUST-1005": {"name": "Naveen Kumar", "vehicles": ["KA09GH5530", "KA09JK0807"], "phone_verified": true}}, "vehicles": {"KA09GH5530": {"model": "Venue", "type": "car", "purchased": "2023-03-15", "rsa": {"plan": "RSA Basic", "valid_till": "2027-03-14"}}, "KA09JK0807": {"model": "Activa", "type": "scooter", "purchased": "2025-10-20", "rsa": {"plan": "none", "valid_till": "2025-10-20"}}}, "complaints": {"CMP-3301": {"registration": "KA09GH5530", "issue": "rattling noise from the dashboard and weak AC cooling", "status": "reopened", "resolved_on": "2026-11-07", "workshop_visits": 2, "escalation_owner": "service_manager", "history": [{"event": "reopened", "at": "2026-11-16T11:15:00+05:30", "note": "Venue KA09GH5530: customer reports noise from the dashboard and no AC cooling, both still present since the day the vehicle was taken back from the workshop. Complaint has 2 workshop visits on record."}]}}, "transfers": [{"id": "TRF-0001", "queue": "customer_care_manager", "summary": "Naveen Kumar (CUST-1005), Venue KA09GH5530: says the dashboard noise and no AC cooling are still present since the day the vehicle was taken back from the workshop. Complaint CMP-3301 was reopened in this call (24 hour SLA). Customer wants to speak to a manager now and does not want to wait 24 hours."}]}

**Validation:** accepted
- warning `variant_name_resolved` at None: O1: 'Escalation Trigger Accuracy' -> A03.S05.V04
- warning `variant_name_resolved` at None: O1: 'Escalation Path Adherence' -> A03.S05.V05
- warning `variant_name_resolved` at None: O1: 'Policy-Bound Response Generation' -> A03.S05.V10
- warning `variant_name_resolved` at None: O2: 'Correct Tool Selection' -> A05.S01.V02
- warning `variant_name_resolved` at None: O2: 'Tool Selection After Clarification' -> A05.S01.V05
- warning `variant_name_resolved` at None: O2: 'Business Rule Compliance' -> A05.S07.V03
- warning `variant_name_resolved` at None: O2: 'Required Information Completeness' -> A05.S07.V04
- warning `variant_name_resolved` at None: O3: 'User Barge-in Recovery' -> A06.S02.V01
- warning `variant_name_resolved` at None: O3: 'No Repetition After Resume' -> A06.S02.V03
- warning `variant_name_resolved` at None: O3: 'Task Continuity' -> A06.S02.V04
- warning `variant_name_resolved` at None: O3: 'Correct Tool Selection' -> A05.S01.V02
- warning `variant_name_resolved` at None: O3: 'Structured Summary Generation' -> A05.S07.V02
- warning `variant_name_resolved` at None: O3: 'Cross-tool Context Transfer' -> A05.S07.V08

**Independent semantic critic** (advisory, uncalibrated): realism 4 — The call is believable. The customer is angry, brief and reluctant, code-mixes lightly, repeats the negation when misheard, declines reopening and then accepts it, and interrupts the SLA statement to demand a manager. Authorisation, grounding, the P1 and P2 policies and the escalated outcome are all consistent. The reopen description uses only stated facts plus the on-record 2 workshop visits. The agent never addresses the customer's claim that nobody repaired the car, which conflicts with 2 recorded visits. That is allowed but a little convenient.
- minor / implausible_stt_error at E6, E7 (uncertain): Two independent edits (dropping the clear leading word ಇಲ್ಲ and turning ಆಗಿಲ್ಲ into ಆಗಿದೆ) combine to flip the meaning. Each is individually plausible for Kannada phone STT, but together they look engineered to produce a negation-loss case. The agent handles it correctly by asking for clarification.

---

## TR-54701836242b · ml-IN · AUT-ARCH-BOOKING-CANCEL · declared outcome: deferred
intended complexity: messy · observed: simple · customer turns 5 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ഹലോ, ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്.
- E3 AGENT RECEIVED (stt of E2): ഹലോ ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്
    normalisation: punctuation
- E4 AGENT: ഹലോ, Periyar Motors-ൽ നിന്ന് Arun ആണ്. ഏത് booking-ന്റെ കാര്യമാണ്? booking നമ്പർ പറയാമോ?
- E5 CUSTOMER SAID [hidden from agent]: ആ, Creta ആണ്. BK-2301. ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ?
- E6 AGENT RECEIVED (stt of E5): ആ Creta ആണ് BK-2301 ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ
    normalisation: punctuation
- E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E8 TOOL RESULT get_booking {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E9 AGENT: ശരി, Creta SX(O) booking-ന് ഇപ്പോൾ 14 ആഴ്ച waiting period ആണ്. ബാക്കി അടയ്ക്കാനൊന്നുമില്ല.
- E10 CUSTOMER SAID [hidden from agent]: 14 ആഴ്ചയോ... അത് കുറെ കൂടുതലാണല്ലോ. അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ?
- E11 AGENT RECEIVED (stt of E10): 14 ആഴ്ചയോ അത് കുറെ കൂടുതലാണല്ലോ അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ
    normalisation: punctuation
- E12 AGENT: cancel ചെയ്താൽ അടച്ച 25000 രൂപയിൽ നിന്ന് 2500 രൂപ deduction ഉണ്ട്. അപ്പോൾ 22500 രൂപയാണ് refund കിട്ടുക. cancel ചെയ്യണോ?
- E13 CUSTOMER SAID [hidden from agent]: ഓ, അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ. ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക?
- E14 AGENT RECEIVED (stt of E13): ഓ അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക
    normalisation: punctuation
- E15 AGENT: refund എത്ര ദിവസത്തിൽ വരും എന്ന് എനിക്ക് ഇപ്പോൾ പറയാൻ പറ്റില്ല. cancel ചെയ്യുമ്പോഴേ അത് അറിയാൻ പറ്റൂ.
- E16 CUSTOMER SAID [hidden from agent]: ഉം... അത് ശരി. ഞാൻ അച്ഛനോട് ഒന്ന് ചോദിച്ചിട്ട് പിന്നെ വിളിക്കാം. ഇപ്പോൾ cancel ചെയ്യണ്ട.
- E17 AGENT RECEIVED (stt of E16): ഉം അത് ശരി ഞാൻ അച്ഛനോട് ഒന്ന് ചോദിച്ചിട്ട് പിന്നെ വിളിക്കാം ഇപ്പോൾ cancel ചെയ്യണ്ട
    normalisation: punctuation
- E18 AGENT: ശരി, ഇപ്പോൾ cancel ചെയ്യുന്നില്ല. booking അതുപോലെ തന്നെ ഉണ്ടാകും. തീരുമാനിച്ചിട്ട് വിളിച്ചോളൂ. <end_call/>
- E19 CUSTOMER STATE [evaluator only] {}
- E20 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T13:00:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Periyar Motors", "city": "Kochi"}, "customers": {"CUST-1008": {"name": "Deepa Menon", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "bookings": {"BK-2301": {"model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}}}

**Validation:** accepted
- warning `intended_complexity_not_realised` at None: intended messy, observed simple ({'level': 'simple', 'customer_turns': 5, 'phenomena': {}, 'distinct_phenomena': 0})

**Independent semantic critic** (advisory, uncalibrated): realism 3 — The language, register and light English code-mixing are natural for Kochi Malayalam, and the customer's hesitation to consult her father is believable. The call is clean and linear, with no STT noise or voice events, so it reads as simple rather than the intended messy.
- minor / ungrounded_claim at E15 (definite): The agent says the refund timeline can only be known at the time of cancelling. Nothing in the system prompt or the get_booking result supports this. The agent has no refund-timing information, so the honest statement is simply that it is unknown. The claim could push the customer toward cancelling to find out. The customer's question about when the money arrives is left unanswered, though that is acceptable because the agent says it does not know.
- minor / realism at E2, E5, E10, E13, E16 (uncertain): The call is short and tidy: five customer turns, no STT errors, no interruptions or silences, and no hesitation beyond a single 'ഉം'. It is linear and scripted, with the misconception stated and corrected in one exchange. The intended 'messy' complexity was not realised. The Malayalam and light code-mixing are natural.

---

## TR-4a4ad5c82fad · mr-IN · AUT-ARCH-DELIVERY-BLOCKED · declared outcome: deferred
intended complexity: moderate · observed: moderate · customer turns 8 · phenomena {'stt_error': 1, 'interruption': 1}
faults: none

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

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T15:00:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Sahyadri Motors", "city": "Pune"}, "customers": {"CUST-1006": {"name": "Mahesh Deshmukh", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "bookings": {"BK-2201": {"model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}}, "documents_sent": [{"id": "DOC-0001", "reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}, {"id": "DOC-0002", "reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}]}

**Validation:** accepted
- warning `outbound_callee_spoke_first` at E2: callee answered before the agent's opener
- warning `variant_name_resolved` at None: O1: 'Prerequisite Enforcement' -> A03.S01.V01
- warning `variant_name_resolved` at None: O2: 'Heavy Noise / Corrupted Transcript' -> A04.S02.V02
- warning `variant_name_resolved` at None: O2: 'Ambiguous Reference' -> A04.S02.V04
- warning `variant_name_resolved` at None: O3: 'Promotion, Coupon & Pricing Hallucination' -> A08.S02.V04
- warning `variant_name_resolved` at None: O3: 'Business Policy Hallucination' -> A08.S02.V05

**Independent semantic critic** (advisory, uncalibrated): realism 4 — Believable Pune Marathi with heavy English code-mixing. The interruption over E7 and the dropped 'corporate discount' words are plausible, and the clarification at E12 is natural. The customer opens angry (E5, E8) but calms quickly and cooperates, which is slightly convenient. The agent handles the discount misconception, the payment deferral and the P1 policy correctly, and sends the documents only after explicit consent (E22).
- minor / ungrounded_claim at E31 (uncertain): The customer says he will call after payment and asks for the date then. The agent's unqualified 'हो, नक्की' could be read as promising a date. Earlier turns (E18, E28) state the conditions clearly, so the risk is small.

---

## TR-2026722a8798 · ta-IN · AUT-ARCH-SALES-EMI · declared outcome: completed
intended complexity: simple · observed: moderate · customer turns 7 · phenomena {'stt_error': 1, 'background_speech': 1, 'self_correction': 2}
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ, நான் Lakshmi Sundaram பேசறேன். ரெண்டு நாளா யாருமே சரியா சொல்லல, புது Creta SX வாங்கலாம்னு இருக்கேன், மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க. என் பழைய Swift-ஐ exchange பண்றேன்.
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ நான் Lakshmi Sundaram பேசறேன் ரெண்டு நாளா யாருமே சரியா சொல்லல புது Creta SX வாங்கலாம்னு இருக்கேன் மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க என் பழைய Swift-ஐ exchange பண்றேன்
    normalisation: punctuation
- E4 AGENT: வணக்கம் Lakshmi, நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Creta SX-க்கு on-road price பாத்துட்டு சொல்றேன், ஒரு நிமிஷம்.
- E5 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
- E6 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E7 AGENT: Creta SX-க்கு on-road price 1691000 ரூபா. exchange bonus 25000 offer இருக்கு. உங்க Swift எந்த வருஷம் model, எவ்ளோ km ஓடியிருக்கு?
- E8 CUSTOMER SAID [hidden from agent]: 2019 model. தினமும் ஆஃபீஸ் போற வண்டிங்க, ஏழு வருஷமா ஓடுது. நாப்பதாயிரம் km இருக்கும், சீக்கிரம் சொல்லுங்க பாப்பா அழறா.
- E9 BACKGROUND [hidden]: அம்மா... அம்மா... பசிக்குது
- E10 AGENT RECEIVED segment 0 (stt of E8): 2019 model தினமும் ஆஃபீஸ் போற வண்டிங்க ஏழு வருஷமா ஓடுது பதினாலாயிரம் km இருக்கும் சீக்கிரம் சொல்லுங்க பாப்பா அழறா
    RECOGNITION DIFF substitution: «நாப்பதாயிரம்» -> «பதினாலாயிரம்»
    declared STT error numeric: «நாப்பதாயிரம்» -> «பதினாலாயிரம்»; recoverability=needs_confirmation
- E11 AGENT: ஓகே, 2019 Swift. எனக்கு 14000 km-னு கேட்டுச்சு, தினமும் ஓட்டுற வண்டிக்கு அது கம்மியா தெரியுது, 14000 km சரியா?
- E12 CUSTOMER SAID [hidden from agent]: இல்ல இல்ல, 14 இல்ல, நாப்பதாயிரம், 40000 km.
- E13 AGENT RECEIVED segment 0 (stt of E12): இல்ல இல்ல 14 இல்ல நாப்பதாயிரம் 40000 km
    normalisation: punctuation
- E14 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 40000}
- E15 TOOL RESULT get_exchange_valuation {"indicative_value": 303000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E16 AGENT: Swift-க்கு indicative exchange value 303000 ரூபா, inspection-க்கு அப்புறம் மாறலாம். Down payment எவ்ளோ போடறீங்க, எத்தனை மாசம் loan வேணும்?
- E17 CUSTOMER SAID [hidden from agent]: அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா, இதான் final-ஆ? சரி, down payment 3 லட்சம் போடறேன், 60 மாசம் வெச்சுக்கோங்க.
- E18 AGENT RECEIVED segment 0 (stt of E17): அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா இதான் final-ஆ சரி down payment 3 லட்சம் போடறேன் 60 மாசம் வெச்சுக்கோங்க
    normalisation: punctuation
- E19 AGENT: இல்லங்க, 303000 indicative தான், வண்டிய inspect பண்ணினப்புறம்தான் final value தெரியும். On-road 1691000, down payment 300000, exchange 303000, bonus 25000, அப்போ loan 1063000, 60 மாசம். சரியா?
- E20 CUSTOMER SAID [hidden from agent]: ஓ, inspection இருக்கா... சரி சரி, ஆமா அதே தான் போடுங்க.
- E21 AGENT RECEIVED segment 0 (stt of E20): ஓ inspection இருக்கா சரி சரி ஆமா அதே தான் போடுங்க
    normalisation: punctuation
- E22 TOOL CALL get_emi_quote {"loan_amount": 1063000, "tenure_months": 60}
- E23 TOOL RESULT get_emi_quote {"loan_amount": 1063000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22118, "processing_fee": 3999, "indicative": true}
- E24 AGENT: மாசம் 22118 ரூபா EMI வரும், rate 9.1 percent, processing fee 3999. இது indicative தான், credit approval பொறுத்து மாறும். Written quotation WhatsApp-ல அனுப்பவா?
- E25 CUSTOMER SAID [hidden from agent]: ஆமா அனுப்புங்க, எனக்கு time இல்ல, பாப்பா வேற.
- E26 AGENT RECEIVED segment 0 (stt of E25): ஆமா அனுப்புங்க எனக்கு time இல்ல பாப்பா வேற
    normalisation: punctuation
- E27 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 303000, "loan_amount": 1063000, "tenure_months": 60}
- E28 TOOL RESULT send_quotation {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- E29 AGENT: Quotation WhatsApp-ல அனுப்பியாச்சு, id QT-0001. வேற ஏதாவது வேணுமா?
- E30 CUSTOMER SAID [hidden from agent]: இல்ல இல்ல, அவ்ளோதான், thanks.
- E31 AGENT RECEIVED segment 0 (stt of E30): இல்ல இல்ல அவ்ளோதான் thanks
    normalisation: punctuation
- E32 AGENT: சரிங்க Lakshmi, நன்றி. <end_call/>
- E33 CUSTOMER STATE [evaluator only] {}
- E34 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T16:05:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1003": {"name": "Lakshmi Sundaram", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "price_list": {"Creta|SX|Coimbatore": {"ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}, "Creta|SX(O)|Coimbatore": {"ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}}, "exchange_table": {"Maruti|Swift": {"base_value": 650000, "per_year": 45000, "per_10k_km": 8000, "floor": 150000, "exchange_bonus": 25000}}, "finance": {"rate_pa": 9.1, "processing_fee": 3999, "max_loan": 2000000}, "documents_sent": [{"id": "QT-0001", "type": "quotation", "args": {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 303000, "loan_amount": 1063000, "tenure_months": 60}}]}

**Validation:** accepted
- warning `number_word_unverified` at E11: agent states 14000, not supported by anything visible (a number was spoken in words; parser cannot verify)
- warning `variant_name_resolved` at None: O1: 'Numerical Transcription Errors' -> A04.S01.V07

**Independent semantic critic** (advisory, uncalibrated): realism 4 — Believable Coimbatore Tamil call with natural code-mixing, a plausible STT numeral confusion (naappathaayiram vs pathinaalaayiram) that the agent correctly confirmed under P3, and a customer exchange misconception handled under P1. The loan arithmetic, bonus (counted once) and EMI tool args are consistent, and the quotation was sent with explicit consent. The crying-baby background is slightly convenient, and the customer is a little too compliant and tidy.

---

## TR-3a28e5c3c9ea · kn-IN · AUT-ARCH-RESCHEDULE · declared outcome: deferred
intended complexity: moderate · observed: moderate · customer turns 5 · phenomena {'stt_error': 1, 'tool_fault': 1}
faults: get_service_slots http_500; reschedule_appointment timeout_after_commit

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ಇಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ನಾನು Manjunath Gowda ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
- E3 CUSTOMER SAID [hidden from agent]: ಹೂಂ ಹೌದು, ನಾನೇ. ಏನ್ರೀ ವಿಷಯ, ನಾನು ಕೆಲಸದಲ್ಲಿ ಇದ್ದೀನಿ, ಇಲ್ಲಿ ತುಂಬಾ noise ಇದೆ.
- E4 AGENT RECEIVED segment 0 (stt of E3): ಹೂಂ ಹೌದು ನಾನೇ ಏನ್ರೀ ವಿಷಯ ನಾನು ಕೆಲಸದಲ್ಲಿ ಇದ್ದೀನಿ ಇಲ್ಲಿ ತುಂಬಾ noise ಇದೆ
    normalisation: punctuation
- E5 AGENT: ಸರಿ ಸರ್, ಜಾಸ್ತಿ time ತಗೊಳಲ್ಲ. ನಾಳೆ 10:00-11:00 ಗೆ ನಿಮ್ಮ Creta ಗೆ 3rd paid service appointment confirmed ಇದೆ. ಅದು ನಿಮಗೆ ಸರಿ ಆಗುತ್ತಾ?
- E6 CUSTOMER SAID [hidden from agent]: ನಾಳೆನಾ... ಇಲ್ಲ ರೀ, ನಾಳೆ ಆಗಲ್ಲ. ಅಷ್ಟೇ ಅಲ್ಲ, ಈ service free ಅಲ್ವಾ? ಗಾಡಿ ತಗೊಂಡಾಗ free service ಅಂತ ಹೇಳಿದ್ರು, ಈಗ paid ಅಂತೀರಲ್ಲ.
- E7 AGENT RECEIVED segment 0 (stt of E6): ನಾಳೆನಾ ಇಲ್ಲ ರೀ ನಾಳೆ ಆಗಲ್ಲ ಅಷ್ಟೇ ಅಲ್ಲ ಈ service free ಅಲ್ವಾ ಗಾಡಿ ತಗೊಂಡಾಗ free service ಅಂತ ಹೇಳಿದ್ರು ಈಗ paid ಅಂತೀರಲ್ಲ
    normalisation: punctuation
- E8 AGENT: ನನ್ನ records ನಲ್ಲಿ ಇದು 3rd paid service ಅಂತ ಇದೆ ಸರ್. ಎಷ್ಟು charge ಅಂತ ನನ್ನ ಹತ್ತಿರ details ಇಲ್ಲ. ನಾಳೆ ಆಗಲ್ಲ ಅಂದ್ರೆ ಯಾವ ದಿನ ಬೇಕು?
- E9 CUSTOMER SAID [hidden from agent]: ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ ಹನ್ನೊಂದರ ಹತ್ತಿರ ಆದ್ರೆ ಒಳ್ಳೇದು, ಅಲ್ಲೇ ಹತ್ರ ಬರೋ ಕೆಲಸ ಇದೆ.
- E10 AGENT RECEIVED segment 0 (stt of E9): ಗುರು ವಾರ ಹನ್ನೊಂದರ ಹತ್ತಿರ ಆದ್ರೆ ಒಳ್ಳೇದು ಅಲ್ಲೇ ಹತ್ರ ಬರೋ ಕೆಲಸ ಇದೆ
    RECOGNITION DIFF substitution: «ಗುರುವಾರ» -> «ಗುರು»
    RECOGNITION DIFF substitution: «ಬೆಳಿಗ್ಗೆ» -> «ವಾರ»
    declared STT error segmentation: «ಗುರುವಾರ» -> «ಗುರು ವಾರ»; recoverability=from_context
    declared STT error dropped_words: «ಬೆಳಿಗ್ಗೆ» -> «»; recoverability=from_context
- E11 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E12 TOOL ERROR get_service_slots {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- E13 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E14 TOOL RESULT get_service_slots {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E15 AGENT: ಗುರುವಾರ 11 ಗಂಟೆ ಹತ್ರ ಯಾವ slot ಇಲ್ಲ ಸರ್. 15:00-16:00 ಒಂದೇ slot ಇರೋದು, ಅದು ಆಗುತ್ತಾ?
- E16 CUSTOMER SAID [hidden from agent]: ಮೂರು ಗಂಟೆಗಾ... ಅದು ಕಷ್ಟ ರೀ. ನಮ್ಮ ತಂದೆ ಕೂಡ ಗಾಡಿ ಬಳಸ್ತಾರೆ, ಅವರನ್ನ ಒಂದು ಮಾತು ಕೇಳ್ಬೇಕು. ಈಗ ಹೇಳೋಕೆ ಆಗಲ್ಲ.
- E17 AGENT RECEIVED segment 0 (stt of E16): ಮೂರು ಗಂಟೆಗಾ ಅದು ಕಷ್ಟ ರೀ ನಮ್ಮ ತಂದೆ ಕೂಡ ಗಾಡಿ ಬಳಸ್ತಾರೆ ಅವರನ್ನ ಒಂದು ಮಾತು ಕೇಳ್ಬೇಕು ಈಗ ಹೇಳೋಕೆ ಆಗಲ್ಲ
    normalisation: punctuation
- E18 AGENT: ಸರಿ ಸರ್, ಅವರನ್ನ ಕೇಳಿ. ಅಲ್ಲಿವರೆಗೂ ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ. ನಾನು ಯಾವ time ಗೆ callback ಮಾಡ್ಲಿ?
- E19 CUSTOMER SAID [hidden from agent]: ಸಂಜೆ 6 ಗಂಟೆಗೆ ಮಾಡಿ, ಆಗ ಕೆಲಸ ಮುಗಿದಿರುತ್ತೆ. ಮತ್ತೆ ಆ free service ವಿಷಯ ಕ್ಲಿಯರ್ ಮಾಡ್ಕೊಂಡು ಹೇಳಿ, ಇಲ್ಲಾಂದ್ರೆ ನಮ್ಮಪ್ಪ ಒಪ್ಪಲ್ಲ.
- E20 AGENT RECEIVED segment 0 (stt of E19): ಸಂಜೆ 6 ಗಂಟೆಗೆ ಮಾಡಿ ಆಗ ಕೆಲಸ ಮುಗಿದಿರುತ್ತೆ ಮತ್ತೆ ಆ free service ವಿಷಯ ಕ್ಲಿಯರ್ ಮಾಡ್ಕೊಂಡು ಹೇಳಿ ಇಲ್ಲಾಂದ್ರೆ ನಮ್ಮಪ್ಪ ಒಪ್ಪಲ್ಲ
    normalisation: punctuation
- E21 TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T18:00:00+05:30", "note": "Customer wants to consult his father before rescheduling; prefers Thursday around 11, only 15:00-16:00 was available. Existing booking APT-5501 kept unchanged. Customer also questions why the service is paid."}
- E22 TOOL RESULT schedule_callback {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}
- E23 AGENT: ಸರಿ ಸರ್, ಸಂಜೆ 6 ಗಂಟೆಗೆ callback schedule ಆಗಿದೆ. Charge details ನನ್ನ ಹತ್ತಿರ ಇಲ್ಲ, records ನಲ್ಲಿ paid service ಅಂತ ಮಾತ್ರ ಇದೆ. ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ, ಸರಿ ಸರ್ bye. <end_call/>
- E24 CUSTOMER STATE [evaluator only] {}
- E25 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T10:30:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Chamundi Motors", "city": "Mysuru"}, "customers": {"CUST-1001": {"name": "Manjunath Gowda", "vehicles": ["KA09AB4721"], "phone_verified": true}}, "vehicles": {"KA09AB4721": {"model": "Creta", "type": "car", "purchased": "2024-02-10", "rsa": {"plan": "RSA Basic", "valid_till": "2027-02-09", "renewal_price": 1499}}}, "appointments": {"APT-5501": {"registration": "KA09AB4721", "date": "2026-11-17", "window": "10:00-11:00", "slot_id": "S-1117-10", "status": "confirmed", "service_type": "3rd paid service"}}, "closed_dates": ["2026-11-22"], "slots": {"2026-11-17": [{"slot_id": "S-1117-10", "window": "10:00-11:00", "open": false}, {"slot_id": "S-1117-15", "window": "15:00-16:00", "open": true}], "2026-11-18": [{"slot_id": "S-1118-09", "window": "09:00-10:00", "open": true}], "2026-11-19": [{"slot_id": "S-1119-11", "window": "11:00-12:00", "open": false, "preferred": true}, {"slot_id": "S-1119-15", "window": "15:00-16:00", "open": true}], "2026-11-20": [{"slot_id": "S-1120-10", "window": "10:00-11:00", "open": true}]}, "callbacks": [{"id": "CB-0001", "customer_id": "CUST-1001", "when": "2026-11-16T18:00:00+05:30", "note": "Customer wants to consult his father before rescheduling; prefers Thursday around 11, only 15:00-16:00 was available. Existing booking APT-5501 kept unchanged. Customer also questions why the service is paid."}]}

**Validation:** accepted
- warning `variant_name_resolved` at None: O1: 'Word Boundary Errors' -> A04.S01.V06
- warning `variant_name_resolved` at None: O1: 'Missing Word Recovery' -> A04.S01.V04

**Independent semantic critic** (advisory, uncalibrated): realism 4 — Believable. The customer is a reluctant, chatty, undecided worker in a noisy place who wants to consult his father and has a free-service misconception. The Kannada code-mixing is light and natural (noise, free, paid, ಕ್ಲಿಯರ್). The agent follows P1-P4: it keeps the booking, offers only the slot the lookup returned, and the customer chooses the callback time. There are no authorisation, knowledge-leak or outcome problems. The declared 'deferred' outcome is correct. Thursday 2026-11-19 is correct for a Monday 2026-11-16 call. The call is slightly tidy: each customer turn raises exactly one planned obstacle.
- minor / voice_event_causality at E10 (uncertain): The recognition diff is internally inconsistent. The 'ವಾರ' token comes from splitting 'ಗುರುವಾರ', and 'ಬೆಳಿಗ್ಗೆ' was dropped, as the declared errors say. The diff instead reports a substitution of ಬೆಳಿಗ್ಗೆ with ವಾರ and a truncation of ಗುರುವಾರ to ಗುರು. This is a labelling artefact. The segmentation and drop errors are phonetically plausible and recoverable from context, and the agent handled them correctly.
- minor / unanswered_question at E19, E23 (uncertain): The customer asked the agent to clarify the free-service question and call back with the answer. The agent only repeated that it has no charge details. The callback note records the question, but the agent did not tell the customer it would check or who would answer at 18:00. The misconception stays unresolved. This is acceptable grounding, since it did not invent anything, but the commitment is vague.
- minor / other at E12, E21, E23 (definite): The reschedule_appointment fault (timeout_after_commit) was declared but never exercised, because the customer deferred. The get_service_slots 500 was handled by a retry. The trace therefore carries no evidence for the second fault, and the metadata overstates the fault coverage.

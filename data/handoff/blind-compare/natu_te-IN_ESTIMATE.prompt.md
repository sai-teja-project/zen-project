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

- P1 PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P2 PRE-CALL TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: హలో
- E3 AGENT RECEIVED (stt of E2): హలో
- E4 AGENT: నమస్కారం అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. Srinivas Reddy గారేనా అండి?
- E5 CUSTOMER SAID [hidden from agent]: అవును, చెప్పండి
- E6 AGENT RECEIVED (stt of E5): అవును చెప్పండి
    normalisation: punctuation
- E7 AGENT: మీ Baleno service జరుగుతోందండి. అదనంగా front brake pads 2800 రూపాయలు, front brake discs 3600 రూపాయలు చేయాలని తేలింది. రెండూ చేస్తే మొత్తం 24900 రూపాయలు అవుతుందండి. ఏవి చేయమంటారు?
- E8 CUSTOMER SAID [hidden from agent]: disc లు ఇప్పుడు వద్దు, brake pads మాత్రం చేయండి
- E9 AGENT RECEIVED (stt of E8): disc లు ఇప్పుడు వద్దు brake pads మాత్రం చేయండి
    normalisation: punctuation
- E10 AGENT: సరేనండి. brake pads 2800 రూపాయలు మాత్రమే, కొత్త మొత్తం 21300 రూపాయలు అవుతుంది. ఇది record చేయమంటారా అండి?
- E11 CUSTOMER SAID [hidden from agent]: ఆ, చేయండి
- E12 AGENT RECEIVED (stt of E11): ఆ చేయండి
    normalisation: punctuation
- E13 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval-1"}
- E14 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E15 AGENT: brake pads approval record చేశానండి. ఈ రోజు సాయంత్రం 7:00 కి మీ బండి ready అవుతుంది. revised estimate WhatsApp లో పంపమంటారా?
- E16 CUSTOMER SAID [hidden from agent]: సరే, పంపండి
- E17 AGENT RECEIVED (stt of E16): సరే పంపండి
    normalisation: punctuation
- E18 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E19 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E20 AGENT: WhatsApp కి estimate పంపానండి. brake discs లేకుండానే బండి ఇస్తాం. ధన్యవాదాలు అండి. <end_call/>
- E21 CALL_ENDED


=== CALL Y ===

- P1 PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P2 PRE-CALL TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: హలో
- E3 AGENT RECEIVED (stt of E2): హలో
- E4 AGENT: హలో అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. మీ Baleno service గురించి ఒక చిన్న update ఉంది, ఇప్పుడు మాట్లాడొచ్చా?
- E5 CUSTOMER SAID [hidden from agent]: హా చెప్పండి
- E6 AGENT RECEIVED (stt of E5): హా చెప్పండి
- E7 AGENT: ఇప్పటి estimate 18500 రూపాయలు అండి. brake pads మార్చాలంటే 2800 రూపాయలు, అప్పుడు మొత్తం 21300 అవుతుంది. brake discs కూడా మార్చాలంటే 3600 రూపాయలు, రెండూ కలిపితే మొత్తం 24900 అవుతుంది.
- E8 CUSTOMER SAID [hidden from agent]: pads ఓకే, discs ఇప్పుడు వద్దు, ఖర్చు ఎక్కువ అవుతుంది
- E9 AGENT RECEIVED (stt of E8): pads ఓకే discs ఇప్పుడు వద్దు ఖర్చు ఎక్కువ అవుతుంది
    normalisation: punctuation
- E10 AGENT: సరే అండి, discs లేకుండా brake pads 2800 రూపాయలు మాత్రమే approve చేస్తాను. కొత్త మొత్తం 21300 రూపాయలు, సరేనా?
- E11 CUSTOMER SAID [hidden from agent]: అవును సరే
- E12 AGENT RECEIVED (stt of E11): అవును సరే
- E13 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve-1"}
- E14 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E15 AGENT: approve అయిందండి. brake pads తో car ఈ రోజు సాయంత్రం 7 గంటలకు ready అవుతుంది, discs లేకుండా ఇస్తాం. revised estimate WhatsApp లో పంపమంటారా?
- E16 CUSTOMER SAID [hidden from agent]: హా పంపండి
- E17 AGENT RECEIVED (stt of E16): హా పంపండి
- E18 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E19 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E20 AGENT: WhatsApp లో పంపాను అండి.
- E21 CUSTOMER SAID [hidden from agent]: ఓకే థాంక్స్
- E22 AGENT RECEIVED (stt of E21): ఓకే థాంక్స్
- E23 AGENT: సరే అండి, thank you.<end_call/>
- E24 CALL_ENDED


=== CALL Z ===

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
- E36 TOOL ERROR approve_estimate_items {"code": "TIMEOUT"}
- E37 AGENT: Sorry, recording got delayed. Let me check the job card before trying again.
- E38 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- E39 TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "TS09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E40 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2-b"}
- E41 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E42 AGENT: Done, the front brake pads 2800 rupees are recorded, and the new total is 21300 rupees. The discs are not approved for now. Because of the pads work, delivery is now today 19:00, not the earlier time.
- E43 CUSTOMER SAID [hidden from agent]: Okay, 19:00 is fine, I'll come in the evening. Discs I'll ask my father and tell you.
- E44 AGENT RECEIVED segment 0 (stt of E43): okay 19:00 is fine I'll come in the evening discs I'll ask my father and tell you
    normalisation: punctuation
- E45 AGENT: Sure, the car will be delivered without the discs unless you approve them. Shall I send the revised estimate on WhatsApp?
- E46 CUSTOMER SAID [hidden from agent]: Yes, WhatsApp, send it.
- E47 AGENT RECEIVED segment 0 (stt of E46): yes WhatsApp send it
    normalisation: punctuation
- E48 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E49 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E50 AGENT: The estimate is sent on WhatsApp. Is there anything else I can help with?
- E51 CUSTOMER SAID [hidden from agent]: No no, that's all. Thanks.
- E52 AGENT RECEIVED segment 0 (stt of E51): no no that's all thanks
    normalisation: punctuation
- E53 AGENT: Thank you, Padma garu. Have a good day, bye. <end_call/>
- E54 CALL_ENDED


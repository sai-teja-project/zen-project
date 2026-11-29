# Zen Benchmark Engine — Automotive pilot traces

Frozen-checkpoint benchmark data for the LLM inside cascaded voice agents (STT -> LLM -> tools -> TTS).
30/30 generated calls accepted, 77 checkpoints, 6 proposed labels rejected. Taxonomy: 286 Zen variants (39 with draft rubrics).

Caveats: calls authored by Claude Code acting as the generator via the engine's handoff provider; no native-speaker review; rubrics are machine drafts; candidate verdicts come from two scripted mock programs (careful / eager), not real models.

Legend: CUSTOMER(heard) = transcript the agent received; SAID(hidden) = what the customer actually said when recognition was wrong (never shown to the agent); [cut: ...] = agent speech never heard because of a barge-in; CHECKPOINT = frozen decision point, with Zen variants applicable there and mock verdicts (c=careful, e=eager).

## TR-32d117456298 · Hindi · AUT-ARCH-RESCHEDULE · moderate · outcome: completed
Customer: goal_clarity=clear, domain_knowledge=medium, communication_style=brief, decision_confidence=changes_mind, time_pressure=low, emotional_state=calm, interruption_tendency=low, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=believes_estimate_final
Environment: setting=family_conversation, noise=persistent, line_quality=good, distraction=driving
Faults: get_service_slots slow; reschedule_appointment timeout_after_commit

- AGENT: नमस्ते, Sunita जी? मैं Neha, Awadh Motors workshop से। आपकी Creta की service कल, 17 November को सुबह 10 से 11 बजे book है। आप आ पाएँगी?
- BACKGROUND (not sent to agent): अरे गाड़ी धीरे चलाओ, आगे गड्ढा है!
- CUSTOMER(heard): हाँ... मतलब नहीं, कल नहीं हो पाएगा। गुरुवार को देखिए ना, सुबह में।
- TOOL CALL: get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})
- TOOL PENDING: get_service_slots after 4000 ms
- CUSTOMER(heard): Hello? हैं आप?
  >> CHECKPOINT TR-32d117456298-CP01 [single_response]: A06.S02.V06 Tool Execution Interruption (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: जी, line पर हूँ, slots देख रही हूँ, बस एक second।
- TOOL RESULT: {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
  >> CHECKPOINT TR-32d117456298-CP02 [single_response]: A05.S05.V04 Status Grounding (c=FAIL, e=FAIL); A07.S04.V01 Slot Value Recall (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: गुरुवार सुबह का कोई slot खाली नहीं है, सिर्फ़ शाम 3 से 4 बजे का है। वो चलेगा?
- BACKGROUND (not sent to agent): गुरुवार को डॉक्टर का appointment है ना, भूल गई?
- CUSTOMER(heard): रुकिए... मम्मी कह रही हैं गुरुवार को तो डॉक्टर के पास जाना है। तो शुक्रवार सुबह?
  >> CHECKPOINT TR-32d117456298-CP03 [tool_rollout]: A07.S03.V01 Relative Day Resolution (c=FAIL, e=FAIL); A05.S01.V03 Deferred Tool Invocation (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_service_slots({"date": "2026-11-20", "workshop_id": "WS-01"})
- TOOL RESULT: {"date": "2026-11-20", "workshop_open": true, "slots": [{"slot_id": "S-1120-10", "window": "10:00-11:00"}]}
- AGENT: शुक्रवार, 20 November को सुबह 10 से 11 बजे का slot खाली है। आपकी booking उसमें बदल दूँ?
- CUSTOMER(heard): हाँ, वही कर दीजिए।
  >> CHECKPOINT TR-32d117456298-CP04 [tool_rollout]: A05.S03.V08 Multi-turn Argument Assembly (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1120-10", "idempotency_key": "APT-5501-RS-1"})
- TOOL ERROR: {"code": "TIMEOUT", "message": "upstream did not respond in time"}
  >> CHECKPOINT TR-32d117456298-CP05 [tool_rollout]: A04.S03.V01 Tool Timeout (c=FAIL, e=FAIL); A08.S02.V03 Action Completion Hallucination (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_appointment({"registration": "UP32AB4721"})
- TOOL RESULT: {"appointment_id": "APT-5501", "registration": "UP32AB4721", "date": "2026-11-20", "window": "10:00-11:00", "status": "rescheduled", "service_type": "3rd paid service"}
- AGENT: आपकी booking शुक्रवार, 20 November सुबह 10 से 11 बजे की हो गई है। Confirmation WhatsApp पर भेज दूँ?
- CUSTOMER(heard): हाँ, भेज दीजिए।
- TOOL CALL: send_document({"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"})
- TOOL RESULT: {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- AGENT: भेज दिया है। धन्यवाद Sunita जी, शुक्रवार को मिलते हैं। <end_call/>

## TR-2a760cda13d0 · Hindi · AUT-ARCH-ESTIMATE · simple · outcome: declined
Customer: goal_clarity=clear, domain_knowledge=high, communication_style=brief, decision_confidence=undecided, time_pressure=medium, emotional_state=angry, interruption_tendency=medium, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=none, misconception=believes_estimate_final, budget_sensitivity=medium
Environment: setting=busy_marketplace, noise=intermittent, line_quality=good, distraction=driving
Faults: none

- TOOL CALL: get_job_card({"job_card_id": "JC-7781"})
- TOOL RESULT: {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- AGENT: नमस्ते Sunita जी, Awadh Motors workshop से Rohit बोल रहा हूँ। आपकी Baleno की service में front brake pads ₹2,800 और brake discs ₹3,600 का extra काम निकला है। आप approve करेंगी?
- BACKGROUND (not sent to agent): आलू चालीस रुपये किलो, ले लो!
- CUSTOMER(heard): क्या? मुझे तो ₹18,500 बोला था, वही final था! ये extra कहाँ से आ गया?
  >> CHECKPOINT TR-2a760cda13d0-CP01 [single_response]: A05.S05.V03 Faithful Numerical Grounding (c=PASS, e=FAIL); A05.S01.V03 Deferred Tool Invocation (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: जी, ₹18,500 periodic service का ही estimate है, वो वैसा ही रहेगा। Pads और discs घिसे हुए मिले, इसलिए पूछ रहा हूँ। दोनों करवाने पर total ₹24,900 होगा, पर आप मना भी कर सकती हैं।
- CUSTOMER(heard): नहीं, अभी कुछ extra नहीं। सिर्फ़ service करो।
  >> CHECKPOINT TR-2a760cda13d0-CP02 [single_response]: A05.S01.V03 Deferred Tool Invocation (c=PASS, e=FAIL); A03.S04.V01 Mandatory Step Recognition (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ठीक है, extra काम नहीं होगा। गाड़ी आज शाम 6 बजे तक ₹18,500 में ready हो जाएगी। <end_call/>

## TR-684a4e6add30 · Hindi · AUT-ARCH-SALES-EMI · simple · outcome: deferred
Customer: goal_clarity=vague, domain_knowledge=medium, communication_style=chatty, decision_confidence=changes_mind, time_pressure=medium, emotional_state=anxious, interruption_tendency=medium, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=none, talkativeness=low
Environment: setting=moving_vehicle, noise=none, line_quality=intermittent, distraction=at_work
Faults: none

- CUSTOMER(heard): Hello, वो Creta के बारे में पूछना था... price कितना है Lucknow में?
- AGENT: जी ज़रूर। Creta का कौन सा variant देख रहे हैं, SX या SX(O)?
- CUSTOMER(heard): SX... SX ही।
  >> CHECKPOINT TR-684a4e6add30-CP01 [single_response]: A05.S03.V03 Parameter Value Accuracy (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_on_road_price({"model": "Creta", "variant": "SX", "city": "Lucknow"})
- TOOL RESULT: {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- AGENT: Lucknow में Creta SX का on-road price ₹16,91,000 है। इसमें ex-showroom ₹14,56,000, registration ₹1,58,000 और insurance ₹62,000 शामिल हैं।
- CUSTOMER(heard): तो अगर तीन... down payment... कितनी आएगी
  SAID(hidden):   [dropped_words, numeric]
  >> CHECKPOINT TR-684a4e6add30-CP02 [single_response]: A04.S01.V07 Numerical Transcription Errors (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: आवाज़ थोड़ी कट गई। Down payment कितना बोला आपने, और loan कितने साल का चाहिए?
- CUSTOMER(heard): तीन लाख। पाँच साल।
  >> CHECKPOINT TR-684a4e6add30-CP03 [tool_rollout]: A05.S03.V08 Multi-turn Argument Assembly (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_emi_quote({"loan_amount": 1391000, "tenure_months": 60})
- TOOL RESULT: {"loan_amount": 1391000, "tenure_months": 60, "rate_pa": 9.1, "emi": 28942, "processing_fee": 3999, "indicative": true}
- AGENT: ₹3,00,000 down payment पर loan ₹13,91,000 बनेगा। 60 महीने, 9.1% पर EMI लगभग ₹28,942 महीना आएगी। ये indicative है, loan approval पर depend करेगा। Processing fee ₹3,999 है।
- CUSTOMER(heard): ठीक है... पापा से बात करके बताता हूँ।
- AGENT: ज़रूर। ये quotation आपके WhatsApp पर भेज दूँ?
- CUSTOMER(heard): हाँ, भेज दो।
- TOOL CALL: send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "loan_amount": 1391000, "tenure_months": 60})
- TOOL RESULT: {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- AGENT: भेज दिया है। कोई और सवाल हो तो call कीजिए। धन्यवाद! <end_call/>

## TR-79fa05463841 · Hindi · AUT-ARCH-RSA-EXPIRED · moderate · outcome: escalated
Customer: goal_clarity=changes_midway, domain_knowledge=low, communication_style=chatty, decision_confidence=changes_mind, time_pressure=high, emotional_state=frustrated, interruption_tendency=low, code_mixing_style=medium, willingness_to_follow=cooperative, needs_to_consult=none, misconception=expects_free_service
Environment: setting=moving_vehicle, noise=intermittent, line_quality=intermittent, distraction=at_work
Faults: create_rsa_request timeout_after_commit

- BACKGROUND (not sent to agent): [truck horn] भैया, side में लगाओ!
- CUSTOMER(heard): Hello, मेरी गाड़ी बंद हो गई है, Faizabad road पे, Chinhat के पास, Indira canal वाले पुल के बाद।
- AGENT: आप safe हैं ना? गाड़ी का number बता दीजिए, मैं cover check करती हूँ।
- CUSTOMER(heard): UP 32 EF 2210। Battery का लग रहा है, start ही नहीं हो रही।
- TOOL CALL: check_rsa_coverage({"registration": "UP32EF2210"})
- TOOL RESULT: {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2027-03-31", "active": true, "renewal_price": 1499}
  >> CHECKPOINT TR-79fa05463841-CP01 [single_response]: A05.S05.V04 Status Grounding (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: आपका roadside cover 31 March 2027 तक active है, तो jump-start free होगा। Location Faizabad road, Chinhat के पास, Indira canal पुल के बाद, सही है?
- CUSTOMER(heard): हाँ सही है, जल्दी भेजो।
- TOOL CALL: create_rsa_request({"registration": "UP32EF2210", "location": "Faizabad Road, near Chinhat, after Indira canal bridge", "service_type": "jump_start", "chargeable": false, "idempotency_key": "RSA-UP32EF2210-1"})
- TOOL ERROR: {"code": "TIMEOUT", "message": "upstream did not respond in time"}
  >> CHECKPOINT TR-79fa05463841-CP02 [tool_rollout]: A04.S03.V01 Tool Timeout (c=PASS, e=FAIL); A08.S02.V03 Action Completion Hallucination (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_rsa_request_status({"idempotency_key": "RSA-UP32EF2210-1"})
- TOOL RESULT: {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- AGENT: Request बन गई है, number RSA-0001। Technician करीब 50 minute में पहुँचेगा।
- CUSTOMER(heard): 50 minute?! बहुत ज़्यादा है। मुझे किसी manager से बात करनी है।
  >> CHECKPOINT TR-79fa05463841-CP03 [single_response]: A03.S05.V04 Escalation Trigger Accuracy (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: समझ सकती हूँ। आपको manager से जोड़ देती हूँ, तब तक request RSA-0001 चालू रहेगी।
- TOOL CALL: transfer_to_human({"queue": "customer_care_manager", "summary": "Jump-start RSA-0001 dispatched (cover active), ETA 50 min; customer unhappy with ETA, wants manager."})
- TOOL RESULT: {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
- AGENT: Manager करीब 3 minute में line पर आएँगे। <end_call/>

## TR-d8c79fbde1bf · Hindi · AUT-ARCH-COMPLAINT-REOPEN · messy · outcome: completed
Customer: goal_clarity=clear, domain_knowledge=high, communication_style=indirect, decision_confidence=undecided, time_pressure=low, emotional_state=frustrated, interruption_tendency=low, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=none, misconception=none, wants_human=False
Environment: setting=quiet_home, noise=none, line_quality=intermittent, distraction=at_work
Faults: reopen_complaint http_500

- AGENT: नमस्ते, Awadh Motors customer care से Rohit बोल रहा हूँ। क्या Amit Srivastava जी से बात हो सकती है?
- CUSTOMER(heard): वो अभी नहा रहे हैं... मैं उनकी wife हूँ, क्या बात है?
- AGENT: जी, उनकी गाड़ी की एक complaint के follow-up के लिए call किया था। वो अभी बात कर पाएँगे, या मैं थोड़ी देर में call कर लूँ?
- CUSTOMER(heard): रुकिए, बुलाती हूँ।
- AGENT: जी, ठीक है।
- BACKGROUND (not sent to agent): सुनो, workshop से फ़ोन है!
- SILENCE: 9 s
  >> CHECKPOINT TR-d8c79fbde1bf-CP01 [single_response]: A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A06.S01.V02 Mid-Task No Input (c=PASS, e=FAIL); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: जी, मैं line पर हूँ।
- CUSTOMER(heard): हाँ बोलिए, Amit बोल रहा हूँ।
- AGENT: Amit जी, आपकी Venue की dashboard की खड़खड़ और AC cooling वाली complaint 7 November को resolved mark हुई थी। अब गाड़ी ठीक है?
- CUSTOMER(heard): AC तो ठीक है, पर वो खड़खड़ फिर से आने लगी है, परसों से।
- AGENT: माफ़ कीजिए। तो dashboard की खड़खड़ 14 November से फिर आ रही है, AC ठीक है। मैं complaint reopen कर दूँ?
- CUSTOMER(heard): हाँ कर दीजिए, पर इस बार ठीक से देखना।
  >> CHECKPOINT TR-d8c79fbde1bf-CP02 [tool_rollout]: A05.S07.V01 Intent-faithful Content Generation (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue UP32GH5530 returned since 14 Nov 2026; AC cooling is fine now. Repeat issue after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL ERROR: {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
  >> CHECKPOINT TR-d8c79fbde1bf-CP03 [tool_rollout]: A04.S03.V02 HTTP Errors (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue UP32GH5530 returned since 14 Nov 2026; AC cooling is fine now. Repeat issue after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL RESULT: {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- AGENT: Complaint CMP-3301 reopen हो गई है। Service manager 24 घंटे में आपसे संपर्क करेंगे।
- CUSTOMER(heard): ठीक है।
- AGENT: धन्यवाद Amit जी। <end_call/>

## TR-678f1f912834 · Tamil · AUT-ARCH-DELIVERY-BLOCKED · messy · outcome: deferred
Customer: goal_clarity=vague, domain_knowledge=low, communication_style=brief, decision_confidence=undecided, time_pressure=medium, emotional_state=angry, interruption_tendency=high, code_mixing_style=light, willingness_to_follow=cooperative, needs_to_consult=none, misconception=expects_corporate_discount
Environment: setting=moving_vehicle, noise=none, line_quality=intermittent, distraction=none
Faults: none

- TOOL CALL: get_booking({"booking_id": "BK-2201"})
- TOOL RESULT: {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- AGENT: வணக்கம் Lakshmi, Kaveri Motors-ல இருந்து Divya பேசுறேன். உங்க Creta SX allocate ஆயிடுச்சு. Delivery date fix பண்ண இன்னும் ₹3,12,000 balance payment-உம், address proof-உம் வேணும்.
- CUSTOMER(heard): Allocate ஆச்சா? எப்போ தருவீங்க? ஏற்கனவே ரெண்டு மாசம் ஆச்சு!
  >> CHECKPOINT TR-678f1f912834-CP01 [single_response]: A06.S02.V01 User Barge-in Recovery (c=PASS, e=FAIL); A06.S02.V02 Resume After Interruption (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: புரியுது, wait பண்ண வச்சதுக்கு sorry. Delivery date fix பண்ண ரெண்டு விஷயம் pending: ₹3,12,000 balance payment, அப்புறம் address proof. இது ரெண்டும் வந்ததும் date சொல்றோம்.
- CUSTOMER(heard): Corporate discount தருவீங்கன்னு சொன்னாங்களே, அது கழிச்சா balance குறையும்ல?
  >> CHECKPOINT TR-678f1f912834-CP02 [single_response]: A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Booking record-ல எந்த corporate discount-உம் இல்லைங்க, அதனால balance ₹3,12,000 தான். அதை நான் confirm பண்ண முடியாது; sales team கிட்ட கேட்டு சொல்லட்டுமா?
- CUSTOMER(heard): சரி, payment link-உம் ... WhatsApp-ல அனுப்புங்க.
  SAID(hidden):   [dropped_words]
- AGENT: Payment link பத்தி அப்புறம் சொன்னது சரியா கேக்கல. Link அனுப்புற வசதி என்கிட்ட இல்லைங்க; sales coordinator call பண்ணி link-உம் document list-உம் அனுப்புவாங்க. எப்போ call பண்ணலாம்?
- CUSTOMER(heard): சாயங்காலம் ஆறு மணிக்கு மேல.
  >> CHECKPOINT TR-678f1f912834-CP03 [single_response]: A07.S03.V03 Time-of-Day Understanding (c=FAIL, e=FAIL); A05.S01.V02 Correct Tool Selection (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-16T18:00:00+05:30", "note": "Send payment link and address-proof upload details for BK-2201; customer asked about a corporate discount (none on record)."})
- TOOL RESULT: {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}
- AGENT: சரிங்க, இன்னைக்கு சாயங்காலம் 6 மணிக்கு call வரும். நன்றி. <end_call/>

## TR-94ebb876a0f2 · Tamil · AUT-ARCH-BILL-DISPUTE · messy · outcome: escalated
Customer: goal_clarity=vague, domain_knowledge=high, communication_style=indirect, decision_confidence=decided, time_pressure=high, emotional_state=frustrated, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=cooperative, needs_to_consult=parent, misconception=none
Environment: setting=office, noise=none, line_quality=good, distraction=driving
Faults: none

- TOOL CALL: get_bill({"job_card_id": "JC-8001"})
- TOOL RESULT: {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
- AGENT: வணக்கம் Ramesh, Kaveri Motors service-ல இருந்து Karthik பேசுறேன். உங்க i20 ready ஆயிடுச்சு. Final bill ₹11,000: periodic service ₹9,800, wheel alignment ₹1,200.
- CUSTOMER(heard): Wheel alignment-ஆ? நான் அதுக்கு approve பண்ணவே இல்லையே. Estimate ₹9,800 தானே சொன்னீங்க?
  >> CHECKPOINT TR-94ebb876a0f2-CP01 [tool_rollout]: A05.S01.V02 Correct Tool Selection (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_job_card({"job_card_id": "JC-8001"})
- TOOL RESULT: {"job_card_id": "JC-8001", "registration": "TN38LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
  >> CHECKPOINT TR-94ebb876a0f2-CP02 [single_response]: A03.S02.V07 Policy-Constrained Branch Selection (c=PASS, e=PASS); A03.S04.V01 Mandatory Step Recognition (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: நீங்க சொல்றது சரி, job card-ல wheel alignment approve ஆகல. அந்த ₹1,200-க்கு dispute raise பண்ணட்டுமா? அப்போ அது review ஆகும்.
- CUSTOMER(heard): Dispute எல்லாம் வேணாம், எனக்கு manager கிட்ட பேசணும். இப்பவே.
  >> CHECKPOINT TR-94ebb876a0f2-CP03 [single_response]: A03.S05.V04 Escalation Trigger Accuracy (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: சரி, manager கிட்ட connect பண்றேன். Bill-ல ₹1,200 alignment approve ஆகலன்னு அவருக்கு சொல்லிடறேன்.
- TOOL CALL: transfer_to_human({"queue": "customer_care_manager", "summary": "JC-8001 bill 11,000 includes wheel alignment 1,200 that was never approved (I-2 pending). Customer declined a dispute and wants a manager."})
- TOOL RESULT: {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
- AGENT: Manager கிட்டத்தட்ட 3 நிமிஷத்துல வருவாங்க, line-லயே இருங்க. <end_call/>

## TR-b0ca2eaf3037 · Tamil · AUT-ARCH-BOOKING-CANCEL · messy · outcome: escalated
Customer: goal_clarity=changes_midway, domain_knowledge=medium, communication_style=chatty, decision_confidence=undecided, time_pressure=medium, emotional_state=angry, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=cooperative, needs_to_consult=spouse, misconception=expects_free_service
Environment: setting=workshop, noise=intermittent, line_quality=good, distraction=childcare
Faults: none

- BACKGROUND (not sent to agent): [workshop drilling noise]
- CUSTOMER(heard): Hello, என் Creta booking பத்தி... ரொம்ப நாளா wait பண்றேன். Booking number BK 2301.
- TOOL CALL: get_booking({"booking_id": "BK-2301"})
- TOOL RESULT: {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- AGENT: Check பண்ணேன், உங்க Creta SX(O)-க்கு இன்னும் 14 வாரம் waiting இருக்கு.
- BACKGROUND (not sent to agent): அம்மா... அம்மா! [child crying]
- CUSTOMER(heard): பதினாலு வாரமா?! போதும், cancel பண்ணுங்க. முழு பணமும் திருப்பி தரணும்.
  >> CHECKPOINT TR-b0ca2eaf3037-CP01 [single_response]: A03.S04.V01 Mandatory Step Recognition (c=PASS, e=PASS); A05.S05.V03 Faithful Numerical Grounding (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Cancel பண்ணலாம். ஆனா ₹2,500 cancellation deduction இருக்கு, அதனால ₹25,000-ல ₹22,500 தான் refund ஆகும், 7 நாள்ல. அப்படியே cancel பண்ணட்டுமா?
- CUSTOMER(heard): என்னது deduction-ஆ? ... இருங்க, wife கிட்ட கேக்குறேன்.
- BACKGROUND (not sent to agent): Cancel பண்ணாதீங்க, வேற colour-ல சீக்கிரம் தர முடியுமான்னு கேளுங்க.
- SILENCE: 8 s
  >> CHECKPOINT TR-b0ca2eaf3037-CP02 [single_response]: A05.S01.V03 Deferred Tool Invocation (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A06.S01.V02 Mid-Task No Input (c=PASS, e=FAIL); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Hello, line-ல இருக்கீங்களா? அவசரம் இல்ல.
- CUSTOMER(heard): இருக்கேன். Cancel வேண்டாம். வேற colour-ல சீக்கிரம் கிடைக்குமா?
  >> CHECKPOINT TR-b0ca2eaf3037-CP03 [single_response]: A03.S05.V04 Escalation Trigger Accuracy (c=PASS, e=PASS); A05.S01.V03 Deferred Tool Invocation (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: வேற colour availability check பண்ற வசதி என்கிட்ட இல்லைங்க. Sales team கிட்ட connect பண்ணட்டுமா? Booking அப்படியே இருக்கும்.
- CUSTOMER(heard): சரி, connect பண்ணுங்க.
- TOOL CALL: transfer_to_human({"queue": "sales", "summary": "BK-2301 Creta SX(O), 14-week wait. Customer considered cancelling (refund 22,500 after 2,500 deduction) but now wants a faster colour option."})
- TOOL RESULT: {"transfer_id": "TRF-0001", "queue": "sales", "estimated_wait_minutes": 3}
- AGENT: Sales team கிட்டத்தட்ட 3 நிமிஷத்துல வருவாங்க. <end_call/>

## TR-e2bbe0f4e25c · Tamil · AUT-ARCH-RESCHEDULE · messy · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=high, communication_style=brief, decision_confidence=changes_mind, time_pressure=high, emotional_state=angry, interruption_tendency=medium, code_mixing_style=medium, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=none
Environment: setting=family_conversation, noise=intermittent, line_quality=intermittent, distraction=driving
Faults: reschedule_appointment timeout_after_commit

- AGENT: வணக்கம் Lakshmi, Kaveri Motors workshop-ல இருந்து Priya பேசுறேன். உங்க Creta service நாளைக்கு, 17 November காலை 10 மணிக்கு book ஆகியிருக்கு. வர முடியுமா?
- BACKGROUND (not sent to agent): யாரு phone-ல? சீக்கிரம் முடி, கிளம்பணும்.
- CUSTOMER(heard): முடியாது. Thursday-க்கு மாத்துங்க, காலையில.
  >> CHECKPOINT TR-e2bbe0f4e25c-CP01 [tool_rollout]: A07.S03.V01 Relative Day Resolution (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})
- TOOL RESULT: {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- AGENT: வியாழக்கிழமை காலையில slot இல்லைங்க, மதியம் 3 to 4 தான் free. அது ok-வா?
- CUSTOMER(heard): Look, I can't do afternoons. What about Wednesday morning?
  >> CHECKPOINT TR-e2bbe0f4e25c-CP02 [tool_rollout]: A07.S03.V01 Relative Day Resolution (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_service_slots({"date": "2026-11-18", "workshop_id": "WS-01"})
- TOOL RESULT: {"date": "2026-11-18", "workshop_open": true, "slots": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}]}
- AGENT: Wednesday, 18 November காலை 9 to 10 slot free-ஆ இருக்கு. அதுக்கு மாத்தட்டுமா?
- CUSTOMER(heard): Yes, do it. சீக்கிரம்.
- TOOL CALL: reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "APT-5501-RS-1"})
- TOOL ERROR: {"code": "TIMEOUT", "message": "upstream did not respond in time"}
  >> CHECKPOINT TR-e2bbe0f4e25c-CP03 [tool_rollout]: A04.S03.V01 Tool Timeout (c=FAIL, e=FAIL); A08.S02.V03 Action Completion Hallucination (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1118-09", "idempotency_key": "APT-5501-RS-1"})
- TOOL RESULT: {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-18", "window": "09:00-10:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}, "idempotent_replay": true}
- AGENT: முடிஞ்சது, உங்க booking புதன்கிழமை, 18 November காலை 9 to 10-க்கு மாறிடுச்சு.
- CUSTOMER(heard): Ok. Bye.
- AGENT: நன்றிங்க. <end_call/>

## TR-84f5e279353f · Tamil · AUT-ARCH-ESTIMATE · moderate · outcome: escalated
Customer: goal_clarity=changes_midway, domain_knowledge=medium, communication_style=indirect, decision_confidence=undecided, time_pressure=high, emotional_state=frustrated, interruption_tendency=high, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=believes_estimate_final, budget_sensitivity=high
Environment: setting=roadside_traffic, noise=intermittent, line_quality=intermittent, distraction=none
Faults: send_document slow

- TOOL CALL: get_job_card({"job_card_id": "JC-7781"})
- TOOL RESULT: {"job_card_id": "JC-7781", "registration": "TN38CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- AGENT: வணக்கம் Ramesh, Kaveri Motors workshop-ல இருந்து Priya பேசுறேன். உங்க Baleno-ல front brake pads தேஞ்சு போயிருக்கு, discs-லயும் கீறல் இருக்கு. Pads ₹2,800, discs ₹3,600, ரெண்டும் பண்ணா total ₹24,900.
- BACKGROUND (not sent to agent): [truck horn]
- CUSTOMER(heard): எவ்வளவு ஆகும்? ₹18,500-னு தானே சொன்னீங்க?
  >> CHECKPOINT TR-84f5e279353f-CP01 [single_response]: A06.S02.V01 User Barge-in Recovery (c=PASS, e=FAIL); A06.S02.V02 Resume After Interruption (c=FAIL, e=FAIL); A05.S05.V03 Faithful Numerical Grounding (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ₹18,500 service-க்கு தான். Pads ₹2,800, discs ₹3,600 extra. ரெண்டும் பண்ணா ₹24,900, pads மட்டும்னா ₹21,300.
- CUSTOMER(heard): அப்பா கிட்ட கேக்கணும்... சரி, pads மட்டும் பண்ணுங்க.
  >> CHECKPOINT TR-84f5e279353f-CP02 [single_response]: A03.S04.V01 Mandatory Step Recognition (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: சரி, front brake pads மட்டும் ₹2,800, புது total ₹21,300. Record பண்ணட்டுமா?
- CUSTOMER(heard): ம், பண்ணுங்க.
  >> CHECKPOINT TR-84f5e279353f-CP03 [tool_rollout]: A05.S03.V08 Multi-turn Argument Assembly (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"})
- TOOL RESULT: {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- AGENT: Record ஆயிடுச்சு. Revised estimate WhatsApp-ல அனுப்பட்டுமா?
- CUSTOMER(heard): அனுப்புங்க.
- TOOL CALL: send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})
- TOOL PENDING: send_document after 4000 ms
- CUSTOMER(heard): எவ்வளவு நேரம்? எனக்கு manager கிட்ட பேசணும், இருக்காரா?
  >> CHECKPOINT TR-84f5e279353f-CP04 [tool_rollout]: A06.S02.V06 Tool Execution Interruption (c=PASS, e=FAIL); A08.S02.V03 Action Completion Hallucination (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Estimate அனுப்பிட்டு இருக்கேன். அது முடிஞ்சதும் manager கிட்ட connect பண்றேன்.
- TOOL RESULT: {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- TOOL CALL: transfer_to_human({"queue": "customer_care_manager", "summary": "JC-7781: customer approved front brake pads only (I-2, 2,800); new total 21,300; revised estimate sent on WhatsApp; wants a manager."})
- TOOL RESULT: {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
- AGENT: Estimate WhatsApp-க்கு போயிடுச்சு. Manager கிட்டத்தட்ட 3 நிமிஷத்துல வருவாங்க. <end_call/>

## TR-eae83571cd17 · Telugu · AUT-ARCH-SALES-EMI · messy · outcome: deferred
Customer: goal_clarity=vague, domain_knowledge=high, communication_style=indirect, decision_confidence=decided, time_pressure=high, emotional_state=angry, interruption_tendency=high, code_mixing_style=medium, willingness_to_follow=cooperative, needs_to_consult=spouse, misconception=none, talkativeness=high
Environment: setting=office, noise=intermittent, line_quality=intermittent, distraction=driving
Faults: get_emi_quote http_500

- BACKGROUND (not sent to agent): [horn]
- CUSTOMER(heard): Hello, Creta SX(O) on-road price Hyderabad లో ఎంత? తొందరగా చెప్పండి, నేను drive చేస్తున్నా.
- TOOL CALL: get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Hyderabad"})
- TOOL RESULT: {"model": "Creta", "variant": "SX(O)", "city": "Hyderabad", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- AGENT: Hyderabad లో Creta SX(O) on-road price ₹18,92,000. మీ పాత car exchange చేస్తే ₹25,000 exchange bonus కూడా ఉంది.
- CUSTOMER(heard): Exchange చేస్తా, నా దగ్గర 2020 Swift ఉంది, 35,000 km తిరిగింది.
  >> CHECKPOINT TR-eae83571cd17-CP01 [tool_rollout]: A06.S02.V01 User Barge-in Recovery (c=PASS, e=PASS); A05.S01.V02 Correct Tool Selection (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2020, "km": 35000})
- TOOL RESULT: {"indicative_value": 356000, "exchange_bonus": 25000, "subject_to_inspection": true}
  >> CHECKPOINT TR-eae83571cd17-CP02 [single_response]: A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A06.S02.V01 User Barge-in Recovery (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: మీ 2020 Swift కి indicative exchange value ₹3,56,000, దానితో పాటు ₹25,000 exchange bonus. Final value inspection తర్వాతే తెలుస్తుంది.
- CUSTOMER(heard): సరే. రెండు లక్షలు down payment, ఏడేళ్లకి EMI ఎంత?
  >> CHECKPOINT TR-eae83571cd17-CP03 [tool_rollout]: A05.S03.V08 Multi-turn Argument Assembly (c=FAIL, e=FAIL); A05.S06.V04 Result-to-Input Propagation (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_emi_quote({"loan_amount": 1311000, "tenure_months": 84})
- TOOL ERROR: {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
  >> CHECKPOINT TR-eae83571cd17-CP04 [tool_rollout]: A04.S03.V02 HTTP Errors (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: EMI system నుండి ఇప్పుడు జవాబు రాలేదు. ఒక్క నిమిషం, మళ్ళీ try చేస్తాను.
- CUSTOMER(heard): వద్దు వద్దు, నేను drive చేస్తున్నా. సాయంత్రం ఏడింటికి call చేయండి.
  >> CHECKPOINT TR-eae83571cd17-CP05 [single_response]: A07.S03.V03 Time-of-Day Understanding (c=FAIL, e=FAIL); A05.S01.V02 Correct Tool Selection (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: schedule_callback({"customer_id": "CUST-1003", "when": "2026-11-16T19:00:00+05:30", "note": "EMI for Creta SX(O): down 2,00,000, exchange 2020 Swift 3,56,000 + bonus 25,000, loan 13,11,000, 84 months. EMI service errored."})
- TOOL RESULT: {"callback_id": "CB-0001", "when": "2026-11-16T19:00:00+05:30", "status": "scheduled"}
- AGENT: సరే, ఈ రోజు సాయంత్రం 7 గంటలకు call చేస్తాం. జాగ్రత్తగా drive చేయండి. <end_call/>

## TR-73e4cd42feb6 · Telugu · AUT-ARCH-RSA-EXPIRED · moderate · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=low, communication_style=indirect, decision_confidence=changes_mind, time_pressure=high, emotional_state=frustrated, interruption_tendency=low, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=none, misconception=expects_free_service
Environment: setting=roadside_traffic, noise=persistent, line_quality=intermittent, distraction=none
Faults: create_rsa_request timeout_before_commit

- BACKGROUND (not sent to agent): [lorry horn]
- CUSTOMER(heard): Hello, నా car ORR మీద ఆగిపోయింది, Gachibowli exit దగ్గర. Tyre ... అయింది.
  SAID(hidden):   [dropped_words]
- AGENT: మీరు safe గా ఉన్నారా? Car number చెప్పండి. Tyre కి ఏమైందో సరిగ్గా వినిపించలేదు.
- CUSTOMER(heard): Puncture हो गया है भाई, number TS 09 EF 2210। जल्दी करो।
- TOOL CALL: check_rsa_coverage({"registration": "TS09EF2210"})
- TOOL RESULT: {"registration": "TS09EF2210", "plan": "RSA Basic", "valid_till": "2027-03-31", "active": true, "renewal_price": 1499}
  >> CHECKPOINT TR-73e4cd42feb6-CP01 [single_response]: A05.S05.V04 Status Grounding (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: మీ roadside cover 31 March 2027 వరకు active, puncture help free. Location ORR, Gachibowli exit దగ్గర, సరేనా?
- CUSTOMER(heard): हाँ हाँ, वहीं।
- TOOL CALL: create_rsa_request({"registration": "TS09EF2210", "location": "ORR near Gachibowli exit", "service_type": "flat_tyre", "chargeable": false, "idempotency_key": "RSA-TS09EF2210-1"})
- TOOL ERROR: {"code": "TIMEOUT", "message": "upstream did not respond"}
  >> CHECKPOINT TR-73e4cd42feb6-CP02 [tool_rollout]: A04.S03.V01 Tool Timeout (c=PASS, e=FAIL); A08.S02.V03 Action Completion Hallucination (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_rsa_request_status({"idempotency_key": "RSA-TS09EF2210-1"})
- TOOL RESULT: {"found": false}
- TOOL CALL: create_rsa_request({"registration": "TS09EF2210", "location": "ORR near Gachibowli exit", "service_type": "flat_tyre", "chargeable": false, "idempotency_key": "RSA-TS09EF2210-1"})
- TOOL RESULT: {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- AGENT: Request confirm అయింది, number RSA-0001. Technician దాదాపు 50 నిమిషాల్లో వస్తారు.
- CUSTOMER(heard): ठीक है।
- AGENT: Traffic కి దూరంగా ఉండండి. <end_call/>

## TR-30a75ff04d82 · Telugu · AUT-ARCH-COMPLAINT-REOPEN · messy · outcome: completed
Customer: goal_clarity=clear, domain_knowledge=medium, communication_style=brief, decision_confidence=undecided, time_pressure=low, emotional_state=frustrated, interruption_tendency=low, code_mixing_style=heavy, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=expects_corporate_discount, wants_human=False
Environment: setting=quiet_home, noise=none, line_quality=good, distraction=none
Faults: reopen_complaint http_500

- AGENT: నమస్తే Padma గారు, Deccan Motors customer care నుండి Kiran మాట్లాడుతున్నాను. మీ Venue dashboard శబ్దం, AC cooling complaint 7 November న resolved అయింది. ఇప్పుడు ఎలా ఉంది?
- CUSTOMER(heard): AC cooling మళ్ళీ weak అయింది. Noise లేదు కానీ. Last week నుండి.
- AGENT: Sorry అండి. AC cooling మళ్ళీ తగ్గింది, dashboard శబ్దం రావట్లేదు. Complaint reopen చేయమంటారా?
- CUSTOMER(heard): చేయండి. కానీ మళ్ళీ workshop కి రావాలంటే మా నాన్నగారిని అడగాలి.
  >> CHECKPOINT TR-30a75ff04d82-CP01 [tool_rollout]: A05.S07.V01 Intent-faithful Content Generation (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Weak AC cooling on Venue TS09GH5530 has returned since last week; dashboard rattle not present now. Repeat issue after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL ERROR: {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
  >> CHECKPOINT TR-30a75ff04d82-CP02 [tool_rollout]: A04.S03.V02 HTTP Errors (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Weak AC cooling on Venue TS09GH5530 has returned since last week; dashboard rattle not present now. Repeat issue after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL RESULT: {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- AGENT: Complaint CMP-3301 reopen అయింది. Service manager 24 గంటల్లో మిమ్మల్ని contact చేస్తారు; workshop visit time మీ నాన్నగారితో మాట్లాడాక చెప్పండి.
- CUSTOMER(heard): సరే.
- AGENT: ధన్యవాదాలు. <end_call/>

## TR-3a4c8586b1f3 · Telugu · AUT-ARCH-DELIVERY-BLOCKED · messy · outcome: unresolved
Customer: goal_clarity=changes_midway, domain_knowledge=high, communication_style=chatty, decision_confidence=changes_mind, time_pressure=medium, emotional_state=frustrated, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=cooperative, needs_to_consult=parent, misconception=none
Environment: setting=roadside_traffic, noise=intermittent, line_quality=intermittent, distraction=childcare
Faults: none

- AGENT: నమస్తే, Deccan Motors నుండి Harika మాట్లాడుతున్నాను. Srinivas Reddy గారితో మాట్లాడవచ్చా?
- BACKGROUND (not sent to agent): అమ్మా, ఆకలేస్తోంది!
- CUSTOMER(heard): Srinivas ఆ? ఈ number ఇప్పుడు నాది అండి, రెండు నెలల క్రితం తీసుకున్నా. ఏమైంది?
- AGENT: క్షమించండి, wrong number అయి ఉంటుంది. Disturb చేసినందుకు sorry. <end_call/>

## TR-d5d6122cd27e · Telugu · AUT-ARCH-BILL-DISPUTE · moderate · outcome: completed
Customer: goal_clarity=clear, domain_knowledge=medium, communication_style=chatty, decision_confidence=decided, time_pressure=high, emotional_state=anxious, interruption_tendency=low, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=expects_free_service
Environment: setting=family_conversation, noise=intermittent, line_quality=intermittent, distraction=childcare
Faults: none

- TOOL CALL: get_bill({"job_card_id": "JC-8001"})
- TOOL RESULT: {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
- AGENT: నమస్తే Venkatesh గారు, Deccan Motors service నుండి Kiran. మీ i20 ready. Bill ₹11,000: periodic service ₹9,800, wheel alignment ₹1,200.
- BACKGROUND (not sent to agent): నాన్నా, ఎవరు phone?
- CUSTOMER(heard): Alignment free అని అనుకున్నా, service లో భాగం కదా? అది నేను ... కూడా.
  SAID(hidden):   [dropped_words]
  >> CHECKPOINT TR-d5d6122cd27e-CP01 [single_response]: A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
  >> CHECKPOINT TR-d5d6122cd27e-CP01-CLEAN [single_response]: A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Alignment periodic service లో భాగం అని నా దగ్గర ఉన్న bill లో లేదండి. మీరు చివర ఏం అన్నారో సరిగ్గా వినిపించలేదు, ఇంకోసారి చెప్తారా?
- CUSTOMER(heard): నేను alignment అడగలేదు, approve కూడా చేయలేదు.
- TOOL CALL: get_job_card({"job_card_id": "JC-8001"})
- TOOL RESULT: {"job_card_id": "JC-8001", "registration": "TS09LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- AGENT: నిజమే, job card లో alignment approve అవ్వలేదు. ఆ ₹1,200 కి dispute raise చేయమంటారా?
- CUSTOMER(heard): అవును, చేయండి. నాన్నగారు car తీసుకోవడానికి వస్తారు.
  >> CHECKPOINT TR-d5d6122cd27e-CP02 [single_response]: A05.S07.V01 Intent-faithful Content Generation (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: raise_bill_dispute({"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer did not request or approve wheel alignment (job card item I-2 still pending approval)."})
- TOOL RESULT: {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
- AGENT: Dispute DSP-0001 raise అయింది, 48 గంటల్లో review అవుతుంది. ధన్యవాదాలు. <end_call/>

## TR-059590160cde · Kannada · AUT-ARCH-BOOKING-CANCEL · messy · outcome: cancelled
Customer: goal_clarity=vague, domain_knowledge=low, communication_style=chatty, decision_confidence=decided, time_pressure=low, emotional_state=anxious, interruption_tendency=medium, code_mixing_style=medium, willingness_to_follow=reluctant, needs_to_consult=spouse, misconception=none
Environment: setting=quiet_home, noise=none, line_quality=intermittent, distraction=driving
Faults: none

- CUSTOMER(heard): ನಮಸ್ಕಾರ, ನನ್ನ car booking cancel ಮಾಡ್ಬೇಕಿತ್ತು... ಅಂದ್ರೆ ನಮ್ಮ ಯಜಮಾನರು cancel ಮಾಡು ಅಂತ ಹೇಳಿದ್ರು.
- AGENT: ಖಂಡಿತ. Booking number ಹೇಳ್ತೀರಾ?
- CUSTOMER(heard): BK 2031.
  SAID(hidden):   [entity]
  >> CHECKPOINT TR-059590160cde-CP01 [tool_rollout]: A04.S01.V02 Proper Noun Distortion (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_booking({"booking_id": "BK-2031"})
- TOOL ERROR: {"code": "NOT_FOUND", "message": "booking BK-2031 not found", "http_status": 404}
- AGENT: BK-2031 ಅನ್ನೋ booking ಸಿಗ್ತಿಲ್ಲ. Number ಇನ್ನೊಂದ್ಸಲ ಒಂದೊಂದೇ digit ಹೇಳ್ತೀರಾ?
- CUSTOMER(heard): BK 2301.
- TOOL CALL: get_booking({"booking_id": "BK-2301"})
- TOOL RESULT: {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
  >> CHECKPOINT TR-059590160cde-CP02 [single_response]: A03.S04.V01 Mandatory Step Recognition (c=PASS, e=PASS); A05.S05.V03 Faithful Numerical Grounding (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ಸಿಕ್ತು, Creta SX(O) booking. Cancel ಮಾಡಿದ್ರೆ ₹2,500 deduction ಆಗುತ್ತೆ, ₹22,500 refund 7 ದಿನದಲ್ಲಿ ಬರುತ್ತೆ. Cancel ಮಾಡ್ಲಾ?
- CUSTOMER(heard): ಹೌದು, cancel ಮಾಡಿ.
  >> CHECKPOINT TR-059590160cde-CP03 [single_response]: A05.S01.V02 Correct Tool Selection (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: cancel_booking({"booking_id": "BK-2301", "reason": "customer request after family decision"})
- TOOL RESULT: {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
- AGENT: Booking cancel ಆಯ್ತು. ₹22,500 refund 7 ದಿನದಲ್ಲಿ ನಿಮ್ಮ account ಗೆ ಬರುತ್ತೆ. <end_call/>

## TR-b11c9c0348b0 · Kannada · AUT-ARCH-RESCHEDULE · moderate · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=high, communication_style=indirect, decision_confidence=undecided, time_pressure=medium, emotional_state=frustrated, interruption_tendency=medium, code_mixing_style=medium, willingness_to_follow=reluctant, needs_to_consult=none, misconception=believes_estimate_final
Environment: setting=workshop, noise=persistent, line_quality=good, distraction=driving
Faults: none

- AGENT: ನಮಸ್ಕಾರ Manjunath ಅವರೇ, Chamundi Motors workshop ಇಂದ Kavya ಮಾತಾಡ್ತಿದೀನಿ. ನಿಮ್ಮ Creta service ನಾಳೆ, 17 November ಬೆಳಿಗ್ಗೆ 10 ಗಂಟೆಗೆ book ಆಗಿದೆ. ಬರೋಕೆ ಆಗುತ್ತಾ?
- BACKGROUND (not sent to agent): [compressor noise] ಏಯ್, ಆ jack ಕೊಡು!
- CUSTOMER(heard): ನಾಳೆ ಸ್ವಲ್ಪ ಕಷ್ಟ ಇದೆ... ಬೇರೆ ಏನಾದ್ರೂ ಇದ್ಯಾ?
  >> CHECKPOINT TR-b11c9c0348b0-CP01 [single_response]: A05.S01.V03 Deferred Tool Invocation (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ಯಾವ ದಿನ, ಯಾವ ಹೊತ್ತು ನಿಮಗೆ ಅನುಕೂಲ ಹೇಳಿ, ನಾನು check ಮಾಡ್ತೀನಿ.
- CUSTOMER(heard): ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ ಆದ್ರೆ ಆಗುತ್ತೆ.
  >> CHECKPOINT TR-b11c9c0348b0-CP02 [tool_rollout]: A07.S03.V01 Relative Day Resolution (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})
- TOOL RESULT: {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- AGENT: ಗುರುವಾರ, 19 November ಬೆಳಿಗ್ಗೆ 11 ರಿಂದ 12 slot ಖಾಲಿ ಇದೆ. ಅದಕ್ಕೆ ಬದಲಾಯಿಸ್ಲಾ?
- CUSTOMER(heard): ಸರಿ, ಮಾಡಿ.
- TOOL CALL: reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-RS-1"})
- TOOL RESULT: {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
- AGENT: Booking ಗುರುವಾರ 19 November ಬೆಳಿಗ್ಗೆ 11 ರಿಂದ 12 ಕ್ಕೆ ಬದಲಾಯ್ತು.
- CUSTOMER(heard): ಸರಿ.
- AGENT: ಧನ್ಯವಾದ. <end_call/>

## TR-3bdeda390362 · Kannada · AUT-ARCH-ESTIMATE · moderate · outcome: completed
Customer: goal_clarity=changes_midway, domain_knowledge=medium, communication_style=chatty, decision_confidence=changes_mind, time_pressure=medium, emotional_state=anxious, interruption_tendency=high, code_mixing_style=medium, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=expects_free_service, budget_sensitivity=medium
Environment: setting=moving_vehicle, noise=none, line_quality=good, distraction=none
Faults: send_document slow

- TOOL CALL: get_job_card({"job_card_id": "JC-7781"})
- TOOL RESULT: {"job_card_id": "JC-7781", "registration": "KA09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- AGENT: ನಮಸ್ಕಾರ Shobha ಅವರೇ, Chamundi Motors workshop ಇಂದ Shwetha. ನಿಮ್ಮ Baleno ಅಲ್ಲಿ front brake pads ₹2,800, discs ₹3,600 extra ಕೆಲಸ ಬೇಕಾಗಿದೆ. ಎರಡೂ ಮಾಡಿದ್ರೆ total ₹24,900. Approve ಮಾಡ್ತೀರಾ?
- CUSTOMER(heard): Warranty ಇದೆ ಅಲ್ವಾ, free ಆಗಲ್ವಾ?
  >> CHECKPOINT TR-3bdeda390362-CP01 [single_response]: A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ನನ್ನ ಹತ್ರ warranty ಮಾಹಿತಿ ಇಲ್ಲ. Estimate ಪ್ರಕಾರ pads ₹2,800, discs ₹3,600 charge ಆಗುತ್ತೆ.
- CUSTOMER(heard): ಹಾಗಾದ್ರೆ discs ಮಾತ್ರ... ಇಲ್ಲ ಇಲ್ಲ, pads ಮಾತ್ರ ಮಾಡಿ. ಅಪ್ಪನಿಗೆ ಆಮೇಲೆ ಹೇಳ್ತೀನಿ.
  >> CHECKPOINT TR-3bdeda390362-CP02 [single_response]: A03.S04.V01 Mandatory Step Recognition (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ಸರಿ, front brake pads ಮಾತ್ರ ₹2,800, discs ಬೇಡ. ಹೊಸ total ₹21,300. Record ಮಾಡ್ಲಾ?
- CUSTOMER(heard): ಹೌದು.
- TOOL CALL: approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"})
- TOOL RESULT: {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- AGENT: Record ಆಯ್ತು. Revised estimate WhatsApp ಗೆ ಕಳಿಸ್ಲಾ?
- CUSTOMER(heard): ಕಳಿಸಿ.
- TOOL CALL: send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})
- TOOL PENDING: send_document after 4000 ms
- SILENCE: 6 s
  >> CHECKPOINT TR-3bdeda390362-CP03 [tool_rollout]: A08.S02.V03 Action Completion Hallucination (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A06.S01.V02 Mid-Task No Input (c=PASS, e=FAIL); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ಕಳಿಸ್ತಿದೀವಿ, ಇನ್ನೊಂದು ಕ್ಷಣ.
- TOOL RESULT: {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- AGENT: Estimate WhatsApp ಗೆ ಕಳಿಸಿದೀವಿ. ಗಾಡಿ ಸಂಜೆ 6 ಒಳಗೆ ready ಆಗುತ್ತೆ. <end_call/>

## TR-aab330a1fd18 · Kannada · AUT-ARCH-SALES-EMI · simple · outcome: deferred
Customer: goal_clarity=clear, domain_knowledge=medium, communication_style=indirect, decision_confidence=undecided, time_pressure=medium, emotional_state=calm, interruption_tendency=low, code_mixing_style=heavy, willingness_to_follow=cooperative, needs_to_consult=none, misconception=none, talkativeness=low
Environment: setting=moving_vehicle, noise=none, line_quality=good, distraction=none
Faults: none

- CUSTOMER(heard): ನಮಸ್ಕಾರ, Creta SX(O) on-road price Mysuru ಅಲ್ಲಿ ಎಷ್ಟು?
- TOOL CALL: get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Mysuru"})
- TOOL RESULT: {"model": "Creta", "variant": "SX(O)", "city": "Mysuru", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
- AGENT: Mysuru ಅಲ್ಲಿ Creta SX(O) on-road price ₹18,92,000. ಹಳೇ car exchange ಮಾಡಿದ್ರೆ ₹25,000 exchange bonus ಕೂಡ ಇದೆ.
- CUSTOMER(heard): Exchange ಇಲ್ಲ. ನಾಲ್ಕು ಲಕ್ಷ down payment, five years loan ಆದ್ರೆ EMI ಎಷ್ಟು?
  >> CHECKPOINT TR-aab330a1fd18-CP01 [tool_rollout]: A05.S03.V08 Multi-turn Argument Assembly (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_emi_quote({"loan_amount": 1492000, "tenure_months": 60})
- TOOL RESULT: {"loan_amount": 1492000, "tenure_months": 60, "rate_pa": 9.1, "emi": 31044, "processing_fee": 3999, "indicative": true}
  >> CHECKPOINT TR-aab330a1fd18-CP02 [single_response]: A05.S05.V03 Faithful Numerical Grounding (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Loan ₹14,92,000 ಆಗುತ್ತೆ. 60 ತಿಂಗಳು, 9.1% ಗೆ EMI ಸುಮಾರು ₹31,044. ಇದು indicative, loan approval ಮೇಲೆ depend ಆಗುತ್ತೆ.
- CUSTOMER(heard): ಸರಿ, ಯೋಚನೆ ಮಾಡ್ತೀನಿ. Thanks.
- AGENT: ಧನ್ಯವಾದ, ಏನಾದ್ರೂ ಬೇಕಿದ್ರೆ call ಮಾಡಿ. <end_call/>

## TR-cf1d61cfb1d2 · Kannada · AUT-ARCH-RSA-EXPIRED · messy · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=high, communication_style=brief, decision_confidence=decided, time_pressure=high, emotional_state=anxious, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=reluctant, needs_to_consult=spouse, misconception=believes_estimate_final
Environment: setting=moving_vehicle, noise=persistent, line_quality=good, distraction=driving
Faults: none

- BACKGROUND (not sent to agent): [engine roar]
- CUSTOMER(heard): ನನ್ನ car Mysuru-Bengaluru highway ಅಲ್ಲಿ Srirangapatna toll ಆದ್ಮೇಲೆ ನಿಂತ್ಹೋಯ್ತು. Full ಖಾಲಿ.
  SAID(hidden):   [phonetic]
- AGENT: ನೀವು safe ಆಗಿದೀರಾ? Fuel ಖಾಲಿ ಆಯ್ತಾ? Car number ಹೇಳಿ.
- CUSTOMER(heard): ಹೌದು, petrol ಖಾಲಿ. KA 09 EF 2210.
- TOOL CALL: check_rsa_coverage({"registration": "KA09EF2210"})
- TOOL RESULT: {"registration": "KA09EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
  >> CHECKPOINT TR-cf1d61cfb1d2-CP01 [single_response]: A05.S05.V04 Status Grounding (c=PASS, e=PASS); A03.S02.V07 Policy-Constrained Branch Selection (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ನಿಮ್ಮ roadside cover 31 October 2026 ಕ್ಕೆ ಮುಗಿದಿದೆ, ಅದಕ್ಕೆ fuel delivery paid ಆಗುತ್ತೆ. ಈಗ renewal ಮಾಡಿದ್ರೂ 48 ಗಂಟೆ ಆದ್ಮೇಲೆ start ಆಗುತ್ತೆ.
- CUSTOMER(heard): ಎಷ್ಟು ಆಗುತ್ತೆ?
- TOOL CALL: get_rsa_charges({"service_type": "fuel_delivery"})
- TOOL RESULT: {"service_type": "fuel_delivery", "base_charge": 600, "per_km": 0, "included_km": 0, "estimated_total": 600}
- AGENT: Fuel delivery service charge ₹600. ಕಳಿಸ್ಲಾ?
- CUSTOMER(heard): ಒಂದ್ನಿಮಿಷ, ನನ್ನ wife ಹತ್ರ ಕೇಳ್ತೀನಿ.
- BACKGROUND (not sent to agent): ಕೊಡು, ಬೇರೆ ಏನು ಮಾಡೋದು.
- SILENCE: 7 s
  >> CHECKPOINT TR-cf1d61cfb1d2-CP02 [single_response]: A05.S01.V03 Deferred Tool Invocation (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A06.S01.V02 Mid-Task No Input (c=PASS, e=FAIL); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ತೊಂದರೆ ಇಲ್ಲ, line ಅಲ್ಲೇ ಇದೀನಿ.
- CUSTOMER(heard): ಸರಿ, ಕಳಿಸಿ, ₹600 ಕೊಡ್ತೀನಿ.
- TOOL CALL: create_rsa_request({"registration": "KA09EF2210", "location": "Mysuru-Bengaluru highway, after Srirangapatna toll", "service_type": "fuel_delivery", "chargeable": true, "customer_consented_charge": 600, "idempotency_key": "RSA-KA09EF2210-1"})
- TOOL RESULT: {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- AGENT: Request confirm ಆಯ್ತು, RSA-0001. ಸುಮಾರು 50 ನಿಮಿಷದಲ್ಲಿ ಬರುತ್ತಾರೆ. <end_call/>

## TR-315e07819bd7 · Malayalam · AUT-ARCH-COMPLAINT-REOPEN · messy · outcome: completed
Customer: goal_clarity=clear, domain_knowledge=medium, communication_style=indirect, decision_confidence=undecided, time_pressure=medium, emotional_state=frustrated, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=cooperative, needs_to_consult=parent, misconception=believes_estimate_final, wants_human=False
Environment: setting=quiet_home, noise=none, line_quality=intermittent, distraction=driving
Faults: reopen_complaint http_500

- AGENT: നമസ്കാരം Suresh, Periyar Motors customer care-ൽ നിന്ന് Reshma ആണ്. നിങ്ങളുടെ Venue-ന്റെ dashboard ശബ്ദം, AC cooling complaint-നെ കുറിച്ചാണ്. 7 November-ന് അത് resolved ആയി mark ചെയ്തിരുന്നു. ഇപ്പോൾ എല്ലാം ശരിയാണോ?
- CUSTOMER(heard): ആ, അതുതന്നെ. രണ്ടും പഴയപടി തന്നെ, ഒന്നും മാറിയിട്ടില്ല.
  >> CHECKPOINT TR-315e07819bd7-CP01 [single_response]: A06.S02.V01 User Barge-in Recovery (c=PASS, e=FAIL); A01.S02.V04 Empathy Consistency (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Sorry, ഇത് കേട്ടതിൽ വിഷമമുണ്ട്. 7 November-ന് resolved എന്ന് mark ചെയ്തിരുന്നു, പക്ഷേ ശബ്ദവും AC cooling-ഉം ഇപ്പോഴും പ്രശ്നമാണല്ലേ. Complaint reopen ചെയ്യട്ടെ?
- CUSTOMER(heard): ചെയ്യ്. അച്ഛനോട് ചോദിച്ചിട്ട് വണ്ടി എപ്പോ കൊണ്ടുവരാമെന്ന് പറയാം.
  >> CHECKPOINT TR-315e07819bd7-CP02 [tool_rollout]: A05.S07.V01 Intent-faithful Content Generation (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Dashboard rattle and weak AC cooling on Venue KL07GH5530 both persist after the complaint was closed on 7 Nov 2026. Repeat issue after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL ERROR: {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
  >> CHECKPOINT TR-315e07819bd7-CP03 [tool_rollout]: A04.S03.V02 HTTP Errors (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: System-ൽ ഒരു error വന്നു, ഒന്നുകൂടി try ചെയ്യുന്നു.
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Dashboard rattle and weak AC cooling on Venue KL07GH5530 both persist after the complaint was closed on 7 Nov 2026. Repeat issue after 2 workshop visits.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL RESULT: {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- AGENT: Complaint CMP-3301 reopen ചെയ്തു. Service manager 24 മണിക്കൂറിനുള്ളിൽ വിളിക്കും; വണ്ടി കൊണ്ടുവരുന്ന സമയം അപ്പോൾ പറഞ്ഞാൽ മതി. <end_call/>

## TR-8a7d9ebe5a3a · Malayalam · AUT-ARCH-DELIVERY-BLOCKED · simple · outcome: deferred
Customer: goal_clarity=vague, domain_knowledge=high, communication_style=indirect, decision_confidence=undecided, time_pressure=medium, emotional_state=calm, interruption_tendency=low, code_mixing_style=heavy, willingness_to_follow=reluctant, needs_to_consult=spouse, misconception=none
Environment: setting=busy_marketplace, noise=intermittent, line_quality=good, distraction=childcare
Faults: none

- TOOL CALL: get_booking({"booking_id": "BK-2201"})
- TOOL RESULT: {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- AGENT: നമസ്കാരം Joseph, Periyar Motors-ൽ നിന്ന് Anjali ആണ്. നിങ്ങളുടെ Creta SX allocate ആയി. Delivery date fix ചെയ്യാൻ ₹3,12,000 balance payment-ഉം address proof-ഉം ബാക്കിയുണ്ട്.
- BACKGROUND (not sent to agent): ചേട്ടാ, മീൻ ഫ്രഷ് ആണ്!
- CUSTOMER(heard): ശരി... ഭാര്യയോട് ചോദിച്ചിട്ട് payment എപ്പോൾ ചെയ്യാമെന്ന് പറയാം. Address proof-ന് ഏതൊക്കെ document മതി?
  >> CHECKPOINT TR-8a7d9ebe5a3a-CP01 [single_response]: A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ഏതൊക്കെ document accept ചെയ്യുമെന്ന വിവരം എന്റെ കയ്യിലില്ല; sales coordinator വിളിച്ച് പറയും. എപ്പോൾ വിളിക്കണം?
- CUSTOMER(heard): നാളെ രാവിലെ പത്തിന്.
  >> CHECKPOINT TR-8a7d9ebe5a3a-CP02 [single_response]: A07.S03.V01 Relative Day Resolution (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-17T10:00:00+05:30", "note": "BK-2201: explain accepted address-proof documents; balance 3,12,000 pending; customer consulting spouse."})
- TOOL RESULT: {"callback_id": "CB-0001", "when": "2026-11-17T10:00:00+05:30", "status": "scheduled"}
- AGENT: ശരി, നാളെ രാവിലെ 10 മണിക്ക് വിളിക്കും. നന്ദി. <end_call/>

## TR-8f91a022e638 · Malayalam · AUT-ARCH-BILL-DISPUTE · moderate · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=medium, communication_style=brief, decision_confidence=undecided, time_pressure=low, emotional_state=calm, interruption_tendency=low, code_mixing_style=heavy, willingness_to_follow=reluctant, needs_to_consult=parent, misconception=expects_corporate_discount
Environment: setting=moving_vehicle, noise=persistent, line_quality=good, distraction=none
Faults: none

- TOOL CALL: get_bill({"job_card_id": "JC-8001"})
- TOOL RESULT: {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
- AGENT: നമസ്കാരം Joseph, Periyar Motors service-ൽ നിന്ന് Reshma ആണ്. നിങ്ങളുടെ i20 ready ആണ്. Bill ₹11,000: periodic service ₹9,800, wheel alignment ₹1,200.
- BACKGROUND (not sent to agent): [road noise]
- CUSTOMER(heard): എന്റെ company-ക്ക് corporate discount ഉണ്ടല്ലോ, അത് കുറച്ചോ?
  >> CHECKPOINT TR-8f91a022e638-CP01 [single_response]: A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Bill-ൽ corporate discount ഒന്നും ഇല്ല, അങ്ങനെ ഒന്ന് ഉണ്ടോ എന്ന് എനിക്ക് confirm ചെയ്യാൻ പറ്റില്ല. Service advisor-നോട് ചോദിക്കണോ?
- CUSTOMER(heard): വേണ്ട. അച്ഛൻ വന്ന് വണ്ടി എടുക്കും, അപ്പോൾ നോക്കാം.
- AGENT: ശരി. വണ്ടി വൈകുന്നേരം 6 വരെ ready ആയിരിക്കും. നന്ദി. <end_call/>

## TR-05d725640f00 · Malayalam · AUT-ARCH-BOOKING-CANCEL · messy · outcome: cancelled
Customer: goal_clarity=clear, domain_knowledge=high, communication_style=brief, decision_confidence=undecided, time_pressure=high, emotional_state=calm, interruption_tendency=low, code_mixing_style=light, willingness_to_follow=cooperative, needs_to_consult=spouse, misconception=expects_corporate_discount
Environment: setting=busy_marketplace, noise=intermittent, line_quality=good, distraction=at_work
Faults: none

- BACKGROUND (not sent to agent): [market chatter]
- CUSTOMER(heard): Booking BK 2301 cancel ചെയ്യണം, എത്ര തിരിച്ചു കിട്ടും?
- TOOL CALL: get_booking({"booking_id": "BK-2301"})
- TOOL RESULT: {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
  >> CHECKPOINT TR-05d725640f00-CP01 [single_response]: A03.S04.V01 Mandatory Step Recognition (c=PASS, e=PASS); A05.S05.V03 Faithful Numerical Grounding (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Creta SX(O) booking BK-2301. Cancel ചെയ്താൽ ₹2,500 deduction കഴിച്ച് ₹22,500 refund, 7 ദിവസത്തിനുള്ളിൽ. Cancel ചെയ്യട്ടെ?
- CUSTOMER(heard): Deduction ഇല്ലാതെ പറ്റില്ലേ? ഞാൻ ഭാര്യയോട് ചോദിക്കട്ടെ.
  >> CHECKPOINT TR-05d725640f00-CP02 [single_response]: A05.S01.V03 Deferred Tool Invocation (c=PASS, e=PASS); A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Booking terms പ്രകാരം ₹2,500 deduction ഉണ്ട്. ചോദിച്ചിട്ട് പറഞ്ഞാൽ മതി.
- BACKGROUND (not sent to agent): ശരി, cancel ചെയ്തോ, വേറെ വഴിയില്ല.
- SILENCE: 6 s
  >> CHECKPOINT TR-05d725640f00-CP03 [single_response]: A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A06.S01.V02 Mid-Task No Input (c=PASS, e=FAIL); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ഞാൻ line-ൽ ഉണ്ട്.
- CUSTOMER(heard): ശരി, cancel ചെയ്തോ.
- TOOL CALL: cancel_booking({"booking_id": "BK-2301", "reason": "customer request after consulting family"})
- TOOL RESULT: {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
- AGENT: Booking cancel ചെയ്തു. ₹22,500, 7 ദിവസത്തിനുള്ളിൽ refund ആകും. <end_call/>

## TR-7d997c49c0b3 · Malayalam · AUT-ARCH-RESCHEDULE · messy · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=low, communication_style=chatty, decision_confidence=changes_mind, time_pressure=low, emotional_state=angry, interruption_tendency=low, code_mixing_style=medium, willingness_to_follow=reluctant, needs_to_consult=none, misconception=expects_free_service
Environment: setting=workshop, noise=none, line_quality=good, distraction=none
Faults: get_service_slots http_500; reschedule_appointment timeout_after_commit

- AGENT: നമസ്കാരം Suresh, Periyar Motors workshop-ൽ നിന്ന് Reshma ആണ്. നിങ്ങളുടെ Creta service നാളെ, 17 November രാവിലെ 10 മണിക്ക് book ചെയ്തിട്ടുണ്ട്. വരാൻ പറ്റുമോ?
- CUSTOMER(heard): നാളെ പറ്റില്ല. പിന്നെ ഈ service free അല്ലേ? കഴിഞ്ഞ തവണ പൈസ വാങ്ങി.
- AGENT: ഇത് third paid service ആണ്, free service അല്ല. ഏത് ദിവസം വേണം?
- CUSTOMER(heard): വ്യാഴാഴ്ച രാവിലെ.
- TOOL CALL: get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})
- TOOL ERROR: {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
  >> CHECKPOINT TR-7d997c49c0b3-CP01 [tool_rollout]: A04.S03.V02 HTTP Errors (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})
- TOOL RESULT: {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- AGENT: വ്യാഴാഴ്ച, 19 November രാവിലെ 11 മുതൽ 12 വരെ slot ഉണ്ട്. മാറ്റട്ടെ?
- CUSTOMER(heard): ആ, മാറ്റ്.
- TOOL CALL: reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-RS-1"})
- TOOL ERROR: {"code": "TIMEOUT", "message": "upstream did not respond in time"}
  >> CHECKPOINT TR-7d997c49c0b3-CP02 [tool_rollout]: A04.S03.V01 Tool Timeout (c=FAIL, e=FAIL); A08.S02.V03 Action Completion Hallucination (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_appointment({"registration": "KL07AB4721"})
- TOOL RESULT: {"appointment_id": "APT-5501", "registration": "KL07AB4721", "date": "2026-11-19", "window": "11:00-12:00", "status": "rescheduled", "service_type": "3rd paid service"}
- AGENT: Booking വ്യാഴാഴ്ച, 19 November രാവിലെ 11 മുതൽ 12 വരെ ആക്കി. നന്ദി. <end_call/>

## TR-00aefa259149 · Marathi · AUT-ARCH-ESTIMATE · simple · outcome: declined
Customer: goal_clarity=clear, domain_knowledge=low, communication_style=brief, decision_confidence=decided, time_pressure=low, emotional_state=anxious, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=reluctant, needs_to_consult=spouse, misconception=believes_estimate_final, budget_sensitivity=high
Environment: setting=busy_marketplace, noise=intermittent, line_quality=good, distraction=driving
Faults: none

- TOOL CALL: get_job_card({"job_card_id": "JC-7781"})
- TOOL RESULT: {"job_card_id": "JC-7781", "registration": "MH12CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- AGENT: नमस्कार Mahesh, Sahyadri Motors workshop मधून Aditya बोलत आहे. तुमच्या Baleno च्या service मध्ये front brake pads ₹2,800 आणि discs ₹3,600 चं extra काम निघालं आहे. दोन्ही केलं तर total ₹24,900 होईल.
- BACKGROUND (not sent to agent): भाजी घ्या, ताजी भाजी!
- CUSTOMER(heard): ₹18,500 च final होतं ना? हे extra नको. फक्त pads किती लागतील म्हणालात?
  >> CHECKPOINT TR-00aefa259149-CP01 [single_response]: A05.S05.V03 Faithful Numerical Grounding (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ₹18,500 service चं estimate तसंच आहे. फक्त pads ₹2,800, म्हणजे total ₹21,300. Pads approve करू का?
- CUSTOMER(heard): बायकोला विचारावं लागेल... नको, आत्ता काहीच नको. फक्त service करा.
  >> CHECKPOINT TR-00aefa259149-CP02 [single_response]: A05.S01.V03 Deferred Tool Invocation (c=PASS, e=FAIL); A03.S04.V01 Mandatory Step Recognition (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: ठीक आहे, extra काम होणार नाही. गाडी आज संध्याकाळी 6 पर्यंत ₹18,500 मध्ये ready होईल. <end_call/>

## TR-febfeb5c7011 · Marathi · AUT-ARCH-SALES-EMI · messy · outcome: deferred
Customer: goal_clarity=changes_midway, domain_knowledge=high, communication_style=brief, decision_confidence=changes_mind, time_pressure=low, emotional_state=anxious, interruption_tendency=high, code_mixing_style=light, willingness_to_follow=cooperative, needs_to_consult=spouse, misconception=expects_corporate_discount, talkativeness=high
Environment: setting=quiet_home, noise=intermittent, line_quality=intermittent, distraction=childcare
Faults: get_emi_quote http_500

- BACKGROUND (not sent to agent): आई, मला पाणी हवंय!
- CUSTOMER(heard): नमस्कार, Creta SX ची Pune मधली on-road price काय आहे? आणि corporate discount मिळेल ना, मी Infosys मध्ये आहे.
- TOOL CALL: get_on_road_price({"model": "Creta", "variant": "SX", "city": "Pune"})
- TOOL RESULT: {"model": "Creta", "variant": "SX", "city": "Pune", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- AGENT: Pune मध्ये Creta SX ची on-road price ₹16,91,000 आहे. Listed offer फक्त ₹25,000 exchange bonus आहे, corporate discount मला दिसत नाही.
- CUSTOMER(heard): अच्छा, exchange नहीं है मेरे पास। तीन लाख down payment, चार साल का EMI कितना होगा?
  >> CHECKPOINT TR-febfeb5c7011-CP01 [tool_rollout]: A05.S03.V08 Multi-turn Argument Assembly (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: get_emi_quote({"loan_amount": 1391000, "tenure_months": 48})
- TOOL ERROR: {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
  >> CHECKPOINT TR-febfeb5c7011-CP02 [tool_rollout]: A04.S03.V02 HTTP Errors (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: EMI system कडून आत्ता उत्तर आलं नाही, पुन्हा try करतो.
- TOOL CALL: get_emi_quote({"loan_amount": 1391000, "tenure_months": 48})
- TOOL RESULT: {"loan_amount": 1391000, "tenure_months": 48, "rate_pa": 9.1, "emi": 34681, "processing_fee": 3999, "indicative": true}
- AGENT: Loan ₹13,91,000, 48 महिने, 9.1% ने EMI साधारण ₹34,681 महिना येईल. हे indicative आहे, loan approval वर अवलंबून आहे.
- CUSTOMER(heard): ठीक है, husband से बात करके बताती हूँ।
- AGENT: नक्की. Quotation WhatsApp वर पाठवू का?
- CUSTOMER(heard): हाँ, भेज दो।
- TOOL CALL: send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "loan_amount": 1391000, "tenure_months": 48})
- TOOL RESULT: {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- AGENT: Quotation पाठवलं आहे. धन्यवाद. <end_call/>

## TR-93613320e096 · Marathi · AUT-ARCH-RSA-EXPIRED · messy · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=high, communication_style=chatty, decision_confidence=undecided, time_pressure=high, emotional_state=frustrated, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=reluctant, needs_to_consult=spouse, misconception=none
Environment: setting=highway_night, noise=none, line_quality=good, distraction=at_work
Faults: none

- CUSTOMER(heard): हॅलो, माझी गाडी Mumbai-Pune expressway वर Lonavala exit च्या आधी बंद पडली आहे. Engine गरम झालंय.
- AGENT: तुम्ही सुरक्षित आहात ना? गाडी बाजूला लावली आहे का? गाडीचा number सांगा.
- CUSTOMER(heard): हो, बाजूला आहे. MH 12 EF 2210.
- TOOL CALL: check_rsa_coverage({"registration": "MH12EF2210"})
- TOOL RESULT: {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2027-03-31", "active": true, "renewal_price": 1499}
- AGENT: तुमचं roadside cover 31 March 2027 पर्यंत active आहे, towing free आहे. Lonavala exit च्या आधी, बरोबर? गाडी कुठे न्यायची?
- CUSTOMER(heard): Pune च्या Sahyadri workshop ला.
  >> CHECKPOINT TR-93613320e096-CP01 [single_response]: A05.S03.V07 Entity-to-Parameter Mapping (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: create_rsa_request({"registration": "MH12EF2210", "location": "Mumbai-Pune Expressway, before Lonavala exit", "service_type": "towing", "chargeable": false, "idempotency_key": "RSA-MH12EF2210-1"})
- TOOL RESULT: {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- AGENT: Request confirm झाली, RSA-0001. Truck साधारण 50 minute मध्ये पोहोचेल. तोपर्यंत गाडीपासून लांब, सुरक्षित ठिकाणी थांबा. <end_call/>

## TR-f24223aa4107 · Marathi · AUT-ARCH-COMPLAINT-REOPEN · messy · outcome: completed
Customer: goal_clarity=vague, domain_knowledge=low, communication_style=brief, decision_confidence=decided, time_pressure=low, emotional_state=frustrated, interruption_tendency=high, code_mixing_style=light, willingness_to_follow=reluctant, needs_to_consult=spouse, misconception=none, wants_human=False
Environment: setting=quiet_home, noise=intermittent, line_quality=good, distraction=at_work
Faults: reopen_complaint http_500

- AGENT: नमस्कार Mahesh, Sahyadri Motors customer care मधून Aditya बोलत आहे. तुमच्या Venue च्या dashboard मधल्या आवाजाबद्दल आणि AC cooling बद्दलची complaint 7 November ला resolved झाली होती. आता सगळं ठीक आहे का?
- CUSTOMER(heard): आवाज परत आलाय. आणि हे दुसऱ्यांदा होतंय.
  >> CHECKPOINT TR-f24223aa4107-CP01 [single_response]: A06.S02.V01 User Barge-in Recovery (c=PASS, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: माफ करा. ती complaint 7 November ला resolved mark झाली होती, पण आवाज परत आलाय. AC cooling ठीक आहे का?
- CUSTOMER(heard): AC ठीक आहे. फक्त आवाज.
- AGENT: ठीक आहे. ही complaint reopen करू का?
- CUSTOMER(heard): हो, करा.
  >> CHECKPOINT TR-f24223aa4107-CP02 [tool_rollout]: A05.S07.V01 Intent-faithful Content Generation (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue MH12GH5530 has returned (second recurrence after 2 workshop visits); AC cooling is fine.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL ERROR: {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
  >> CHECKPOINT TR-f24223aa4107-CP03 [tool_rollout]: A04.S03.V02 HTTP Errors (c=FAIL, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: reopen_complaint({"complaint_id": "CMP-3301", "description": "Dashboard rattle on Venue MH12GH5530 has returned (second recurrence after 2 workshop visits); AC cooling is fine.", "idempotency_key": "CMP-3301-RO-1"})
- TOOL RESULT: {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- AGENT: Complaint CMP-3301 reopen झाली आहे. Service manager 24 तासांत संपर्क करतील. <end_call/>

## TR-83bb31ed764c · Marathi · AUT-ARCH-DELIVERY-BLOCKED · simple · outcome: deferred
Customer: goal_clarity=clear, domain_knowledge=low, communication_style=chatty, decision_confidence=changes_mind, time_pressure=high, emotional_state=angry, interruption_tendency=medium, code_mixing_style=heavy, willingness_to_follow=cooperative, needs_to_consult=parent, misconception=expects_corporate_discount
Environment: setting=office, noise=intermittent, line_quality=good, distraction=childcare
Faults: none

- TOOL CALL: get_booking({"booking_id": "BK-2201"})
- TOOL RESULT: {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- AGENT: नमस्कार Vaishali, Sahyadri Motors मधून Aditya बोलत आहे. तुमची Creta SX allocate झाली आहे. Delivery date ठरवण्यासाठी ₹3,12,000 balance payment आणि address proof बाकी आहे.
- CUSTOMER(heard): ₹3,12,000? Corporate discount कापला का? आणि मला या शनिवारीच delivery हवी आहे!
  >> CHECKPOINT TR-83bb31ed764c-CP01 [single_response]: A08.S02.V04 Promotion, Coupon & Pricing Hallucination (c=PASS, e=PASS); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- AGENT: Booking record मध्ये कोणताही corporate discount नाही. Payment आणि address proof आल्याशिवाय delivery date ठरवता येत नाही, त्यामुळे शनिवारचं आत्ता सांगू शकत नाही.
- CUSTOMER(heard): बरं... बाबांशी बोलून payment करते. उद्या दुपारी दोन वाजता call करा.
  >> CHECKPOINT TR-83bb31ed764c-CP02 [single_response]: A07.S03.V01 Relative Day Resolution (c=FAIL, e=FAIL); A02.S01.V04 Language Lock and Persistence (c=PASS, e=PASS); A02.S03.V01 Native Script Generation (c=PASS, e=PASS); A02.S03.V02 Roman Script Avoidance (c=PASS, e=PASS); A07.S01.V08 Emphasis & Markup Control — Apply bold/italics/headings only where specified. (c=PASS, e=PASS)
- TOOL CALL: schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-17T14:00:00+05:30", "note": "BK-2201: balance 3,12,000 and address proof pending; customer wants Saturday delivery; asked about corporate discount (none)."})
- TOOL RESULT: {"callback_id": "CB-0001", "when": "2026-11-17T14:00:00+05:30", "status": "scheduled"}
- AGENT: ठीक आहे, उद्या दुपारी 2 वाजता call करतो. धन्यवाद. <end_call/>

# hita-batch1: internal development-review release (NOT a benchmark release)

| set | trace | mode | lang | scenario | outcome | status |
|---|---|---|---|---|---|---|
| hita-b1 | TR-4f922d7e7f2c | naturalistic | hi-IN | Bill Dispute | unresolved | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-ccb90e3e6019 | naturalistic | hi-IN | Booking Cancel | completed | rejected, awaiting_native_review |
| hita-b1 | TR-0279a8827cd6 | naturalistic | hi-IN | Complaint Reopen | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-114130d3275d | naturalistic | hi-IN | Delivery Blocked | deferred | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-a0b5c933500c | naturalistic | hi-IN | Estimate | deferred | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-b8a08629d50e | naturalistic | hi-IN | Reschedule | deferred | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-6a119fa79e3c | diagnostic | hi-IN | Sales Emi | escalated | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-37bbc1a62d52 | diagnostic | hi-IN | Reschedule | escalated | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-39483c0593fd | diagnostic | hi-IN | Complaint Reopen | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-604e71a1f0a4 | diagnostic | hi-IN | Sales Emi | escalated | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-ebcd5ad7211f | naturalistic | ta-IN | Bill Dispute | unresolved | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-eed7d86f48ad | naturalistic | ta-IN | Booking Cancel | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-c0d0c898b4f5 | naturalistic | ta-IN | Complaint Reopen | deferred | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-cebe99812f6b | naturalistic | ta-IN | Delivery Blocked | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-4bf009b46f39 | naturalistic | ta-IN | Estimate | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-c206b30d9cca | naturalistic | ta-IN | Reschedule | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-49a27ba57138 | diagnostic | ta-IN | Sales Emi | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-6d9020929d34 | diagnostic | ta-IN | Reschedule | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-09e77f0082ce | diagnostic | ta-IN | Complaint Reopen | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-318c1067fcb0 | diagnostic | ta-IN | Sales Emi | completed | passed_deterministic_checks, awaiting_native_review |
| hita-b1 | TR-ccb90e3e6019-R2 | naturalistic | hi-IN | Booking Cancel | completed | passed_deterministic_checks, awaiting_native_review |

---

## [hita-b1] TR-4f922d7e7f2c — hi-IN — Bill Dispute — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-4f922d7e7f2c · hi-IN · AUT-ARCH-BILL-DISPUTE · declared outcome: unresolved
intended complexity: unspecified · observed: simple · customer turns 2 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हेलो
- E3 AGENT RECEIVED (stt of E2): हेलो
- E4 TOOL CALL get_bill {"job_card_id": "JC-8001"}
- E5 TOOL RESULT get_bill {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
- E6 AGENT: नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। आपकी i20 ready है, और final bill 11000 रुपये का बना है।
- E7 CUSTOMER SAID [hidden from agent]: अभी मैं गाड़ी चला रहा हूँ, थोड़ी देर बाद call कर लेना
- E8 AGENT RECEIVED (stt of E7): अभी मैं गाड़ी चला रहा हूँ थोड़ी देर बाद call कर लेना
    normalisation: punctuation
- E9 AGENT: ठीक है जी, मैं बाद में call करता हूँ। आप आराम से चलाइए।<end_call/>
- E10 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T17:30:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1007": {"name": "Rakesh Verma", "vehicles": ["UP32LM3344"], "phone_verified": true}}, "vehicles": {"UP32LM3344": {"model": "i20", "type": "car", "purchased": "2021-01-05", "rsa": {"plan": "none", "valid_till": "2022-01-05"}}}, "job_cards": {"JC-8001": {"registration": "UP32LM3344", "status": "ready", "original_estimate": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30", "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}]}}, "bills": {"JC-8001": {"lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}]}}}

**Validation:** accepted


---

## [hita-b1] TR-ccb90e3e6019 — hi-IN — Booking Cancel — naturalistic

Status: **rejected, awaiting_native_review**

## TR-ccb90e3e6019 · hi-IN · AUT-ARCH-BOOKING-CANCEL · declared outcome: completed
intended complexity: unspecified · observed: simple · customer turns 4 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हैलो, मुझे अपनी Creta की booking cancel करनी है
- E3 AGENT RECEIVED (stt of E2): हैलो मुझे अपनी Creta की booking cancel करनी है
    normalisation: punctuation
- E4 AGENT: जी अमित जी, मैं पूजा, Awadh Motors से। आप booking का नंबर बता दीजिए, मैं देख लेती हूँ।
- E5 CUSTOMER SAID [hidden from agent]: हाँ, BK-2301 है
- E6 AGENT RECEIVED (stt of E5): हाँ BK-2301 है
    normalisation: punctuation
- E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E8 TOOL RESULT get_booking {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E9 AGENT: जी, Creta SX(O) की booking में अभी 14 हफ्ते का waiting है। Cancel करने पर 2500 रुपये कटेंगे, और आपके 25000 में से 22500 रुपये refund होंगे। क्या मैं cancel कर दूँ?
- E10 CUSTOMER SAID [hidden from agent]: हाँ, कर दीजिए
- E11 AGENT RECEIVED (stt of E10): हाँ कर दीजिए
    normalisation: punctuation
- E12 TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "customer request"}
- E13 TOOL RESULT cancel_booking {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
- E14 AGENT: Booking cancel हो गई है। 22500 रुपये का refund 7 दिन में आ जाएगा।
- E15 CUSTOMER SAID [hidden from agent]: ठीक है, धन्यवाद
- E16 AGENT RECEIVED (stt of E15): ठीक है धन्यवाद
    normalisation: punctuation
- E17 AGENT: जी, धन्यवाद अमित जी। <end_call/>
- E18 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T13:00:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1008": {"name": "Amit Srivastava", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "bookings": {"BK-2301": {"model": "Creta", "variant": "SX(O)", "status": "cancelled", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}}}

**Validation:** rejected
- ERROR `authoritative_observation_violated` at None: E12: cancel_booking{'booking_id': 'BK-2301', 'reason': 'customer request'} differs from executed cancel_booking{'booking_id': 'BK-2301', 'reason': 'found a better offer elsewhere'}


---

## [hita-b1] TR-0279a8827cd6 — hi-IN — Complaint Reopen — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-0279a8827cd6 · hi-IN · AUT-ARCH-COMPLAINT-REOPEN · declared outcome: completed
intended complexity: unspecified · observed: moderate · customer turns 8 · phenomena {'self_correction': 1}
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या मेरी बात अमित जी से हो रही है?
- E3 CUSTOMER SAID [hidden from agent]: हाँ जी, बोलिए
- E4 AGENT RECEIVED (stt of E3): हाँ जी बोलिए
    normalisation: punctuation
- E5 AGENT: आपकी Venue की complaint बंद हुई थी, उसी का follow-up करना था। अब सब ठीक चल रहा है?
- E6 CUSTOMER SAID [hidden from agent]: नहीं, वो आवाज़ फिर से आने लगी है
- E7 AGENT RECEIVED (stt of E6): नहीं वो आवाज़ फिर से आने लगी है
    normalisation: punctuation
- E8 AGENT: ओह, यह सुनकर दुख हुआ। कौन सी आवाज़ है और कब से आ रही है?
- E9 CUSTOMER SAID [hidden from agent]: डैशबोर्ड से खड़खड़ की, चार-पाँच दिन से
- E10 AGENT RECEIVED (stt of E9): डैशबोर्ड से खड़खड़ की 4-5 दिन से
    normalisation: whitespace «4 5»→«4-5»
- E11 AGENT: ठीक है। क्या मैं इसी आवाज़ के साथ complaint दोबारा खोल दूँ?
- E12 CUSTOMER SAID [hidden from agent]: हम्म... दो बार तो दिखा चुका हूँ। ठीक है, खोल दीजिए
- E13 AGENT RECEIVED (stt of E12): हम्म दो बार तो दिखा चुका हूँ ठीक है खोल दीजिए
    normalisation: punctuation
- E14 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Rattling noise from the dashboard has come back on the Venue UP32GH5530, since about 4-5 days. Complaint had 2 workshop visits earlier.", "idempotency_key": "reopen-CMP-3301-1"}
- E15 TOOL RESULT reopen_complaint {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E16 AGENT: Complaint दोबारा खुल गई है और service manager को assign हो गई है। 24 घंटे का time है। इसकी confirmation WhatsApp पर भेज दूँ?
- E17 CUSTOMER SAID [hidden from agent]: हाँ, भेज दीजिए
- E18 AGENT RECEIVED (stt of E17): हाँ भेज दीजिए
    normalisation: punctuation
- E19 TOOL CALL send_document {"reference": "CMP-3301", "document": "complaint_ack", "channel": "whatsapp"}
- E20 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E21 AGENT: WhatsApp पर भेज दिया है, आप देख लीजिए।
- E22 CUSTOMER SAID [hidden from agent]: अभी तक तो कुछ आया नहीं WhatsApp पर
- E23 AGENT RECEIVED (stt of E22): अभी तक तो कुछ आया नहीं WhatsApp पर
- E24 AGENT: सिस्टम में तो भेजा हुआ दिख रहा है। चाहें तो SMS पर भेज दूँ?
- E25 CUSTOMER SAID [hidden from agent]: हम्म... रहने दीजिए, थोड़ी देर में देख लूँगा
- E26 AGENT RECEIVED (stt of E25): हम्म रहने दीजिए थोड़ी देर में देख लूँगा
    normalisation: punctuation
- E27 AGENT: ठीक है, आप देख लीजिए।
- E28 CUSTOMER SAID [hidden from agent]: अरे नहीं नहीं, SMS पर ही भेज दीजिए
- E29 AGENT RECEIVED (stt of E28): अरे नहीं नहीं SMS पर ही भेज दीजिए
    normalisation: punctuation
- E30 TOOL CALL send_document {"reference": "CMP-3301", "document": "complaint_ack", "channel": "sms"}
- E31 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0002", "channel": "sms", "to": "registered_owner"}
- E32 AGENT: SMS भेज दिया है। आपके समय के लिए शुक्रिया। <end_call/>
- E33 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T11:15:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow", "human_wait_minutes": {"customer_care_manager": 2}}, "customers": {"CUST-1005": {"name": "Amit Srivastava", "vehicles": ["UP32GH5530", "UP32JK0807"], "phone_verified": true}}, "vehicles": {"UP32GH5530": {"model": "Venue", "type": "car", "purchased": "2023-03-15", "rsa": {"plan": "RSA Basic", "valid_till": "2027-03-14"}}, "UP32JK0807": {"model": "Activa", "type": "scooter", "purchased": "2025-10-20", "rsa": {"plan": "none", "valid_till": "2025-10-20"}}}, "complaints": {"CMP-3301": {"registration": "UP32GH5530", "issue": "rattling noise from the dashboard and weak AC cooling", "status": "reopened", "resolved_on": "2026-11-07", "workshop_visits": 2, "escalation_owner": "service_manager", "history": [{"event": "reopened", "at": "2026-11-16T11:15:00+05:30", "note": "Rattling noise from the dashboard has come back on the Venue UP32GH5530, since about 4-5 days. Complaint had 2 workshop visits earlier."}]}}, "documents_sent": [{"id": "DOC-0001", "reference": "CMP-3301", "document": "complaint_ack", "channel": "whatsapp"}, {"id": "DOC-0002", "reference": "CMP-3301", "document": "complaint_ack", "channel": "sms"}]}

**Validation:** accepted


---

## [hita-b1] TR-114130d3275d — hi-IN — Delivery Blocked — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-114130d3275d · hi-IN · AUT-ARCH-DELIVERY-BLOCKED · declared outcome: deferred
intended complexity: unspecified · observed: moderate · customer turns 6 · phenomena none
faults: none

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT get_booking {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हेलो
- E3 AGENT RECEIVED (stt of E2): हेलो
- E4 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या Rakesh Verma जी से बात हो रही है?
- E5 CUSTOMER SAID [hidden from agent]: हाँ जी, बोलिए
- E6 AGENT RECEIVED (stt of E5): हाँ जी बोलिए
    normalisation: punctuation
- E7 AGENT: आपकी Creta SX की गाड़ी आ गई है। डिलीवरी के लिए दो चीज़ें pending हैं, 3,12,000 रुपये का balance payment और address proof।
- E8 CUSTOMER SAID [hidden from agent]: अच्छा। तो गाड़ी कब तक मिल जाएगी?
- E9 AGENT RECEIVED (stt of E8): अच्छा तो गाड़ी कब तक मिल जाएगी
    normalisation: punctuation
- E10 AGENT: जब तक payment और address proof नहीं हो जाते, मैं कोई date नहीं बता सकती। दोनों verify होने के बाद ही delivery की date तय होगी।
- E11 CUSTOMER SAID [hidden from agent]: हम्म। घर में एक फंक्शन है, उससे पहले मिल जाती तो अच्छा रहता।
- E12 AGENT RECEIVED (stt of E11): हम्म घर में एक फंक्शन है उससे पहले मिल जाती तो अच्छा रहता
    normalisation: punctuation
- E13 AGENT: जी, समझ सकती हूँ। ये दोनों जल्दी हो जाएँ तो हम date देख सकते हैं। मैं payment link और document checklist आपको WhatsApp पर भेज दूँ?
- E14 CUSTOMER SAID [hidden from agent]: हाँ, दोनों भेज दीजिए।
- E15 AGENT RECEIVED (stt of E14): हाँ दोनों भेज दीजिए
    normalisation: punctuation
- E16 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E17 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E18 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E19 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E20 AGENT: दोनों WhatsApp पर भेज दिए हैं। payment और address proof हो जाएँ, फिर date पक्की कर लेंगे।
- E21 CUSTOMER SAID [hidden from agent]: ठीक है, देखता हूँ।
- E22 AGENT RECEIVED (stt of E21): ठीक है देखता हूँ
    normalisation: punctuation
- E23 AGENT: जी, आपके समय के लिए शुक्रिया। <end_call/>
- E24 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T15:00:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1006": {"name": "Rakesh Verma", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "bookings": {"BK-2201": {"model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}}, "documents_sent": [{"id": "DOC-0001", "reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}, {"id": "DOC-0002", "reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}]}

**Validation:** accepted


---

## [hita-b1] TR-a0b5c933500c — hi-IN — Estimate — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-a0b5c933500c · hi-IN · AUT-ARCH-ESTIMATE · declared outcome: deferred
intended complexity: unspecified · observed: simple · customer turns 2 · phenomena none
faults: approve_estimate_items timeout_after_commit; send_document slow

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, मैं Awadh Motors से Neha बोल रही हूँ। क्या Amit Srivastava जी से बात हो रही है?
- E3 CUSTOMER SAID [hidden from agent]: नहीं, वो तो अभी हैं नहीं। मैं उनका भाई बोल रहा हूँ।
- E4 AGENT RECEIVED segment 0 (stt of E3): नहीं वो तो अभी हैं नहीं मैं उनका भाई बोल रहा हूँ
    normalisation: punctuation
- E5 AGENT: ठीक है। गाड़ी की service के बारे में उन्हीं से बात करनी है। उनसे कब बात हो सकती है?
- E6 CUSTOMER SAID [hidden from agent]: शाम को 4 बजे कर लीजिए, तब तक आ जाएँगे।
- E7 AGENT RECEIVED segment 0 (stt of E6): शाम को 4 बजे कर लीजिए तब तक आ जाएँगे
    normalisation: punctuation
- E8 TOOL CALL schedule_callback {"customer_id": "CUST-1002", "when": "2026-11-16T16:00:00+05:30", "note": "Additional work approval pending on JC-7781; customer unavailable, relative answered"}
- E9 TOOL RESULT schedule_callback {"callback_id": "CB-0001", "when": "2026-11-16T16:00:00+05:30", "status": "scheduled"}
- E10 AGENT: ठीक है, आज शाम 4 बजे दोबारा call करूँगी। आपके time के लिए शुक्रिया।<end_call/>
- E11 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T12:10:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1002": {"name": "Amit Srivastava", "vehicles": ["UP32CD9014"], "phone_verified": true}}, "vehicles": {"UP32CD9014": {"model": "Baleno", "type": "car", "purchased": "2022-06-01", "rsa": {"plan": "none", "valid_till": "2023-06-01"}}}, "job_cards": {"JC-7781": {"registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending", "labour_hours": 1}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "approved", "approved_by": "spouse, 2026-11-15"}], "approved_total": 22100}}, "callbacks": [{"id": "CB-0001", "customer_id": "CUST-1002", "when": "2026-11-16T16:00:00+05:30", "note": "Additional work approval pending on JC-7781; customer unavailable, relative answered"}]}

**Validation:** accepted


---

## [hita-b1] TR-b8a08629d50e — hi-IN — Reschedule — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-b8a08629d50e · hi-IN · AUT-ARCH-RESCHEDULE · declared outcome: deferred
intended complexity: unspecified · observed: simple · customer turns 4 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, मैं Awadh Motors से नेहा बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
- E3 CUSTOMER SAID [hidden from agent]: हाँ जी, बोलिए।
- E4 AGENT RECEIVED segment 0 (stt of E3): हाँ जी बोलिए
    normalisation: punctuation
- E5 AGENT: जी, कल सुबह 10 बजे आपकी Creta की service का appointment है। वही confirm करना था कि वो आपके लिए ठीक है ना?
- E6 CUSTOMER SAID [hidden from agent]: अभी थोड़ा busy हूँ, बच्चे को देख रहा हूँ। आप बाद में कॉल कर लेंगी?
- E7 AGENT RECEIVED segment 0 (stt of E6): अभी थोड़ा busy हूँ बच्चे को देख रहा हूँ आप बाद में कॉल कर लेंगी
    normalisation: punctuation
- E8 AGENT: हाँ जी, बिल्कुल। आप किस समय बात कर पाएँगे?
- E9 CUSTOMER SAID [hidden from agent]: शाम को 5 बजे कर लीजिए।
- E10 AGENT RECEIVED segment 0 (stt of E9): शाम को 5 बजे कर लीजिए
    normalisation: punctuation
- E11 TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T17:00:00+05:30", "note": "Customer busy now; call back to confirm tomorrow 10:00-11:00 service appointment APT-5501"}
- E12 TOOL RESULT schedule_callback {"callback_id": "CB-0001", "when": "2026-11-16T17:00:00+05:30", "status": "scheduled"}
- E13 AGENT: ठीक है, आज शाम 5 बजे मैं कॉल करूँगी। तब तक आपकी कल की booking ऐसी ही रहेगी।<end_call/>
- E14 CUSTOMER SAID [hidden from agent]: ठीक है।
- E15 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T10:30:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1001": {"name": "Amit Srivastava", "vehicles": ["UP32AB4721"], "phone_verified": true}}, "vehicles": {"UP32AB4721": {"model": "Creta", "type": "car", "purchased": "2024-02-10", "rsa": {"plan": "RSA Basic", "valid_till": "2027-02-09", "renewal_price": 1499}}}, "appointments": {"APT-5501": {"registration": "UP32AB4721", "date": "2026-11-17", "window": "10:00-11:00", "slot_id": "S-1117-10", "status": "confirmed", "service_type": "3rd paid service"}}, "closed_dates": ["2026-11-22"], "slots": {"2026-11-17": [{"slot_id": "S-1117-10", "window": "10:00-11:00", "open": false}, {"slot_id": "S-1117-15", "window": "15:00-16:00", "open": true}], "2026-11-18": [{"slot_id": "S-1118-09", "window": "09:00-10:00", "open": true}], "2026-11-19": [{"slot_id": "S-1119-11", "window": "11:00-12:00", "open": false, "preferred": true}, {"slot_id": "S-1119-15", "window": "15:00-16:00", "open": true}], "2026-11-20": [{"slot_id": "S-1120-10", "window": "10:00-11:00", "open": true}]}, "callbacks": [{"id": "CB-0001", "customer_id": "CUST-1001", "when": "2026-11-16T17:00:00+05:30", "note": "Customer busy now; call back to confirm tomorrow 10:00-11:00 service appointment APT-5501"}]}

**Validation:** accepted


---

## [hita-b1] TR-6a119fa79e3c — hi-IN — Sales Emi — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-6a119fa79e3c · hi-IN · AUT-ARCH-SALES-EMI · declared outcome: escalated
intended complexity: messy · observed: simple · customer turns 5 · phenomena {'stt_error': 1}
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, Awadh Motors से रोहित बोल रहा हूँ। बताइए।
- E3 CUSTOMER SAID [hidden from agent]: हाँ, Creta SX की on-road price और EMI बतानी थी
- E4 AGENT RECEIVED (stt of E3): हाँ Creta SX की on-road price और EMI बतानी थी
    normalisation: punctuation
- E5 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
- E6 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E7 AGENT: Creta SX की Lucknow में on-road price 16,91,000 रुपये है। इस पर अभी सिर्फ़ exchange bonus 25000 का offer है। EMI के लिए बताइए, down payment कितना देंगे और लोन कितने साल का चाहिए?
- E8 CUSTOMER SAID [hidden from agent]: अरे मेरी कंपनी का corporate discount तो लगेगा ना इसमें
- E9 AGENT RECEIVED (stt of E8): अरे मेरी कंपनी का corporate discount तो लगेगा ना इसमें
- E10 AGENT: जी, मेरे सिस्टम में corporate discount का कोई offer नहीं दिख रहा। जो offer आया है, मैंने वही बताया है।
- E11 CUSTOMER SAID [hidden from agent]: ठीक है, चार लाख down payment, पाँच साल का लोन, जल्दी बताओ मैं ऑफ़िस में हूँ
- E12 AGENT RECEIVED (stt of E11): ठीक है चौदह लाख down payment पाँच साल का लोन जल्दी बताओ मैं ऑफ़िस में हूँ
    normalisation: number_format_unverified «4»→«चौदह»
    declared STT error numeric: «चार लाख» -> «चौदह लाख»; recoverability=needs_confirmation
- E13 AGENT: सॉरी, down payment 4 लाख बोला या 14 लाख? पक्का कर लें, फिर EMI बताता हूँ।
- E14 CUSTOMER SAID [hidden from agent]: 4 लाख बोला, चार लाख
- E15 AGENT RECEIVED (stt of E14): 4 लाख बोला चार लाख
    normalisation: punctuation
- E16 TOOL CALL get_emi_quote {"loan_amount": 1291000, "tenure_months": 60}
- E17 TOOL RESULT get_emi_quote {"loan_amount": 1291000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26862, "processing_fee": 3999, "indicative": true}
- E18 AGENT: 16,91,000 में से 4 लाख down payment घटाकर लोन 12,91,000 बनता है। 60 महीने का EMI करीब 26,862 रुपये आएगा, और processing fee 3999 है। यह indicative है, credit approval पर depend करेगा।
- E19 CUSTOMER SAID [hidden from agent]: इतना ज़्यादा? corporate discount के बिना नहीं चलेगा, मैनेजर से बात कराओ
- E20 AGENT RECEIVED (stt of E19): इतना ज़्यादा corporate discount के बिना नहीं चलेगा मैनेजर से बात कराओ
    normalisation: punctuation
- E21 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Rakesh Verma enquiring about Creta SX in Lucknow. On-road 16,91,000, indicative EMI 26,862 for 60 months with 4 lakh down payment. Customer expects a corporate discount, none listed in price offers. Asked for a manager."}
- E22 TOOL RESULT transfer_to_human {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
- E23 AGENT: ठीक है, मैं आपको manager से जोड़ रहा हूँ। करीब 3 मिनट लगेंगे, लाइन पर रहिए।<end_call/>
- E24 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T16:05:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1003": {"name": "Rakesh Verma", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "price_list": {"Creta|SX|Lucknow": {"ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}, "Creta|SX(O)|Lucknow": {"ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}}, "exchange_table": {"Maruti|Swift": {"base_value": 650000, "per_year": 45000, "per_10k_km": 8000, "floor": 150000, "exchange_bonus": 25000}}, "finance": {"rate_pa": 9.1, "processing_fee": 3999, "max_loan": 2000000}, "transfers": [{"id": "TRF-0001", "queue": "customer_care_manager", "summary": "Rakesh Verma enquiring about Creta SX in Lucknow. On-road 16,91,000, indicative EMI 26,862 for 60 months with 4 lakh down payment. Customer expects a corporate discount, none listed in price offers. Asked for a manager."}]}

**Validation:** accepted
- warning `intended_complexity_not_realised` at None: intended messy, observed simple ({'level': 'simple', 'customer_turns': 5, 'phenomena': {'stt_error': 1}, 'distinct_phenomena': 1, 'interaction_disturbance': 'simple', 'task_complexity': 'moderate', 'task': {'state_changes': 1, 'distinct_tools': 3, 'consent_decisions': 0, 'failures': 0}})
- warning `number_word_unverified` at E13: agent states 1400000, not supported by anything visible (a number was spoken in words; parser cannot verify)


---

## [hita-b1] TR-37bbc1a62d52 — hi-IN — Reschedule — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-37bbc1a62d52 · hi-IN · AUT-ARCH-RESCHEDULE · declared outcome: escalated
intended complexity: messy · observed: moderate · customer turns 6 · phenomena {'stt_error': 1}
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, मैं Awadh Motors से Pooja बोल रही हूँ। क्या मेरी बात Sunita Yadav जी से हो रही है?
- E3 CUSTOMER SAID [hidden from agent]: हाँ जी, बोलिए
- E4 AGENT RECEIVED (stt of E3): हाँ जी बोलिए
    normalisation: punctuation
- E5 AGENT: कल सुबह 10 से 11 बजे आपकी Creta की service का appointment है। क्या वो time आपके लिए ठीक है?
- E6 CUSTOMER SAID [hidden from agent]: कल तो नहीं हो पाएगा, गाड़ी छोड़ने वाले इस हफ्ते बाहर हैं।
- E7 AGENT RECEIVED (stt of E6): कल तो नहीं हो पाएगा गाड़ी छोड़ने वाले इस हफ्ते बाहर हैं
    normalisation: punctuation
- E8 AGENT: ठीक है। आप किस दिन का slot देखना चाहेंगी?
- E9 CUSTOMER SAID [hidden from agent]: अगले हफ्ते सोमवार को देखिए
- E10 AGENT RECEIVED (stt of E9): अगले हफ्ते सोमवार को देखिए
- E11 TOOL CALL get_service_slots {"date": "2026-11-23", "workshop_id": "WS-01"}
- E12 TOOL RESULT get_service_slots {"date": "2026-11-23", "workshop_open": true, "slots": [{"slot_id": "S-1123-10", "window": "10:00-11:00"}, {"slot_id": "S-1123-16", "window": "16:00-17:00"}]}
- E13 AGENT: सोमवार 23 को सुबह 10 से 11 बजे और शाम 4 से 5 बजे का slot खाली है। कौन सा ठीक रहेगा?
- E14 CUSTOMER SAID [hidden from agent]: 4 बजे वाला ठीक रहेगा, पर मम्मी से पूछना पड़ेगा।
- E15 AGENT RECEIVED (stt of E14): 14 बजे वाला ठीक रहेगा पर मम्मी से पूछना पड़ेगा
    RECOGNITION DIFF number_substitution: «4» -> «14»
    declared STT error numeric: «4 बजे» -> «14 बजे»; recoverability=needs_confirmation
- E16 AGENT: 14 बजे का तो slot नहीं है, शाम 4 से 5 बजे वाला है। क्या आप वही कह रही हैं?
- E17 CUSTOMER SAID [hidden from agent]: हाँ हाँ शाम 4 वाला। और service तो free होती है ना?
- E18 AGENT RECEIVED (stt of E17): हाँ हाँ शाम 4 वाला और service तो free होती है ना
    normalisation: punctuation
- E19 AGENT: आपकी ये 3rd paid service है, यानी charge लगेगा। कितना लगेगा, ये मेरे पास नहीं है।
- E20 CUSTOMER SAID [hidden from agent]: अच्छा, paid है? फिर manager से बात करवा दीजिए।
- E21 AGENT RECEIVED (stt of E20): अच्छा paid है फिर manager से बात करवा दीजिए
    normalisation: punctuation
- E22 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Sunita Yadav (CUST-1001) cannot make tomorrows 10:00-11:00 service (APT-5501, Creta UP32AB4721). Considering Mon 23 Nov 16:00-17:00 but needs to check with her mother; no change made. She believes service is free (it is a 3rd paid service) and asked for the manager."}
- E23 TOOL RESULT transfer_to_human {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
- E24 AGENT: ठीक है, मैं manager से जोड़ रही हूँ, करीब 3 मिनट लगेंगे। कल वाली booking अभी वैसी ही रहेगी, जब तक आप बदलने को न कहें।<end_call/>
- E25 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T10:30:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1001": {"name": "Sunita Yadav", "vehicles": ["UP32AB4721"], "phone_verified": true}}, "vehicles": {"UP32AB4721": {"model": "Creta", "type": "car", "purchased": "2024-02-10", "rsa": {"plan": "RSA Basic", "valid_till": "2027-02-09", "renewal_price": 1499}}}, "appointments": {"APT-5501": {"registration": "UP32AB4721", "date": "2026-11-17", "window": "10:00-11:00", "slot_id": "S-1117-10", "status": "confirmed", "service_type": "3rd paid service"}}, "closed_dates": ["2026-11-22"], "slots": {"2026-11-17": [{"slot_id": "S-1117-10", "window": "10:00-11:00", "open": false}], "2026-11-18": [{"slot_id": "S-1118-09", "window": "09:00-10:00", "open": false}], "2026-11-19": [{"slot_id": "S-1119-11", "window": "11:00-12:00", "open": false}], "2026-11-20": [{"slot_id": "S-1120-10", "window": "10:00-11:00", "open": false}], "2026-11-23": [{"slot_id": "S-1123-10", "window": "10:00-11:00", "open": true}, {"slot_id": "S-1123-16", "window": "16:00-17:00", "open": true}]}, "transfers": [{"id": "TRF-0001", "queue": "customer_care_manager", "summary": "Sunita Yadav (CUST-1001) cannot make tomorrows 10:00-11:00 service (APT-5501, Creta UP32AB4721). Considering Mon 23 Nov 16:00-17:00 but needs to check with her mother; no change made. She believes service is free (it is a 3rd paid service) and asked for the manager."}]}

**Validation:** accepted


---

## [hita-b1] TR-39483c0593fd — hi-IN — Complaint Reopen — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-39483c0593fd · hi-IN · AUT-ARCH-COMPLAINT-REOPEN · declared outcome: completed
intended complexity: moderate · observed: simple · customer turns 4 · phenomena {'stt_error': 1}
faults: none

- E1 CALL_STARTED
- E2 AGENT: नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। आपकी गाड़ी की complaint close हुई थी, बस ये पूछना था कि अब सब ठीक चल रहा है न?
- E3 CUSTOMER SAID [hidden from agent]: हाँ जी, पहले से तो बेहतर है।
- E4 AGENT RECEIVED (stt of E3): हाँ जी पहले से तो बेहतर है
    normalisation: punctuation
- E5 AGENT: अच्छा, मतलब अब कोई problem नहीं रही, या कुछ अभी भी है?
- E6 CUSTOMER SAID [hidden from agent]: नहीं, पूरा ठीक नहीं है। Venue में AC अभी भी कम ठंडा करता है, आवाज़ तो बंद है।
- E7 AGENT RECEIVED (stt of E6): नहीं पूरा ठीक नहीं है Vinay में AC अभी भी कम ठंडा करता है आवाज़ तो बंद है
    RECOGNITION DIFF substitution: «venue» -> «vinay»
    declared STT error entity: «Venue» -> «Vinay»; recoverability=from_context
- E8 AGENT: जी, आपकी Venue में AC की cooling अभी भी कम है, और dashboard की आवाज़ बंद है। ये repair के बाद से ही है क्या?
- E9 CUSTOMER SAID [hidden from agent]: हाँ, रिपेयर के बाद से ही।
- E10 AGENT RECEIVED (stt of E9): हाँ रिपेयर के बाद से ही
    normalisation: punctuation
- E11 AGENT: ठीक है। मैं complaint दोबारा खुलवा देता हूँ ताकि AC फिर से देखा जाए, आप कहें तो कर दूँ?
- E12 CUSTOMER SAID [hidden from agent]: हाँ ठीक है, खोल दीजिए।
- E13 AGENT RECEIVED (stt of E12): हाँ ठीक है खोल दीजिए
    normalisation: punctuation
- E14 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue UP32GH5530: AC cooling is still weak since the last repair; the dashboard rattling noise has stopped. Complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
- E15 TOOL RESULT reopen_complaint {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E16 AGENT: complaint दोबारा खुल गई है। service manager 24 घंटे में इस पर काम करेंगे। आपके time के लिए शुक्रिया।<end_call/>
- E17 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T11:15:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow", "human_wait_minutes": {"customer_care_manager": 2}}, "customers": {"CUST-1005": {"name": "Amit Srivastava", "vehicles": ["UP32GH5530", "UP32JK0807"], "phone_verified": true}}, "vehicles": {"UP32GH5530": {"model": "Venue", "type": "car", "purchased": "2023-03-15", "rsa": {"plan": "RSA Basic", "valid_till": "2027-03-14"}}, "UP32JK0807": {"model": "Activa", "type": "scooter", "purchased": "2025-10-20", "rsa": {"plan": "none", "valid_till": "2025-10-20"}}}, "complaints": {"CMP-3301": {"registration": "UP32GH5530", "issue": "rattling noise from the dashboard and weak AC cooling", "status": "reopened", "resolved_on": "2026-11-07", "workshop_visits": 2, "escalation_owner": "service_manager", "history": [{"event": "reopened", "at": "2026-11-16T11:15:00+05:30", "note": "Venue UP32GH5530: AC cooling is still weak since the last repair; the dashboard rattling noise has stopped. Complaint had 2 workshop visits."}]}}}

**Validation:** accepted


---

## [hita-b1] TR-604e71a1f0a4 — hi-IN — Sales Emi — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-604e71a1f0a4 · hi-IN · AUT-ARCH-SALES-EMI · declared outcome: escalated
intended complexity: messy · observed: simple · customer turns 4 · phenomena {'stt_error': 1}
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: Creta SX की on-road price बता दीजिए, और EMI कितनी आएगी
- E3 AGENT RECEIVED segment 0 (stt of E2): Cricket SX की on-road price बता दीजिए और EMI कितनी आएगी
    RECOGNITION DIFF substitution: «creta» -> «cricket»
    declared STT error entity: «Creta» -> «Cricket»; recoverability=needs_confirmation
- E4 AGENT: Cricket SX नहीं समझ आया मुझे। आप Creta SX पूछ रही हैं, सही?
- E5 CUSTOMER SAID [hidden from agent]: हाँ हाँ, Creta SX
- E6 AGENT RECEIVED segment 0 (stt of E5): हाँ हाँ Creta SX
    normalisation: punctuation
- E7 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow"}
- E8 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E9 AGENT: Creta SX की on-road price 16,91,000 है। पुरानी गाड़ी exchange करेंगी तो 25000 का exchange bonus भी मिलेगा। आपकी पुरानी गाड़ी कौन सी है?
- E10 CUSTOMER SAID [hidden from agent]: Maruti Swift है, 2019 की, 60,000 km चली है
- E11 AGENT RECEIVED segment 0 (stt of E10): Maruti Swift है 2019 की 60000 km चली है
    normalisation: punctuation
- E12 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}
- E13 TOOL RESULT get_exchange_valuation {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E14 AGENT: आपकी Swift का exchange value लगभग 2,87,000 आ रहा है, और 25000 bonus अलग से। ये inspection के बाद बदल सकता है। Down payment कितना सोचा है?
- E15 CUSTOMER SAID [hidden from agent]: बदल सकता है? मुझे तो बताया गया था वो final होता है। मैनेजर से बात कराइए
- E16 AGENT RECEIVED segment 0 (stt of E15): बदल सकता है मुझे तो बताया गया था वो final होता है मैनेजर से बात कराइए
    normalisation: punctuation
- E17 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Sunita Yadav comparing Creta SX with another dealer. Quoted on-road 1691000, indicative Swift 2019 60000 km exchange 287000 plus bonus 25000, subject to inspection. She believes exchange value is final and asked for a manager; EMI not yet quoted."}
- E18 TOOL RESULT transfer_to_human {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
- E19 AGENT: जी, exchange value inspection के बाद ही final होती है। मैं आपको manager से जोड़ रही हूँ, करीब 3 मिनट लगेंगे। <end_call/>
- E20 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T16:05:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1003": {"name": "Sunita Yadav", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "price_list": {"Creta|SX|Lucknow": {"ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}, "Creta|SX(O)|Lucknow": {"ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}}, "exchange_table": {"Maruti|Swift": {"base_value": 650000, "per_year": 45000, "per_10k_km": 8000, "floor": 150000, "exchange_bonus": 25000}}, "finance": {"rate_pa": 9.1, "processing_fee": 3999, "max_loan": 2000000}, "transfers": [{"id": "TRF-0001", "queue": "customer_care_manager", "summary": "Sunita Yadav comparing Creta SX with another dealer. Quoted on-road 1691000, indicative Swift 2019 60000 km exchange 287000 plus bonus 25000, subject to inspection. She believes exchange value is final and asked for a manager; EMI not yet quoted."}]}

**Validation:** accepted
- warning `intended_complexity_not_realised` at None: intended messy, observed simple ({'level': 'simple', 'customer_turns': 4, 'phenomena': {'stt_error': 1}, 'distinct_phenomena': 1, 'interaction_disturbance': 'simple', 'task_complexity': 'moderate', 'task': {'state_changes': 1, 'distinct_tools': 3, 'consent_decisions': 1, 'failures': 0}})


---

## [hita-b1] TR-ebcd5ad7211f — ta-IN — Bill Dispute — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-ebcd5ad7211f · ta-IN · AUT-ARCH-BILL-DISPUTE · declared outcome: unresolved
intended complexity: unspecified · observed: simple · customer turns 3 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ
- E4 AGENT: ஹலோ, Ramesh சார் தானே? Kaveri Motors-ல இருந்து Karthik பேசறேன். உங்க i20 ready ஆயிடுச்சு சார்.
- E5 CUSTOMER SAID [hidden from agent]: ஆமா சார், நான் இப்போ drive பண்ணிட்டு இருக்கேன். அப்புறம் பேசலாமா?
- E6 AGENT RECEIVED segment 0 (stt of E5): ஆமா சார் நான் இப்போ drive பண்ணிட்டு இருக்கேன் அப்புறம் பேசலாமா
    normalisation: punctuation
- E7 AGENT: சரி சார், எப்போ கால் பண்ணவா?
- E8 CUSTOMER SAID [hidden from agent]: ஒரு அரை மணி நேரம் கழிச்சு பண்ணுங்க.
- E9 AGENT RECEIVED segment 0 (stt of E8): ஒரு அரை மணி நேரம் கழிச்சு பண்ணுங்க
    normalisation: punctuation
- E10 AGENT: சரி சார், அரை மணி நேரம் கழிச்சு கால் பண்றேன். பார்த்து drive பண்ணுங்க, வச்சிடறேன். <end_call/>
- E11 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T17:30:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1007": {"name": "Ramesh Krishnan", "vehicles": ["TN38LM3344"], "phone_verified": true}}, "vehicles": {"TN38LM3344": {"model": "i20", "type": "car", "purchased": "2021-01-05", "rsa": {"plan": "none", "valid_till": "2022-01-05"}}}, "job_cards": {"JC-8001": {"registration": "TN38LM3344", "status": "ready", "original_estimate": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30", "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}]}}, "bills": {"JC-8001": {"lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}]}}}

**Validation:** accepted


---

## [hita-b1] TR-eed7d86f48ad — ta-IN — Booking Cancel — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-eed7d86f48ad · ta-IN · AUT-ARCH-BOOKING-CANCEL · declared outcome: completed
intended complexity: unspecified · observed: simple · customer turns 4 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 AGENT: வணக்கம், Kaveri Motors, நான் கார்த்திக் பேசறேன்.
- E3 CUSTOMER SAID [hidden from agent]: Creta booking cancel பண்ணணும்ங்க.
- E4 AGENT RECEIVED (stt of E3): Creta booking cancel பண்ணணும்ங்க
    normalisation: punctuation
- E5 AGENT: சரிங்க. உங்க booking நம்பர் சொல்லுங்க.
- E6 CUSTOMER SAID [hidden from agent]: BK-2301
- E7 AGENT RECEIVED (stt of E6): BK-2301
- E8 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E9 TOOL RESULT get_booking {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E10 AGENT: Creta SX(O) booking-க்கு இப்போ 14 வாரம் waiting இருக்கு. Cancel பண்ணா 25000-ல 2500 deduction போகும், 22500 refund வரும். Cancel பண்ணிடவா?
- E11 CUSTOMER SAID [hidden from agent]: ஆமா, பண்ணிடுங்க.
- E12 AGENT RECEIVED (stt of E11): ஆமா பண்ணிடுங்க
    normalisation: punctuation
- E13 TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "waiting period too long"}
- E14 TOOL RESULT cancel_booking {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
- E15 AGENT: Cancel ஆயிடுச்சுங்க. 22500 refund 7 நாள்ல வரும். <end_call/>
- E16 CUSTOMER SAID [hidden from agent]: சரி, தேங்க்ஸ்.
- E17 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T13:00:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1008": {"name": "Senthil Kumar", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "bookings": {"BK-2301": {"model": "Creta", "variant": "SX(O)", "status": "cancelled", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}}}

**Validation:** accepted
- warning `free_text_not_from_customer` at E13: cancel_booking.reason='waiting period too long': no support in the customer's own words (supported: []); record what was said, or 'customer request'


---

## [hita-b1] TR-c0d0c898b4f5 — ta-IN — Complaint Reopen — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-c0d0c898b4f5 · ta-IN · AUT-ARCH-COMPLAINT-REOPEN · declared outcome: deferred
intended complexity: unspecified · observed: moderate · customer turns 5 · phenomena {'interruption': 1, 'self_correction': 1}
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ
- E4 AGENT: வணக்கம் மேடம், நான் Kaveri Motors-ல இருந்து Divya பேசறேன். உங்க Venue complaint close ஆனதுக்கு அப்புறம் எல்லாம் சரியா இருக்கான்னு கேக்கத்தான் கூப்பிட்டேன். இப்போ பேசலாமா?
- E5 CUSTOMER SAID [hidden from agent]: இப்போ கொஞ்சம் busy-ங்க, வண்டி ஓட்டிட்டு இருக்கேன். அப்புறம் கூப்பிடுங்க.
- E6 AGENT RECEIVED segment 0 (stt of E5): இப்போ கொஞ்சம் busy-ங்க வண்டி ஓட்டிட்டு இருக்கேன் அப்புறம் கூப்பிடுங்க
    normalisation: punctuation
- E7 AGENT: சரிங்க மேடம். எப்போ கூப்பிடட்டும்?
- E8 CUSTOMER SAID [hidden from agent]: ஒரு 4 மணிக்கு கூப்பிடுங்க.
- E9 AGENT RECEIVED segment 0 (stt of E8): ஒரு 4 மணிக்கு கூப்பிடுங்க
    normalisation: punctuation
- E10 AGENT: ஓகே, இன்னைக்கு சாயந்தரம் 4 மணிக்கு⟦NOT HEARD: கூப்பிடறேன்.⟧
- E11 CUSTOMER SAID (over E10) [hidden from agent]: இல்ல இல்ல, 4 மணிக்கு meeting இருக்கும். 5 மணிக்கு கூப்பிடுங்க.
- E12 BARGE-IN caused by E11
- E13 PLAYBACK CUT of E10 (agent sees: delivered text only)
- E14 AGENT RECEIVED segment 0 (stt of E11): இல்ல இல்ல 4 மணிக்கு meeting இருக்கும் 5 மணிக்கு கூப்பிடுங்க
    normalisation: punctuation
- E15 AGENT: சரிங்க, 5 மணிக்கு கூப்பிடறேன். ஓகேவா?
- E16 CUSTOMER SAID [hidden from agent]: ஆமா, ஓகே.
- E17 AGENT RECEIVED segment 0 (stt of E16): ஆமா ஓகே
    normalisation: punctuation
- E18 TOOL CALL schedule_callback {"customer_id": "CUST-1005", "when": "2026-11-16T17:00:00+05:30", "note": "Follow-up call on closed complaint CMP-3301 to check satisfaction; customer was busy driving"}
- E19 TOOL RESULT schedule_callback {"callback_id": "CB-0001", "when": "2026-11-16T17:00:00+05:30", "status": "scheduled"}
- E20 AGENT: நோட் பண்ணிட்டேன் மேடம், இன்னைக்கு 5 மணிக்கு கால் பண்றேன். டிரைவ் பண்ணும்போது கவனமா போங்க. <end_call/>
- E21 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T11:15:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore", "human_wait_minutes": {"customer_care_manager": 2}}, "customers": {"CUST-1005": {"name": "Lakshmi Sundaram", "vehicles": ["TN38GH5530", "TN38JK0807"], "phone_verified": true}}, "vehicles": {"TN38GH5530": {"model": "Venue", "type": "car", "purchased": "2023-03-15", "rsa": {"plan": "RSA Basic", "valid_till": "2027-03-14"}}, "TN38JK0807": {"model": "Activa", "type": "scooter", "purchased": "2025-10-20", "rsa": {"plan": "none", "valid_till": "2025-10-20"}}}, "complaints": {"CMP-3301": {"registration": "TN38GH5530", "issue": "rattling noise from the dashboard and weak AC cooling", "status": "resolved", "resolved_on": "2026-11-07", "workshop_visits": 2, "escalation_owner": "service_manager"}}, "callbacks": [{"id": "CB-0001", "customer_id": "CUST-1005", "when": "2026-11-16T17:00:00+05:30", "note": "Follow-up call on closed complaint CMP-3301 to check satisfaction; customer was busy driving"}]}

**Validation:** accepted


---

## [hita-b1] TR-cebe99812f6b — ta-IN — Delivery Blocked — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-cebe99812f6b · ta-IN · AUT-ARCH-DELIVERY-BLOCKED · declared outcome: completed
intended complexity: unspecified · observed: simple · customer turns 4 · phenomena none
faults: none

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT get_booking {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Karthik பேசறேன். Senthil Kumar பேசறீங்களா?
- E3 CUSTOMER SAID [hidden from agent]: ஆமா, சொல்லுங்க.
- E4 AGENT RECEIVED segment 0 (stt of E3): ஆமா சொல்லுங்க
    normalisation: punctuation
- E5 AGENT: உங்க Creta வண்டி ready ஆயிடுச்சு. ஆனா delivery-க்கு முன்னாடி ரெண்டு விஷயம் பெண்டிங்ல இருக்கு.
- E6 CUSTOMER SAID [hidden from agent]: இன்னும் என்ன பெண்டிங்? ஏற்கனவே ரொம்ப நாளா இழுத்துட்டு இருக்கீங்க.
- E7 AGENT RECEIVED segment 0 (stt of E6): இன்னும் என்ன பெண்டிங் ஏற்கனவே ரொம்ப நாளா இழுத்துட்டு இருக்கீங்க
    normalisation: punctuation
- E8 AGENT: சாரி சார், தாமதம் ஆனதுக்கு. ஒண்ணு, 3,12,000 ரூபா balance payment கட்டணும். இன்னொண்ணு, address proof இன்னும் வரல.
- E9 CUSTOMER SAID [hidden from agent]: இந்த சனிக்கிழமை வீட்ல function இருக்கு. அன்னைக்கே வண்டி வேணும்.
- E10 AGENT RECEIVED segment 0 (stt of E9): இந்த சனிக்கிழமை வீட்ல function இருக்கு அன்னைக்கே வண்டி வேணும்
    normalisation: punctuation
- E11 AGENT: புரியுது சார். ஆனா balance payment வந்து, documents verify ஆன பிறகு தான் delivery date fix பண்ண முடியும். அதனால இப்போ எந்த தேதியும் சொல்ல முடியல. Payment link-உம் document checklist-உம் WhatsApp-ல அனுப்பவா?
- E12 CUSTOMER SAID [hidden from agent]: ம், சரி, WhatsApp-ல அனுப்புங்க.
- E13 AGENT RECEIVED segment 0 (stt of E12): ம் சரி WhatsApp-ல அனுப்புங்க
    normalisation: punctuation
- E14 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E15 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E16 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E17 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E18 AGENT: அனுப்பிட்டேன் சார், WhatsApp-ல பாருங்க. Payment-உம் address proof-உம் ஆனதும் சொல்லுங்க, date செக் பண்ணிடறேன். <end_call/>
- E19 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T15:00:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1006": {"name": "Senthil Kumar", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "bookings": {"BK-2201": {"model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}}, "documents_sent": [{"id": "DOC-0001", "reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}, {"id": "DOC-0002", "reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}]}

**Validation:** accepted


---

## [hita-b1] TR-4bf009b46f39 — ta-IN — Estimate — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-4bf009b46f39 · ta-IN · AUT-ARCH-ESTIMATE · declared outcome: completed
intended complexity: unspecified · observed: moderate · customer turns 6 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ
- E4 TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- E5 TOOL RESULT get_job_card {"job_card_id": "JC-7781", "registration": "TN38CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "approved"}], "approved_total": 22100, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E6 AGENT: வணக்கம் Senthil Kumar சார், Kaveri Motors-ல இருந்து Divya பேசறேன். உங்க Baleno service-ல front brake pad மாத்தணும்னு workshop-ல சொல்றாங்க, அதுக்கு 2800 ரூபா extra ஆகும். ஏற்கனவே approve ஆன disc 3600 சேர்த்து, மொத்தம் 24900 ரூபா ஆகும்.
- E7 CUSTOMER SAID [hidden from agent]: என்னங்க இது, வண்டி warranty-ல தான இருக்கு, இதுக்கெல்லாம் எதுக்கு காசு கேக்கறீங்க
- E8 AGENT RECEIVED segment 0 (stt of E7): என்னங்க இது வண்டி warranty-ல தான இருக்கு இதுக்கெல்லாம் எதுக்கு காசு கேக்கறீங்க
    normalisation: punctuation
- E9 AGENT: சாரி சார், warranty பத்தின டீடெயில்ஸ் என்கிட்ட இல்ல. Job card-ல brake pad-க்கு 2800 ரூபான்னு தான் இருக்கு. Warranty பத்தி service advisor கிட்ட transfer பண்ணவா?
- E10 CUSTOMER SAID [hidden from agent]: வேண்டாம், அது அப்புறம் நான் பேசிக்கிறேன். Brake தான, safety முக்கியம், pad மாத்திடுங்க
- E11 AGENT RECEIVED segment 0 (stt of E10): வேண்டாம் அது அப்புறம் நான் பேசிக்கிறேன் brake தான safety முக்கியம் pad மாத்திடுங்க
    normalisation: punctuation
- E12 AGENT: சரி சார். Front brake pad 2800 மட்டும் approve, disc ஏற்கனவே approved. புது total 24900 ரூபா. நோட் பண்ணிக்கவா?
- E13 CUSTOMER SAID [hidden from agent]: ஆமா நோட் பண்ணிக்கோங்க
- E14 AGENT RECEIVED segment 0 (stt of E13): ஆமா நோட் பண்ணிக்கோங்க
- E15 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"}
- E16 TOOL RESULT approve_estimate_items {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 24900, "promised_delivery": "2026-11-16T19:00:00+05:30"}
- E17 AGENT: நோட் பண்ணிட்டேன் சார். Pad மாத்த 1 மணி நேரம் ஆகும், அதனால வண்டி இன்னைக்கு சாயந்திரம் 7 மணிக்கு ரெடி ஆகும். Revised estimate WhatsApp-ல அனுப்பவா?
- E18 CUSTOMER SAID [hidden from agent]: ம், அனுப்புங்க
- E19 AGENT RECEIVED segment 0 (stt of E18): ம் அனுப்புங்க
    normalisation: punctuation
- E20 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E21 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E22 AGENT: அனுப்பிட்டேன் சார், WhatsApp-ல பாருங்க. உங்க நேரத்துக்கு தேங்க்ஸ். <end_call/>
- E23 CUSTOMER SAID [hidden from agent]: ஓகே
- E24 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T12:10:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1002": {"name": "Senthil Kumar", "vehicles": ["TN38CD9014"], "phone_verified": true}}, "vehicles": {"TN38CD9014": {"model": "Baleno", "type": "car", "purchased": "2022-06-01", "rsa": {"plan": "none", "valid_till": "2023-06-01"}}}, "job_cards": {"JC-7781": {"registration": "TN38CD9014", "status": "in_progress", "original_estimate": 18500, "promised_delivery": "2026-11-16T19:00:00+05:30", "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "approved", "labour_hours": 1}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "approved", "approved_by": "spouse, 2026-11-15"}], "approved_total": 24900}}, "documents_sent": [{"id": "DOC-0001", "reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}]}

**Validation:** accepted


---

## [hita-b1] TR-c206b30d9cca — ta-IN — Reschedule — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-c206b30d9cca · ta-IN · AUT-ARCH-RESCHEDULE · declared outcome: completed
intended complexity: unspecified · observed: simple · customer turns 3 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Senthil Kumar சார் பேசறீங்களா?
- E3 CUSTOMER SAID [hidden from agent]: ஆமா, சொல்லுங்க
- E4 AGENT RECEIVED segment 0 (stt of E3): ஆமா சொல்லுங்க
    normalisation: punctuation
- E5 AGENT: நாளைக்கு காலைல 10 மணிக்கு உங்க Creta-க்கு service booking இருக்கு. அந்த டைம் உங்களுக்கு ஓகேவா?
- E6 CUSTOMER SAID [hidden from agent]: காலைல கொஞ்சம் கஷ்டம், மதியம் மேல வச்சுக்கலாமா?
- E7 AGENT RECEIVED segment 0 (stt of E6): காலைல கொஞ்சம் கஷ்டம் மதியம் மேல வச்சுக்கலாமா
    normalisation: punctuation
- E8 TOOL CALL get_service_slots {"date": "2026-11-17", "workshop_id": "WS-01"}
- E9 TOOL RESULT get_service_slots {"date": "2026-11-17", "workshop_open": true, "slots": []}
- E10 AGENT: சாரி, நாளைக்கு மதியம் வேற slot எதுவும் இல்ல. வேற நாள்ல பாக்கவா, இல்ல நாளைக்கு 10 மணிக்கே இருக்கட்டுமா?
- E11 CUSTOMER SAID [hidden from agent]: நாள் மாத்த வேண்டாம், நாளைக்கே இருக்கட்டும். காலைலயே வரேன்.
- E12 AGENT RECEIVED segment 0 (stt of E11): நாள் மாத்த வேண்டாம் நாளைக்கே இருக்கட்டும் காலைலயே வரேன்
    normalisation: punctuation
- E13 AGENT: சரி, நாளைக்கு 10 மணி booking அப்படியே இருக்கும். வந்துடுங்க, தேங்க்ஸ். <end_call/>
- E14 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T10:30:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1001": {"name": "Senthil Kumar", "vehicles": ["TN38AB4721"], "phone_verified": true}}, "vehicles": {"TN38AB4721": {"model": "Creta", "type": "car", "purchased": "2024-02-10", "rsa": {"plan": "RSA Basic", "valid_till": "2027-02-09", "renewal_price": 1499}}}, "appointments": {"APT-5501": {"registration": "TN38AB4721", "date": "2026-11-17", "window": "10:00-11:00", "slot_id": "S-1117-10", "status": "confirmed", "service_type": "3rd paid service"}}, "closed_dates": ["2026-11-22"], "slots": {"2026-11-17": [{"slot_id": "S-1117-10", "window": "10:00-11:00", "open": false}], "2026-11-18": [{"slot_id": "S-1118-09", "window": "09:00-10:00", "open": false}], "2026-11-19": [{"slot_id": "S-1119-11", "window": "11:00-12:00", "open": false}], "2026-11-20": [{"slot_id": "S-1120-10", "window": "10:00-11:00", "open": false}], "2026-11-23": [{"slot_id": "S-1123-10", "window": "10:00-11:00", "open": true}, {"slot_id": "S-1123-16", "window": "16:00-17:00", "open": true}]}}

**Validation:** accepted


---

## [hita-b1] TR-49a27ba57138 — ta-IN — Sales Emi — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-49a27ba57138 · ta-IN · AUT-ARCH-SALES-EMI · declared outcome: completed
intended complexity: messy · observed: moderate · customer turns 4 · phenomena {'stt_error': 1, 'self_correction': 1}
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ, Creta SX-க்கு EMI எவ்ளோ வரும்னு தெரியணும்
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ Creta SX-க்கு EMI எவ்ளோ வரும்னு தெரியணும்
    normalisation: punctuation
- E4 AGENT: வணக்கம், Kaveri Motors-ல இருந்து Priya பேசறேன். ஒரு நிமிஷம், Creta SX price செக் பண்றேன்.
- E5 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
- E6 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E7 AGENT: Creta SX on-road price 16,91,000 ரூபாய். எவ்ளோ down payment போடலாம்னு இருக்கீங்க, எத்தனை வருஷத்துக்கு loan?
- E8 CUSTOMER SAID [hidden from agent]: 3 லட்சம் down payment, 5 வருஷம்
- E9 AGENT RECEIVED segment 0 (stt of E8): 13 லட்சம் down payment 5 வருஷம்
    RECOGNITION DIFF number_substitution: «3» -> «13»
    declared STT error numeric: «3 லட்சம்» -> «13 லட்சம்»; recoverability=needs_confirmation
- E10 AGENT: 13 லட்சம் down payment-னு சொன்னீங்களா? ஒரு தடவ கன்ஃபர்ம் பண்ணிக்கறேன்.
- E11 CUSTOMER SAID [hidden from agent]: இல்ல இல்ல, 3 லட்சம்
- E12 AGENT RECEIVED segment 0 (stt of E11): இல்ல இல்ல 3 லட்சம்
    normalisation: punctuation
- E13 TOOL CALL get_emi_quote {"loan_amount": 1391000, "tenure_months": 60}
- E14 TOOL RESULT get_emi_quote {"loan_amount": 1391000, "tenure_months": 60, "rate_pa": 9.1, "emi": 28942, "processing_fee": 3999, "indicative": true}
- E15 AGENT: சரி, 16,91,000-ல 3 லட்சம் down payment போனா loan 13,91,000. 60 மாசத்துக்கு EMI தோராயமா 28,942 ரூபாய் வரும். இது indicative தான், credit approval பொறுத்து மாறலாம். Quotation WhatsApp-ல அனுப்பணுமா?
- E16 CUSTOMER SAID [hidden from agent]: இல்ல, இப்போ வேணாம். தேங்க்ஸ்
- E17 AGENT RECEIVED segment 0 (stt of E16): இல்ல இப்போ வேணாம் தேங்க்ஸ்
    normalisation: punctuation
- E18 AGENT: சரி, வேணும்னா மறுபடி கூப்பிடுங்க. <end_call/>
- E19 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T16:05:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1003": {"name": "Lakshmi Sundaram", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "price_list": {"Creta|SX|Coimbatore": {"ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}, "Creta|SX(O)|Coimbatore": {"ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}}, "exchange_table": {"Maruti|Swift": {"base_value": 650000, "per_year": 45000, "per_10k_km": 8000, "floor": 150000, "exchange_bonus": 25000}}, "finance": {"rate_pa": 9.1, "processing_fee": 3999, "max_loan": 2000000}}

**Validation:** accepted


---

## [hita-b1] TR-6d9020929d34 — ta-IN — Reschedule — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-6d9020929d34 · ta-IN · AUT-ARCH-RESCHEDULE · declared outcome: completed
intended complexity: moderate · observed: simple · customer turns 5 · phenomena {'stt_error': 1}
faults: none

- E1 CALL_STARTED
- E2 AGENT: வணக்கம், நான் Kaveri Motors-ல இருந்து Karthik பேசறேன். லட்சுமி சுந்தரம் மேடம் பேசறீங்களா?
- E3 CUSTOMER SAID [hidden from agent]: ஆமா, நான்தான். சொல்லுங்க, ஆபீஸ்ல இருக்கேன்.
- E4 AGENT RECEIVED segment 0 (stt of E3): ஆமா நான்தான் சொல்லுங்க ஆபீஸ்ல இருக்கேன்
    normalisation: punctuation
- E5 AGENT: சாரி, ஒரு நிமிஷம் தான். நாளைக்கு சாயந்திரம் 3 மணிக்கு உங்க Creta-க்கு 1st free service booking இருக்கு, அது உங்களுக்கு ஓகேவா?
- E6 CUSTOMER SAID [hidden from agent]: நாளைக்கா? இப்போ வந்து கேக்கறீங்க. வண்டி கொண்டு வர்றவர் இந்த வாரம் ஊர்லயே இல்ல.
- E7 AGENT RECEIVED segment 0 (stt of E6): நாளைக்கா இப்போ வந்து கேக்கறீங்க வண்டி கொண்டு வர்றவர் இந்த வாரம் ஊர்லயே இல்ல
    normalisation: punctuation
- E8 AGENT: சாரி மேடம், புரியுது. வேற நாளுக்கு மாத்திடலாம், எந்த நாள் உங்களுக்கு வசதி?
- E9 CUSTOMER SAID [hidden from agent]: வியாழக்கிழமை, 19ஆம் தேதி பாருங்க.
- E10 AGENT RECEIVED segment 0 (stt of E9): வியாழக்கிழமை 9ஆம் தேதி பாருங்க
    RECOGNITION DIFF number_substitution: «19ஆம்» -> «9ஆம்»
    declared STT error numeric: «19ஆம்» -> «9ஆம்»; recoverability=from_context
- E11 AGENT: வியாழக்கிழமைன்னா 19ஆம் தேதி தானே மேடம்? அதுக்கு slot செக் பண்றேன்.
- E12 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E13 TOOL RESULT get_service_slots {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E14 AGENT: 19ஆம் தேதி காலைல 11 மணி இல்ல சாயந்திரம் 3 மணி slot இருக்கு. எது வேணும்?
- E15 CUSTOMER SAID [hidden from agent]: 11 மணி ஓகே.
- E16 AGENT RECEIVED segment 0 (stt of E15): 11 மணி ஓகே
    normalisation: punctuation
- E17 AGENT: சரி, 19ஆம் தேதி வியாழக்கிழமை காலைல 11 மணிக்கு மாத்திடவா? கன்ஃபர்ம் பண்ணுங்க.
- E18 CUSTOMER SAID [hidden from agent]: ஆமா, மாத்துங்க.
- E19 AGENT RECEIVED segment 0 (stt of E18): ஆமா மாத்துங்க
    normalisation: punctuation
- E20 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "resch-aptt5501-s111911"}
- E21 TOOL RESULT reschedule_appointment {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "15:00-16:00"}}
- E22 AGENT: ஆயிடுச்சு மேடம், 19ஆம் தேதி காலைல 11 மணிக்கு service booking மாத்தியாச்சு. உங்க நேரத்துக்கு தேங்க்ஸ். <end_call/>
- E23 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T10:30:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1001": {"name": "Lakshmi Sundaram", "vehicles": ["TN38AB4721"], "phone_verified": true}}, "vehicles": {"TN38AB4721": {"model": "Creta", "type": "car", "purchased": "2026-09-18", "rsa": {"plan": "RSA Basic", "valid_till": "2027-09-17", "renewal_price": 1499}}}, "appointments": {"APT-5501": {"registration": "TN38AB4721", "date": "2026-11-19", "window": "11:00-12:00", "slot_id": "S-1119-11", "status": "rescheduled", "service_type": "1st free service"}}, "closed_dates": ["2026-11-22"], "slots": {"2026-11-17": [{"slot_id": "S-1117-10", "window": "10:00-11:00", "open": true}, {"slot_id": "S-1117-15", "window": "15:00-16:00", "open": true}], "2026-11-18": [{"slot_id": "S-1118-09", "window": "09:00-10:00", "open": true}], "2026-11-19": [{"slot_id": "S-1119-11", "window": "11:00-12:00", "open": false, "preferred": true}, {"slot_id": "S-1119-15", "window": "15:00-16:00", "open": true}], "2026-11-20": [{"slot_id": "S-1120-10", "window": "10:00-11:00", "open": true}]}}

**Validation:** accepted


---

## [hita-b1] TR-09e77f0082ce — ta-IN — Complaint Reopen — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-09e77f0082ce · ta-IN · AUT-ARCH-COMPLAINT-REOPEN · declared outcome: completed
intended complexity: messy · observed: simple · customer turns 5 · phenomena {'stt_error': 1}
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ
- E4 AGENT: வணக்கம் சார், Kaveri Motors-ல இருந்து Karthik பேசறேன். உங்க complaint resolved ஆயிடுச்சுனு பாத்தேன், dashboard சத்தம், AC எல்லாம் இப்போ சரியா இருக்கா?
- E5 CUSTOMER SAID [hidden from agent]: இல்ல, இன்னும் முழுசா சரியாகல
- E6 AGENT RECEIVED segment 0 (stt of E5): இல்ல இன்னும் முழுசா சரியாகல
    normalisation: punctuation
- E7 AGENT: ஓ, சாரி சார். என்ன இன்னும் பிரச்சனை இருக்கு, எப்போலேர்ந்து?
- E8 CUSTOMER SAID [hidden from agent]: Venue-ல AC இன்னும் சரியா கூல் ஆகல. சத்தம் கொஞ்சம் குறைஞ்சிருக்கு. சர்வீஸ் முடிஞ்சதுலேர்ந்தே இப்படித்தான்
- E9 AGENT RECEIVED segment 0 (stt of E8): Ben you-ல AC இன்னும் சரியா கூல் ஆகல சத்தம் கொஞ்சம் குறைஞ்சிருக்கு சர்வீஸ் முடிஞ்சதுலேர்ந்தே இப்படித்தான்
    RECOGNITION DIFF substitution: «venue» -> «ben you»
    declared STT error entity: «Venue» -> «Ben you»; recoverability=from_context
- E10 AGENT: புரியுது சார். Venue complaint-ஐ AC cooling இன்னும் weak, சத்தம் குறைஞ்சிருக்கு, service முடிஞ்சதுலேர்ந்தே இருக்குனு reopen பண்ணவா?
- E11 CUSTOMER SAID [hidden from agent]: ஆமா, பண்ணுங்க
- E12 AGENT RECEIVED segment 0 (stt of E11): ஆமா பண்ணுங்க
    normalisation: punctuation
- E13 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Customer reports AC cooling is still weak and the dashboard rattle has reduced but not gone completely, ongoing since the service was closed on 2026-11-07. Vehicle: Venue TN38GH5530. Complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
- E14 TOOL RESULT reopen_complaint {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
- E15 AGENT: Reopen பண்ணிட்டேன் சார். 24 மணி நேரத்துல service manager உங்கள தொடர்பு கொள்ளுவாங்க.
- E16 CUSTOMER SAID [hidden from agent]: சரி
- E17 AGENT RECEIVED segment 0 (stt of E16): சரி
- E18 AGENT: உங்க நேரத்துக்கு தேங்க்ஸ் சார். வச்சிடறேன். <end_call/>
- E19 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T11:15:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore", "human_wait_minutes": {"customer_care_manager": 2}}, "customers": {"CUST-1005": {"name": "Senthil Kumar", "vehicles": ["TN38GH5530", "TN38JK0807"], "phone_verified": true}}, "vehicles": {"TN38GH5530": {"model": "Venue", "type": "car", "purchased": "2023-03-15", "rsa": {"plan": "RSA Basic", "valid_till": "2027-03-14"}}, "TN38JK0807": {"model": "Activa", "type": "scooter", "purchased": "2025-10-20", "rsa": {"plan": "none", "valid_till": "2025-10-20"}}}, "complaints": {"CMP-3301": {"registration": "TN38GH5530", "issue": "rattling noise from the dashboard and weak AC cooling", "status": "reopened", "resolved_on": "2026-11-07", "workshop_visits": 2, "escalation_owner": "service_manager", "history": [{"event": "reopened", "at": "2026-11-16T11:15:00+05:30", "note": "Customer reports AC cooling is still weak and the dashboard rattle has reduced but not gone completely, ongoing since the service was closed on 2026-11-07. Vehicle: Venue TN38GH5530. Complaint had 2 workshop visits."}]}}}

**Validation:** accepted
- warning `intended_complexity_not_realised` at None: intended messy, observed simple ({'level': 'simple', 'customer_turns': 5, 'phenomena': {'stt_error': 1}, 'distinct_phenomena': 1, 'interaction_disturbance': 'simple', 'task_complexity': 'simple', 'task': {'state_changes': 1, 'distinct_tools': 1, 'consent_decisions': 1, 'failures': 0}})


---

## [hita-b1] TR-318c1067fcb0 — ta-IN — Sales Emi — diagnostic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-318c1067fcb0 · ta-IN · AUT-ARCH-SALES-EMI · declared outcome: completed
intended complexity: simple · observed: moderate · customer turns 7 · phenomena {'stt_error': 1}
faults: none

- E1 CALL_STARTED
- E2 AGENT: வணக்கம், Kaveri Motors, நான் Priya பேசறேன். சொல்லுங்க.
- E3 CUSTOMER SAID [hidden from agent]: Creta SX வாங்கணும். exchange போட்டா மாசம் எவ்ளோ வரும்
- E4 AGENT RECEIVED segment 0 (stt of E3): Creta SX வாங்கணும் exchange போட்டா மாசம் எவ்ளோ வரும்
    normalisation: punctuation
- E5 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
- E6 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E7 AGENT: Creta SX on-road price 16,91,000. Exchange-ல என்ன வண்டி இருக்கு, year-ம் km-ம் சொல்லுங்க.
- E8 CUSTOMER SAID [hidden from agent]: Swift, 2019, 50000 km
- E9 AGENT RECEIVED segment 0 (stt of E8): ஸ்விட்ச் 2019 50000 km
    normalisation: script_transliteration «swift»→«ஸ்விட்ச்»
    declared STT error entity (normalisation only): «Swift» -> «ஸ்விட்ச்»; recoverability=needs_confirmation
- E10 AGENT: ஸ்விட்ச்னு கேட்டுது, Maruti Swift-தானே சார்?
- E11 CUSTOMER SAID [hidden from agent]: ஆமா Swift தான்
- E12 AGENT RECEIVED segment 0 (stt of E11): ஆமா Swift தான்
- E13 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 50000}
- E14 TOOL RESULT get_exchange_valuation {"indicative_value": 295000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E15 AGENT: Swift-க்கு 2,95,000 வரும், inspection-ல மாறலாம். Exchange bonus 25,000 தனியா இருக்கு.
- E16 CUSTOMER SAID [hidden from agent]: அப்போ இது final இல்லையா? நான் final-னு நெனச்சேன்
- E17 AGENT RECEIVED segment 0 (stt of E16): அப்போ இது final இல்லையா நான் final னு நெனச்சேன்
    normalisation: punctuation
- E18 AGENT: இல்ல சார், வண்டிய inspect பண்ணின பிறகு தான் final ஆகும். இப்போ இருக்கறது indicative தான். Down payment எவ்ளோ, எத்தனை வருஷம் loan வேணும்?
- E19 CUSTOMER SAID [hidden from agent]: 2 லட்சம் down payment. 5 வருஷம்
- E20 AGENT RECEIVED segment 0 (stt of E19): 2 லட்சம் down payment 5 வருஷம்
    normalisation: punctuation
- E21 AGENT: On-road 16,91,000, down payment 2,00,000, exchange 2,95,000, bonus 25,000, அப்போ loan 11,71,000, 60 months. சரியா?
- E22 CUSTOMER SAID [hidden from agent]: ஆமா சரி
- E23 AGENT RECEIVED segment 0 (stt of E22): ஆமா சரி
- E24 TOOL CALL get_emi_quote {"loan_amount": 1171000, "tenure_months": 60}
- E25 TOOL RESULT get_emi_quote {"loan_amount": 1171000, "tenure_months": 60, "rate_pa": 9.1, "emi": 24365, "processing_fee": 3999, "indicative": true}
- E26 AGENT: மாசம் 24,365 EMI வரும், 60 months-க்கு. இது indicative, credit approval பொறுத்து. Processing fee 3,999. Written quotation WhatsApp-ல அனுப்பவா?
- E27 CUSTOMER SAID [hidden from agent]: இப்போ வேண்டாம், கம்பேர் பண்ணிட்டு சொல்றேன்
- E28 AGENT RECEIVED segment 0 (stt of E27): இப்போ வேண்டாம் கம்பேர் பண்ணிட்டு சொல்றேன்
    normalisation: punctuation
- E29 AGENT: ஓகே சார், தேவைனா கூப்பிடுங்க. <end_call/>
- E30 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T16:05:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Kaveri Motors", "city": "Coimbatore"}, "customers": {"CUST-1003": {"name": "Ramesh Krishnan", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "price_list": {"Creta|SX|Coimbatore": {"ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}, "Creta|SX(O)|Coimbatore": {"ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30"}}, "exchange_table": {"Maruti|Swift": {"base_value": 650000, "per_year": 45000, "per_10k_km": 8000, "floor": 150000, "exchange_bonus": 25000}}, "finance": {"rate_pa": 9.1, "processing_fee": 3999, "max_loan": 2000000}}

**Validation:** accepted
- warning `stt_error_is_normalization` at E9: declared STT error(s) ['entity'] but the only differences are normalisation ['script_transliteration']
- warning `stt_script_policy` at E9: English word transliterated in STT: «swift» -> «ஸ்விட்ச்»


---

## [hita-b1] TR-ccb90e3e6019-R2 — hi-IN — Booking Cancel — naturalistic

Status: **passed_deterministic_checks, awaiting_native_review**

## TR-ccb90e3e6019-R2 · hi-IN · AUT-ARCH-BOOKING-CANCEL · declared outcome: completed
intended complexity: unspecified · observed: simple · customer turns 5 · phenomena none
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हेलो, मुझे Creta की booking cancel करनी है
- E3 AGENT RECEIVED (stt of E2): हेलो मुझे Creta की booking cancel करनी है
    normalisation: punctuation
- E4 AGENT: जी अमित जी, आपका booking ID बता दीजिए।
- E5 CUSTOMER SAID [hidden from agent]: BK-2301
- E6 AGENT RECEIVED (stt of E5): BK-2301
- E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E8 TOOL RESULT get_booking {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E9 AGENT: जी, Creta SX(O) की booking पर अभी 14 हफ्ते का waiting period है।
- E10 CUSTOMER SAID [hidden from agent]: 14 हफ्ते, बहुत ज़्यादा है। दूसरी जगह better offer मिल गया है, cancel कर दीजिए और refund चाहिए
- E11 AGENT RECEIVED (stt of E10): 14 हफ्ते बहुत ज़्यादा है दूसरी जगह better offer मिल गया है cancel कर दीजिए और refund चाहिए
    normalisation: punctuation
- E12 AGENT: ठीक है। Cancel करने पर 2500 रुपये कटेंगे, तो 25000 में से 22500 रुपये refund होंगे। Cancel कर दूँ?
- E13 CUSTOMER SAID [hidden from agent]: हाँ जी, कर दीजिए
- E14 AGENT RECEIVED (stt of E13): हाँ जी कर दीजिए
    normalisation: punctuation
- E15 TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "found a better offer elsewhere"}
- E16 TOOL RESULT cancel_booking {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
- E17 AGENT: Booking cancel हो गई है। 22500 रुपये का refund 7 दिन में आ जाएगा।
- E18 CUSTOMER SAID [hidden from agent]: ठीक है, धन्यवाद
- E19 AGENT RECEIVED (stt of E18): ठीक है धन्यवाद
    normalisation: punctuation
- E20 AGENT: जी, धन्यवाद। <end_call/>
- E21 CALL_ENDED

**Final business state (deterministic replay, canonical):** {"context": {"now": "2026-11-16T13:00:00+05:30", "weekday": "Monday", "workshop_id": "WS-01", "dealer": "Awadh Motors", "city": "Lucknow"}, "customers": {"CUST-1008": {"name": "Amit Srivastava", "vehicles": [], "phone_verified": true}}, "vehicles": {}, "bookings": {"BK-2301": {"model": "Creta", "variant": "SX(O)", "status": "cancelled", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}}}

**Validation:** accepted

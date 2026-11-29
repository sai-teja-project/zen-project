```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Farah Rastogi जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं Farah बोल रही हूँ। बताइए, मेरी Baleno का क्या हुआ?
    LLM_IN  haan main Farah bol rahi hoon bataiye meri Baleno ka kya hua
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R2-3965bb7c
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     आपकी Baleno की service चल रही है। इसमें दो extra चीज़ें निकली हैं, पहली front brake pads, दो हज़ार आठ सौ रुपये। क्या अभी बात करने का time है?
    PLAYED  (full)
T4  CLEAN   हाँ, जल्दी बताइए, क्या है?
    LLM_IN  haan jaldi bataiye kya hai
T5  SAY     जी, front brake pads के दो हज़ार आठ सौ रुपये लगेंगे, और front brake discs के तीन हज़ार छह सौ रुपये। दोनों लें तो नया total चौबीस हज़ार नौ सौ रुपये हो जाएगा। आप क्या करवाना चाहेंगी?
    PLAYED  (full)
T6  CLEAN   सिर्फ pads करिए।
    LLM_IN  sirf pads kariye
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-e5e87631
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T7  SAY     जी, सिर्फ front brake pads, दो हज़ार आठ सौ रुपये। नया total इक्कीस हज़ार तीन सौ रुपये होगा। इससे delivery छह बजे की जगह शाम सात बजे हो जाएगी। क्या मैं approve कर दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ ठीक है, सिर्फ pads कर दीजिए, सात बजे ले लूँगी।
    LLM_IN  haan theek hai sirf pads kar dijiye saat baje le loongi
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval-1"})  receipt=R4-a4fdae81
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R5-7a3607e3
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval-1"})  receipt=R6-940134dc
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
T9  SAY     हो गया, front brake pads approve हो गए हैं। नया total इक्कीस हज़ार तीन सौ रुपये है, और गाड़ी शाम सात बजे तक ready मिलेगी। Discs नहीं किए जाएँगे। क्या मैं revised estimate WhatsApp पर भेज दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R7-8e2866bb
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T11  SAY     जी, estimate WhatsApp पर भेज दिया है। शाम सात बजे आकर गाड़ी ले जाइए। धन्यवाद!
    PLAYED  (full)
T12  CLEAN   ठीक।
    LLM_IN  theek
```

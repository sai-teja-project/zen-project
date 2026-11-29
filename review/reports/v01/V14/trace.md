```text
T1  SAY     नमस्ते, मैं Tal Autohub, Bhopal से Neha बोल रही हूँ। क्या मेरी बात Manoj Bajpai जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मनोज बाजपेयी बोल रहा हूँ।
    LLM_IN  haan manoj bajpai bol raha hoon
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R1-58522af5
      ← {"job_card_id": "JC-7781", "registration": "MP04CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी Manoj जी, आपकी Baleno की service चल रही है। जाँच में front brake pads बदलने की ज़रूरत निकली है, उसका अलग से दो हज़ार आठ सौ रुपये लगेगा। क्या बाकी details बता दूँ?
    PLAYED  (full)
T4  CLEAN   हाँ, बता दीजिए, जो भी बाकी काम और खर्चा है।
    LLM_IN  haan bata dijiye jo bhi baaki kaam aur kharcha hai
T5  SAY     front brake discs के तीन हज़ार छह सौ जोड़कर total चौबीस हज़ार नौ सौ, अभी अठारह हज़ार पाँच सौ है। कौन से काम करवाने हैं?
    PLAYED  (full)
T6  CLEAN   बस वो पहला वाला कर दीजिए, दूसरा रहने दें। टोटल कितना बनेगा फिर?
    LLM_IN  bas wo pehla wala kar dijiye doosra rehne dein total kitna banega phir
T7  SAY     सिर्फ़ front brake pads, दो हज़ार आठ सौ रुपये। Discs नहीं होंगे, तो नया total इक्कीस हज़ार तीन सौ रुपये बनेगा। इसे approve कर दूँ?
    PLAYED  (full)
    LLM_IN  [no_input 6000ms]
T8  SAY     Manoj जी, front brake pads दो हज़ार आठ सौ रुपये, total इक्कीस हज़ार तीन सौ रुपये। मैं approve कर दूँ?
    PLAYED  Manoj जी, front brake pads दो हज़ार आठ सौ रुपये,  [agent_reply_interrupted at_word=10 unspoken="total इक्कीस हज़ार तीन सौ रुपये। मैं approve कर दूँ?"]
T9  CLEAN   हाँ ठीक है, approve कर दीजिए।
    LLM_IN  haan theek hai approve kar dijiye
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"})  receipt=R2-74cfde8d
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-62ad4de6
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T19:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T10  SAY     Front brake pads approve हो गए हैं, total इक्कीस हज़ार तीन सौ रुपये। गाड़ी की delivery अब आज शाम सात बजे होगी, पहले छह बजे थी।
    PLAYED  (full)
T11  CLEAN   ठीक है, धन्यवाद।
    LLM_IN  theek hai dhanyawaad
T12  SAY     जी। चाहें तो revised estimate WhatsApp पर भेज दूँ?
    PLAYED  (full)
T13  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R4-c10a9423
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T14  SAY     Estimate WhatsApp पर भेज दिया है। धन्यवाद Manoj जी, नमस्ते।
    PLAYED  (full)
T15  CLEAN   हाँ ठीक है, नमस्ते। मैं शाम को सात बजे आता हूँ।
    LLM_IN  haan theek hai namaste main shaam ko saat baje aata hoon
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Usha Pandey जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ।
    LLM_IN  haan
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R1-a8b1473e
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     आपकी Baleno की service चल रही है, और काम के दौरान दो extra चीज़ें दिखी हैं जिनके लिए आपकी मंज़ूरी चाहिए। क्या अभी दो मिनट बात कर सकते हैं?
    PLAYED  (full)
T4  CLEAN   हाँ, जल्दी बताइए, क्या काम है और कितना खर्चा आएगा?
    LLM_IN  haan jaldi bataiye kya kaam hai aur kitna kharcha aayega
T5  SAY     पहला, front brake pads बदलने हैं, जिसके अट्ठाईस सौ रुपये लगेंगे। क्या ये करवाना है?
    PLAYED  (full)
T6  CLEAN   हाँ pads बदल दीजिए। दूसरा काम क्या था?
    LLM_IN  haan pads badal dijiye doosra kaam kya tha
T7  SAY     दूसरा, front brake discs बदलने हैं, जिसके छत्तीस सौ रुपये लगेंगे। क्या ये भी करवाना है?
    PLAYED  (full)
T8  CLEAN   नहीं discs मत बदलिए, सिर्फ pads ही रहने दीजिए।
    LLM_IN  nahi discs mat badliye
    LLM_IN  sirf pads hi rahne dijiye
T9  SAY     ठीक है, discs नहीं बदलेंगे। तो सिर्फ front brake pads के अट्ठाईस सौ रुपये जुड़ेंगे, और नया total इक्कीस हज़ार तीन सौ रुपये होगा। मैं ये मंज़ूरी record कर दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ, बस record कर दीजिए जल्दी।
    LLM_IN  haan bas record kar dijiye jaldi
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"})  receipt=R2-10a0a476
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-3c6b56af
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T19:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T11  SAY     हो गया, front brake pads की मंज़ूरी record हो गई है और total इक्कीस हज़ार तीन सौ रुपये है। Delivery अब आज शाम सात बजे तक होगी, पहले छह बजे थी। क्या revised estimate WhatsApp पर भेज दूँ?
    PLAYED  (full)
T12  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R4-153d415f
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T13  SAY     Estimate WhatsApp पर भेज दिया है। धन्यवाद Usha जी, शाम सात बजे गाड़ी तैयार मिलेगी।
    PLAYED  (full)
T14  CLEAN   ठीक है, शुक्रिया। रख रही हूँ।
    LLM_IN  theek hai shukriya rakh rahi hoon
```

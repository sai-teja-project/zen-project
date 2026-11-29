```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मेरी बात Gaurav Dubey जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, बोल रहा हूँ।
    LLM_IN  haan bol raha hoon
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R1-9c8461c8
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी धन्यवाद। आपकी Baleno की service चल रही है, और उसमें दो extra काम निकले हैं। पहला, front brake pads, दो हज़ार आठ सौ रुपये। इसे बताऊँ या पहले दूसरा भी सुन लेंगे?
    PLAYED  (full)
T4  CLEAN   दूसरा भी बता दीजिए, disc का कितना है?
    LLM_IN  doosra bhi bata dijiye disc ka kitna hai
T5  SAY     Front brake discs के तीन हज़ार छह सौ रुपये हैं। दोनों लगवाएँ तो पुराने अठारह हज़ार पाँच सौ में नौ हज़ार... माफ़ कीजिए, छह हज़ार चार सौ जुड़कर कुल चौबीस हज़ार नौ सौ रुपये होंगे। आप क्या करवाना चाहेंगे?
    PLAYED  (full)
T6  CLEAN   सिर्फ brake pad कर दीजिए, disc रहने दें।
    LLM_IN  sirf brake pad kar dijiye disc rahne dein
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R2-0a89c55f
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T7  SAY     ठीक है, सिर्फ front brake pads, दो हज़ार आठ सौ रुपये। नया कुल इक्कीस हज़ार तीन सौ रुपये होगा, और गाड़ी शाम को सात बजे तक मिलेगी, पहले छह बजे थी। क्या मैं brake pads approve कर दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ, कर दीजिए।
    LLM_IN  haan kar dijiye
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve-1"})  receipt=R3-b430c45b
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
T9  SAY     जी, front brake pads approve हो गए। कुल इक्कीस हज़ार तीन सौ रुपये, और डिलीवरी शाम सात बजे तक। Disc छोड़ दिया है, उसके बिना ही गाड़ी मिलेगी। क्या revised estimate WhatsApp पर भेज दूँ?
    PLAYED  जी, front brake pads approve हो गए।  [agent_reply_interrupted at_word=7 unspoken="कुल इक्कीस हज़ार तीन सौ रुपये, और डिलीवरी शाम सात बजे तक। Disc छोड़ दिया है, उसके बिना ही गाड़ी मिलेगी। क्या revised estimate WhatsApp पर भेज दूँ?"]
T10  CLEAN   ठीक है, धन्यवाद।
    LLM_IN  theek hai dhanyawaad
T11  SAY     जी, शुक्रिया। Disc के बिना ही गाड़ी मिलेगी, और बाकी जो बताया था वही रहेगा, यानी कुल इक्कीस हज़ार तीन सौ रुपये और शाम सात बजे तक delivery। Revised estimate WhatsApp पर भेज दूँ?
    PLAYED  (full)
T12  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R4-88b511c0
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T13  SAY     जी, estimate WhatsApp पर भेज दिया है। आपका समय देने के लिए शुक्रिया, गाड़ी शाम सात बजे तक तैयार मिलेगी।
    PLAYED  (full)
T14  CLEAN   ठीक है भैया, बहुत-बहुत धन्यवाद। मैं शाम को आता हूँ।
    LLM_IN  theek hai bhaiya bahut-bahut dhanyavaad main shaam ko aata hoon
```

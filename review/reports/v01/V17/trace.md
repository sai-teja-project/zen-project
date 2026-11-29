```text
T1  SAY     नमस्ते, मैं Malwa Wheels, Indore से Rohit बोल रहा हूँ। क्या मेरी बात Jagdish Tiwari जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, बोलिए जी।
    LLM_IN  haan boliye ji
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R1-e92dbe6c
      ← {"job_card_id": "JC-7781", "registration": "MP09CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी धन्यवाद। आपकी Baleno की service चल रही है, और जाँच में दो extra काम निकले हैं जिनके लिए आपकी हाँ चाहिए। पहला, front brake pads, दो हज़ार आठ सौ रुपये। बताइए, इसे करवाना है?
    PLAYED  (full)
T4  CLEAN   पहले दूसरा काम और total बता दीजिए।
    LLM_IN  pehle doosra kaam aur total bata dijiye
T5  SAY     दूसरा काम front brake discs तीन हज़ार छह सौ रुपये; दोनों add कर, approved अठारह हज़ार पाँच सौ से revised total चौबीस हज़ार नौ सौ रुपये होगा। क्या करवाएँगे?
    PLAYED  (full)
T6  CLEAN   नहीं
    LLM_IN  nahi
T7  SAY     जी, समझ गया। मतलब brake pads और brake discs, दोनों नहीं करवाने हैं, सही?
    PLAYED  (full)
T8  CLEAN   अरे नहीं, brake pads बदल दीजिए, discs रहने दीजिए।
    LLM_IN  arey nahi brake pads badal dijiye discs rehne dijiye
T9  SAY     ठीक है जी। सिर्फ front brake pads, दो हज़ार आठ सौ रुपये, और discs नहीं होंगे। Revised total इक्कीस हज़ार तीन सौ रुपये होगा। मैं ये approve कर दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ
    LLM_IN  haan
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"})  receipt=R2-cefa4e9f
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-467616a8
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T19:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T11  SAY     ब्रेक pads approve हैं, total इक्कीस हज़ार तीन सौ रुपये। Discs नहीं होंगे, गाड़ी उनके बिना आज शाम सात बजे तक मिलेगी। Revised estimate WhatsApp करूँ?
    PLAYED  (full)
T12  CLEAN   हाँ, WhatsApp पर भेज दीजिए, ठीक है।
    LLM_IN  haan WhatsApp par bhej dijiye theek hai
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R4-38a608ae
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T13  SAY     जी, estimate WhatsApp पर भेज दिया है। कुछ और पूछना है आपको?
    PLAYED  (full)
T14  CLEAN   हाँ, वो छह बजे बोला था, सात बजे से पहले नहीं हो पाएगी?
    LLM_IN  haan wo char baje bola tha saat baje se pehle nahi ho payegi
T15  SAY     जी, चार बजे की बात मैंने नहीं कही। पहले छह बजे का time था, और pads जुड़ने से अब शाम सात बजे मिलेगी। गाड़ी सात बजे तक तैयार हो जाएगी।
    PLAYED  (full)
T16  CLEAN   अच्छा ठीक है, सात बजे ले लूँगा।
    LLM_IN  achha theek hai ek baje le loonga
T17  SAY     एक बजे तक गाड़ी तैयार नहीं होगी जी, delivery शाम सात बजे की है। क्या आप सात बजे आएँगे?
    PLAYED  (full)
T18  CLEAN   हाँ, सात बजे।
    LLM_IN  haan saat baje
T19  SAY     ठीक है जी, शाम सात बजे गाड़ी तैयार मिलेगी। धन्यवाद, नमस्कार।
    PLAYED  (full)
T20  CLEAN   हाँ, ठीक है भैया, नमस्कार। हैलो?
    LLM_IN  haan theek hai bhaiya namaskar hello
```

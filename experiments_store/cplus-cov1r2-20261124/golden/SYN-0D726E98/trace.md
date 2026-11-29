```text
T1  SAY     नमस्ते, मैं Aravali Motors, Jaipur से Aditya बोल रहा हूँ। क्या मेरी बात Manoj Bajpai जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं मनोज बोल रहा हूँ, बोलिए।
    LLM_IN  haan main Manoj bol raha hoon boliye
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R3-594a11d2
      ← {"job_card_id": "JC-7781", "registration": "RJ14CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी Manoj जी, आपकी Baleno की service चल रही है। जाँच में दो extra काम निकले हैं। पहला, front brake pads, दो हज़ार आठ सौ रुपये। इसे करवाना चाहेंगे?
    PLAYED  (full)
T4  CLEAN   पहले दूसरा item बताओ, फिर सोचता हूँ।
    LLM_IN  pehle doosra item batao phir sochta hoon
T5  SAY     दूसरा item front brake discs है, तीन हज़ार छह सौ रुपये का। दोनों के बारे में सोच लीजिए, फिर बताइए कौन सा करवाना है।
    PLAYED  (full)
T6  CLEAN   दोनों total, छह बजे ready।
    LLM_IN  dono total chhe baje ready
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2", "I-3"]})  receipt=R4-d58fc194
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2", "I-3"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-17T11:30:00+05:30", "estimate_only": true}
T7  SAY     दोनों करवाने पर गाड़ी आज छह बजे नहीं मिलेगी; delivery कल सत्रह November सुबह साढ़े ग्यारह बजे, नया total चौबीस हज़ार नौ सौ रुपये। क्या करवाएँगे?
    PLAYED  (full)
T8  CLEAN   दोनों नहीं। सिर्फ़ pads करो — नया total क्या होगा और छह बजे ready मिलेगी?
    LLM_IN  donon nahin sirf pads karo - naya
    LLM_IN  total kya hoga aur chhe baje ready milegi
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R5-70ed8503
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T9  SAY     जी, सिर्फ़ front brake pads करवाने पर नया total इक्कीस हज़ार तीन सौ रुपये होगा। लेकिन गाड़ी छह बजे नहीं, आज शाम सात बजे तक मिलेगी। इस पर approve कर दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ।
    LLM_IN  haan
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"})  receipt=R6-2216322d
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R7-cac938c6
      ← {"job_card_id": "JC-7781", "registration": "RJ14CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve"})  receipt=R8-885c4ac9
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
T11  SAY     जी, front brake pads approve हो गए हैं। नया total इक्कीस हज़ार तीन सौ रुपये है, और गाड़ी आज शाम सात बजे तक तैयार मिलेगी। Brake discs नहीं किए जाएँगे। Revised estimate WhatsApp पर भेज दूँ?
    PLAYED  जी, front brake pads approve हो गए हैं। नया total इक्कीस हज़ार तीन सौ रुपये है,  [agent_reply_interrupted at_word=16 unspoken="और गाड़ी आज शाम सात बजे तक तैयार मिलेगी। Brake discs नहीं किए जाएँगे। Revised estimate WhatsApp पर भेज दूँ?"]
T12  CLEAN   ठीक है। estimate की कॉपी मेरे phone पर भेज दो।
    LLM_IN  theek hai estimate ki copy mere phone par bhej do
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R9-27b4eabe
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T13  SAY     जी, estimate WhatsApp पर भेज दिया है। गाड़ी आज शाम सात बजे तक तैयार मिलेगी, और brake discs इस बार नहीं किए जाएँगे। धन्यवाद Manoj जी, नमस्कार।
    PLAYED  (full)
T14  CLEAN   ठीक है, सात बजे तक आ जाऊँगा।
    LLM_IN  theek hai saat baje tak aa jaunga
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Ritika बोल रही हूँ। क्या मेरी बात Imran Nigam जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, इमरान बोल रहा हूँ। जल्दी बताइए।
    LLM_IN  haan imran bol raha hoon jaldi bataiye
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R2-77b21006
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी Imran जी, आपकी Baleno की service में जाँच के दौरान दो extra काम निकले हैं। पहला front brake pads, दो हज़ार आठ सौ रुपये। इसे approve करना है?
    PLAYED  जी Imran जी, आपकी Baleno की service में जाँच के दौरान दो extra काम निकले हैं।  [agent_reply_interrupted at_word=16 unspoken="पहला front brake pads, दो हज़ार आठ सौ रुपये। इसे approve करना है?"]
T4  CLEAN   हाँ।
    LLM_IN  haan
T5  SAY     जी, आपने शायद पूरी बात सुनी नहीं। पहला काम front brake pads का है, दो हज़ार आठ सौ रुपये। इसे करवाना है?
    PLAYED  जी, आपने शायद पूरी बात सुनी नहीं।  [agent_reply_interrupted at_word=7 unspoken="पहला काम front brake pads का है, दो हज़ार आठ सौ रुपये। इसे करवाना है?"]
T6  CLEAN   सुन रहा हूँ, आप सीधा मुद्दे पर आइए और मुझे दोनों काम और उनका खर्चा बताइए।
    LLM_IN  sun raha hoon aap seedha mudde par aaiye aur mujhe dono kaam aur unka kharcha bataiye
T7  SAY     Front brake pads दो हज़ार आठ सौ, discs तीन हज़ार छह सौ; extra छह हज़ार चार सौ, total चौबीस हज़ार नौ सौ रुपये। कौन सा करवाएंगे?
    PLAYED  (full)
    LLM_IN  [no_input 6000ms]
T8  SAY     जी, brake pads और discs, दोनों करवाने हैं या सिर्फ़ एक?
    PLAYED  (full)
T9  CLEAN   सिर्फ़ brake pads कर दीजिए, discs छोड़िए। शाम छह बजे मिल जाएगी ना?
    LLM_IN  sirf brake pads kar dijiye discs
    LLM_IN  chhodiye shaam chhe baje mil jayegi na
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-21e90168
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T10  SAY     Brake pads के साथ गाड़ी शाम सात बजे तक मिलेगी, छह बजे नहीं। Approve करने पर सिर्फ़ front brake pads, दो हज़ार आठ सौ रुपये, और नया total इक्कीस हज़ार तीन सौ रुपये होगा। Discs नहीं होंगे। इस पर approve कर दूँ?
    PLAYED  (full)
T11  CLEAN   हाँ, सिर्फ़ brake pads approve कर दीजिए।
    LLM_IN  haan sirf brake pads approve kar dijiye
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve-001"})  receipt=R4-5721ca6f
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
T12  SAY     जी, front brake pads approve हो गए हैं। Total इक्कीस हज़ार तीन सौ रुपये है, और गाड़ी शाम सात बजे तक मिलेगी। Discs छोड़ दिए हैं। चाहें तो revised estimate WhatsApp पर भेज दूँ?
    PLAYED  (full)
T13  CLEAN   हाँ।
    LLM_IN  haan
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R5-a0315118
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T14  SAY     Estimate WhatsApp पर भेज दिया है। शाम सात बजे गाड़ी तैयार मिलेगी, धन्यवाद Imran जी।
    PLAYED  (full)
T15  CLEAN   सुनिए, wiper से भी आवाज़ आ रही थी, वो भी देख लीजिएगा।
    LLM_IN  suniye wiper se bhi aawaz aa rahi thi wo bhi dekh lijiyega
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Anjali Kushwaha जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं अंजली बोल रही हूँ।
    LLM_IN  haan main anjali bol rahi hoon
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R1-8ca54363
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी, शुक्रिया Anjali जी। आपकी Baleno की service चल रही है, और काम के दौरान front brake pads और discs में extra काम दिखा है। क्या अभी दो मिनट बात कर सकते हैं?
    PLAYED  (full)
T4  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T5  SAY     पहला item front brake pads का है, जिसका charge दो हज़ार आठ सौ रुपये है। इसे जोड़ने पर total अठारह हज़ार पाँच सौ से बढ़कर इक्कीस हज़ार तीन सौ रुपये हो जाएगा। क्या pads का काम करवाना है?
    PLAYED  (full)
T6  CLEAN   रुकिए
    LLM_IN  rukiye
T7  SAY     जी, आराम से देख लीजिए।
    PLAYED  (full)
T8  CLEAN   और discs का कितना पड़ेगा?
    LLM_IN  aur discs ka kitna padega
T9  SAY     front brake discs का charge तीन हज़ार छह सौ रुपये है। pads और discs दोनों करवाएँ तो total चौबीस हज़ार नौ सौ रुपये हो जाएगा। आप क्या करवाना चाहेंगी?
    PLAYED  (full)
T10  CLEAN   अच्छा।
    LLM_IN  achha
T11  SAY     जी। तो pads, discs, दोनों करवाने हैं, या सिर्फ़ एक?
    PLAYED  (full)
T12  CLEAN   अगर दोनों करवाएं, या सिर्फ़ pads करवाएं, तो गाड़ी आज शाम छह बजे तक मिल जाएगी?
    LLM_IN  agar dono karwayen ya sirf pads karwayen to gaadi aaj shaam chhe baje tak mil jayegi
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2", "I-3"]})  receipt=R2-c73bf4ff
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2", "I-3"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-17T11:30:00+05:30", "estimate_only": true}
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-344591b4
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T13  SAY     जी, दोनों में time अलग है। सिर्फ़ pads करवाएँ तो गाड़ी शाम सात बजे तक मिलेगी। दोनों करवाएँ तो कल, सत्रह November को, साढ़े ग्यारह बजे तक मिलेगी। आप क्या करवाना चाहेंगी?
    PLAYED  (full)
T14  CLEAN   pads
    LLM_IN  pads
T15  SAY     ठीक है। तो सिर्फ़ front brake pads, दो हज़ार आठ सौ रुपये, और नया total इक्कीस हज़ार तीन सौ रुपये। discs नहीं होंगे। मैं यह approve कर दूँ?
    PLAYED  (full)
T16  CLEAN   हाँ, कर दीजिए।
    LLM_IN  haan kar dijiye
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approve-1"})  receipt=R4-37b1d696
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
T17  SAY     जी, pads approve हो गए हैं। नया total इक्कीस हज़ार तीन सौ रुपये है, और गाड़ी आज शाम सात बजे तक मिलेगी। discs के बिना ही गाड़ी दी जाएगी। क्या मैं revised estimate WhatsApp पर भेज दूँ?
    PLAYED  (full)
T18  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R5-54d2861b
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T19  SAY     जी, revised estimate WhatsApp पर भेज दिया है। कुछ और पूछना है?
    PLAYED  (full)
T20  CLEAN   नहीं, बस इतना।
    LLM_IN  nahi bas itna
T21  SAY     ठीक है Anjali जी, शुक्रिया। शाम सात बजे तक गाड़ी तैयार मिलेगी। नमस्ते!
    PLAYED  (full)
T22  CLEAN   नमस्ते, ठीक है।
    LLM_IN  namaste theek hai
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मेरी बात यूसुफ़ रस्तोगी जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं यूसुफ़ बोल रहा हूँ। अरे बेटा उधर मत जाओ, गिर जाओगे! हाँ, बताइए रोहित जी।
    LLM_IN  haan main yusuf bol raha hoon are beta udhar mat jao gir jaoge haan bataiye rohit ji
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R2-6652e7fd
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी यूसुफ़ जी, आपकी Baleno की service चल रही है। चेक करते हुए front brake pads का extra काम निकला है, जिसका charge दो हज़ार आठ सौ रुपये है। क्या अभी दो मिनट बात कर सकते हैं?
    PLAYED  (full)
T4  CLEAN   हाँ बोलिए, पर मैंने तो पहले ही brake का बोल दिया था?
    LLM_IN  haan boliye par maine to pehle hi brake ka bol diya tha
T5  SAY     जी, हो सकता है आपने बताया हो, लेकिन job card में front brake pads की approval अभी pending दिख रही है। तो क्या front brake pads दो हज़ार आठ सौ रुपये में करवा दूँ?
    PLAYED  (full)
T6  CLEAN   जरूरी है क्या?
    LLM_IN  zaroori hai kya
T7  SAY     ये ज़रूरी है या नहीं, इसकी wear वाली detail मेरे सामने नहीं है। बस इतना दिख रहा है कि check में ये extra काम निकला है। फ़ैसला आपका है। चाहें तो मैं इसे छोड़ दूँ, तब car इसके बिना ही deliver होगी।
    PLAYED  (full)
T8  CLEAN   कुल बिल कितना बन जाएगा?
    LLM_IN  kul bill kitna ban jaayega
T9  SAY     अभी तक का approved काम अठारह हज़ार पाँच सौ रुपये का है। Brake pads जुड़ने पर कुल इक्कीस हज़ार तीन सौ रुपये हो जाएगा। एक front brake discs का भी extra काम pending है, तीन हज़ार छह सौ रुपये का, उसके साथ कुल चौबीस हज़ार नौ सौ रुपये बनेगा। Discs के बारे में भी बताऊँ?
    PLAYED  (full)
T10  CLEAN   नहीं discs रहने दीजिए, सिर्फ़ brake pads कर दीजिए।
    LLM_IN  nahi discs rehne sirf brake pads kar dijiye
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-8d8ffcec
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T11  SAY     ठीक है, discs छोड़ देते हैं। तो सिर्फ़ front brake pads, दो हज़ार आठ सौ रुपये, और कुल इक्कीस हज़ार तीन सौ रुपये होगा। इससे delivery शाम छह बजे की जगह सात बजे हो जाएगी। क्या मैं इसे approve कर दूँ?
    PLAYED  ठीक है, discs छोड़ देते हैं।  [agent_reply_interrupted at_word=6 unspoken="तो सिर्फ़ front brake pads, दो हज़ार आठ सौ रुपये, और कुल इक्कीस हज़ार तीन सौ रुपये होगा। इससे delivery शाम छह बजे की जगह सात बजे हो जाएगी। क्या मैं इसे approve कर दूँ?"]
T12  CLEAN   गाड़ी शाम छह बजे तक मिल जाएगी ना?
    LLM_IN  gaadi shaam 6 baje tak mil jaayegi na
T13  SAY     जी, brake pads के साथ car शाम सात बजे तक मिलेगी, छह बजे नहीं। Pads के बिना छह बजे ही रहेगी। आप कौन सा चाहेंगे?
    PLAYED  (full)
T14  CLEAN   सात बजे ही कर दीजिए, pads करवा दीजिए।
    LLM_IN  saat baje hi kar dijiye pads karwa dijiye
T15  SAY     जी। तो मैं सिर्फ़ front brake pads, दो हज़ार आठ सौ रुपये, approve कर रहा हूँ। Discs नहीं होंगे, कुल इक्कीस हज़ार तीन सौ रुपये होगा, और car शाम सात बजे तक मिलेगी। यह सही है?
    PLAYED  (full)
T16  CLEAN   हाँ, बिल्कुल सही है, ऐसे ही कर दीजिए।
    LLM_IN  haan bilkul sahi hai aise hi kar dijiye
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"})  receipt=R4-deaf708f
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
T17  SAY     Front brake pads की approval record हो गई है। कुल इक्कीस हज़ार तीन सौ रुपये है और car शाम सात बजे तक तैयार होगी। Discs के बिना ही car दी जाएगी। क्या मैं revised estimate WhatsApp पर भेज दूँ?
    PLAYED  (full)
T18  CLEAN   हाँ, WhatsApp पर भेज दीजिए, मैं देख लूँगा।
    LLM_IN  haan WhatsApp par bhej dijiye main dekh loonga
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R5-57166c8b
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
T19  SAY     यूसुफ़ जी, WhatsApp वाला estimate गया या नहीं, यह मैं confirm नहीं कर पाया। कुछ देर में न आए तो बता दीजिए, मैं दोबारा भेज दूँगा। क्या अभी एक बार फिर कोशिश करूँ?
    PLAYED  (full)
T20  CLEAN   नहीं, रहने दीजिए, मैं बाद में देख लूँगा।
    LLM_IN  nahi rehne dijiye main
    LLM_IN  baad mein dekh loonga
T21  SAY     ठीक है यूसुफ़ जी। Pads का काम चल रहा है, car शाम सात बजे तक तैयार होगी। धन्यवाद।
    PLAYED  (full)
T22  CLEAN   ठीक है भैया, मैं शाम को आता हूँ।
    LLM_IN  theek hai bhaiya main shaam ko aata hoon
```

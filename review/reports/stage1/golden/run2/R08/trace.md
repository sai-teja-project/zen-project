```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?
    PLAYED  नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ।  [agent_reply_interrupted at_word=10 unspoken="क्या मेरी बात Rakesh Verma जी से हो रही है?"]
T2  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T3  SAY     जी, आपकी service booking के बारे में call किया है। क्या मैं Rakesh Verma जी से बात कर रहा हूँ?
    PLAYED  (full)
T4  CLEAN   हाँ, राकेश ही बोल रहा हूँ। भाई कल मैं गाड़ी नहीं ला पाऊँगा, office में meeting है।
    LLM_IN  haan rakesh hi bol raha hoon bhai kal main gaadi nahi laa paunga office mein meeting hai
T5  SAY     ठीक है जी, कोई दिक्कत नहीं। आपकी कल की service booking को आगे shift कर देते हैं। आप किस दिन गाड़ी ला पाएँगे?
    PLAYED  (full)
T6  CLEAN   Thursday को रख लीजिए, उन्नीस तारीख को।
    LLM_IN  Thursday ko rakh lijiye 19 tareekh ko
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-570d2880
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T7  SAY     उन्नीस November को दो slots खाली हैं, सुबह ग्यारह से बारह बजे और दोपहर तीन से चार बजे। इनमें से कौन सा आपके लिए ठीक रहेगा?
    PLAYED  (full)
T8  CLEAN   वही पहले वाला ठीक है, कर दीजिए।
    LLM_IN  wahi pehle wala
    LLM_IN  theek hai kar dijiye
T9  SAY     ठीक है जी। मैं आपकी service उन्नीस November, गुरुवार को सुबह ग्यारह बजे से बारह बजे वाले slot में कर दूँ? बस एक बार हाँ बोल दीजिए।
    PLAYED  (full)
T10  CLEAN   हाँ, बिल्कुल, confirm कर दीजिए।
    LLM_IN  haan bilkul confirm kar dijiye
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R2-a3e181e7
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T11  SAY     जी, आपकी service अब उन्नीस November, गुरुवार को सुबह ग्यारह से बारह बजे के लिए booking हो गई है। क्या मैं confirmation WhatsApp पर भेज दूँ?
    PLAYED  (full)
T12  CLEAN   हाँ, भेज दीजिए। शुक्रिया।
    LLM_IN  haan bhej dijiye shukriya
    ⟶ send_document({"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"})  receipt=R3-de82647f
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T13  SAY     जी, confirmation WhatsApp पर भेज दिया है। उन्नीस November को ग्यारह बजे workshop में मिलते हैं, धन्यवाद।
    PLAYED  (full)
T14  CLEAN   ठीक है, थैंक यू।
    LLM_IN  theek hai thank you
```

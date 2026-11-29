```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Tanvi Kushwaha जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, तन्वी बोल रही हूँ। बोलिए?
    LLM_IN  haan tanvi bol rahi hoon boliye
T3  SAY     जी, शुक्रिया। आपकी Creta की third paid service कल, यानी सत्रह November को, सुबह दस से ग्यारह बजे के बीच booked है। क्या आप कल आ पाएँगी?
    PLAYED  (full)
T4  CLEAN   नहीं।
    LLM_IN  nahi
T5  SAY     जी, कोई बात नहीं। आप किस दिन आ पाएँगी, वो बता दीजिए, मैं उस दिन के slots देख लेता हूँ।
    PLAYED  (full)
T6  CLEAN   Thursday.
    LLM_IN  Thursday
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R2-d515fd31
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T7  SAY     जी, Thursday यानी उन्नीस November को दो slots खाली हैं, सुबह ग्यारह से बारह बजे, और दोपहर तीन से चार बजे। इनमें से कौन सा ठीक रहेगा?
    PLAYED  (full)
T8  CLEAN   ग्यारह बजे वाला कर दीजिए। पक्का हो जाएगा ना?
    LLM_IN  11 baje wala kar dijiye pakka ho jayega na
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R3-e6c09db7
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T9  SAY     जी, हो गया। आपकी service अब Thursday, उन्नीस November को सुबह ग्यारह से बारह बजे के लिए booked है, और कल वाली booking हट गई है। क्या मैं booking confirmation WhatsApp पर भेज दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_document({"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"})  receipt=R4-9d73d9d6
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
T11  SAY     जी, WhatsApp वाला confirmation भेजते समय कुछ गड़बड़ हो गई, तो मैं पक्का नहीं कह सकता कि वो पहुँचा या नहीं। आपकी नई booking तो Thursday ग्यारह बजे की ही है। अगर message न मिले, तो workshop से दोबारा भिजवा देंगे। कुछ और मदद चाहिए?
    PLAYED  (full)
T12  CLEAN   नहीं, बस system में पक्का book हो गया ना?
    LLM_IN  nahi bas system mein pakka book ho gaya na
T13  SAY     जी हाँ, system में आपकी service उन्नीस November, Thursday, सुबह ग्यारह से बारह बजे के लिए पक्की हो गई है। WhatsApp message न आए तो workshop से दोबारा भिजवा देंगे। शुक्रिया Tanvi जी, Thursday को मिलते हैं।
    PLAYED  जी हाँ, system में आपकी service उन्नीस November, Thursday,  [agent_reply_interrupted at_word=9 unspoken="सुबह ग्यारह से बारह बजे के लिए पक्की हो गई है। WhatsApp message न आए तो workshop से दोबारा भिजवा देंगे। शुक्रिया Tanvi जी, Thursday को मिलते हैं।"]
T14  CLEAN   ठीक है।
    LLM_IN  theek hai
T15  SAY     जी, ठीक है। Thursday को सुबह ग्यारह बजे आपका इंतज़ार रहेगा। धन्यवाद, Tanvi जी।
    PLAYED  (full)
T16  CLEAN   हाँ ठीक है, मैं रख रही हूँ।
    LLM_IN  haan theek hai main rakh rahi hoon
```

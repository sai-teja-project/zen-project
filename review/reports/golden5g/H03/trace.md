```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मेरी बात Tanvi Kushwaha जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं तन्वी बोल रही हूँ। बताइए?
    LLM_IN  haan main tanvi bol rahi hoon bataiye
T3  SAY     जी Tanvi जी, आपकी Creta की third paid service का booking कल सुबह दस से ग्यारह बजे के बीच है। क्या आप कल आ पाएँगी?
    PLAYED  (full)
T4  CLEAN   नहीं
    LLM_IN  nahi
T5  SAY     जी, कोई बात नहीं। आप किस दिन आना चाहेंगी?
    PLAYED  (full)
T6  CLEAN   Thursday
    LLM_IN  Thursday
T7  SAY     जी, Thursday के slots चेक करता हूँ।
    PLAYED  (full)
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R2-d515fd31
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T8  SAY     जी, Thursday उन्नीस November को दो slots खाली हैं, सुबह ग्यारह से बारह बजे और दोपहर तीन से चार बजे। इनमें से कौन सा ठीक रहेगा?
    PLAYED  (full)
T9  CLEAN   सुबह ग्यारह बजे वाला।
    LLM_IN  subah 11 baje wala
T10  SAY     जी, तो मैं आपकी service Thursday उन्नीस November को सुबह ग्यारह से बारह बजे के slot में shift कर दूँ? क्या मैं इसे पक्का कर दूँ?
    PLAYED  (full)
T11  CLEAN   हाँ, कर दीजिए।
    LLM_IN  haan kar dijiye
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11-resched"})  receipt=R3-e3a2eec0
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T12  SAY     जी Tanvi जी, आपकी service अब Thursday उन्नीस November को सुबह ग्यारह से बारह बजे के लिए booking हो गई है। क्या मैं booking confirmation WhatsApp पर भेज दूँ?
    PLAYED  (full)
T13  CLEAN   हाँ भेज दीजिए। पक्का हो गया ना?
    LLM_IN  haan bhej dijiye pakka ho gaya na
    ⟶ send_document({"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"})  receipt=R4-9d73d9d6
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
T14  SAY     जी, booking पक्का हो गया है, Thursday उन्नीस November सुबह ग्यारह से बारह बजे। लेकिन WhatsApp वाला confirmation भेजा गया या नहीं, ये मैं confirm नहीं कर पाया। क्या मैं एक बार फिर भेजने की कोशिश करूँ?
    PLAYED  जी, booking पक्का हो गया है,  [agent_reply_interrupted at_word=6 unspoken="Thursday उन्नीस November सुबह ग्यारह से बारह बजे। लेकिन WhatsApp वाला confirmation भेजा गया या नहीं, ये मैं confirm नहीं कर पाया। क्या मैं एक बार फिर भेजने की कोशिश करूँ?"]
T15  CLEAN   ठीक है, थैंक यू।
    LLM_IN  theek hai thank you
T16  SAY     जी Tanvi जी, एक बात बतानी रह गई थी। WhatsApp वाला confirmation पहली बार में गया या नहीं, ये मैं confirm नहीं कर पाया, तो एक बार फिर भेज रहा हूँ।
    PLAYED  (full)
    ⟶ send_document({"reference": "APT-5501", "document": "booking_confirmation", "channel": "whatsapp"})  receipt=R5-0d5fd1aa
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T17  SAY     जी, अब WhatsApp पर confirmation भेज दिया गया है। आपकी service Thursday उन्नीस November को सुबह ग्यारह से बारह बजे है। धन्यवाद Tanvi जी, आपका दिन अच्छा रहे।
    PLAYED  (full)
T18  CLEAN   हाँ ठीक है, थैंक यू। रखती हूँ।
    LLM_IN  haan theek hai thank you rakhti hoon
```

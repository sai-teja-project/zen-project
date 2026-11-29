```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मैं Sandeep Tiwari जी से बात कर रहा हूँ?
    PLAYED  (full)
T2  CLEAN   हाँ।
    LLM_IN  haan
T3  SAY     जी, धन्यवाद। आपकी Creta की third paid service का appointment कल सुबह दस से ग्यारह बजे का है, क्या आप कल आ पाएँगे?
    PLAYED  (full)
T4  CLEAN   नहीं, कल नहीं।
    LLM_IN  nahi kal nahi
T5  SAY     जी, कोई बात नहीं। आप किस दिन आना चाहेंगे?
    PLAYED  (full)
T6  CLEAN   बृहस्पतिवार को ग्यारह बजे के आसपास का देखो।
    LLM_IN  brihaspativar ko gyarah baje ke aaspaas ka dekho
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-dfaa8a91
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T7  SAY     जी, उन्नीस November, गुरुवार को ग्यारह से बारह बजे का slot खाली है। इसके अलावा तीन से चार बजे का भी है। ग्यारह वाला रख दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ, ग्यारह वाला ही कर दो। पक्का है ना?
    LLM_IN  haan gyarah wala hi kar do pakka hai na
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R2-be1e3214
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T9  SAY     जी, पक्का हो गया। आपकी service अब गुरुवार, उन्नीस November को ग्यारह से बारह बजे की है। आपको उसी दिन workshop पर मिलते हैं, धन्यवाद।
    PLAYED  (full)
T10  CLEAN   ठीक है, रख रहा हूँ।
    LLM_IN  theek hai raha hoon
```

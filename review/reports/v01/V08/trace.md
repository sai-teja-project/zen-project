```text
T1  SAY     नमस्ते, मैं Chhota Nagpur Cars, Ranchi से Swati बोल रही हूँ। क्या मेरी बात Rizwan Saxena जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, बोल रहा हूँ।
    LLM_IN  haan bol raha hoon
T3  SAY     जी, शुक्रिया Rizwan जी। कल सुबह दस से ग्यारह बजे आपकी Creta की service का booking है, वो आपके लिए ठीक है?
    PLAYED  जी, शुक्रिया Rizwan जी।  [agent_reply_interrupted at_word=4 unspoken="कल सुबह दस से ग्यारह बजे आपकी Creta की service का booking है, वो आपके लिए ठीक है?"]
T4  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T5  SAY     जी, कल सुबह दस से ग्यारह बजे आपकी Creta की तीसरी paid service का booking है। क्या ये time आपके लिए ठीक है?
    PLAYED  (full)
T6  CLEAN   नहीं, मुश्किल है।
    LLM_IN  nahi mushkil hai
T7  SAY     जी, कोई बात नहीं। आप किस दिन आ सकेंगे?
    PLAYED  (full)
T8  CLEAN   गुरुवार को ग्यारह बजे ठीक रहेगा, उन्नीस तारीख को।
    LLM_IN  guruwar ko gyarah baje theek
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R2-bc6eff5a
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R3-75d18615
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T9  SAY     जी, गुरुवार उन्नीस November को ग्यारह से बारह बजे का slot खाली है। इसी में आपकी service reschedule कर दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ, गुरुवार ग्यारह बजे का कर दीजिए।
    LLM_IN  haan guruwar gyarah baje ka kar dijiye
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R4-9e838ec3
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T11  SAY     जी, आपकी service अब गुरुवार उन्नीस November को ग्यारह से बारह बजे के लिए reschedule हो गई है। गाड़ी उसी time पर workshop ले आइए। नमस्कार।
    PLAYED  (full)
T12  CLEAN   हाँ ठीक है, मैं गुरुवार को आऊँगा, धन्यवाद।
    LLM_IN  haan theek main guruwar ko aaunga dhanyavaad
```

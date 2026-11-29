```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Vikas Gupta जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, Vikas Gupta।
    LLM_IN  haan Vikas Gupta
T3  SAY     जी Vikas जी, आपकी Creta की third paid service कल सुबह दस से ग्यारह बजे के लिए booked है। क्या आप कल आ पा रहे हैं?
    PLAYED  (full)
T4  CLEAN   नहीं।
    LLM_IN  nahi
T5  SAY     ठीक है जी। किस दिन आ सकते हैं आप?
    PLAYED  (full)
T6  CLEAN   मुझे बुधवार नहीं, उसके बाद वाला कोई दिन चाहिए।
    LLM_IN  mujhe budhvar nahi uske baad
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-65abd505
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T7  SAY     ठीक है जी, बुधवार के बाद गुरुवार, उन्नीस November को दो slot हैं। ग्यारह से बारह बजे, और तीन से चार बजे।
    PLAYED  (full)
T8  CLEAN   हाँ, ग्यारह बजे।
    LLM_IN  haan gyarah baje
T9  SAY     ठीक है जी। तो गुरुवार, उन्नीस November, सुबह ग्यारह से बारह बजे वाला slot पक्का कर दूँ, आपकी service के लिए?
    PLAYED  (full)
T10  CLEAN   हाँ, गुरुवार ग्यारह बजे ठीक है जी।
    LLM_IN  haan guruvaar gyarah baje theek hai ji
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R2-ddd76365
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T11  SAY     जी Vikas जी, आपकी service गुरुवार, उन्नीस November को सुबह ग्यारह से बारह बजे के लिए booked हो गई है। उस दिन गाड़ी लेकर workshop आ जाइए। धन्यवाद, नमस्कार।
    PLAYED  (full)
T12  CLEAN   तीसरी service फ्री थी ना? कोई charge लगेगा?
    LLM_IN  teesri service free thi na charge lagega
```

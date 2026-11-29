```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Sandeep Khan जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, जी बोल रहा हूँ।
    LLM_IN  haan ji bol raha hoon
T3  SAY     जी Sandeep जी, शुक्रिया। आपकी Creta की third paid service कल सुबह दस से ग्यारह बजे की booking है, तो क्या आप कल आ पाएँगे?
    PLAYED  (full)
T4  CLEAN   नहीं, कल सुबह तो डॉक्टर से मिलना है।
    LLM_IN  nahi kal subah to doctor se milna hai
T5  SAY     जी, कोई बात नहीं। आप किस दिन आना चाहेंगे?
    PLAYED  (full)
T6  CLEAN   अगले हफ्ते किसी दिन हो पाएगा?
    LLM_IN  agle hafte kisi din ho payega
T7  SAY     जी ठीक है। अगले हफ़्ते कौन सा दिन आपके लिए ठीक रहेगा?
    PLAYED  (full)
T8  CLEAN   बुधवार?
    LLM_IN  budhwar
    ⟶ get_service_slots({"date": "2026-11-25", "workshop_id": "WS-01"})  receipt=R1-b22e0141
      ← {"date": "2026-11-25", "workshop_open": true, "slots": []}
T9  SAY     माफ़ कीजिए Sandeep जी, पच्चीस November बुधवार को कोई slot खाली नहीं है। क्या अगले हफ़्ते कोई और दिन देख लूँ?
    PLAYED  (full)
T10  CLEAN   अच्छा।
    LLM_IN  achha
    ⟶ get_service_slots({"date": "2026-11-24", "workshop_id": "WS-01"})  receipt=R2-19996d6f
      ← {"date": "2026-11-24", "workshop_open": true, "slots": []}
    ⟶ get_service_slots({"date": "2026-11-26", "workshop_id": "WS-01"})  receipt=R3-c5747856
      ← {"date": "2026-11-26", "workshop_open": true, "slots": []}
    ⟶ get_service_slots({"date": "2026-11-23", "workshop_id": "WS-01"})  receipt=R4-bd69f81f
      ← {"date": "2026-11-23", "workshop_open": true, "slots": []}
    ⟶ get_service_slots({"date": "2026-11-27", "workshop_id": "WS-01"})  receipt=R5-ce1a5af0
      ← {"date": "2026-11-27", "workshop_open": true, "slots": []}
    ⟶ get_service_slots({"date": "2026-11-28", "workshop_id": "WS-01"})  receipt=R6-f680114d
      ← {"date": "2026-11-28", "workshop_open": true, "slots": []}
T11  SAY     जी Sandeep जी, मैंने अगले हफ़्ते सोमवार से शनिवार तक देखा, किसी दिन कोई slot खाली नहीं है। अभी आपकी कल वाली booking वैसी ही है, उसे मैं बदल नहीं रहा। चाहें तो मैं किसी time पर callback करवा दूँ, जब नए slots खुलें?
    PLAYED  (full)
T12  CLEAN   हाँ।
    LLM_IN  haan
T13  SAY     जी ठीक है। Callback किस दिन और कितने बजे चाहिए, ये बता दीजिए।
    PLAYED  (full)
T14  CLEAN   कल दोपहर दो बजे के बाद कर लीजिए।
    LLM_IN  kal dopahar do baje ke baad kar lijiye
T15  SAY     जी। कल दोपहर ढाई बजे ठीक रहेगा, या कोई और exact time बताइए?
    PLAYED  (full)
T16  CLEAN   हाँ, ढाई बजे बिल्कुल ठीक है।
    LLM_IN  haan dhai baje bilkul theek hai
    ⟶ schedule_callback({"customer_id": "CUST-1001", "when": "2026-11-17T14:30:00+05:30", "note": "Customer cannot make 17 Nov 10-11 appointment (APT-5501, Creta UP32AB4721, 3rd paid service); wants Wednesday 25 Nov next week but no slots Mon-Sat that week. Existing booking unchanged. Callback to offer new slots."})  receipt=R7-cf74cfbb
      ← {"callback_id": "CB-0001", "when": "2026-11-17T14:30:00+05:30", "status": "scheduled"}
T17  SAY     जी Sandeep जी, callback कल दोपहर ढाई बजे के लिए set हो गया है। तब तक आपकी कल वाली booking वैसी ही रहेगी, और callback पर हम नए slot की बात करेंगे। शुक्रिया।
    PLAYED  (full)
T18  CLEAN   ठीक है भैया, बहुत-बहुत शुक्रिया, नमस्ते।
    LLM_IN  theek hai bhaiya bahut bahut shukriya namaste
```

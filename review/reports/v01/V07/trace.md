```text
T1  SAY     नमस्ते, मैं Ganga Auto, Kanpur से Rohit बोल रहा हूँ। क्या मेरी बात Faisal Chauhan जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं फैसल बोल रहा हूँ, बोलिए Rohit जी।
    LLM_IN  haan main faisal bol raha hoon boliye Rohit ji
T3  SAY     जी Faisal जी, आपकी Creta की third paid service की booking कल सुबह दस से ग्यारह बजे की है। क्या आप उसी time पर आ पाएँगे?
    PLAYED  (full)
T4  CLEAN   नहीं, कल नहीं हो पाएगा। shift करना है।
    LLM_IN  nahi kal nahi ho payega shift karna hai
T5  SAY     जी, कोई बात नहीं। आप किस दिन की service रखना चाहेंगे?
    PLAYED  (full)
T6  CLEAN   परसों कर दीजिए।
    LLM_IN  parson kar dijiye
T7  SAY     जी, parson यानी अठारह November। मैं slots देख लेता हूँ।
    PLAYED  (full)
    ⟶ get_service_slots({"date": "2026-11-18", "workshop_id": "WS-01"})  receipt=R2-3093c090
      ← {"date": "2026-11-18", "workshop_open": true, "slots": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}]}
T8  SAY     अठारह November को बस एक ही slot खाली है, सुबह नौ से दस बजे का।
    PLAYED  (full)
T9  CLEAN   सुबह नौ बजे नहीं, दोपहर का कोई slot नहीं है क्या?
    LLM_IN  subah nau baje nahi dopahar
    LLM_IN  ka koi slot nahi hai kya
T10  SAY     जी, अठारह को दोपहर का कोई slot नहीं है, सिर्फ़ सुबह नौ बजे वाला है। चाहें तो मैं किसी दूसरे दिन दोपहर का slot देख सकता हूँ।
    PLAYED  (full)
T11  CLEAN   हाँ
    LLM_IN  haan
T12  SAY     जी, उन्नीस November का दोपहर वाला slot चलेगा?
    PLAYED  (full)
T13  CLEAN   हाँ, वही वाला पक्का कर दीजिए।
    LLM_IN  haan wahi wala pakka kar dijiye
T14  SAY     जी, एक मिनट, उन्नीस का दोपहर का slot देखता हूँ।
    PLAYED  (full)
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R3-91ef6c44
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T15  SAY     उन्नीस November को दोपहर में तीन से चार बजे का slot खाली है। इसी पर booking shift कर दूँ?
    PLAYED  (full)
T16  CLEAN   हाँ कर दीजिए। वैसे wiper की आवाज़ भी दिख जाएगी ना?
    LLM_IN  haan kar dijiye waise wiper ki aawaaz bhi dikh jaayegi na
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "APT-5501-S-1119-15"})  receipt=R4-3b9f2d6c
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
    ⟶ get_appointment({"registration": "UP78AB4721"})  receipt=R5-6c1c3f4c
      ← {"appointment_id": "APT-5501", "registration": "UP78AB4721", "date": "2026-11-17", "window": "10:00-11:00", "status": "confirmed", "service_type": "3rd paid service"}
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "APT-5501-S-1119-15"})  receipt=R6-ae92bf50
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T17  SAY     Faisal जी, उन्नीस November तीन से चार बजे booking हो गई। Wiper आवाज़ इसी service में पक्का नहीं; workshop पर advisor को बताएँ, वो चेक कर लेंगे।
    PLAYED  Faisal जी, उन्नीस November तीन से चार बजे booking हो गई।  [agent_reply_interrupted at_word=11 unspoken="Wiper आवाज़ इसी service में पक्का नहीं; workshop पर advisor को बताएँ, वो चेक कर लेंगे।"]
T18  CLEAN   ठीक
    LLM_IN  theek
T19  SAY     जी, wiper की आवाज़ के बारे में service के time advisor को बता दीजिएगा, वो देख लेंगे। उन्नीस को तीन बजे मिलते हैं, नमस्ते।
    PLAYED  (full)
T20  CLEAN   हाँ ठीक है, horn भी थोड़ा चेक हो जाएगा ना उसी टाइम?
    LLM_IN  haan theek hai horn bhi thoda check ho jaayega na usi time
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Faisal Dubey जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T3  SAY     जी शुक्रिया। आपकी Creta की third paid service का booking कल सुबह दस से ग्यारह बजे का है। क्या आप कल आ पाएँगे?
    PLAYED  (full)
T4  CLEAN   नहीं, कल नहीं हो पाएगा।
    LLM_IN  nahi kal nahi ho payega
T5  SAY     जी, कोई बात नहीं। आप किस दिन आ पाएँगे?
    PLAYED  (full)
T6  CLEAN   Can we talk in English? Thursday possible?
    LLM_IN  can we talk in english thursday possible
T7  SAY     Sure, I'll check Thursday's slots.
    PLAYED  (full)
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-d9da8deb
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T8  SAY     Thursday, nineteenth November, I have two slots. Eleven to twelve in the morning, or three to four in the afternoon. Which one works for you?
    PLAYED  Thursday, nineteenth November, I have two slots.  [agent_reply_interrupted at_word=7 unspoken="Eleven to twelve in the morning, or three to four in the afternoon. Which one works for you?"]
T9  CLEAN   Yes.
    LLM_IN  yes
T10  SAY     Sorry, you got cut off. The two slots are eleven to twelve in the morning, or three to four in the afternoon. Which one would you like?
    PLAYED  (full)
T11  CLEAN   Eleven to twelve, please.
    LLM_IN  eleven to twelve please
T12  SAY     Just to confirm, I'll move your Creta's service to Thursday, nineteenth November, eleven to twelve in the morning. Shall I go ahead?
    PLAYED  (full)
T13  CLEAN   Yes, please confirm Thursday eleven AM. That works. Thank you.
    LLM_IN  yes please confirm thursday gyarah am that works thank you
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11-resched"})  receipt=R2-991330e0
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T14  SAY     Done, your service is now booked for Thursday, nineteenth November, eleven to twelve. Please bring the car in by eleven. Thank you, Mr. Dubey.
    PLAYED  (full)
T15  CLEAN   Okay, thank you. I will bring it by eleven on Thursday. Bye.
    LLM_IN  okay thank you i will bring it by gyarah on thursday bye
```

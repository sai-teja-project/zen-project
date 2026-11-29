```text
T1  SAY     नमस्ते, मैं Magadh Motors, Patna से Aditya बोल रहा हूँ। क्या मेरी बात Meenakshi Khan जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T3  SAY     जी, धन्यवाद। आपकी Creta की third paid service कल सुबह दस से ग्यारह बजे के लिए booked है। क्या आप उसी time पर आ पाएँगे?
    PLAYED  (full)
    LLM_IN  [no_input 6000ms]
T4  SAY     जी, कल सुबह दस बजे वाली service के लिए आ पाएँगे आप, या time बदलना है?
    PLAYED  (full)
T5  CLEAN   कल तीन बजे बाद ही।
    LLM_IN  kal teen baje baad hi
T6  SAY     जी, कल तीन बजे के बाद के slots देख लेता हूँ।
    PLAYED  (full)
    ⟶ get_service_slots({"date": "2026-11-17", "workshop_id": "WS-01"})  receipt=R1-f3bcddce
      ← {"date": "2026-11-17", "workshop_open": true, "slots": [{"slot_id": "S-1117-15", "window": "15:00-16:00"}]}
T7  SAY     कल तीन से चार बजे वाला एक slot खाली है। उसके बाद का कोई slot नहीं है। क्या ये रख दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ, कल तीन से चार वाला कर दीजिए।
    LLM_IN  haan kal teen se char wala kar dijiye
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1117-15", "idempotency_key": "APT-5501-S-1117-15-20261116"})  receipt=R2-f3ed36de
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-17", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T9  SAY     जी, आपकी service अब कल दोपहर तीन से चार बजे के लिए booked हो गई है। गाड़ी उसी time पर ले आइए। कुछ और पूछना है?
    PLAYED  (full)
T10  CLEAN   नहीं, बस time मत बदलिएगा फिर से।
    LLM_IN  nahi bas time mat badliyega phir se
T11  SAY     जी, बिल्कुल नहीं बदलेंगे। कल तीन बजे आपका इंतज़ार रहेगा, नमस्कार।
    PLAYED  (full)
T12  CLEAN   हाँ ठीक है, पर मुझे confirmation message आएगा क्या WhatsApp पर? drive कर रही हूँ तो मुझे ध्यान रहेगा।
    LLM_IN  haan theek hai par mujhe confirmation message kya WhatsApp par drive kar rahi hoon to mujhe dhyan rahega
```

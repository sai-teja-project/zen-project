```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Pankaj Khan जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T3  SAY     जी Pankaj जी, आपकी Creta की third paid service का booking कल सुबह दस से ग्यारह बजे के लिए है। क्या आप कल आ रहे हैं?
    PLAYED  (full)
T4  CLEAN   नहीं, कल नहीं हो पाएगा। थोड़ा काम आ गया है, तो कल सुबह नहीं आ सकते। इसको किसी और दिन के लिए reschedule कर दीजिए।
    LLM_IN  nahi kal nahi ho payega thoda kaam aa gaya hai to kal subah
T5  SAY     जी, कोई बात नहीं। आप किस दिन आना चाहेंगे? मैं उस दिन के slots देख लेता हूँ।
    PLAYED  (full)
T6  CLEAN   इस हफ्ते बाद में, Thursday दोपहर का slot देखिए।
    LLM_IN  is hafte baad mein Thursday dopahar ka slot dekhiye
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-cb9c706c
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T7  SAY     जी, उन्नीस November, Thursday को दोपहर में तीन से चार बजे का slot खाली है। इसके अलावा सुबह ग्यारह से बारह बजे का भी है। तीन बजे वाला रख दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ।
    LLM_IN  haan
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "APT-5501-S-1119-15-20261116"})  receipt=R2-1012c307
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T9  SAY     जी Pankaj जी, आपकी service का booking अब Thursday, उन्नीस November को दोपहर तीन से चार बजे के लिए हो गया है। उस दिन workshop पर मिलते हैं, धन्यवाद।
    PLAYED  जी Pankaj जी, आपकी service का booking अब Thursday, उन्नीस November को दोपहर तीन से चार बजे के लिए हो गया है।  [agent_reply_interrupted at_word=22 unspoken="उस दिन workshop पर मिलते हैं, धन्यवाद।"]
T10  CLEAN   हाँ ठीक है, समझ गया। Thursday दोपहर तीन बजे आ जाऊँगा, रख लीजिए वही slot, बस confirm कर दीजिए।
    LLM_IN  haan theek hai samajh gaya Thursday dopahar teen baje aa jaunga rakh lijiye wahi slot bas confirm kar dijiye
T11  SAY     जी, वो slot confirm हो चुका है। Thursday, उन्नीस November को दोपहर तीन से चार बजे आपका booking पक्का है। धन्यवाद, Pankaj जी।
    PLAYED  (full)
T12  CLEAN   ठीक है, बहुत शुक्रिया। मैं Thursday को आ जाऊँगा, नमस्कार।
    LLM_IN  theek hai bahut shukriya main Thursday ko aa jaaunga namaskar
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मैं राकेश वर्मा जी से बात कर रहा हूँ?
    PLAYED  नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ।  [agent_reply_interrupted at_word=10 unspoken="क्या मैं राकेश वर्मा जी से बात कर रहा हूँ?"]
T2  CLEAN   हाँ Rohit जी, नमस्कार, बोलिए क्या बात है?
    LLM_IN  haan Rohit ji namaskar boliye kya baat hai
T3  SAY     जी नमस्कार, Awadh Motors से service के सिलसिले में call किया है। बात करने से पहले बस इतना पक्का कर लूँ, क्या मैं राकेश वर्मा जी से बात कर रहा हूँ?
    PLAYED  (full)
T4  CLEAN   हाँ, मैं राकेश वर्मा ही बोल रहा हूँ।
    LLM_IN  haan main rakesh verma hi bol raha hoon
T5  SAY     जी शुक्रिया वर्मा जी। आपकी Creta की third paid service कल सत्रह November को सुबह दस से ग्यारह बजे के लिए booked है। क्या आप कल आ पाएँगे?
    PLAYED  (full)
T6  CLEAN   नहीं, कल meeting है।
    LLM_IN  nahi kal meeting hai
T7  SAY     जी, कोई बात नहीं। आप किस दिन आना चाहेंगे?
    PLAYED  (full)
T8  CLEAN   इस हफ्ते Thursday उन्नीस तारीख को कोई slot मिल पाएगा क्या?
    LLM_IN  is hafte Thursday 19 tareekh
    LLM_IN  ko koi slot mil payega kya
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-570d2880
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T9  SAY     जी, उन्नीस November को दो slots खाली हैं, सुबह ग्यारह से बारह बजे और दोपहर तीन से चार बजे। इनमें से कौन सा आपके लिए ठीक रहेगा?
    PLAYED  (full)
T10  CLEAN   हाँ, वही पहले वाला ठीक रहेगा मेरे लिए। बस आप एक बार मुझे पक्का confirm कर दीजिए कि Thursday को ग्यारह बजे का slot lock हो गया है ना?
    LLM_IN  haan wahi pehle wala theek rahega mere liye bas aap ek baar mujhe pakka confirm kar dijiye ki Thursday ko 11 baje ka slot lock ho gaya hai na
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R2-a3e181e7
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T11  SAY     जी वर्मा जी, आपकी service का booking अब Thursday उन्नीस November को सुबह ग्यारह से बारह बजे के लिए confirm हो गया है। पहले वाला कल का slot हट गया है। आप Creta लेकर Thursday को workshop आ जाइए। कुछ और मदद चाहिए?
    PLAYED  (full)
T12  CLEAN   नहीं, बस इतना ही, थैंक यू।
    LLM_IN  nahi bas itna hi thank you
T13  SAY     जी शुक्रिया वर्मा जी। Thursday को मिलते हैं, नमस्ते।
    PLAYED  (full)
T14  CLEAN   ठीक है रोहित जी, बहुत-बहुत धन्यवाद। मैं Thursday को Creta लेकर ठीक ग्यारह बजे आ जाऊँगा, नमस्ते।
    LLM_IN  theek hai Rohit ji bahut bahut dhanyawaad Main Thursday ko Creta lekar theek 11 baje aa jaaunga namaste
```

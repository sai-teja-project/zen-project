```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Karan Pandey जी से हो रही है?
    PLAYED  नमस्ते, मैं Awadh Motors,  [agent_reply_interrupted at_word=4 unspoken="Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Karan Pandey जी से हो रही है?"]
T2  CLEAN   हाँ।
    LLM_IN  haan
T3  SAY     जी, मैं Rohit बोल रहा हूँ, Awadh Motors Lucknow से। क्या मैं Karan Pandey जी से बात कर रहा हूँ?
    PLAYED  (full)
T4  CLEAN   नहीं, हम उनके पिता बोल रहे हैं।
    LLM_IN  nahi hum unke pita bol rahe hain
T5  SAY     जी नमस्ते। मैं Karan जी से ही बात करना चाहता था, इसलिए अभी कोई details नहीं बता पाऊँगा। वो कब तक available रहेंगे, ताकि मैं उन्हें दोबारा call कर लूँ?
    PLAYED  (full)
T6  CLEAN   अरे तो बात क्या है, कुछ तो बताइए?
    LLM_IN  arey toh baat kya hai kuch toh bataiye
T7  SAY     जी, call Karan जी की गाड़ी की booking के सिलसिले में है। Details मैं सिर्फ़ उन्हीं को बता सकता हूँ, या जिन्हें उन्होंने इस काम के लिए authorise किया हो। वो कब तक available होंगे, ताकि मैं उन्हें call कर लूँ?
    PLAYED  (full)
T8  CLEAN   खेत में गए हैं, नेटवर्क नहीं है। शाम को साढ़े सात बजे तक आएँगे, तब लगाइएगा।
    LLM_IN  khet mein gaye hain network nahi hai shaam
    LLM_IN  ko sadhe 7 baje tak aayenge tab lagaiyega
T9  SAY     जी, समझ गया। साढ़े सात तक वो आ जाएँगे, तो मैं आज शाम आठ बजे call कर लूँ? ये time ठीक रहेगा?
    PLAYED  (full)
T10  CLEAN   हाँ, आठ बजे कर लेना।
    LLM_IN  haan 8 baje kar lena
    ⟶ schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-16T20:00:00+05:30", "note": "Outbound call about Karan Pandey's booking BK-2201. Father answered; Karan was out of network and will be back by about 7:30 pm. Father agreed to a call at 8 pm. No booking details shared. Speak to Karan only."})  receipt=R1-d18ddc57
      ← {"callback_id": "CB-0001", "when": "2026-11-16T20:00:00+05:30", "status": "scheduled"}
T11  SAY     जी, आज शाम आठ बजे Karan जी को call करने का callback schedule हो गया है। धन्यवाद, नमस्ते।
    PLAYED  (full)
T12  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
```

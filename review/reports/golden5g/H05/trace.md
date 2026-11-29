```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Karan Pandey जी से हो रही है?
    PLAYED  नमस्ते, मैं Awadh Motors,  [agent_reply_interrupted at_word=4 unspoken="Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Karan Pandey जी से हो रही है?"]
T2  CLEAN   हाँ
    LLM_IN  haan
T3  SAY     जी, Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मैं Karan Pandey जी से बात कर रहा हूँ?
    PLAYED  (full)
T4  CLEAN   नहीं, हम उनके पिताजी बोल रहे हैं।
    LLM_IN  nahi hum unke pitaji bol rahe hain
T5  SAY     जी नमस्ते। मैं Karan जी की booking के सिलसिले में call कर रहा था, लेकिन details मैं उन्हीं से या उनके बताए किसी authorised आदमी से ही share कर सकता हूँ। Karan जी से बात कब हो सकती है, ताकि मैं उस time पर callback कर दूँ?
    PLAYED  (full)
T6  CLEAN   शाम को करिए, तब तक आ जाएगा।
    LLM_IN  shaam ko kariye tab tak aa jaayega
T7  SAY     जी ठीक है। शाम को कितने बजे call करूँ? जैसे छह बजे या सात बजे, जो आपको ठीक लगे।
    PLAYED  (full)
T8  CLEAN   साढ़े सात बजे के आसपास लगाइएगा।
    LLM_IN  saadhe 7 baje
    LLM_IN  ke aaspaas lagaiyega
T9  SAY     जी, तो मैं आज शाम ठीक साढ़े सात बजे call करूँ? आप बस हाँ बोल दीजिए।
    PLAYED  (full)
T10  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
    ⟶ schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-16T19:30:00+05:30", "note": "Spoke with Karan's father; Karan not available. Customer to be called back at 7:30 PM today regarding booking BK-2201. No details shared."})  receipt=R1-cab74259
      ← {"callback_id": "CB-0001", "when": "2026-11-16T19:30:00+05:30", "status": "scheduled"}
T11  SAY     जी, callback आज शाम साढ़े सात बजे के लिए schedule हो गया है। Karan जी को बता दीजिएगा। धन्यवाद, नमस्ते।
    PLAYED  (full)
T12  CLEAN   हाँ, बता देंगे। नमस्ते।
    LLM_IN  haan bata denge namaste
```

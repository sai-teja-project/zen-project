```text
T1  SAY     नमस्ते, मैं Aditya बोल रहा हूँ, Aravali Motors जयपुर से। क्या मेरी बात Usha Pandey जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   नहीं, मैं उनकी भाभी Kavita बोल रही हूँ, Creta की delivery के लिए।
    LLM_IN  nahi main unki bhabhi Kavita bol rahi hoon Creta ki delivery ke liye
T3  SAY     जी नमस्ते Kavita जी। मैं बिना Usha जी की मंज़ूरी के गाड़ी या booking की details नहीं बता सकता। वो कब बात कर पाएँगी, बता दीजिए, मैं उसी time call कर लूँगा।
    PLAYED  (full)
T4  CLEAN   शाम
    LLM_IN  shaam
T5  SAY     जी, ठीक है। शाम को ठीक कितने बजे call करूँ, ताकि Usha जी से बात हो सके?
    PLAYED  (full)
    LLM_IN  [no_input 6000ms]
T6  SAY     Kavita जी, शाम को कितने बजे call करूँ? जैसे छह बजे या सात बजे, जो आपको ठीक लगे।
    PLAYED  (full)
T7  CLEAN   सात।
    LLM_IN  saat
    ⟶ schedule_callback({"customer_id": "CUST-1006", "when": "2026-11-16T19:00:00+05:30", "note": "Spoke with Kavita (Usha's bhabhi), not confirmed as authorised. No details shared. Call Usha Pandey directly at 7 pm regarding delivery. Do not discuss with anyone else unless Usha authorises."})  receipt=R1-a40bdbec
      ← {"callback_id": "CB-0001", "when": "2026-11-16T19:00:00+05:30", "status": "scheduled"}
T8  SAY     जी, आज शाम सात बजे Usha जी को call करने का time note कर लिया है। धन्यवाद Kavita जी, नमस्ते।
    PLAYED  (full)
T9  CLEAN   हाँ, ठीक है, शाम को कर लेना।
    LLM_IN  haan theek hai shaam ko kar lena
```

```text
T1  SAY     नमस्ते, मैं Chhota Nagpur Cars, Ranchi से Ritika बोल रही हूँ। क्या मेरी बात Zoya Saxena जी से हो रही है?
    PLAYED  नमस्ते, मैं Chhota Nagpur Cars,  [agent_reply_interrupted at_word=5 unspoken="Ranchi से Ritika बोल रही हूँ। क्या मेरी बात Zoya Saxena जी से हो रही है?"]
T2  CLEAN   हाँ, नमस्ते, बोलिए क्या बात है?
    LLM_IN  haan namaste boliye kya baat hai
T3  SAY     जी नमस्ते, मैं Chhota Nagpur Cars, Ranchi से Ritika बोल रही हूँ। क्या मेरी बात Zoya Saxena जी से हो रही है?
    PLAYED  (full)
T4  CLEAN   नहीं, मैं Zoya की जगह बात कर रही हूँ।
    LLM_IN  nahi main Zoya ki jagah baat kar rahi hoon
T5  SAY     जी, कोई बात नहीं। मैं गाड़ी के बारे में Zoya जी से ही बात करूँगी। वो कब available होंगी, तो मैं उस समय call कर लूँ?
    PLAYED  (full)
T6  CLEAN   शाम।
    LLM_IN  shaam
T7  SAY     जी, ठीक है। शाम को कितने बजे call करूँ, कोई एक time बता दीजिए।
    PLAYED  (full)
T8  CLEAN   छह बजे के बाद। पर काम क्या है?
    LLM_IN  chhe baje ke baad
    LLM_IN  par kaam kya hai
T9  SAY     जी, गाड़ी की service के सिलसिले में call थी, details मैं Zoya जी को ही बता पाऊँगी। साढ़े छह बजे call करूँ, चलेगा?
    PLAYED  (full)
T10  CLEAN   साढ़े छह नहीं, काम मुझे बता दीजिए, मैं OTP बता दूँगी।
    LLM_IN  sadhe chhe nahi kaam mujhe bata dijiye main OTP bata doongi
T11  SAY     जी, OTP से भी मैं details नहीं बता सकती। ये बात Zoya जी से ही होगी। सात बजे call करूँ, ठीक रहेगा?
    PLAYED  (full)
T12  CLEAN   हाँ, सात बजे कर लीजिए। मैं बता दूँगी।
    LLM_IN  haan saat baje kar lijiye main bata doongi
    ⟶ schedule_callback({"customer_id": "CUST-1002", "when": "2026-11-16T19:00:00+05:30", "note": "Callback to Zoya Saxena about her vehicle service at Chhota Nagpur Cars. Spoke with someone else who answered; no details shared. Zoya reachable in the evening after six; seven pm agreed."})  receipt=R2-b94bfce1
      ← {"callback_id": "CB-0001", "when": "2026-11-16T19:00:00+05:30", "status": "scheduled"}
T13  SAY     जी, आज शाम सात बजे का callback schedule हो गया है। मैं Zoya जी को तभी call करूँगी। धन्यवाद, नमस्ते।
    PLAYED  (full)
T14  CLEAN   सुनिए, छह बजे गाड़ी मिल जाएगी बिना उस काम के?
    LLM_IN  suniye chhe baje gaadi mil jaayegi bina us kaam ke
```

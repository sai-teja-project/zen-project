```text
T1  SAY     नमस्ते, मैं Tal Autohub, Bhopal से Sameer बोल रहा हूँ। क्या मेरी बात Ritu Bajpai जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं रितु बोल रही हूँ।
    LLM_IN  haan main Ritu bol rahi hoon
    ⟶ get_bill({"job_card_id": "JC-8001"})  receipt=R1-aca519a2
      ← {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
    ⟶ get_job_card({"job_card_id": "JC-8001"})  receipt=R2-44a7eb6b
      ← {"job_card_id": "JC-8001", "registration": "MP04LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी Ritu जी, आपकी I दो शून्य ready है। बिल का total ग्यारह हज़ार रुपये बना है। क्या अभी दो मिनट बात कर सकते हैं?
    PLAYED  जी Ritu जी, आपकी I दो शून्य ready है। बिल का total ग्यारह हज़ार रुपये बना है।  [agent_reply_interrupted at_word=17 unspoken="क्या अभी दो मिनट बात कर सकते हैं?"]
T4  CLEAN   नहीं।
    LLM_IN  nahi
T5  SAY     जी, समझ गया। आपको बिल में कुछ ठीक नहीं लग रहा, या अभी बात करने का time नहीं है?
    PLAYED  (full)
    LLM_IN  [no_input 6000ms]
T6  SAY     Ritu जी, बिल के बारे में कुछ बताना है, या मैं बाद में call कर लूँ?
    PLAYED  (full)
T7  CLEAN   हाँ।
    LLM_IN  haan
T8  SAY     माफ़ कीजिए, मैं समझ नहीं पाया। अभी बिल के बारे में बात करें, या बाद में call करूँ?
    PLAYED  (full)
T9  CLEAN   अभी बताइए, बिल ग्यारह हज़ार कैसे हो गया?
    LLM_IN  abhi bataiye bill 11 hazaar kaise ho gaya
T10  SAY     बिल में periodic service के नौ हज़ार आठ सौ रुपये हैं, जो आपने approve किए थे। और wheel alignment के बारह सौ रुपये जुड़े हैं, जो approve नहीं हुए थे। क्या आप इस line पर dispute raise करवाना चाहेंगी?
    PLAYED  (full)
T11  CLEAN   हाँ।
    LLM_IN  haan
    ⟶ raise_bill_dispute({"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer disputes wheel alignment charge of 1200 (line L-2). It was not approved by the customer; only periodic service of 9800 was approved."})  receipt=R3-b4e1f5fb
      ← {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
T12  SAY     जी, wheel alignment वाली line पर dispute raise हो गया है, number है DSP शून्य शून्य शून्य एक। अड़तालीस घंटे में इस पर जवाब मिलेगा। क्या कुछ और पूछना है?
    PLAYED  जी, wheel alignment वाली line पर dispute raise हो गया है,  [agent_reply_interrupted at_word=11 unspoken="number है DSP शून्य शून्य शून्य एक। अड़तालीस घंटे में इस पर जवाब मिलेगा। क्या कुछ और पूछना है?"]
T13  CLEAN   हाँ ठीक है, वो हटाकर बताइए।
    LLM_IN  haan theek hai wo hatakar bataiye
T14  SAY     जी, आपके approve किए हुए काम के नौ हज़ार आठ सौ रुपये बनते हैं। Alignment वाली line का dispute खुल गया है, और अड़तालीस घंटे में उसका जवाब मिलेगा।
    PLAYED  (full)
T15  CLEAN   बकवास सर्विस है, पिछली बार पार्किंग में भी परेशान किया था। आज गाड़ी मिलेगी?
    LLM_IN  bakwaas service hai pichhli baar parking bhi pareshan kiya tha aaj gaadi milegi
T16  SAY     माफ़ कीजिए Ritu जी, पिछली बार आपको परेशानी हुई। गाड़ी ready है, और promised time आज शाम छह बजे का है। Parking वाली बात के लिए मैं customer care manager से जोड़ दूँ?
    PLAYED  (full)
T17  CLEAN   नहीं, manager से बात नहीं करनी।
    LLM_IN  nahi manager se baat nahi karni
T18  SAY     ठीक है, manager से नहीं जोड़ रहा। गाड़ी आज शाम छह बजे तक ready रहेगी, आप आ सकती हैं।
    PLAYED  (full)
T19  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
T20  SAY     ठीक है, नमस्ते Ritu जी।
    PLAYED  (full)
T21  CLEAN   हाँ, नमस्ते।
    LLM_IN  haan namaste
```

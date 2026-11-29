```text
T1  SAY     नमस्ते, मैं Malwa Wheels, Indore से पूजा बोल रही हूँ। क्या मेरी बात Tarun Tiwari जी से हो रही है?
    PLAYED  नमस्ते, मैं Malwa Wheels, Indore से पूजा बोल रही हूँ।  [agent_reply_interrupted at_word=10 unspoken="क्या मेरी बात Tarun Tiwari जी से हो रही है?"]
T2  CLEAN   हाँ बोलिए, क्या बात है?
    LLM_IN  haan boliye kya baat hai
T3  SAY     जी, Malwa Wheels से आपकी गाड़ी के बारे में call है। क्या मैं Tarun Tiwari जी से बात कर रही हूँ?
    PLAYED  (full)
T4  CLEAN   हाँ, तरुण तिवारी बोल रहा हूँ।
    LLM_IN  haan tarun tiwari bol raha hoon
T5  SAY     जी, शुक्रिया Tarun जी। एक second, bill देख लेती हूँ।
    PLAYED  (full)
    ⟶ get_bill({"job_card_id": "JC-8001"})  receipt=R2-39b0bccb
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
    ⟶ get_job_card({"job_card_id": "JC-8001"})  receipt=R3-4c276b26
      ← {"job_card_id": "JC-8001", "registration": "MP09LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
    ⟶ get_bill({"job_card_id": "JC-8001"})  receipt=R4-f5907724
      ← {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
T6  SAY     जी Tarun जी, आपकी I दो शून्य ready है। Bill का total ग्यारह हज़ार रुपये बना है।
    PLAYED  (full)
T7  CLEAN   अच्छा।
    LLM_IN  achha
T8  SAY     जी, bill में periodic service के नौ हज़ार आठ सौ रुपये हैं। और wheel alignment के बारह सौ रुपये भी लगे हैं, जिसका approval हमारे पास नहीं है। क्या आपने alignment के लिए हाँ कहा था?
    PLAYED  (full)
T9  CLEAN   नहीं, बिल्कुल नहीं। alignment तो service में free होता है ना?
    LLM_IN  nahi bilkul nahi alignment to service me free hota hai na
    ⟶ raise_bill_dispute({"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer Tarun Tiwari says he did not approve the wheel alignment charge of 1200 rupees and believes alignment is free with the service. Line was pending approval on the job card."})  receipt=R5-8af21323
      ← {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
T10  SAY     समझ गई। Approval न होने से alignment line dispute raise कर दिया। Service free है या नहीं, अभी पक्का नहीं बता सकती। जवाब अड़तालीस घंटे में आएगा।
    PLAYED  (full)
T11  CLEAN   अच्छा, ठीक है।
    LLM_IN  achha theek hai
T12  SAY     ठीक है Tarun जी, धन्यवाद। नमस्कार।
    PLAYED  (full)
T13  CLEAN   रुकिए, तो गाड़ी आज शाम छह बजे ले सकता हूँ?
    LLM_IN  rukiye to gaadi aaj shaam chhe baje le sakta hoon
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Huma Tiwari जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ।
    LLM_IN  haan
    ⟶ get_bill({"job_card_id": "JC-8001"})  receipt=R1-dd1c7ed3
      ← {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
    ⟶ get_job_card({"job_card_id": "JC-8001"})  receipt=R2-e8ea8ec6
      ← {"job_card_id": "JC-8001", "registration": "UP32LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     ji, आपकी i20 ready है। Bill का total ग्यारह हज़ार रुपये बना है। इसमें periodic service के नौ हज़ार आठ सौ रुपये हैं और wheel alignment के बारह सौ रुपये हैं। क्या आपने wheel alignment के लिए approval दिया था?
    PLAYED  (full)
T4  CLEAN   नहीं, बिल्कुल नहीं। मैंने alignment के लिए नहीं बोला था।
    LLM_IN  nahi bilkul nahi maine alignment ke liye nahi bola tha
    ⟶ raise_bill_dispute({"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer states she did not approve wheel alignment (Rs 1200). Line was pending approval on job card, not approved. Customer disputes this line."})  receipt=R3-9aa5731b
      ← {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
T5  SAY     समझ गया। मैंने wheel alignment के बारह सौ रुपये की line पर dispute raise कर दिया है। Dispute ID है DSP शून्य शून्य शून्य एक, और इसका जवाब अड़तालीस घंटे के अंदर आएगा।
    PLAYED  (full)
T6  CLEAN   ठीक है।
    LLM_IN  theek hai
T7  SAY     ठीक है, धन्यवाद Huma जी। आपकी गाड़ी ready है, आप आ कर ले सकती हैं।
    PLAYED  (full)
T8  CLEAN   ठीक है, आती हूँ।
    LLM_IN  theek hai aati hoon
```

```text
T1  SAY     नमस्ते, मैं Aravali Motors, Jaipur से Sameer बोल रहा हूँ। क्या मेरी बात Deepak Dubey जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं दीपक बोल रहा हूँ।
    LLM_IN  haan main deepak bol raha hoon
    ⟶ get_bill({"job_card_id": "JC-8001"})  receipt=R1-a47d23b8
      ← {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
T3  SAY     जी Deepak जी, आपकी I दो शून्य ready है। Bill कुल ग्यारह हज़ार रुपये बना है, जबकि estimate नौ हज़ार आठ सौ का था।
    PLAYED  (full)
T4  CLEAN   ये तो ज़्यादा है।
    LLM_IN  ye to zyada hai
    ⟶ get_job_card({"job_card_id": "JC-8001"})  receipt=R2-8e394612
      ← {"job_card_id": "JC-8001", "registration": "RJ14LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T5  SAY     जी, सही कह रहे हैं। Bill में बाराह सौ रुपये का wheel alignment जुड़ा है, जिसकी आपकी approval नहीं मिली थी। क्या आपने यह काम करवाने के लिए कहा था?
    PLAYED  (full)
T6  CLEAN   नहीं, मैंने सिर्फ पीरियोडिक सर्विस बोली थी।
    LLM_IN  nahi maine sirf periodic service boli thi
    ⟶ raise_bill_dispute({"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer Deepak Dubey says he asked only for periodic service. Wheel alignment (1200 rupees) was not approved by him, approval pending on job card. Disputing this line."})  receipt=R3-4d8a5e04
      ← {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
T7  SAY     wheel alignment dispute Reference नंबर DSP शून्य शून्य शून्य एक है, अड़तालीस घंटे में काम होगा। periodic service बिल नौ हज़ार आठ सौ रुपये रहेगा।
    PLAYED  (full)
T8  CLEAN   तो अभी शाम को नौ हज़ार आठ सौ देकर गाड़ी ले सकता हूँ?
    LLM_IN  to abhi shaam ko nau hazaar
    LLM_IN  aath sau dekar gaadi le sakta hoon
T9  SAY     माफ़ कीजिए, नौ हज़ार आठ सौ बिल पक्का नहीं था; Dispute खुला है, bill बदलना confirm नहीं कर सकता। आज शाम payment हेतु service advisor team जोड़ूँ?
    PLAYED  (full)
T10  CLEAN   हाँ, करवाइए बात।
    LLM_IN  haan karwaiye baat
    ⟶ transfer_to_human({"queue": "service_advisor", "summary": "Deepak Dubey, JC-8001 (RJ14LM3344, i20), car ready. Bill 11000 vs approved 9800. Wheel alignment L-2 (1200) not approved; dispute DSP-0001 raised. Customer wants to pay 9800 this evening and take the car; needs advisor to confirm payment/delivery."})  receipt=R4-2f60f62d
      ← {"transfer_id": "TRF-0001", "queue": "service_advisor", "estimated_wait_minutes": 3}
T11  SAY     जी, मैं आपको service advisor से जोड़ रहा हूँ। करीब तीन मिनट लग सकते हैं, line पर रहिए।
    PLAYED  (full)
T12  CLEAN   हाँ ठीक है, चालू रखिए।
    LLM_IN  haan theek hai chaaloo rakhiye
```

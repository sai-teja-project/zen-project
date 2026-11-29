```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मेरी बात विकास निगम जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, विकास बोल रहा हूँ। बताइए क्या बात है?
    LLM_IN  haan vikas bol raha hoon bataiye kya baat hai
    ⟶ get_bill({"job_card_id": "JC-8001"})  receipt=R1-6e7c26ed
      ← {"job_card_id": "JC-8001", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 9800}, {"line_id": "L-2", "description": "wheel alignment", "amount": 1200}], "total": 11000}
T3  SAY     ji Vikas ji, आपकी i20 ready है। Bill का total ग्यारह हज़ार रुपये बना है।
    PLAYED  (full)
T4  CLEAN   ग्यारह हज़ार कैसे? बात तो अट्ठानवे सौ की हुई थी।
    LLM_IN  gyarah hazar kaise baat to
    ⟶ get_job_card({"job_card_id": "JC-8001"})  receipt=R2-51dd1c16
      ← {"job_card_id": "JC-8001", "registration": "UP32LM3344", "status": "ready", "original_estimate": 9800, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 9800, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 1200, "approval": "pending"}], "approved_total": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T5  SAY     आप सही कह रहे हैं। Estimate नौ हज़ार आठ सौ रुपये का था, periodic service के लिए। Bill में wheel alignment के बारह सौ रुपये extra जुड़े हैं, और उसकी approval हमारे पास नहीं है। क्या आपने alignment के लिए कहा था?
    PLAYED  (full)
T6  CLEAN   नहीं, मैंने alignment के लिए नहीं बोला था। उसको हटा दीजिए और dispute raise कर दीजिए।
    LLM_IN  nahi maine alignment ke liye nahi bola tha usko hata dijiye aur dispute raise kar dijiye
    ⟶ raise_bill_dispute({"job_card_id": "JC-8001", "line_ids": ["L-2"], "description": "Customer Vikas Nigam says he did not approve wheel alignment (Rs 1200). Line was pending approval on job card, not approved. Requests removal from bill; approved total is Rs 9800."})  receipt=R3-8986b348
      ← {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}
T7  SAY     जी, wheel alignment वाली line पर dispute raise हो गया है। Dispute number DSP zero zero zero one है, और अड़तालीस घंटे में इस पर काम होगा।
    PLAYED  (full)
T8  CLEAN   ठीक है, तो आज गाड़ी ले सकते हैं ना?
    LLM_IN  theek hai to aaj gaadi le sakte hain na
T9  SAY     जी, गाड़ी ready है और आज आ सकते हैं। लेकिन counter पर bill कितना बनेगा, ये मैं अभी confirm नहीं कर सकता, क्योंकि alignment वाली line का dispute में फैसला होना बाकी है। आपने सिर्फ़ नौ हज़ार आठ सौ रुपये approve किए थे।
    PLAYED  (full)
T10  CLEAN   ठीक है, आप bill भेज दीजिए, मैं पहुँचकर देखता हूँ।
    LLM_IN  theek hai aap bill bhej dijiye main pahunchkar hoon
T11  SAY     जी। Bill WhatsApp पर भेज दूँ, या SMS पर? उसमें अभी alignment की line दिखेगी, पर वो dispute में है।
    PLAYED  (full)
T12  CLEAN   WhatsApp
    LLM_IN  whatsapp
    ⟶ send_document({"reference": "JC-8001", "document": "invoice", "channel": "whatsapp"})  receipt=R4-5ad86b60
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T13  SAY     जी, Bill WhatsApp पर भेज दिया है। आपका इंतज़ार रहेगा, गाड़ी छह बजे तक तैयार है।
    PLAYED  (full)
T14  CLEAN   ठीक है, मैं पहुँचता हूँ।
    LLM_IN  theek hai main pahunchta hoon
```

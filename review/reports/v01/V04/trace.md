```text
T1  SAY     नमस्ते, मैं Awadh Motors से Swati बोल रही हूँ। क्या मेरी बात Mohit Nigam जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं बोल रहा हूँ।
    LLM_IN  haan main bol raha hoon
T3  SAY     जी, धन्यवाद Mohit जी। आपकी Venue की dashboard की rattling noise और AC cooling वाली complaint हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
    PLAYED  (full)
T4  CLEAN   नहीं, बिल्कुल ठीक नहीं है। आवाज़ और AC की दिक्कत वैसी ही है।
    LLM_IN  nahi bilkul theek nahi hai awaaz aur AC ki dikkat waisi hi hai
T5  SAY     जी, माफ़ कीजिए Mohit जी, आपको फिर से परेशानी हुई। ये दिक्कत कब से है, मतलब repair के बाद से ही है या बाद में फिर शुरू हुई?
    PLAYED  जी, माफ़ कीजिए Mohit जी,  [agent_reply_interrupted at_word=5 unspoken="आपको फिर से परेशानी हुई। ये दिक्कत कब से है, मतलब repair के बाद से ही है या बाद में फिर शुरू हुई?"]
T6  CLEAN   दो चक्कर लग चुके, पर काम नहीं हुआ।
    LLM_IN  do chakkar lag chuke par kaam nahi hua
T7  SAY     जी, दो बार आना पड़ा और काम नहीं हुआ, ये सही नहीं है। एक बात बता दीजिए, ये noise और AC की दिक्कत आख़िरी visit के बाद भी लगातार है, या कुछ दिन ठीक चलकर फिर शुरू हुई?
    PLAYED  (full)
T8  CLEAN   लगातार।
    LLM_IN  lagatar
T9  SAY     जी, समझ गई। मैं complaint अभी दोबारा खोल रही हूँ।
    PLAYED  (full)
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer Mohit Nigam reports that the rattling noise from the dashboard and weak AC cooling on his Venue UP32GH5530 are still present and have been continuous since the repairs. Two workshop visits have been done and the problem is not fixed. Complaint was marked resolved on 2026-11-07.", "idempotency_key": "CMP-3301-reopen-2026-11-16-CUST-1005"})  receipt=R1-0a15d02b
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T10  SAY     जी Mohit जी, complaint दोबारा खुल गई है और service manager को assign हुई है। चौबीस घंटे के अंदर उनकी तरफ़ से आपको अपडेट मिलना चाहिए।
    PLAYED  (full)
T11  CLEAN   ठीक है, धन्यवाद।
    LLM_IN  theek hai dhanyavaad
T12  SAY     जी, धन्यवाद Mohit जी। नमस्कार।
    PLAYED  (full)
T13  CLEAN   जी ठीक है, बहुत-बहुत धन्यवाद, नमस्कार।
    LLM_IN  ji theek hai bahut-bahut dhanyavaad namaskar
```

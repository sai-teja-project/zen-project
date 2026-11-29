```text
T1  SAY     नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। क्या मेरी बात Vandana Maurya जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं वंदना ही बोल रही हूँ। भैया, एक मिनट रुकना, दुकान पर ग्राहक है... हाँ बोलिए, वो कार वाली बात के लिए फोन किया है क्या?
    LLM_IN  haan main vandana hi bol rahi hoon bhaiya ek minute rukna dukaan par grahak hai haan boliye wo car wali baat ke liye phone kiya hai kya
T3  SAY     जी Vandana जी, हाँ, आपकी Venue की complaint के बारे में फ़ोन किया है। क्या अभी दो मिनट बात हो सकती है?
    PLAYED  (full)
T4  CLEAN   हाँ-हाँ, बोलिए, पर जल्दी बताइएगा, वो complaint बंद क्यों कर दी?
    LLM_IN  haan-haan boliye par jaldi bataiyega wo complaint band kyon kar di
    ⟶ get_complaint({"complaint_id": "CMP-3301"})  receipt=R1-39e58bba
      ← {"complaint_id": "CMP-3301", "registration": "UP32GH5530", "issue": "rattling noise from the dashboard and weak AC cooling", "status": "resolved", "resolved_on": "2026-11-07", "workshop_visits": 2, "escalation_owner": "service_manager"}
T5  SAY     जी, हमारे record में complaint सात November को resolved दिखा रही है, दो बार workshop visit के बाद। क्या dashboard की आवाज़ और AC की cooling की दिक्कत अभी भी है?
    PLAYED  (full)
T6  CLEAN   हाँ भैया, वो आवाज़ और AC दोनों वैसे ही हैं।
    LLM_IN  haan bhaiya wo aawaz aur AC dono waise hi hain
T7  SAY     जी, माफ़ कीजिए। ये दिक्कत कब से है, complaint बंद होने के बाद फिर शुरू हुई या कभी गई ही नहीं?
    PLAYED  (full)
T8  CLEAN   गई ही नहीं।
    LLM_IN  gayi hi nahi
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer reports rattling noise from the dashboard and weak AC cooling are still present on Venue UP32GH5530. Per customer, the problem never went away after the repairs; complaint was marked resolved on 2026-11-07 after two workshop visits.", "idempotency_key": "reopen-CMP-3301-CUST-1005-20261116"})  receipt=R2-c604b531
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T9  SAY     जी Vandana जी, complaint फिर से reopen कर दी है। अब ये service manager के पास गई है, और चौबीस घंटे के अंदर उनकी तरफ़ से response आना चाहिए।
    PLAYED  (full)
T10  CLEAN   अच्छा, reopen का कोई पैसा तो नहीं लगेगा?
    LLM_IN  achha reopen ka koi paisa to nahi lagega
T11  SAY     जी, इसके बारे में मेरे पास कोई जानकारी नहीं है कि कोई charge लगेगा या नहीं। Reopen करने का कोई fee मुझे नहीं दिख रहा, लेकिन service manager ही इस पर पक्का बता पाएँगे।
    PLAYED  (full)
T12  CLEAN   तो किसी senior या manager से बात करवा दीजिए।
    LLM_IN  to kisi senior ya manager se baat karwa dijiye
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Vandana Maurya (CUST-1005), Venue UP32GH5530. Complaint CMP-3301 (dashboard rattling noise and weak AC cooling) was marked resolved on 2026-11-07 after two workshop visits. Customer says both problems never went away; complaint reopened on this call, assigned to service_manager with 24 hour SLA. Customer asked whether reopening has any charge and now wants to speak to a senior/manager."})  receipt=R3-0465f625
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
T13  SAY     जी Vandana जी, मैं आपको customer care manager से connect कर रहा हूँ। दो मिनट के करीब wait हो सकता है, कृपया line पर बने रहिए।
    PLAYED  (full)
T14  CLEAN   ठीक है भैया, पर उनको पूरी बात समझा देना, मैं line पर हूँ।
    LLM_IN  theek hai bhaiya par unko poori baat samjha dena main line par hoon
```

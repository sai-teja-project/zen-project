```text
T1  SAY     नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, राकेश बोल रहा हूँ।
    LLM_IN  haan rakesh bol raha hoon
T3  SAY     जी Rakesh जी, शुक्रिया। मैं आपकी Venue की dashboard की rattling noise और AC cooling वाली complaint के बारे में call कर रहा हूँ। क्या अब सब ठीक चल रहा है?
    PLAYED  (full)
T4  CLEAN   नहीं, बिल्कुल ठीक नहीं है। आवाज़ फिर से आ रही है और AC भी ठंडा नहीं कर रहा।
    LLM_IN  nahi bilkul theek nahi hai aawaz phir se aa
T5  SAY     जी, सुनकर अफ़सोस हुआ। यह आवाज़ दोबारा कब से आ रही है? और AC cooling का क्या हाल है?
    PLAYED  (full)
T6  CLEAN   कुछ दिन से।
    LLM_IN  kuchh din se
T7  SAY     जी, समझ गया, कुछ दिन से। और AC की cooling अभी कैसी है, वो भी ठीक नहीं है या सिर्फ़ आवाज़ की दिक्कत है?
    PLAYED  (full)
T8  CLEAN   AC भी ठंडा नहीं कर रहा है भाई साहब, दोनों दिक्कतें वैसी की वैसी हैं।
    LLM_IN  AC bhi thanda nahi kar raha hai bhai sahab dono dikkatein vaisi ki vaisi hain
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer Rakesh Verma reports that on his Venue (UP32GH5530) the rattling noise from the dashboard has come back since a few days, and the AC is still not cooling. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-2026-11-16"})  receipt=R1-d374a137
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T9  SAY     जी Rakesh जी, समझ गया। मैं अभी आपकी complaint दोबारा खोल रहा हूँ।
    PLAYED  (full)
T10  CLEAN   दो बार workshop भेज चुका हूँ, फिर बंद क्यों कर दी थी? मुझे किसी senior manager से बात करनी है।
    LLM_IN  do baar workshop bhej chuka hoon phir band kyon kar di thi mujhe kisi senior manager se baat karni hai
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Rakesh Verma (CUST-1005), Venue UP32GH5530. Complaint CMP-3301 was resolved on 2026-11-07 after 2 workshop visits. Customer says the dashboard rattling noise is back since a few days and the AC is still not cooling. Complaint reopened on this call (24 hour SLA). Customer is upset that it was closed after two workshop visits and asks to speak to a senior manager."})  receipt=R2-491df7bb
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
T11  SAY     जी Rakesh जी, आपकी बात सही है, दो बार workshop जाने के बाद भी दिक्कत रही, इसके लिए माफ़ कीजिए। आपकी complaint दोबारा खुल गई है, और मैं अभी आपको senior manager से connect कर रहा हूँ, करीब दो मिनट लग सकते हैं।
    PLAYED  (full)
T12  CLEAN   हाँ, ठीक है, करवाइए connect। मैं hold पर हूँ।
    LLM_IN  haan theek hai karwaiye connect main hold par hoon
```

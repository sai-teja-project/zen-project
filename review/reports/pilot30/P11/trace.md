```text
T1  SAY     नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात Poonam Ansari जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, पूनम बोल रही हूँ। बताइए, किसलिए फोन किया है?
    LLM_IN  haan poonam bol rahi hoon bataiye kisliye phone kiya hai
T3  SAY     जी Poonam जी, आपकी Venue की dashboard की rattling noise और AC cooling वाली complaint हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
    PLAYED  (full)
T4  CLEAN   बिल्कुल ठीक नहीं है, फिर आवाज़ आ रही है।
    LLM_IN  bilkul theek nahi hai phir aawaz aa rahi hai
T5  SAY     ओह, माफ़ कीजिए Poonam जी। आवाज़ कहाँ से और कब से आ रही है, थोड़ा बताइए?
    PLAYED  (full)
T6  CLEAN   वही dashboard से, दो दिन बाद ही शुरू हो गई।
    LLM_IN  wahi dashboard se do din baad hi shuru ho gayi
T7  SAY     जी, समझ गया। और AC की cooling कैसी है, वो ठीक चल रही है या उसमें भी problem है?
    PLAYED  (full)
T8  CLEAN   अरे AC भी बिल्कुल ठंडा नहीं कर रहा है भाई, दो दिन में ही हवा गरम फेंकने लगा। वैसे मेरे पास अभी बस दो बजे तक का टाइम है, अम्मी को डॉक्टर के ले जाना है।
    LLM_IN  arey AC bhi bilkul thanda nahi kar raha hai bhai do din mein hi hawa garam phekne laga vaise mere paas abhi bas do baje tak ka time hai ammi ko doctor ke le jaana hai
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer Poonam Ansari reports that on her Venue (UP32GH5530) the rattling noise from the dashboard has returned and the AC is not cooling, blowing hot air. Both problems started two days after the complaint was marked resolved on 2026-11-07. Complaint has had 2 workshop visits so far.", "idempotency_key": "reopen-CMP-3301-20261116-1"})  receipt=R1-46da8f88
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T9  SAY     जी Poonam जी, आपकी complaint दोबारा reopen हो गई है। ये हमारे service manager को assign हुई है, और चौबीस घंटे के अंदर उनकी तरफ से response आएगा। मैं आपको WhatsApp पर complaint की acknowledgement भेज दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_document({"reference": "CMP-3301", "document": "complaint_ack", "channel": "whatsapp"})  receipt=R2-442c4fd2
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T11  SAY     जी, WhatsApp पर acknowledgement भेज दी है। और कुछ मदद चाहिए, या आप अम्मी को doctor के पास ले जाइए?
    PLAYED  (full)
T12  CLEAN   नहीं, बस इतना ही। manager से बोल दीजिएगा कि ठीक से देखें, मैं अब निकलती हूँ।
    LLM_IN  nahi bas itna hi manager se bol dijiyega ki theek se dekhein main ab nikalti hoon
T13  SAY     जी Poonam जी। अलग से message भेजने का option मेरे पास नहीं है, लेकिन complaint में noise और AC की दोनों problem लिखी हैं, और ये भी कि पहले दो बार workshop visit हो चुका है। manager वो सब देखेंगे। आप अम्मी को doctor के पास ले जाइए, ध्यान रखिएगा।
    PLAYED  (full)
T14  CLEAN   ठीक है भैया, शुक्रिया। मैं रखती हूँ फिर।
    LLM_IN  theek hai bhaiya shukriya main rakhti hoon phir
```

```text
T1  SAY     नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात Meenakshi Pandey जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं ही बोल रही हूँ। जल्दी बताइए, मेरे पास ज्यादा समय नहीं है, बाबूजी साथ हैं।
    LLM_IN  haan main hi bol rahi hoon jaldi bataiye mere paas jyada samay nahi hai babuji saath hain
T3  SAY     जी, शुक्रिया। आपकी Venue की complaint, dashboard की rattling और AC cooling वाली, हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
    PLAYED  (full)
T4  CLEAN   खाक ठीक है! बिना पूछे closed कर दिया। पिछली बार भी काउंटर वाले ने बदतमीजी की थी, आवाज और AC वैसे ही खराब है।
    LLM_IN  khaak theek hai bina poochhe closed kar diya pichhli baar bhi counter wale ne badtameezi ki thi aawaz aur AC waise hi kharab hai
T5  SAY     माफ़ कीजिए, आपको ये सब झेलना पड़ा। मैं complaint दोबारा खुलवा देता हूँ। बस इतना बता दीजिए, ये आवाज़ और AC की दिक्कत कब से है?
    PLAYED  (full)
T6  CLEAN   पिछले दो-तीन दिनों से फिर शुरू हो गया।
    LLM_IN  pichle do-teen dino se phir shuru ho gaya
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer reports the rattling noise from the dashboard and weak AC cooling are still present on her Venue UP32GH5530. The problem started again about two to three days ago. Complaint was marked resolved on 2026-11-07 after two workshop visits; customer says it was closed without asking her.", "idempotency_key": "reopen-CMP-3301-20261116-1"})  receipt=R1-8cc740c1
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T7  SAY     जी, complaint दोबारा खुल गई है और service manager को assign हुई है। चौबीस घंटे के अंदर आपको उनकी तरफ़ से response मिलना चाहिए।
    PLAYED  (full)
T8  CLEAN   ठीक है, देखते हैं।
    LLM_IN  theek hai dekhte hain
T9  SAY     जी, ठीक है। असुविधा के लिए माफ़ी चाहता हूँ। धन्यवाद, नमस्ते।
    PLAYED  (full)
T10  CLEAN   हाँ, जल्दी कॉल करवाइएगा। नमस्ते।
    LLM_IN  haan jaldi call karwaiyega namaste
```

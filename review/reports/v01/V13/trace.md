```text
T1  SAY     नमस्ते, मैं Ganga Auto से Kabir बोल रहा हूँ। क्या मेरी बात Kavita Chauhan जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं ही हूँ।
    LLM_IN  haan main hi hoon
T3  SAY     जी, शुक्रिया। आपकी Venue की dashboard की rattling noise और AC cooling वाली complaint हमने सात November को resolved की थी। क्या अब सब ठीक चल रहा है?
    PLAYED  (full)
T4  CLEAN   नहीं।
    LLM_IN  nahi
T5  SAY     जी, माफ़ कीजिए। अभी क्या problem हो रही है, और कब से?
    PLAYED  (full)
T6  CLEAN   वही dashboard की आवाज़ और AC फिर खराब है कुछ दिन से! पिछली बार Activa के काम में भी दो महीने घुमाया था, तुम लोग कोई काम ठीक से क्यों नहीं करते?
    LLM_IN  wahi dashboard ki aawaz aur AC phir kharab hai kuch din se pichhli baar Activa ke kaam mein bhi do mahine ghumaya tha tum log koi kaam theek se kyon nahi karte
T7  SAY     मैं समझ सकता हूँ, आपको बार-बार परेशान होना पड़ रहा है। मैं अभी Venue की complaint फिर से खोल देता हूँ।
    PLAYED  (full)
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer reports that the rattling noise from the dashboard and the AC problem have returned on Venue UP78GH5530, for the last few days. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-2026-11-16-a"})  receipt=R1-39aaaad4
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T8  SAY     जी, Venue की complaint फिर खोलकर service manager को assign कर दी, चौबीस घंटे में काम होगा। Activa अलग है, कुछ करवाना हो तो बताइए।
    PLAYED  (full)
T9  CLEAN   दो बार जा चुकी हूँ, मुझे manager से अभी बात करनी है।
    LLM_IN  do baar ja chuki hoon mujhe manager se abhi baat karni hai
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Kavita Chauhan (CUST-1005) ka Venue UP78GH5530 ka complaint CMP-3301 (dashboard rattling noise aur weak AC cooling) 7 Nov ko resolved hua tha, lekin kuch din se wahi problem wapas hai. Do workshop visits ho chuki hain. Complaint abhi reopen kiya gaya, service manager ko assign. Customer naraz hai, usne Activa ke pichhle kaam mein bhi do mahine ghumaye jaane ki baat kahi, aur abhi manager se baat karna chahti hai."})  receipt=R2-7a0c68da
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
T10  SAY     जी, मैं आपको अभी manager से जोड़ रहा हूँ। पूरी बात उन्हें बता दी है, दो मिनट के करीब लग सकते हैं, line पर रहिए।
    PLAYED  (full)
T11  CLEAN   हाँ, जोड़िए।
    LLM_IN  haan jodiye
```

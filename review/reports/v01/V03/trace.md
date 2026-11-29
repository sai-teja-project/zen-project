```text
T1  SAY     नमस्ते, मैं Ganga Auto, Kanpur से Ritika बोल रही हूँ। क्या मेरी बात Pallavi Ansari जी से हो रही है?
    PLAYED  (full)
    ⟶ get_booking({"booking_id": "BK-2201"})  receipt=R1-55e77405
      ← {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
T2  SAY     नमस्ते, मैं Ganga Auto, Kanpur से Ritika बोल रही हूँ। क्या मेरी बात Pallavi Ansari जी से हो रही है?
    PLAYED  (full)
T3  CLEAN   हाँ, मैं पल्लवी।
    LLM_IN  haan main Pallavi
T4  SAY     जी Pallavi जी, आपकी Creta SX की booking के बारे में call किया है। Delivery से पहले दो चीज़ें pending हैं। अभी बात करने का time है?
    PLAYED  (full)
T5  CLEAN   हाँ बताइए, अभी बात कर सकती हूँ।
    LLM_IN  haan bataiye abhi baat kar sakti hoon
T6  SAY     जी, पहली चीज़ balance payment है। आपका तीन लाख बारह हज़ार रुपये बाकी है, loan disbursed हो चुका है और पचास हज़ार आप पहले दे चुकी हैं।
    PLAYED  (full)
T7  CLEAN   ये तीन लाख बारह हज़ार कैसे बाकी हो सकता है, मुझे तो कहा गया था loan के बाद कुछ नहीं देना पड़ेगा।
    LLM_IN  ye teen lakh barah hazar kaise baaki ho sakta hai mujhe to kaha gaya tha loan ke baad kuch nahi dena padega
T8  SAY     On-road price सोलह लाख बासठ हज़ार में loan तेरह लाख, आपके दिए पचास हज़ार घटाकर तीन लाख बारह हज़ार बचे। पहले क्या कहा नहीं दिख रहा, sales team जोड़ूँ?
    PLAYED  (full)
T9  CLEAN   नहीं, पहले दूसरी pending चीज़ बताइए, वो क्या है?
    LLM_IN  nahi pehle doosri pending
    LLM_IN  cheez bataiye wo kya hai
T10  SAY     दूसरी चीज़ address proof है। वो अभी हमारे पास नहीं आया है, और जब तक वो verify नहीं होता, delivery की date fix नहीं हो सकती।
    PLAYED  (full)
T11  CLEAN   अच्छा।
    LLM_IN  achha
T12  SAY     जी। मैं payment link और document checklist WhatsApp पर भेज दूँ?
    PLAYED  (full)
T13  CLEAN   हाँ, WhatsApp पर भेज दीजिए।
    LLM_IN  haan WhatsApp par bhej dijiye
    ⟶ send_document({"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"})  receipt=R2-b3210aca
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
    ⟶ send_document({"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"})  receipt=R3-712fb8f5
      ← {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
T14  SAY     जी, payment link और document checklist दोनों WhatsApp पर भेज दिए हैं। Balance को लेकर sales team से बात करवानी हो तो बता दीजिए।
    PLAYED  (full)
T15  CLEAN   ठीक है, अगर cancel करना पड़ा तो क्या पाँच हज़ार कटेंगे?
    LLM_IN  theek hai agar cancel karna pada toh kya nau hazaar katenge
T16  SAY     नौ हज़ार नहीं, booking में cancellation deduction पाँच हज़ार रुपये दिख रहा है। इससे ज़्यादा या कम जानकारी नहीं, चाहें तो sales team से बात करवाऊँ?
    PLAYED  (full)
T17  CLEAN   नहीं, अभी रहने दीजिए, मैं बाद में देखूँगी।
    LLM_IN  nahi abhi rehne dijiye main baad mein dekhoongi
T18  SAY     जी, ठीक है। Payment और address proof हो जाए तो delivery की date आपको बता दी जाएगी। नमस्कार।
    PLAYED  (full)
T19  CLEAN   ठीक है, नमस्कार।
    LLM_IN  theek hai namaskar
```

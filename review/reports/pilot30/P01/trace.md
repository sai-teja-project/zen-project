```text
    ⟶ get_booking({"booking_id": "BK-2201"})  receipt=R1-729d423f
      ← {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। आपकी गाड़ी की booking के बारे में call किया है। क्या मेरी बात Karan Rastogi जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, करन बोल रहा हूँ। बढ़िया हुआ आपने call कर लिया, बताइए।
    LLM_IN  haan karan bol raha hoon badhiya hua aapne call kar liya bataiye
T3  SAY     जी Karan जी, आपकी Creta SX की delivery के लिए दो चीज़ें pending हैं। पहली, balance payment, जो तीन लाख बारह हज़ार रुपये बाकी है।

क्या मैं दूसरी चीज़ भी बता दूँ?
    PLAYED  (full)
T4  CLEAN   अरे रुकिए, balance कैसा? मेरा loan तो disburse हो गया ना भाई!
    LLM_IN  arey rukiye balance kaisa mera loan
T5  SAY     जी, loan के तेरह लाख रुपये disburse हो चुके हैं। On-road price सोलह लाख बासठ हज़ार रुपये है, और आपने पचास हज़ार booking में दिए हैं। इसलिए तीन लाख बारह हज़ार रुपये बचते हैं।
    PLAYED  (full)
T6  CLEAN   अच्छा, ऐसा है क्या। मुझे लगा पूरा loan में ही cover था।
    LLM_IN  achha aisa hai kya mujhe laga poora loan mein hi cover tha
T7  SAY     जी, loan तेरह लाख का है, इसलिए पूरी price उसमें cover नहीं होती। बाकी तीन लाख बारह हज़ार रुपये आपको अलग से देने होंगे।

Loan कितने का होना था, ये मेरे पास नहीं दिख रहा। चाहें तो मैं किसी advisor से बात करवा दूँ।
    PLAYED  (full)
T8  CLEAN   नहीं नहीं, अभी advisor की ज़रूरत नहीं है, ठीक है।
    LLM_IN  nahi nahi abhi advisor ki
    LLM_IN  zaroorat nahi hai theek hai
T9  SAY     ठीक है। दूसरी चीज़ address proof है, वो अभी हमारे पास नहीं आया है।

जब तक balance payment और address proof दोनों पूरे नहीं होते, मैं delivery की date fix नहीं कर सकता। क्या मैं payment link और document checklist WhatsApp पर भेज दूँ?
    PLAYED  (full)
T10  CLEAN   हाँ, WhatsApp पर भेज दीजिए। मैं अभी drive कर रहा हूँ, तो शाम को देखकर बताता हूँ।
    LLM_IN  haan WhatsApp par bhej dijiye main abhi drive kar raha hoon to shaam ko dekhkar batata hoon
    ⟶ send_document({"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"})  receipt=R2-8981cd1f
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
    ⟶ send_document({"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"})  receipt=R3-5626c499
      ← {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
T11  SAY     जी, payment link और document checklist दोनों WhatsApp पर भेज दिए हैं। आप शाम को आराम से देख लीजिए, और drive safe कीजिए।
    PLAYED  (full)
T12  CLEAN   हाँ, ठीक है भाई।
    LLM_IN  haan theek hai bhai
```

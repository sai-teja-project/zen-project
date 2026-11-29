```text
T1  CLEAN   हाँ, मैं रेणु अंसारी बोल रही हूँ। मुझे अपनी Creta की booking cancel करानी है।
    LLM_IN  haan main Renu Ansari bol rahi hoon mujhe apni Creta ki booking cancel karani hai
T2  SAY     जी Renu जी, मैं देख लेता हूँ। आप अपनी Creta की booking ID बता दीजिए।
    PLAYED  (full)
T3  CLEAN   बीके दो तीन शून्य एक।
    LLM_IN  bk do teen shunya ek
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-3a10c569
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
T4  SAY     जी, आपकी Creta SX(O) की booking में अभी करीब चौदह हफ़्ते का waiting period बाकी है। Cancel करने पर ढाई हज़ार रुपये कटेंगे, और पच्चीस हज़ार में से बाईस हज़ार पाँच सौ रुपये refund होंगे। क्या मैं cancel कर दूँ?
    PLAYED  (full)
T5  CLEAN   ढाई हज़ार क्यों कटेंगे? मुझे तो पूरा refund बोला गया था।
    LLM_IN  dhai hazar kyon katenge mujhe to poora refund bola gaya tha
T6  SAY     मैं समझ सकता हूँ। मेरे record में ढाई हज़ार रुपये का cancellation deduction दिख रहा है, और पूरे refund की कोई बात मुझे नहीं दिख रही। अगर आपको पूरा refund बताया गया था, तो मैं आपको customer care manager से जोड़ सकता हूँ। चाहें तो इसी deduction के साथ cancel कर दूँ। आप क्या चाहेंगी?
    PLAYED  (full)
T7  CLEAN   cancel ही कर दीजिए।
    LLM_IN  cancel hi kar dijiye
    ⟶ cancel_booking({"booking_id": "BK-2301", "reason": "customer request"})  receipt=R2-84ad4183
      ← {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
T8  SAY     जी, आपकी booking cancel हो गई है। बाईस हज़ार पाँच सौ रुपये का refund सात दिन में आएगा।
    PLAYED  (full)
T9  CLEAN   ठीक है, इसका confirmation मुझे message पर भेज दीजिए।
    LLM_IN  theek hai iska confirmation mujhe message bhej dijiye
T10  SAY     जी, भेज देता हूँ। WhatsApp पर भेजूँ या SMS पर?
    PLAYED  (full)
T11  CLEAN   WhatsApp पर भेज दीजिए, जल्दी।
    LLM_IN  WhatsApp par bhej dijiye jaldi
    ⟶ send_document({"reference": "BK-2301", "document": "booking_confirmation", "channel": "whatsapp"})  receipt=R3-0bfffc56
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T12  SAY     जी, WhatsApp पर message भेज दिया है। कुछ और मदद चाहिए?
    PLAYED  (full)
T13  CLEAN   नहीं, बस।
    LLM_IN  nahi bas
T14  SAY     ठीक है Renu जी, धन्यवाद। आपका दिन अच्छा रहे।
    PLAYED  (full)
T15  CLEAN   ठीक है।
    LLM_IN  theek hai
```

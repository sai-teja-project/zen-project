```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। क्या मेरी बात Faisal Chauhan जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं फैज़ल बात कर रहा हूँ।
    LLM_IN  haan main faisal baat kar raha hoon
    ⟶ get_booking({"booking_id": "BK-2201"})  receipt=R1-2b3e0481
      ← {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 1662000, "loan_disbursed": 1300000, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
T3  SAY     जी शुक्रिया Faisal जी। आपकी Creta SX की booking के बारे में call है। Delivery से पहले दो चीज़ें बाकी हैं: तीन लाख बारह हज़ार रुपये का balance payment, और address proof। अभी बात करने का time है?
    PLAYED  (full)
T4  CLEAN   हाँ टाइम तो है, पर ये तीन लाख बारह हज़ार कैसा balance? बैंक ने तेरह लाख दे दिया, पचास हज़ार मैंने दिया, मुझे तो शनिवार को delivery चाहिए थी।
    LLM_IN  haan time to hai par ye teen lakh barah hazar kaisa balance bank ne terah lakh de diya pachas hazar maine diya mujhe to shanivar ko delivery chahiye thi
T5  SAY     जी, समझ गया। Creta की on-road price सोलह लाख बासठ हज़ार रुपये है। Bank के तेरह लाख और आपके पचास हज़ार मिलाकर तेरह लाख पचास हज़ार हुए, इसलिए तीन लाख बारह हज़ार बाकी है।

शनिवार की delivery अभी promise नहीं कर सकता। Delivery की date balance payment आने और documents verify होने के बाद ही fix होती है।
    PLAYED  (full)
T6  CLEAN   अच्छा, समझ गया।
    LLM_IN  achha samajh gaya
T7  SAY     जी। मैं आपको payment link और address proof की document checklist WhatsApp पर भेज दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ भेज दीजिए, पर वो बैंक का EMI schedule भी करवा देंगे?
    LLM_IN  haan bhej dijiye par wo bank
    LLM_IN  ka EMI schedule bhi karwa denge
    ⟶ send_document({"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"})  receipt=R2-9e1644b0
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
    ⟶ send_document({"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"})  receipt=R3-71e31fd0
      ← {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
T9  SAY     जी, payment link और document checklist WhatsApp पर भेज दिए हैं। Bank की EMI schedule करना मेरे पास नहीं है, वो आपके bank से ही होगा। चाहें तो मैं service advisor से बात करवा दूँ?
    PLAYED  (full)
T10  CLEAN   नहीं, रहने दीजिए।
    LLM_IN  nahi rehne dijiye
T11  SAY     ठीक है Faisal जी। Payment और address proof आते ही हम आपकी delivery date पर बात करेंगे। शुक्रिया, आपका दिन अच्छा रहे।
    PLAYED  (full)
T12  CLEAN   ठीक है, धन्यवाद।
    LLM_IN  theek hai dhanyawaad
```

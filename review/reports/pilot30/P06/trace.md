```text
T1  CLEAN   नमस्ते, वो अपनी कार बुकिंग के बारे में पूछना था।
    LLM_IN  namaste wo apni car booking ke bare mein poochna tha
T2  SAY     नमस्ते Nitin जी, मैं Rohit बोल रहा हूँ, Awadh Motors से। आप अपना booking reference बता दीजिए, मैं status देखता हूँ।
    PLAYED  (full)
T3  CLEAN   हाँ।
    LLM_IN  haan
T4  SAY     जी, booking reference बोल दीजिए। अगर याद न हो तो बता दीजिए, मैं दूसरे तरीके से ढूँढने की कोशिश करता हूँ।
    PLAYED  (full)
T5  CLEAN   हाँ, बी के दो तीन शून्य एक है।
    LLM_IN  haan BK do teen zero ek hai
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-5a0809ec
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 2500, "on_road_price": 1662000, "loan_disbursed": 1300000}
T6  SAY     जी Nitin जी, आपकी Creta SX(O) की booking अभी waiting status में है। Estimate के हिसाब से अभी लगभग चौदह हफ़्ते का wait बचा है, बशर्ते जो चीज़ें pending हैं वो बिना देरी के clear हो जाएँ। ये सिर्फ़ अंदाज़ा है, delivery की date नहीं।
    PLAYED  (full)
T7  CLEAN   चौदह हफ़्ते? वैसे आपके यहाँ पुरानी कार सर्विस भी होती है क्या?
    LLM_IN  chaudah hafte waise aapke yahan purani
    LLM_IN  car service bhi hoti hai kya
T8  SAY     Purani car की service के बारे में मेरे पास पक्की जानकारी नहीं है। चाहें तो मैं आपको हमारे service advisor से connect कर दूँ, वो सही बता देंगे।
    PLAYED  (full)
T9  CLEAN   नहीं, रहने दीजिए। वो pending क्या है?
    LLM_IN  nahi rahne dijiye wo pending kya hai
T10  SAY     दो चीज़ें pending हैं, balance payment और address proof। Balance में तीन लाख बारह हज़ार रुपये देने बाकी हैं।
    PLAYED  (full)
T11  CLEAN   लोन तो हो गया था, फिर इतना balance? ये सब मुझे WhatsApp पर भेज दीजिए, सोच कर बताता हूँ।
    LLM_IN  loan to ho gaya tha phir itna balance ye sab mujhe WhatsApp par bhej dijiye soch kar batata hoon
    ⟶ send_document({"reference": "BK2301", "document": "payment_link", "channel": "whatsapp"})  receipt=R2-39f0fca0
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
    ⟶ send_document({"reference": "BK2301", "document": "document_checklist", "channel": "whatsapp"})  receipt=R3-0dda7403
      ← {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
T12  SAY     मैंने WhatsApp पर payment link और documents की checklist भेज दी है। On-road price सोलह लाख बासठ हज़ार रुपये है, उसमें से loan तेरह लाख और आपका पचास हज़ार रुपये मिलाकर तेरह लाख पचास हज़ार हुए। बाकी तीन लाख बारह हज़ार रुपये अभी देने हैं।
    PLAYED  (full)
T13  CLEAN   ठीक है, देखता हूँ।
    LLM_IN  theek hai dekhta hoon
T14  SAY     जी, ठीक है Nitin जी। आराम से देख लीजिए, कोई सवाल हो तो फिर call कर लीजिए। धन्यवाद।
    PLAYED  (full)
T15  CLEAN   हाँ, ठीक है। नमस्ते।
    LLM_IN  haan theek hai namaste
```

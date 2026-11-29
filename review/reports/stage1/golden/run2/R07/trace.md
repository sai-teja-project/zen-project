```text
T1  CLEAN   हेलो
    LLM_IN  hello
T2  SAY     नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। बताइए, आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   हाँ, मुझे अपनी कार बुकिंग का status जानना था, कितना wait और बचा है?
    LLM_IN  haan mujhe apni car booking ka status
T4  SAY     जी, ज़रूर। आप अपना booking reference बता दीजिए।
    PLAYED  (full)
T5  CLEAN   BK तेईस शून्य एक
    LLM_IN  BK 2 3 0 1
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-5fb5119f
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 2500, "on_road_price": 1662000, "loan_disbursed": 1300000}
T6  SAY     जी, BK दो तीन शून्य एक आपकी Creta SX(O) की है, और अभी status waiting में है। अंदाज़ा है कि लगभग चौदह हफ़्ते और लगेंगे, अगर pending चीज़ें बिना देरी के पूरी हो जाएँ। ये सिर्फ़ estimate है, delivery date नहीं है।

अभी balance payment और address proof pending हैं। balance तीन लाख बारह हज़ार रुपये बाकी है।
    PLAYED  (full)
T7  CLEAN   तीन लाख बारह हज़ार? इतना सारा balance कैसे?
    LLM_IN  3 lakh 12 hazar itna sara balance kaise
T8  SAY     जी, Creta की on-road price सोलह लाख बासठ हज़ार रुपये है। उसमें से पचास हज़ार रुपये आपने दिए हैं और तेरह लाख रुपये का loan disburse हो चुका है। बाकी तीन लाख बारह हज़ार रुपये आपको देने हैं।
    PLAYED  (full)
T9  CLEAN   अच्छा, इतना balance तो अभी तुरंत नहीं हो पाएगा। मुझे घर पर अपनी wife से बात करनी पड़ेगी, उसके बाद ही कुछ कर सकता हूँ। आप मुझे बाद में call कर सकते हैं?
    LLM_IN  achha itna balance to abhi turant nahi ho payega mujhe ghar par apni wife se baat karni padegi uske baad hi kuch kar sakta hoon aap mujhe baad mein call kar sakte hain
T10  SAY     जी, बिल्कुल, आप आराम से बात कर लीजिए। मैं आपको call back कर दूँगा, आपके लिए कौन सा दिन और time ठीक रहेगा?
    PLAYED  (full)
T11  CLEAN   कल शाम को पाँच बजे के बाद कर लीजिए, और documents की details WhatsApp कर देना।
    LLM_IN  kal shaam ko 5 baje ke baad kar lijiye aur documents ki details WhatsApp kar dena
    ⟶ schedule_callback({"customer_id": "CUST-1008", "when": "2026-11-17T17:30:00+05:30", "note": "Customer BK-2301 (Creta SX(O)) will discuss balance 3,12,000 with wife; asked for callback after 5 PM on 17 Nov."})  receipt=R2-c251d426
      ← {"callback_id": "CB-0001", "when": "2026-11-17T17:30:00+05:30", "status": "scheduled"}
    ⟶ send_document({"reference": "BK-2301", "document": "document_checklist", "channel": "whatsapp"})  receipt=R3-eae840f4
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T12  SAY     जी, कल शाम साढ़े पाँच बजे के लिए callback schedule हो गया है। documents की checklist आपके registered number पर WhatsApp कर दी है। धन्यवाद, आपका दिन अच्छा रहे।
    PLAYED  जी, कल शाम साढ़े पाँच बजे के लिए callback schedule हो गया है।  [agent_reply_interrupted at_word=13 unspoken="documents की checklist आपके registered number पर WhatsApp कर दी है। धन्यवाद, आपका दिन अच्छा रहे।"]
T13  CLEAN   ठीक है, details भेज दीजिएगा।
    LLM_IN  theek hai details bhej dijiyega
T14  SAY     जी, details WhatsApp पर भेज दी गई हैं, आप check कर लीजिए। कल शाम साढ़े पाँच बजे बात करते हैं, धन्यवाद।
    PLAYED  (full)
T15  CLEAN   हाँ ठीक है, मैं message देख लेता हूँ और कल शाम को बात करते हैं, थैंक यू।
    LLM_IN  haan theek hai main message dekh leta hoon aur kal shaam ko baat karte hain thank you
```

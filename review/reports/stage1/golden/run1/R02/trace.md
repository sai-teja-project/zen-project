```text
T1  CLEAN   हाँ, नमस्कार।
    LLM_IN  haan namaskar
T2  SAY     नमस्कार, मैं Awadh Motors से रोहित बोल रहा हूँ। बताइए, आपकी क्या मदद कर सकता हूँ? अगर booking reference आपके पास है तो वो बता दीजिए।
    PLAYED  (full)
T3  CLEAN   हाँ, booking reference BK teees zero ek hai. Creta ka delivery status janna tha.
    LLM_IN  haan booking reference BK 2301 hai
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-5fb5119f
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 2500, "on_road_price": 1662000, "loan_disbursed": 1300000}
T4  SAY     जी, आपकी Creta SX(O) की booking अभी waiting status में है। अभी से करीब चौदह हफ़्ते का wait estimate है, ये सिर्फ़ अंदाज़ा है, पक्की तारीख नहीं, और ये तभी है जब pending चीज़ें जल्दी clear हो जाएँ।

दो चीज़ें pending हैं: balance payment और address proof। Balance तीन लाख बारह हज़ार रुपये देना है।
    PLAYED  (full)
T5  CLEAN   तीन लाख बारह हज़ार? पर मेरा तो loan sanction हो चुका था, इतना balance कैसे बचा?
    LLM_IN  3 lakh 12 hazar par mera to loan sanction ho chuka tha itna balance kaise bacha
T6  SAY     जी, समझाता हूँ। Creta की on-road price सोलह लाख बासठ हज़ार रुपये है। इसमें से पचास हज़ार आपने पहले दिए हैं और loan तेरह लाख रुपये disburse हुआ है। तो बाकी तीन लाख बारह हज़ार रुपये बचते हैं, जो loan से cover नहीं हुए।

क्या ये हिसाब आपको समझ आ रहा है?
    PLAYED  (full)
T7  CLEAN   हाँ, हिसाब तो समझ आ गया, लेकिन इतना balance तुरंत देना मुश्किल होगा। मुझे wife से बात करनी पड़ेगी, अभी commit नहीं कर सकता।
    LLM_IN  haan hisaab toh samajh aa gaya lekin itna balance turant dena mushkil hoga mujhe wife se baat karni padegi abhi commit nahi kar sakta
T8  SAY     जी, कोई बात नहीं, आप आराम से wife से बात कर लीजिए। चाहें तो मैं आपको बाद में call back कर दूँ। किस दिन और कितने बजे ठीक रहेगा?
    PLAYED  (full)
T9  CLEAN   कल शाम को सात बजे के बाद कर लीजिए। और वो documents की details मुझे WhatsApp पर भेज देंगे?
    LLM_IN  kal shaam ko 1 baje ke baad kar lijiye aur wo documents ki details mujhe WhatsApp par bhej denge
    ⟶ send_document({"reference": "BK2301", "document": "document_checklist", "channel": "whatsapp"})  receipt=R2-0e24d46e
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T10  SAY     जी, document checklist आपके WhatsApp पर भेज दी है।

Callback के लिए एक बात पक्की कर लूँ: कल दोपहर एक बजे के आसपास ठीक रहेगा, या शाम को किसी खास time पर?
    PLAYED  (full)
T11  CLEAN   शाम को ही, सात बजे के बाद।
    LLM_IN  shaam ko hi saat baje ke baad
    ⟶ schedule_callback({"customer_id": "CUST-1008", "when": "2026-11-17T19:30:00+05:30", "note": "Booking BK2301: customer will discuss balance payment of 3,12,000 with wife. Wants callback after 7 PM on 17 Nov. Document checklist sent on WhatsApp."})  receipt=R3-c5a088e1
      ← {"callback_id": "CB-0001", "when": "2026-11-17T19:30:00+05:30", "status": "scheduled"}
T12  SAY     जी, कल शाम साढ़े सात बजे आपको call back करने के लिए schedule कर दिया है। आप wife से बात कर लीजिए, तब तक checklist भी आपके पास है।

धन्यवाद, नमस्कार।
    PLAYED  जी, कल शाम साढ़े सात बजे आपको call back करने के लिए schedule कर दिया है।  [agent_reply_interrupted at_word=16 unspoken="आप wife से बात कर लीजिए, तब तक checklist भी आपके पास है। धन्यवाद, नमस्कार।"]
T13  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
T14  SAY     जी, ठीक है। कल शाम मिलते हैं, नमस्कार।
    PLAYED  (full)
T15  CLEAN   हाँ, नमस्कार।
    LLM_IN  haan namaskar
```

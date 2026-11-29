```text
T1  CLEAN   हाँ, नमस्कार। बुकिंग का पता करना था।
    LLM_IN  haan namaskar booking ka pata karna tha
T2  SAY     नमस्कार जी, मैं Rohit, Awadh Motors से। आप अपना booking reference बता दीजिए, मैं देखता हूँ।
    PLAYED  (full)
T3  CLEAN   हाँ, मेरा booking reference बी के दो तीन शून्य एक है। आप देख कर बता दीजिए कि इसका क्या status चल रहा है।
    LLM_IN  haan mera booking reference BK do teen shunya ek hai aap
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-dd1537f5
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 2500, "on_road_price": 1662000, "loan_disbursed": 1300000}
T4  SAY     जी, आपकी Creta SX(O) की booking अभी waiting status में है। Balance payment और address proof pending हैं, और balance तीन लाख बारह हज़ार रुपये बाकी है।
    PLAYED  (full)
T5  CLEAN   गाड़ी आने में कितना time लगेगा?
    LLM_IN  gaadi aane mein kitna time lagega
T6  SAY     अभी से करीब चौदह हफ्ते का estimate है, अगर balance payment और address proof जल्दी clear हो जाएँ। ये सिर्फ़ estimate है, पक्की delivery date नहीं है, वो payment मिलने और documents verify होने के बाद ही fix होगी।
    PLAYED  अभी से करीब चौदह हफ्ते का estimate है,  [agent_reply_interrupted at_word=8 unspoken="अगर balance payment और address proof जल्दी clear हो जाएँ। ये सिर्फ़ estimate है, पक्की delivery date नहीं है, वो payment मिलने और documents verify होने के बाद ही fix होगी।"]
T7  CLEAN   चौदह हफ्ते? वैसे balance payment एक December के बाद ही हो पाएगा।
    LLM_IN  chaudah hafte vaise balance payment ek
    LLM_IN  December ke baad hi ho paayega
T8  SAY     जी, समझ गया। वो चौदह हफ्ते तभी हैं जब payment और address proof बिना देरी के clear हों, तो December के बाद payment होने पर wait बढ़ सकता है। कितना बढ़ेगा, ये मैं अभी नहीं बता सकता। चाहें तो मैं एक December के बाद का callback रख दूँ?
    PLAYED  (full)
T9  CLEAN   हाँ, रख दीजिए।
    LLM_IN  haan rakh dijiye
T10  SAY     जी। एक December के बाद किस दिन और कितने बजे call करें? एक पक्का time बता दीजिए।
    PLAYED  (full)
T11  CLEAN   दो December, सुबह।
    LLM_IN  do December subah
T12  SAY     ठीक है, दो December। सुबह कितने बजे call करूँ?
    PLAYED  (full)
T13  CLEAN   सुबह दस बजे के आसपास।
    LLM_IN  subah das baje aaspaas
T14  SAY     ठीक है जी। तो दो December को सुबह दस बजे call करूँ, ये पक्का रखें?
    PLAYED  (full)
T15  CLEAN   हाँ, पक्का रखिए।
    LLM_IN  haan pakka rakhiye
    ⟶ schedule_callback({"customer_id": "CUST-1008", "when": "2026-12-02T10:00:00+05:30", "note": "Booking BK-2301 (Creta SX(O)): customer will pay balance only after 1 December. Callback to follow up on balance payment and address proof."})  receipt=R2-14eeda1c
      ← {"callback_id": "CB-0001", "when": "2026-12-02T10:00:00+05:30", "status": "scheduled"}
T16  SAY     जी, callback दो December को सुबह दस बजे के लिए schedule हो गया है। धन्यवाद जी, आपका दिन शुभ रहे।
    PLAYED  (full)
T17  CLEAN   ठीक है, धन्यवाद।
    LLM_IN  theek hai dhanyawaad
```

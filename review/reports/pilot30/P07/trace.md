```text
T1  CLEAN   हाँ, नमस्ते।
    LLM_IN  haan namaste
T2  SAY     नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। बताइए, मैं आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
T4  SAY     जी, बताइए, आप किस बारे में बात करना चाहते हैं? Booking के बारे में या कुछ और?
    PLAYED  (full)
T5  CLEAN   booking के बारे में। Creta का स्टेटस जानना है।
    LLM_IN  booking ke baare mein creta ka status jaanna hai
T6  SAY     जी, Creta booking का status देख लेता हूँ। आप अपना booking ID बता दीजिए।
    PLAYED  (full)
T7  CLEAN   बीके दो तीन शून्य एक
    LLM_IN  BK do teen shunya ek
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-0dbe4a19
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
T8  SAY     जी, आपकी Creta SX(O) की booking अभी waiting में है। Delivery में करीब चौदह हफ़्ते का wait और बाकी है।

आपका पच्चीस हज़ार रुपये का payment हो चुका है और कुछ बकाया नहीं है।
    PLAYED  (full)
T9  CLEAN   हूँ।
    LLM_IN  hoon
T10  SAY     जी, कोई और बात जानना चाहते हैं इस booking के बारे में?
    PLAYED  (full)
T11  CLEAN   नहीं, कैंसिल कराना है।
    LLM_IN  nahi cancel karana hai
T12  SAY     जी, cancel करने पर ढाई हज़ार रुपये की deduction कटेगी। पच्चीस हज़ार में से बाईस हज़ार पाँच सौ रुपये refund होंगे। क्या मैं cancel कर दूँ?
    PLAYED  जी, cancel करने पर ढाई हज़ार रुपये की deduction कटेगी।  [agent_reply_interrupted at_word=10 unspoken="पच्चीस हज़ार में से बाईस हज़ार पाँच सौ रुपये refund होंगे। क्या मैं cancel कर दूँ?"]
T13  CLEAN   ढाई हज़ार क्यों?
    LLM_IN  dhai hazaar kyon
T14  SAY     जी, ये cancellation deduction हमारी booking policy के हिसाब से है। इसकी ज़्यादा detail मेरे पास नहीं है।

इसके बाद बाईस हज़ार पाँच सौ रुपये refund होंगे। क्या मैं cancel कर दूँ?
    PLAYED  (full)
T15  CLEAN   कैंसिलेशन से पहले, आपका सर्विस सेंटर पुरानी Honda City देखता है?
    LLM_IN  cancellation se pehle aapka service centre purani Honda City dekhta hai
T16  SAY     जी, Honda City के बारे में मेरे पास कोई जानकारी नहीं है। आप क्या चाहते हैं, उसकी service करवानी है या कुछ और?

Cancel अभी नहीं किया है। आप बताइए, आगे क्या करना है।
    PLAYED  (full)
T17  CLEAN   हाँ, cancel कर दीजिए। बाईस हज़ार पाँच सौ का refund process कर दीजिए।
    LLM_IN  haan cancel kar dijiye do do paanch aath zero ka refund process kar dijiye
T18  SAY     जी, एक बात पक्की कर लूँ। Refund बाईस हज़ार पाँच सौ रुपये का होगा, बाईस हज़ार पाँच सौ अस्सी का नहीं। इसी amount पर cancel कर दूँ?
    PLAYED  (full)
T19  CLEAN   हाँ, ठीक है, बाईस हज़ार पाँच सौ पर cancel कर दीजिए।
    LLM_IN  haan theek hai 22500 par cancel kar dijiye
    ⟶ cancel_booking({"booking_id": "BK-2301", "reason": "customer request"})  receipt=R2-5b35fce5
      ← {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
T20  SAY     जी, आपकी booking cancel हो गई है। बाईस हज़ार पाँच सौ रुपये का refund सात दिन में process होगा।
    PLAYED  (full)
T21  CLEAN   Cancellation का कोई reference number मिलेगा?
    LLM_IN  Cancellation ka koi reference number milega
```

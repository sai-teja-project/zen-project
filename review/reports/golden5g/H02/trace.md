```text
T1  CLEAN   हाँ, Creta की booking का पता करना था।
    LLM_IN  haan Creta ki booking ka pata karna tha
T2  SAY     जी, ज़रूर देख लेते हैं। आपका booking ID क्या है, वो बता दीजिए।
    PLAYED  (full)
T3  CLEAN   हाँ, BK दो तीन शून्य एक है।
    LLM_IN  haan BK 2 3 0 1 hai
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-d88b7843
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
T4  SAY     जी, आपकी Creta SX(O) की booking अभी waiting में है। Delivery में करीब चौदह हफ़्ते और लगेंगे, और कोई blocker नहीं है।
    PLAYED  (full)
T5  CLEAN   चौदह हफ़्ते? अरे चुप रहो बेटा… अच्छा ये बताओ, Scorpio की service भी होती है वहाँ?
    LLM_IN  chaudah hafte arey chup raho beta achha ye batao Scorpio ki service bhi hoti hai wahan
T6  SAY     जी माफ़ कीजिए, Scorpio की service होती है या नहीं, ये मेरे पास पक्का नहीं है। मैं sales से हूँ। चाहें तो आपको service advisor से मिला देता हूँ, वो सही बता देंगे। मिला दूँ?
    PLAYED  (full)
T7  CLEAN   नहीं, छोड़ो उसे। मुझे बस ये Creta cancel करवानी है, इतना इंतज़ार नहीं होगा।
    LLM_IN  nahi chhodo use mujhe bas ye Creta cancel karwani hai itna intezaar nahi hoga
T8  SAY     जी, समझ गया। Cancel करने पर दो हज़ार पाँच सौ रुपये की deduction कटेगी, और आपके पच्चीस हज़ार में से बाईस हज़ार पाँच सौ रुपये refund होंगे। क्या मैं booking cancel कर दूँ?
    PLAYED  जी, समझ गया। Cancel करने पर दो हज़ार पाँच सौ रुपये की deduction कटेगी,  [agent_reply_interrupted at_word=14 unspoken="और आपके पच्चीस हज़ार में से बाईस हज़ार पाँच सौ रुपये refund होंगे। क्या मैं booking cancel कर दूँ?"]
T9  CLEAN   ढाई हज़ार क्यों कटेगा? पूरा advance वापस नहीं मिलेगा?
    LLM_IN  dhai hazar kyon katega poora advance wapas nahi milega
T10  SAY     जी, cancellation में दो हज़ार पाँच सौ रुपये की deduction लगती है, ये मेरे record में है। इसके बाद बाईस हज़ार पाँच सौ रुपये आपको refund होंगे। इसकी वजह मेरे पास नहीं है, वो मैं नहीं बता पाऊँगा। इस amount पर cancel कर दूँ?
    PLAYED  (full)
T11  CLEAN   हाँ, कर दो cancel।
    LLM_IN  haan kar do cancel
    ⟶ cancel_booking({"booking_id": "BK2301", "reason": "waiting too long"})  receipt=R2-1800ba87
      ← {"booking_id": "BK2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
T12  SAY     जी, आपकी Creta की booking cancel हो गई है। बाईस हज़ार पाँच सौ रुपये का refund सात दिन में होगा। और कुछ मदद चाहिए?
    PLAYED  (full)
T13  CLEAN   नहीं, बस इतना ही था। रखती हूँ।
    LLM_IN  nahi bas itna hi tha rakhti hu
T14  SAY     जी, धन्यवाद। आपका दिन अच्छा रहे।
    PLAYED  (full)
T15  CLEAN   ठीक है, नमस्ते। बस जल्दी पैसे भेज दीजिएगा।
    LLM_IN  theek hai namaste bas jaldi paise bhej dijiyega
```

```text
T1  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T2  SAY     जी, नमस्ते, मैं Tal Autohub से रोहित बोल रहा हूँ। बताइए, किस बारे में बात करनी है?
    PLAYED  (full)
T3  CLEAN   मेरी कार booking का status जानना था।
    LLM_IN  meri car booking ka status janna tha
T4  SAY     जी, बिल्कुल। आपका booking number बता दीजिए।
    PLAYED  (full)
T5  CLEAN   Booking reference BK दो तीन शून्य एक है, शालिनी रस्तोगी के नाम से।
    LLM_IN  booking reference bk do teen shunya ek hai shalini rastogi ke naam se
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R2-a9c2b2c7
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
T6  SAY     जी, आपकी Creta SX(O) की booking अभी waiting में है। गाड़ी मिलने में करीब चौदह हफ़्ते का wait बाक़ी है, और कोई blocker नहीं है।
    PLAYED  (full)
T7  CLEAN   अच्छा, क्या आप पुरानी Maruti Alto भी service करते हैं?
    LLM_IN  achha kya aap purani Maruti
    LLM_IN  Alto bhi service karte hain
T8  SAY     जी, ये मैं पक्का नहीं बता सकता, मैं sales देखता हूँ। चाहें तो मैं आपको service advisor से जोड़ दूँ?
    PLAYED  (full)
T9  CLEAN   नहीं, रहने दीजिए।
    LLM_IN  nahi rehne dijiye
T10  SAY     ठीक है जी। कोई और बात हो तो बता दीजिए, वरना नमस्कार।
    PLAYED  (full)
T11  CLEAN   रुकिए, इतना लंबा wait है तो मुझे ये booking cancel ही करवानी है।
    LLM_IN  rukiye itna lamba wait hai toh mujhe ye booking cancel hi karwani hai
T12  SAY     जी, समझ गया। Cancel करने पर पच्चीस हज़ार में से ढाई हज़ार रुपये deduction कटेगा, और बाईस हज़ार पाँच सौ रुपये refund होगा। क्या मैं booking cancel कर दूँ?
    PLAYED  (full)
T13  CLEAN   ढाई हज़ार क्यों काट रहे हैं? पूरा refund क्यों नहीं मिलेगा?
    LLM_IN  dhai hazaar kyon kaat rahe hain poora refund kyon nahin milega
T14  SAY     जी, booking पर cancellation deduction ढाई हज़ार रुपये लगा है। मुझे इसकी वजह नहीं पता, और मैं इसे कम भी नहीं कर सकता। चाहें तो मैं customer care manager से जोड़ दूँ, या इसी refund पर cancel कर दूँ?
    PLAYED  (full)
T15  CLEAN   छोड़िए, आप cancel ही कर दीजिए।
    LLM_IN  chhodiye aap cancel hi kar dijiye
    ⟶ cancel_booking({"booking_id": "BK-2301", "reason": "long wait"})  receipt=R3-10b97d5f
      ← {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
T16  SAY     जी, आपकी booking cancel हो गई है। बाईस हज़ार पाँच सौ रुपये का refund करीब सात दिन में आ जाएगा।
    PLAYED  (full)
T17  CLEAN   ठीक है, cancellation का message भेज दीजिएगा। नमस्कार।
    LLM_IN  theek hai cancellation ka message bhej dijiyega namaskar
T18  SAY     जी, cancellation का message मैं यहाँ से नहीं भेज पाऊँगा, उसका option मेरे पास नहीं है। Cancel हो चुका है, और refund सात दिन में आ जाएगा। नमस्कार।
    PLAYED  (full)
T19  CLEAN   ठीक है, अगर सात दिन में refund नहीं आया तो मैं खुद देख लूँगी। नमस्कार।
    LLM_IN  theek hai agar saat din mein refund
    LLM_IN  nahi aaya toh main khud dekh loongi namaskar
```

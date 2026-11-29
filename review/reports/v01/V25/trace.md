```text
T1  CLEAN   हाँ नमस्कार, मुझे अपनी गाड़ी की booking के बारे में बात करनी थी।
    LLM_IN  haan namaskar mujhe apni gaadi ki booking ke baare mein baat karni thi
T2  SAY     जी नमस्कार, बताइए। आपकी booking का नंबर बता दीजिए, मैं देख लेती हूँ।
    PLAYED  (full)
T3  CLEAN   हाँ, जी।
    LLM_IN  haan ji
T4  SAY     जी, booking का नंबर बता दीजिए। अगर पास में नहीं है तो गाड़ी का नंबर भी चल जाएगा।
    PLAYED  (full)
T5  CLEAN   हाँ, एक मिनट।
    LLM_IN  haan ek minute
T6  SAY     जी, आराम से देख लीजिए।
    PLAYED  (full)
T7  CLEAN   क्या कहा? आवाज़ कट गई थी।
    LLM_IN  kya kaha aawaaz kat gayi thi
T8  SAY     माफ़ कीजिए, आवाज़ कट गई थी। आप अपनी booking का नंबर बता दीजिए, या गाड़ी का नंबर भी चलेगा।
    PLAYED  (full)
T9  CLEAN   हाँ, notes में देख रहा हूँ, एक मिनट।
    LLM_IN  haan notes mein dekh raha hoon minute
T10  SAY     जी, कोई जल्दी नहीं है। मिल जाए तो बता दीजिए।
    PLAYED  (full)
T11  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
T12  SAY     जी, मिल गया हो तो booking का नंबर बोल दीजिए। एक-एक digit बताइएगा।
    PLAYED  (full)
T13  CLEAN   हाँ, लिखिए, BK दो तीन शून्य एक।
    LLM_IN  haan likhiye BK do teen shunya ek
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R2-58296e5e
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R3-aa647943
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
T14  SAY     जी, booking मिल गई, Creta SX(O) की। अभी इसमें लगभग चौदह हफ़्ते का waiting period बचा है। आप इसके बारे में क्या करना चाहते हैं?
    PLAYED  (full)
T15  CLEAN   चौदह हफ़्ते बहुत ज़्यादा हैं, cancel कर दीजिए।
    LLM_IN  chaudah hafte bahut zyada hain cancel kar dijiye
T16  SAY     जी, समझ गई। Cancel करने पर पच्चीस हज़ार में से ढाई हज़ार रुपये की deduction कटेगी, और बाईस हज़ार पाँच सौ रुपये का refund मिलेगा। क्या मैं इसी refund के साथ booking cancel कर दूँ?
    PLAYED  (full)
T17  CLEAN   नहीं, मुझे पूरा refund चाहिए।
    LLM_IN  nahi mujhe poora refund chahiye
T18  SAY     जी, मैं समझ सकती हूँ। लेकिन ढाई हज़ार की deduction लगेगी, उसे मैं हटा नहीं सकती। आप चाहें तो booking रख लें, या मैं customer care manager से बात करवा दूँ।
    PLAYED  (full)
T19  CLEAN   पिछली बार भी कोई callback नहीं आया, सब बकवास है, आप cancel ही करिए।
    LLM_IN  pichhli baar bhi koi callback nahi aaya sab bakwaas hai aap cancel hi kariye
    ⟶ cancel_booking({"booking_id": "BK-2301", "reason": "waiting period too long"})  receipt=R4-02986bf8
      ← {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
T20  SAY     जी, आपकी booking cancel हो गई है। बाईस हज़ार पाँच सौ रुपये का refund सात दिन में आएगा। callback नहीं आने का मुझे खेद है।
    PLAYED  (full)
T21  CLEAN   ठीक है, लेकिन इसका cancellation confirmation मुझे WhatsApp या message पर भेज दीजिए, proof के लिए।
    LLM_IN  theek hai lekin iska cancellation confirmation mujhe WhatsApp ya par bhej dijiye proof ke liye
T22  SAY     जी, cancellation का proof भेजने वाला document मेरे पास नहीं है, और booking confirmation भेजना यहाँ ठीक नहीं रहेगा। मैं customer care manager से जोड़ दूँ, ताकि वो लिखित proof दिलवा दें?
    PLAYED  (full)
T23  CLEAN   नहीं, रहने दीजिए, समय नहीं है।
    LLM_IN  nahi rehne dijiye samay nahi hai
T24  SAY     ठीक है जी। Refund सात दिन में आ जाएगा। अगर proof चाहिए हो तो दोबारा call कर लीजिएगा। नमस्कार।
    PLAYED  (full)
T25  CLEAN   हाँ, नमस्कार जी।
    LLM_IN  haan namaskar ji
```

```text
T1  CLEAN   हाँ
    LLM_IN  haan
T2  SAY     जी नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। बताइए, मैं आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   हाँ भईया, वो Creta की booking का पता करना था।
    LLM_IN  haan bhaiya wo Creta ki booking ka pata karna tha
T4  SAY     जी, बिल्कुल। आप अपना booking ID बता दीजिए, मैं Creta की booking चेक करता हूँ।
    PLAYED  (full)
T5  CLEAN   बीके दो तीन शून्य एक।
    LLM_IN  BK do teen zero ek
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-721d76f4
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
T6  SAY     जी, आपकी Creta SX(O) की booking अभी waiting में है। Delivery में करीब चौदह हफ़्ते और लगेंगे। आपने पच्चीस हज़ार रुपये भरे हैं, और कोई balance बाकी नहीं है।
    PLAYED  (full)
T7  CLEAN   अरे चौदह हफ़्ते! इतना इंतज़ार नहीं होगा, इसे cancel कर दीजिए।
    LLM_IN  arey chaudah hafte itna intezaar nahi hoga ise cancel kar dijiye
T8  SAY     जी समझ गया। Cancel करने पर ढाई हज़ार रुपये कटेंगे, और बाकी बाईस हज़ार पाँच सौ रुपये refund होंगे। क्या मैं cancel कर दूँ?
    PLAYED  (full)
T9  CLEAN   ढाई हज़ार क्यों कटेंगे भईया?
    LLM_IN  dhai hazar kyon katenge bhaiya
T10  SAY     जी, यह Awadh Motors की cancellation का deduction है, booking cancel होने पर इतना कटता है। इसकी और detail मेरे पास नहीं है। अगर आप चाहें तो मैं cancel कर दूँ, या आप manager से बात कर सकते हैं।
    PLAYED  (full)
T11  CLEAN   हाँ
    LLM_IN  haan
T12  SAY     जी, मैंने दो बातें पूछी थीं, इसलिए पक्का कर लूँ। क्या ढाई हज़ार कटकर बाईस हज़ार पाँच सौ रुपये refund के साथ booking cancel कर दूँ?
    PLAYED  (full)
T13  CLEAN   हाँ, cancel कर दीजिए, पर मुझे loan का document भी यहीं से करवाना था।
    LLM_IN  haan cancel kar dijiye par mujhe loan ka document bhi yahin se karwana tha
    ⟶ cancel_booking({"booking_id": "BK2301", "reason": "wait too long"})  receipt=R2-73cd73ff
      ← {"booking_id": "BK2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
T14  SAY     जी, booking cancel हो गई है। बाईस हज़ार पाँच सौ रुपये का refund सात दिन में आएगा। Loan के document के बारे में, किस चीज़ की ज़रूरत है, ज़रा बताइए?
    PLAYED  (full)
T15  CLEAN   पहले cancellation का confirmation message भेजिए।
    LLM_IN  pehle cancellation ka confirmation message bhejiye
T16  SAY     जी। Message WhatsApp पर भेजूँ, SMS पर, या email पर?
    PLAYED  (full)
T17  CLEAN   WhatsApp और SMS दोनों पर भेज दीजिए भईया, ताकि मेरे पास पक्का proof रहे। काउंटर पर भीड़ है, ज़रा जल्दी भेजिएगा।
    LLM_IN  WhatsApp aur SMS dono par bhej dijiye bhaiya taaki mere paas pakka proof rahe counter par hai zara jaldi bhejiyega
T18  SAY     माफ़ कीजिए, मेरे पास cancellation का confirmation message भेजने का option नहीं है। Booking confirmation भेजूँगा तो वो गलत होगा, क्योंकि booking अब cancel हो चुकी है। Written proof के लिए मैं आपको customer care manager से जोड़ दूँ?
    PLAYED  (full)
T19  CLEAN   हाँ, जोड़ दीजिए।
    LLM_IN  haan jod dijiye
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Customer Tarun Bajpai (CUST-1008) cancelled Creta booking BK2301 on this call because wait too long. Deduction 2500, refund 22500 in 7 days. Wants written cancellation confirmation on WhatsApp and SMS as proof; no such document available to agent. Also asked about loan document help."})  receipt=R3-5abeba61
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
T20  SAY     जी, मैं आपको customer care manager से जोड़ रहा हूँ। करीब तीन मिनट लग सकते हैं, आप line पर रहिए। Cancellation का proof और loan document की बात आप उन्हीं को बता दीजिए।
    PLAYED  (full)
T21  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
```

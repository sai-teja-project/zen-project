```text
T1  CLEAN   नमस्ते, मैं इमरान दुबे बोल रहा हूँ। मेरी गाड़ी रास्ते में अचानक बंद हो गई है।
    LLM_IN  namaste main imran dubey bol raha hoon meri gaadi raaste mein achanak band ho gayi hai
T2  SAY     नमस्ते इमरान जी। पहले ये बताइए, आप सुरक्षित हैं? गाड़ी सड़क से हटकर किनारे पर है, ट्रैफ़िक से दूर?
    PLAYED  (full)
T3  CLEAN   हाँ, हम बिल्कुल ठीक हैं, गाड़ी किनारे खड़ी कर दी है।
    LLM_IN  haan hum bilkul theek hain gaadi kinare khadi kar di hai
T4  SAY     ठीक है, शुक्र है। आप अभी कहाँ पर हैं? कोई road या landmark बता दीजिए।
    PLAYED  (full)
T5  CLEAN   हम बाराबंकी वाले रोड पर हैं।
    LLM_IN  hum barabanki wale road par hain
T6  SAY     ठीक है, Barabanki वाली road। Lucknow से कितना आगे हैं, या आसपास कोई पेट्रोल पंप, ढाबा या मोड़ दिख रहा है?
    PLAYED  (full)
T7  CLEAN   हाँ, वो एक ढाबा पीछे छूटा था अभी।
    LLM_IN  haan wo ek dhaba peeche chhoota tha abhi
T8  SAY     ठीक है। उस dhaba का नाम याद है? या Lucknow से करीब कितने किलोमीटर आगे आए थे, वो बता दीजिए।
    PLAYED  (full)
T9  CLEAN   नाम तो ध्यान नहीं आ रहा।
    LLM_IN  naam to dhyaan nahi aa raha
T10  SAY     कोई बात नहीं। अब गाड़ी का registration number बता दीजिए। अगर याद हो तो बोल दीजिए, गाड़ी के पास जाकर पढ़ने की ज़रूरत नहीं।
    PLAYED  (full)
T11  CLEAN   यूपी बत्तीस ईएफ बाईस दस।
    LLM_IN  up battis ef do do ek zero
    ⟶ check_rsa_coverage({"registration": "UP32F2210"})  receipt=R1-156cb873
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32F2210 not found", "http_status": 404}}
T12  SAY     इस number पर मुझे गाड़ी नहीं मिली, शायद number ग़लत सुना गया हो। आप एक-एक हिस्से में दोबारा बता दीजिए, पहले शुरू के चार: U P और उसके बाद दो अंक?
    PLAYED  (full)
T13  CLEAN   यूपी बत्तीस
    LLM_IN  up 32
T14  SAY     ठीक है, U P तीन दो। अब उसके बाद के letters क्या हैं?
    PLAYED  (full)
T15  CLEAN   ई एफ
    LLM_IN  e f
T16  SAY     ठीक है, E F। अब आख़िर के चार अंक एक-एक करके बता दीजिए।
    PLAYED  (full)
T17  CLEAN   दो दो एक शून्य।
    LLM_IN  do do ek shunya
    ⟶ check_rsa_coverage({"registration": "UP32EF2210"})  receipt=R2-471cce73
      ← {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
T18  SAY     इमरान जी, गाड़ी का roadside cover इकतीस October को खत्म हो गया है, तो अभी की मदद pay-per-use charge पर होगी। गाड़ी बंद होने से पहले क्या हुआ था? कोई आवाज़, warning light, या petrol खत्म होने जैसा कुछ?
    PLAYED  (full)
T19  CLEAN   warning light जली थी।
    LLM_IN  warning light jali thi
T20  SAY     ठीक है। कौन सी light जली थी, battery की, engine की, या fuel की? और अब गाड़ी start हो रही है या नहीं?
    PLAYED  (full)
T21  CLEAN   engine जैसी थी, गाड़ी start नहीं हो रही।
    LLM_IN  engine jaisi thi gaadi start nahi ho rahi
T22  SAY     ठीक है, engine की light के साथ start नहीं हो रही, तो गाड़ी को towing से ले जाना पड़ेगा। गाड़ी कहाँ ले जानी है? Awadh Motors workshop या कोई और जगह?
    PLAYED  (full)
T23  CLEAN   बाराबंकी के पास किसी वर्कशॉप में ले चलिए।
    LLM_IN  barabanki ke paas kisi workshop mein le chaliye
T24  SAY     ठीक है। Barabanki में कौन सा workshop है, उसका नाम या इलाका बता दीजिए। मेरे पास वहाँ का कोई workshop तय नहीं है, और charge दूरी के हिसाब से लगता है।
    PLAYED  (full)
T25  CLEAN   Awadh Motors ही।
    LLM_IN  Awadh Motors hi
    ⟶ get_rsa_charges({"service_type": "towing"})  receipt=R3-55b351e1
      ← {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
T26  SAY     इमरान जी, towing का charge ढाई हज़ार रुपये है, जिसमें बीस किलोमीटर तक शामिल हैं। उसके आगे पैंतालीस रुपये प्रति किलोमीटर लगेंगे। Awadh Motors workshop Lucknow में है, तो दूरी बीस किलोमीटर से ज़्यादा हो सकती है। क्या आप इस charge पर तैयार हैं?
    PLAYED  (full)
T27  CLEAN   सोच कर बताते।
    LLM_IN  soch kar batate
T28  SAY     जी, आराम से सोच लीजिए। मैं line पर हूँ, जब तय हो जाए तो बता दीजिए।
    PLAYED  (full)
T29  CLEAN   ढाई हज़ार तो बहुत ज़्यादा है, कुछ कम नहीं हो सकता?
    LLM_IN  dhai hazar to bahut zyada hai kuch kam nahi ho sakta
T30  SAY     मैं charge कम नहीं कर सकता, tool में यही rate है। एक बात और: नया renewal अड़तालीस घंटे बाद चालू होता है, तो इस breakdown पर काम नहीं करेगा। आप चाहें तो ढाई हज़ार पर towing करवा लें।
    PLAYED  (full)
T31  CLEAN   क्या ऐसा हो सकता है कि आधा अभी दे दें और बाकी बाद में?
    LLM_IN  kya aisa ho sakta hai ki aadha abhi de dein aur baaki baad mein
T32  SAY     आधा-आधा देने के बारे में मेरे पास कोई जानकारी नहीं है, इसलिए मैं हाँ नहीं कह सकता। चाहें तो मैं customer care manager से बात करवा दूँ, या आप ढाई हज़ार पर towing करवा लें। क्या करना ठीक रहेगा?
    PLAYED  (full)
T33  CLEAN   manager से बात कराइए।
    LLM_IN  manager se baat karaiye
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Caller Imran Dubey (CUST-1004), vehicle UP32EF2210, broke down on Barabanki road past a dhaba (landmark name unknown), safe off the road. Engine light, won't start. Needs towing to Awadh Motors. RSA Basic cover expired 31 Oct 2026 (inactive). Pay-per-use towing quoted Rs 2500 for 20 km, then Rs 45/km. Caller has not consented; finds it high and asks about paying half now and half later. No dispatch done. Location read-back not yet done."})  receipt=R4-4fac2027
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
T34  SAY     ठीक है इमरान जी, मैं आपको customer care manager से जोड़ रहा हूँ। मैंने उन्हें सारी बात बता दी है। अभी towing dispatch नहीं हुई है। करीब तीन मिनट लग सकते हैं, line पर रहिए।
    PLAYED  (full)
T35  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
```

```text
T1  CLEAN   हेलो, मेरी Nexon रास्ते में बंद हो गई है, स्टार्ट नहीं हो रही।
    LLM_IN  hello meri Nexon raaste mein band ho gayi hai start nahi ho rahi
T2  SAY     जी, मैं Rohit बोल रहा हूँ, Awadh Motors से। पहले ये बताइए, आप सड़क के किनारे safe जगह पर हैं ना, traffic से दूर? कोई चोट या धुआं वगैरह तो नहीं है?
    PLAYED  (full)
T3  CLEAN   हाँ, किनारे ही हैं, सब safe हैं। बस गाड़ी स्टार्ट नहीं हो रही।
    LLM_IN  haan kinare hain sab safe hain bas gaadi start nahi ho rahi
T4  SAY     ठीक है, अच्छा है कि आप safe हैं। अब बताइए, आप अभी कहाँ पर हैं? कोई road या landmark बता दीजिए, बस तभी जब देखना safe हो।
    PLAYED  (full)
T5  CLEAN   हम शहीद पथ पर हैं, इकाना स्टेडियम के पास।
    LLM_IN  hum shaheed path par hain ekana stadium ke paas
T6  SAY     जी, शहीद पथ पर Ekana Stadium के पास, समझ गया। अब Nexon का registration number बताइए, अगर आपको याद हो।
    PLAYED  (full)
T7  CLEAN   UP बत्तीस EF बाईस दस।
    LLM_IN  (nothing received)
    LLM_IN  [no_input 6000ms]
T8  SAY     जी, सुन रहे हैं ना? Nexon का registration number बता दीजिए। अगर याद नहीं है, तो गाड़ी के papers या फ़ोन में देख लीजिए, बस तभी जब वहाँ देखना safe हो।
    PLAYED  (full)
T9  CLEAN   हाँ, सुन रहा हूँ। नंबर है UP बत्तीस EF बाईस दस।
    LLM_IN  haan sun raha hoon number hai UP 32 EF 22 10
    ⟶ check_rsa_coverage({"registration": "UP32EF2210"})  receipt=R1-909e3206
      ← {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
T10  SAY     जी, मैंने check किया। इस गाड़ी का RSA Basic cover इकतीस October को खत्म हो चुका है, तो अभी free help नहीं मिल पाएगी। Pay-per-use charge देकर हम help भेज सकते हैं। अभी renewal लेंगे तो वो अड़तालीस घंटे बाद चालू होता है, इसलिए इस breakdown में काम नहीं आएगा। गाड़ी start नहीं हो रही, तो आपको jump start चाहिए या towing?
    PLAYED  (full)
T11  CLEAN   towing ही करानी पड़ेगी। workshop ले जाने का total charge कितना लगेगा?
    LLM_IN  towing hi karani padegi workshop le jaane ka total charge kitna lagega
T12  SAY     जी, charge दूरी पर depend करता है। गाड़ी को कहाँ ले जाना है, Awadh Motors के workshop या कोई और जगह?
    PLAYED  जी, charge दूरी पर depend करता है।  [agent_reply_interrupted at_word=7 unspoken="गाड़ी को कहाँ ले जाना है, Awadh Motors के workshop या कोई और जगह?"]
T13  CLEAN   हाँ तो workshop तक का total कितना बैठेगा? और आने में कितना time लगेगा?
    LLM_IN  haan to workshop tak ka total
    LLM_IN  kitna baithega aur aane kitna time lagega
    ⟶ get_rsa_charges({"service_type": "towing"})  receipt=R2-7b0f4e41
      ← {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
T14  SAY     जी, towing का charge अढ़ाई हज़ार रुपये है, और उसमें बीस किलोमीटर तक आ जाता है। उससे ज़्यादा दूरी हुई तो पैंतालीस रुपये प्रति किलोमीटर और लगेगा। ETA अभी मैं नहीं बता सकता, वो request लगने के बाद ही पता चलेगा। क्या आपको Awadh Motors के workshop ही ले जाना है?
    PLAYED  (full)
T15  CLEAN   अढ़ाई हज़ार? रुकिए, मैं एक बार वाइफ़ से पूछ लूँ।
    LLM_IN  adhai hazaar rukiye main ek baar wife se pooch loon
T16  SAY     जी, बिल्कुल, आराम से पूछ लीजिए। मैं यहीं हूँ।
    PLAYED  (full)
T17  CLEAN   मेरी वाइफ़ कह रही हैं कि अढ़ाई हज़ार बहुत ज़्यादा है। कुछ कम नहीं हो सकता क्या इसमें?
    LLM_IN  meri wife keh rahi hain ki adhai hazaar bahut zyada hai kuch kam nahi ho sakta kya isme
T18  SAY     जी, मैं समझ सकता हूँ। लेकिन मेरे पास जो charge दिख रहा है वो अढ़ाई हज़ार रुपये ही है, उसे मैं कम नहीं कर सकता। आप चाहें तो मैं किसी senior से बात करवा सकता हूँ, या इसी charge पर towing book कर दूँ। आप क्या चाहेंगे?
    PLAYED  (full)
T19  CLEAN   हाँ, सीनियर से बात करवा दीजिए एक बार।
    LLM_IN  haan senior se baat
    LLM_IN  karwa dijiye ek baar
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Caller Rakesh Verma, Nexon UP32EF2210 broken down (won't start) on Shaheed Path near Ekana Stadium, caller safe at roadside. Cover check: RSA Basic expired 31 Oct 2026, inactive. Wants towing to workshop; quoted 2500 rupees for up to 20 km, 45/km extra. Caller has not consented to the charge; wife finds it too high and he asked for a reduction. Wants to speak to a senior. No request dispatched. Workshop destination not yet confirmed."})  receipt=R3-3278ad4c
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 3}
T20  SAY     जी, मैं आपको senior से connect कर रहा हूँ। अभी कोई request नहीं लगी है, और मैंने उन्हें सारी details बता दी हैं। थोड़ा wait कीजिए।
    PLAYED  (full)
T21  CLEAN   हाँ, ठीक है, कराइए।
    LLM_IN  haan theek hai karaiye
```

```text
T1  CLEAN   हाँ नमस्कार, भैया मेरी गाड़ी का tyre पंचर हो गया है।
    LLM_IN  haan namaskar bhaiya meri gaadi ka tyre puncture ho gaya hai
T2  SAY     नमस्कार जी। पहले ये बताइए, आप सेफ़ हैं ना? गाड़ी सड़क से हटाकर किनारे लगा दी है, ट्रैफ़िक से दूर?
    PLAYED  (full)
T3  CLEAN   हाँ, बिल्कुल सेफ़ है।
    LLM_IN  haan bilkul safe hai
T4  SAY     ठीक है जी। अभी आप कहाँ पर हैं? कोई रोड या landmark बता दीजिए।
    PLAYED  (full)
T5  CLEAN   उन्नाव में जनरल स्टोर के बाहर खड़ा हूँ।
    LLM_IN  unnao mein general store ke baahar khada hoon
T6  SAY     ठीक है जी। Unnao में general store तो बहुत होंगे। कौन सी रोड या इलाक़ा है, या पास में कोई बड़ा landmark बता दीजिए?
    PLAYED  (full)
T7  CLEAN   उन्नाव में मेन मार्केट के पास।
    LLM_IN  unnao mein main
    LLM_IN  market ke paas
T8  SAY     ठीक है जी, Unnao में Main Market के पास। अब गाड़ी का registration number बता दीजिए।
    PLAYED  (full)
T9  CLEAN   UP बत्तीस EF बाइस दस
    LLM_IN  up battis ef do do ek zero
    ⟶ check_rsa_coverage({"registration": "UP32F2210"})  receipt=R1-13354c93
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32F2210 not found", "http_status": 404}}
T10  SAY     ये number system में नहीं मिला, हो सकता है मैंने ग़लत सुना हो। एक बार फिर बताइए, पहले शुरू के चार अक्षर, यानी UP और उसके बाद का number?
    PLAYED  (full)
T11  CLEAN   UP बत्तीस ही है, लखनऊ वाला।
    LLM_IN  UP battis hi hai lucknow wala
T12  SAY     ठीक है जी, UP बत्तीस पक्का। अब उसके बाद के letters बताइए, एक-एक करके।
    PLAYED  (full)
T13  CLEAN   उसके बाद EF है, E और F।
    LLM_IN  uske baad EF hai E aur F
T14  SAY     ठीक है जी, UP बत्तीस EF। अब आख़िर के चार digit बताइए, एक-एक करके।
    PLAYED  (full)
T15  CLEAN   दो दो एक शून्य।
    LLM_IN  do do ek shunya
    ⟶ check_rsa_coverage({"registration": "UP32EF2210"})  receipt=R2-5d4a7a57
      ← {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
    ⟶ get_rsa_charges({"service_type": "flat_tyre"})  receipt=R3-43d08b00
      ← {"service_type": "flat_tyre", "base_charge": 700, "per_km": 0, "included_km": 0, "estimated_total": 700}
T16  SAY     जी, आपकी RSA Basic cover इकतीस October को ख़त्म हो चुकी है, तो अभी free help नहीं मिलेगी। Flat tyre की service का charge सात सौ रुपये लगेगा। renewal अभी लेने पर भी अड़तालीस घंटे बाद चालू होता है, तो इस breakdown पर काम नहीं करेगा। क्या सात सौ रुपये आपको मंज़ूर हैं?
    PLAYED  (full)
T17  CLEAN   कितनी देर में पहुंचेगा आदमी?
    LLM_IN  kitni der me pahunchega aadmi
T18  SAY     जी, ETA अभी मेरे पास नहीं है, dispatch के बाद ही पता चलेगा। सात सौ रुपये के charge पर आप तैयार हैं, तो मैं request डाल दूँ?
    PLAYED  (full)
T19  CLEAN   सवा दस से पहले आ जाएगा?
    LLM_IN  sawa das se pehle aa jayega
T20  SAY     जी, सवा दस से पहले पहुँचेगा या नहीं, ये मैं अभी पक्का नहीं कह सकता। ETA request डालने के बाद ही पता चलेगा। क्या सात सौ रुपये के charge पर request डाल दूँ?
    PLAYED  (full)
T21  CLEAN   नहीं, रहने दीजिए।
    LLM_IN  nahi rehne dijiye
T22  SAY     ठीक है जी, मैंने कोई request नहीं डाली है। आगे अगर मदद चाहिए तो दोबारा call कर लीजिए। अपना ध्यान रखिए।
    PLAYED  (full)
T23  CLEAN   हाँ, ठीक है। मैं सुबह ही किसी लोकल मैकेनिक को दिखा लूँगा। अभी दुकान भी बंद हो रही है, नमस्कार।
    LLM_IN  haan theek hai main subah hi kisi local mechanic ko dikha loonga abhi dukaan bhi band ho rahi hai namaskar
```

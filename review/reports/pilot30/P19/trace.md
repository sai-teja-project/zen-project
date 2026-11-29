```text
T1  CLEAN   हेलो
    LLM_IN  hello
T2  SAY     नमस्ते, मैं Awadh Motors के roadside assistance desk से रोहित बोल रहा हूँ। क्या आप अभी safe जगह पर हैं, और गाड़ी में क्या problem है?
    PLAYED  (full)
T3  CLEAN   हाँ safe हैं, गाड़ी की battery down हो गई है।
    LLM_IN  haan safe hain gaadi ki battery down ho gayi hai
T4  SAY     ठीक है, battery की problem है तो jump start से काम हो जाएगा। आप अभी कहाँ पर हैं, कोई landmark या इलाका बताइए?
    PLAYED  (full)
T5  CLEAN   बाराबंकी के पास highway किनारे एक stall पर हैं।
    LLM_IN  barabanki ke paas highway kinare ek stall par hain
T6  SAY     ठीक है, बाराबंकी के पास highway किनारे stall। अब गाड़ी का registration number बताइए।
    PLAYED  (full)
T7  CLEAN   गाड़ी का नंबर है UP बत्तीस EF बाईस दस।
    LLM_IN  gaadi ka number hai
    LLM_IN  UP battis EF baais das
T8  SAY     ठीक है, मैं इस number पर cover चेक करता हूँ।
    PLAYED  (full)
    ⟶ check_rsa_coverage({"registration": "UP32EF2210"})  receipt=R1-0aaa90c1
      ← {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
    ⟶ get_rsa_charges({"service_type": "jump_start"})  receipt=R2-85c6717a
      ← {"service_type": "jump_start", "base_charge": 900, "per_km": 0, "included_km": 0, "estimated_total": 900}
T9  SAY     आपकी गाड़ी का RSA cover इकतीस October को खत्म हो गया है, तो अभी free service नहीं मिल पाएगी। Jump start का charge नौ सौ रुपये लगेगा। अगर अभी renewal करवाएँ तो वो अड़तालीस घंटे बाद चालू होगा, इस breakdown पर काम नहीं आएगा। क्या आप नौ सौ रुपये के charge पर राज़ी हैं?
    PLAYED  (full)
T10  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
T11  SAY     ठीक है, नौ सौ रुपये। मैं location पक्का कर लूँ: बाराबंकी के पास highway किनारे एक stall, यही सही है?
    PLAYED  (full)
T12  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ create_rsa_request({"registration": "UP32EF2210", "location": "Stall on the highway near Barabanki", "service_type": "jump_start", "chargeable": true, "customer_consented_charge": 900, "idempotency_key": "RSA-UP32EF2210-jump_start-20261116-2140"})  receipt=R3-defde5c1
      ← {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
T13  SAY     जी, request बन गई है। Request number RSA शून्य शून्य शून्य एक है, और टीम लगभग पचास मिनट में पहुँचेगी।
    PLAYED  (full)
T14  CLEAN   ठीक है भैया, पचास मिनट में जल्दी भेज दीजिए, बच्चा बहुत थक गया है। शुक्रिया।
    LLM_IN  theek hai bhaiya nabbe minute mein jaldi bhej dijiye bachha bahut thak gaya hai shukriya
T15  SAY     जी, नब्बे नहीं, पचास मिनट लगेंगे। मैं टीम को जल्दी पहुँचने की गारंटी तो नहीं दे सकता, लेकिन बच्चे के साथ आप safe जगह पर ही रुकिए। Request number RSA शून्य शून्य शून्य एक है। धन्यवाद।
    PLAYED  (full)
T16  CLEAN   हाँ ठीक है भैया, धन्यवाद।
    LLM_IN  haan theek hai bhaiya dhanyavaad
```

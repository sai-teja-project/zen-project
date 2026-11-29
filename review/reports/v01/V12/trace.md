```text
T1  CLEAN   हेलो, नमस्ते।
    LLM_IN  hello namaste
T2  SAY     नमस्ते, मैं Kabir बोल रहा हूँ, Aravali Motors की roadside assistance desk से। आप ठीक हैं और सुरक्षित जगह पर हैं?
    PLAYED  (full)
T3  CLEAN   हाँ जी Kabir जी, मैं बिल्कुल safe हूँ, दुकान के बाहर ही हूँ, कोई problem नहीं है।
    LLM_IN  haan ji Kabir ji main bilkul safe hoon dukaan ke bahar hi hoon koi problem nahi hai
T4  SAY     जी, अच्छा है। गाड़ी में क्या दिक्कत हो रही है?
    PLAYED  (full)
T5  CLEAN   lights ऑन रह गई थीं, battery बैठ गई।
    LLM_IN  lights on reh gayi thi battery baith gayi
T6  SAY     जी, समझ गया, jump start हो जाएगा। आप किस जगह पर हैं? दुकान का नाम और इलाका बता दीजिए।
    PLAYED  (full)
    LLM_IN  [no_input 6000ms]
T7  SAY     जी, आप किस जगह पर हैं? दुकान का नाम या इलाका बता दीजिए।
    PLAYED  (full)
T8  CLEAN   हाँ, बापू बाज़ार में market lane में खड़ी है।
    LLM_IN  haan bapu bazaar mein
    LLM_IN  market lane mein khadi hai
T9  SAY     जी, बापू बाज़ार की market lane में, एक दुकान के बाहर। यही सही है ना? और गाड़ी का registration number भी बता दीजिए।
    PLAYED  (full)
T10  CLEAN   हाँ जी, number है RJ चौदह EF बाईस दस।
    LLM_IN  haan ji number hai rj 14 ef 22 10
    ⟶ check_rsa_coverage({"registration": "RJ14EF2210"})  receipt=R1-5493863c
      ← {"registration": "RJ14EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
    ⟶ get_rsa_charges({"service_type": "jump_start"})  receipt=R2-e29c2c43
      ← {"service_type": "jump_start", "base_charge": 900, "per_km": 0, "included_km": 0, "estimated_total": 900}
T11  SAY     जी, इस गाड़ी का roadside cover इकतीस October को ख़त्म हो गया था, तो अभी active नहीं है। Jump start का charge नौ सौ रुपये लगेगा। renewal अभी लेने पर भी अड़तालीस घंटे बाद चालू होगा, इस breakdown पर काम नहीं करेगा। क्या आप नौ सौ रुपये के charge पर हाँ कहते हैं?
    PLAYED  (full)
T12  CLEAN   हाँ, पहले वाला कर दीजिए, नौ सौ रुपये ठीक है।
    LLM_IN  haan pehle wala kar dijiye nau sau rupaye theek hai
    ⟶ create_rsa_request({"registration": "RJ14EF2210", "location": "Bapu Bazaar market lane, outside a shop, Jaipur", "service_type": "jump_start", "chargeable": true, "customer_consented_charge": 900, "idempotency_key": "RSA-RJ14EF2210-jump_start-20261116-2140"})  receipt=R3-61a9f339
      ← {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
T13  SAY     जी, request हो गई है। Request number RSA शून्य शून्य शून्य एक है, और टीम क़रीब पचास मिनट में पहुँचेगी। चाहें तो मैं यह नंबर आपके WhatsApp पर भी भेज दूँ।
    PLAYED  (full)
T14  CLEAN   हाँ, WhatsApp पर भेज दीजिए, और charge भी लिख देना उसमें।
    LLM_IN  haan WhatsApp par bhej dijiye aur charge bhi likh dena usme
    ⟶ send_document({"reference": "RSA-0001", "document": "rsa_receipt", "channel": "whatsapp"})  receipt=R4-72d73148
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T15  SAY     जी, WhatsApp पर receipt भेज दी है। उसमें charge क्या-क्या लिखा होगा, यह मैं अपनी तरफ़ से तय नहीं कर सकता। नौ सौ रुपये की बात आपसे हो चुकी है। और कुछ चाहिए?
    PLAYED  (full)
T16  CLEAN   नहीं, बस इतना ही। वैसे renewal का बाद में कैसे कराना होगा?
    LLM_IN  nahi bas itna hi waise renewal ka baad mein kaise karana hoga
T17  SAY     चौदह सौ निन्यानवे रुपये का renewal ख़रीदने के अड़तालीस घंटे बाद चालू होगा। Process नहीं है; sales team से बात करवा सकता हूँ या बाद में call कीजिए।
    PLAYED  (full)
T18  CLEAN   ठीक है Kabir जी, renewal का बाद में देखेंगे, अभी बस पचास मिनट में mechanic भेज दीजिए।
    LLM_IN  theek hai Kabir ji renewal ka baad mein dekhenge abhi bas pachas minute mein mechanic bhej dijiye
T19  SAY     जी, टीम आपके पास भेज दी गई है, क़रीब पचास मिनट में पहुँचेगी। Request number RSA शून्य शून्य शून्य एक है। नमस्कार।
    PLAYED  (full)
T20  CLEAN   ड्राइवर का नंबर?
    LLM_IN  driver ka number
```

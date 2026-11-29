```text
T1  CLEAN   हेलो, नमस्ते। क्या मेरी आवाज़ साफ़ आ रही है आपको? दरअसल मैं रास्ते से बोल रहा था और थोड़ा परेशान था। क्या roadside assistance वाले डिपार्टमेंट में ही बात हो रही है मेरी?
    LLM_IN  hello namaste kya meri aawaaz saaf aa rahi hai aapko darasal main raaste se bol raha tha aur thoda pareshan tha kya roadside assistance wale department mein hi baat ho rahi hai meri
T2  SAY     जी नमस्ते, आपकी आवाज़ साफ़ आ रही है। हाँ, ये Awadh Motors का roadside assistance desk है, मैं Rohit बोल रहा हूँ।

सबसे पहले बताइए, आप अभी safe जगह पर हैं? गाड़ी सड़क से हटकर खड़ी है और कोई injury तो नहीं है?
    PLAYED  (full)
T3  CLEAN   हाँ
    LLM_IN  haan
T4  SAY     जी, पक्का कर लूँ। आप और गाड़ी सड़क से हटकर, traffic से दूर safe जगह पर खड़े हैं ना? और किसी को चोट तो नहीं लगी?
    PLAYED  (full)
T5  CLEAN   हाँ, सब ठीक हैं, किनारे पर हैं। बस गाड़ी स्टार्ट नहीं हो रही।
    LLM_IN  haan sab theek hain kinare par hain bas start nahi ho rahi
T6  SAY     ठीक है, safe हैं ये अच्छी बात है। आप अभी कहाँ पर हैं? कोई road, area या landmark बताइए।
    PLAYED  (full)
T7  CLEAN   हम लोग फैज़ाबाद रोड पर हैं, वो कमता चौराहे से थोड़ा आगे निकले थे बस।
    LLM_IN  hum log faizabad road par hain vo
    LLM_IN  kamta chauraha se thoda aage nikle the bas
T8  SAY     ठीक है, Faizabad Road पर हैं। चौराहे का नाम मुझे साफ़ नहीं सुनाई दिया, क्या वो "कमता चौराहा" है? उससे थोड़ा आगे, Faizabad Road पर, यही जगह है ना?
    PLAYED  (full)
T9  CLEAN   हाँ, वही जगह।
    LLM_IN  haan wahi jagah
T10  SAY     जी, location मैंने समझ ली। अब गाड़ी का registration number बताइए, जो नंबर प्लेट पर लिखा है।
    PLAYED  (full)
T11  CLEAN   जी, गाड़ी का नंबर लिख लीजिए, UP बत्तीस EF बाईस दस है। ये Nexon गाड़ी है, बस जल्दी देख लीजिए।
    LLM_IN  ji gaadi ka number likh lijiye UP 22 EF 22
    LLM_IN  10 hai ye Nexon gaadi hai bas jaldi dekh lijiye
    ⟶ check_rsa_coverage({"registration": "UP22EF2210"})  receipt=R1-d474019e
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP22EF2210 not found", "http_status": 404}}
T12  SAY     ji, अभी चेक करता हूँ।
    PLAYED  (full)
T13  CLEAN   हाँ, प्लीज़ जल्दी चेक करके बताइए।
    LLM_IN  haan please jaldi check karke bataiye
T14  SAY     जी, इस नंबर पर मुझे गाड़ी नहीं मिली। हो सकता है नंबर सुनने में कुछ गलत आया हो। एक बार धीरे-धीरे बताइए, पहले शुरू के चार अक्षर और अंक, UP और उसके बाद के दो अंक?
    PLAYED  (full)
T15  CLEAN   UP बत्तीस
    LLM_IN  UP 33
T16  SAY     ओह, UP तैंतीस, ठीक है, पहले मैंने बाईस सुना था। अब इसके आगे के अक्षर और आख़िर के चार अंक बताइए।
    PLAYED  (full)
T17  CLEAN   अरे नहीं, तैंतीस नहीं है भाई साहब, बत्तीस बोला मैंने। UP बत्तीस।
    LLM_IN  arey nahi 33 nahi hai bhai sahab 22 bola maine UP 32
T18  SAY     माफ़ कीजिए, मुझे अभी भी साफ़ नहीं हुआ। UP के बाद दो अंक बाईस हैं या बत्तीस? एक बार सिर्फ़ यही दोहरा दीजिए।
    PLAYED  (full)
T19  CLEAN   UP के बाद बत्तीस है भाई साहब, three two, बत्तीस। बाईस नहीं है, बत्तीस है। अब ठीक से चेक करिए।
    LLM_IN  UP ke baad 33 hai bhai sahab three two 32
    LLM_IN  22 nahi hai 32 hai Ab theek se check kariye
    ⟶ get_customer_vehicles({"customer_id": "CUST-1004"})  receipt=R2-94909db1
      ← {"vehicles": [{"registration": "UP32EF2210", "model": "Nexon", "type": "car", "purchased": "2023-10-12"}]}
T20  SAY     आपके नाम पर एक ही Nexon मिली है, और उसका नंबर UP तीन दो EF दो दो एक शून्य है। क्या यही आपकी गाड़ी है?
    PLAYED  (full)
T21  CLEAN   हाँ, बिल्कुल यही गाड़ी है।
    LLM_IN  haan yahi gaadi hai
    ⟶ check_rsa_coverage({"registration": "UP32EF2210"})  receipt=R3-d4e95c88
      ← {"registration": "UP32EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
T22  SAY     जी, इस गाड़ी का roadside cover अभी active नहीं है, ३१ October को खत्म हो गया था। इसलिए help मिलेगी तो charge लगेगा, और उसका amount मैं आपको बताऊँगा।

पहले ये बताइए, चाबी घुमाने पर गाड़ी में क्या होता है? Lights और आवाज़ आती है, या बिल्कुल कुछ नहीं होता?
    PLAYED  (full)
T23  CLEAN   आवाज़ आती है, स्टार्ट नहीं होती।
    LLM_IN  aawaz aati hai start nahi hoti
T24  SAY     ठीक है, आवाज़ आ रही है तो शायद battery की दिक्कत नहीं है। Fuel कितना है गाड़ी में, कहीं tank खाली तो नहीं हो गया?
    PLAYED  (full)
T25  CLEAN   नहीं, fuel तो है, आधा टैंक भरा हुआ है।
    LLM_IN  nahi fuel toh hai aadha tank bhara hua hai
T26  SAY     ठीक है, तो मौके पर start होना मुश्किल लग रहा है, गाड़ी को workshop ले जाना पड़ सकता है। Towing के लिए गाड़ी कहाँ ले जानी है? Awadh Motors workshop या कोई और जगह?
    PLAYED  (full)
T27  CLEAN   वही Awadh Motors वाली workshop ही ले चलिए।
    LLM_IN  wahi Awadh Motors wali workshop hi le chaliye
    ⟶ get_rsa_charges({"service_type": "towing"})  receipt=R4-3d3fc709
      ← {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
T28  SAY     ji, towing का charge दो हज़ार पाँच सौ रुपये है, इसमें बीस kilometre तक शामिल हैं। उससे ज़्यादा दूरी होने पर पैंतालीस रुपये per kilometre extra लगेंगे।

क्या आप दो हज़ार पाँच सौ रुपये के charge के लिए हाँ कहते हैं, ताकि मैं towing भेज दूँ?
    PLAYED  (full)
T29  CLEAN   वर्कशॉप तक कुल कितना ख़र्चा बैठेगा और टो वैन आने में कितना टाइम लगेगा? मुझे पूरा हिसाब बता दीजिए।
    LLM_IN  workshop tak kul kitna kharcha baithega aur tow van aane mein kitna time lagega mujhe poora hisab bata dijiye
T30  SAY     मुझे workshop की exact दूरी अभी नहीं पता। अगर बीस kilometre के अंदर है तो कुल दो हज़ार पाँच सौ रुपये ही लगेंगे। उससे ऊपर हर kilometre के पैंतालीस रुपये extra जुड़ेंगे।

Tow van कितने time में पहुँचेगी, ये मैं अभी नहीं बता सकता, वो request भेजने के बाद ही पता चलेगा। क्या आप इन charges पर, यानी दो हज़ार पाँच सौ रुपये से शुरू, राज़ी हैं?
    PLAYED  (full)
T31  CLEAN   ऐसे बिना टाइम और पक्का ख़र्चा जाने हाँ नहीं बोल सकता। रात का वक़्त है, वाइफ़ भी साथ में है, बिना पूछे कैसे करूँ? अगर अभी रीन्यू करवा लें तो क्या ये टोइंग उसमें कवर हो जाएगी?
    LLM_IN  aise bina time aur pakka kharcha jaane haan nahi bol sakta raat ka waqt hai wife bhi saath me hai bina poochhe kaise karoon agar abhi renew karwa lein to kya ye towing usme cover ho jaayegi
T32  SAY     जी नहीं, renewal अभी करवाएँगे तो वो अड़तालीस घंटे बाद active होगा। इसलिए आज की इस towing में वो cover नहीं करेगा, charge देना ही पड़ेगा।

आप अपनी wife से पूछ लीजिए, मैं line पर हूँ। चाहें तो मैं किसी human colleague से जोड़ दूँ, शायद वो दूरी और time ज़्यादा बता सकें।
    PLAYED  (full)
T33  CLEAN   हाँ, एक मिनट रुकिए, पूछता हूँ।
    LLM_IN  haan ek minute
    LLM_IN  rukiye poochta hoon
    LLM_IN  [no_input 6000ms]
T34  SAY     जी, आराम से पूछ लीजिए, मैं यहीं हूँ।
    PLAYED  (full)
T35  CLEAN   मेरी वाइफ़ बोल रही हैं कि इतना चार्ज बहुत ज़्यादा है। क्या कोई सस्ता तरीक़ा नहीं है, या फिर हम ख़ुद कुछ इंतज़ाम करें?
    LLM_IN  meri wife bol rahi hain ki itna charge bahut zyada hai kya koi sasta tareeqa nahi hai ya phir hum khud kuch intezam karein
T36  SAY     जी, मेरे पास towing का यही charge है, दो हज़ार पाँच सौ रुपये। इससे सस्ता option मेरे पास नहीं है।

आप चाहें तो अपने से कोई mechanic या जान-पहचान वाला बुला सकते हैं, उसमें मैं कुछ नहीं कह सकता। या मैं आपको किसी human colleague से जोड़ दूँ, वो charge के बारे में बात कर सकते हैं। आप क्या करना चाहेंगे?
    PLAYED  (full)
T37  CLEAN   हाँ, आप किसी सीनियर या human colleague से बात करवा दीजिए। शायद वो कुछ कम कर दें या सही टाइम बता पाएँ, क्योंकि वाइफ़ इतने पैसों के लिए मान नहीं रहीं।
    LLM_IN  haan aap kisi senior ya human colleague se baat karwa dijiye wo kuch kam kar dein ya sahi time bata paayein kyonki wife itne paison ke liye maan nahin rahin
    ⟶ transfer_to_human({"queue": "rsa_desk", "summary": "Caller Rakesh Verma, Nexon UP32EF2210, broken down (cranks, won't start, half tank fuel) on Faizabad Road just past Kamta chauraha. Caller and wife are safe, off the road. Vehicle confirmed from customer record. RSA Basic cover inactive (expired 2026-10-31). Towing to Awadh Motors workshop quoted at Rs 2500 (20 km included, Rs 45/km extra). Caller has NOT consented; wife finds it too high. Wants a possible reduction and a firm ETA. No request dispatched."})  receipt=R5-d436d839
      ← {"transfer_id": "TRF-0001", "queue": "rsa_desk", "estimated_wait_minutes": 3}
T38  SAY     ठीक है, मैं आपको अभी colleague से जोड़ रहा हूँ। मैंने उन्हें बता दिया है कि कोई request अभी नहीं भेजी गई है, और charge पर आपका सवाल है। Wait लगभग तीन मिनट का है, line पर बने रहिए।
    PLAYED  (full)
T39  CLEAN   ठीक है, मैं लाइन पर ही हूँ। बस जल्दी कनेक्ट करवा दीजिए, क्योंकि बच्चे के साथ सड़क पर इंतज़ार करना मुश्किल हो रहा है।
    LLM_IN  theek hai main line par hi hoon bas jaldi connect karwa dijiye kyonki bachche ke saath sadak par karna mushkil ho raha hai
```

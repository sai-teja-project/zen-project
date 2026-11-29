```text
T1  CLEAN   हाँ, नमस्ते।
    LLM_IN  haan namaste
T2  SAY     नमस्ते, मैं Awadh Motors, Lucknow से रोहित बोल रहा हूँ। बताइए, मैं आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   Creta के बारे में पता करना था।
    LLM_IN  Creta ke baare mein pata karna tha
T4  SAY     जी, ज़रूर। Creta का कौन सा variant देख रहे हैं आप?
    PLAYED  (full)
T5  CLEAN   SX देखना है। उसका on-road price कितना पड़ेगा?
    LLM_IN  sx dekhna hai uska on road price kitna padega
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX", "city": "Lucknow"})  receipt=R1-01cdbf48
      ← {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
T6  SAY     जी, Creta SX का on-road price Lucknow में सोलह लाख इक्यानवे हज़ार रुपये है। इसमें अभी पच्चीस हज़ार रुपये का exchange bonus भी चल रहा है, जो तीस November तक valid है। आपके पास कोई पुरानी गाड़ी है exchange के लिए?
    PLAYED  (full)
T7  CLEAN   Swift है। वैसे आपकी workshop में Santro की आवाज ठीक हो जाएगी?
    LLM_IN  Swift hai waise aapki workshop mein
    LLM_IN  Santro ki aawaaz theek ho jaayegi
T8  SAY     जी, आवाज़ थोड़ी साफ़ नहीं आई। Exchange में आप Swift देना चाहते हैं? उसका साल और कितने किलोमीटर चली है, बता दीजिए।
    PLAYED  (full)
T9  CLEAN   हाँ, Swift है। दो हज़ार उन्नीस की है, साठ हज़ार चली होगी।
    LLM_IN  haan Swift hai 2015 ki hai 60000 chali hogi
    ⟶ get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2015, "km": 60000})  receipt=R2-22f9b939
      ← {"indicative_value": 150000, "exchange_bonus": 25000, "subject_to_inspection": true}
T10  SAY     जी, आपकी Swift का indicative exchange value एक लाख पचास हज़ार रुपये आ रहा है, और ये physical inspection के बाद ही final होगा। इसके ऊपर पच्चीस हज़ार का exchange bonus अलग से मिलेगा। Down payment कितना सोचा है आपने?
    PLAYED  (full)
T11  CLEAN   डेढ़ लाख? इतना कम?
    LLM_IN  dedh lakh itna kam
T12  SAY     जी, समझ सकता हूँ। ये अभी का indicative value है, और असली value गाड़ी की inspection के बाद ही तय होगी। मैं इसे अपनी तरफ़ से बढ़ा नहीं सकता। आगे बढ़ें, तो down payment कितना रखना चाहेंगे?
    PLAYED  (full)
T13  CLEAN   नहीं।
    LLM_IN  nahi
T14  SAY     जी। "नहीं" से आपका मतलब है कि down payment नहीं देना, या exchange वाली बात पर आगे नहीं बढ़ना?
    PLAYED  (full)
T15  CLEAN   Exchange नहीं करना। बहुत कम है।
    LLM_IN  exchange nahi karna bahut kam hai
T16  SAY     जी, कोई बात नहीं, exchange ज़रूरी नहीं है। ध्यान रहे, exchange bonus exchange के साथ ही मिलता है, तो बिना exchange के on-road price सोलह लाख इक्यानवे हज़ार ही रहेगा। आगे loan और EMI का हिसाब देखना चाहेंगे, या बस quotation भेज दूँ?
    PLAYED  (full)
T17  CLEAN   नहीं, रहने दीजिए।
    LLM_IN  nahi rahne dijiye
T18  SAY     जी, ठीक है। जब भी Creta के बारे में दोबारा बात करनी हो, Awadh Motors में फ़ोन कर लीजिए। धन्यवाद, नमस्ते।
    PLAYED  (full)
T19  CLEAN   ठीक है, धन्यवाद। नमस्ते।
    LLM_IN  theek hai dhanyawaad namaste
```

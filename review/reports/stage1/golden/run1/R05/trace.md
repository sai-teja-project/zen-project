```text
T1  CLEAN   हाँ नमस्कार, मुझे एक गाड़ी के बारे में पूछना था।
    LLM_IN  haan namaskar mujhe ek gaadi ke baare mein poochna tha
T2  SAY     नमस्कार, मैं Awadh Motors से रोहित बोल रहा हूँ। जी बताइए, आप कौन सी गाड़ी के बारे में जानना चाहते हैं?
    PLAYED  (full)
T3  CLEAN   Creta SX(O)
    LLM_IN  creta sx o
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})  receipt=R1-b7e069cc
      ← {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
T4  SAY     जी, एक मिनट, मैं Creta SX(O) की Lucknow की price चेक करता हूँ।
    PLAYED  (full)
T5  CLEAN   हाँ देख लीजिए, और मुझे ऑन-रोड प्राइस बताइएगा। साथ में मुझे अपनी पुरानी गाड़ी भी एक्सचेंज करनी है, तो उसका भी हिसाब समझना था।
    LLM_IN  haan dekh lijiye aur mujhe on-road price bataiyega saath mein mujhe apni puraani gaadi bhi exchange karni hai toh uska bhi hisaab samajhna tha
T6  SAY     Creta SX(O) की Lucknow में on-road price अठारह लाख बयानवे हज़ार रुपये है। इसके साथ अभी पच्चीस हज़ार रुपये का exchange bonus भी चल रहा है, जो तीस November तक valid है। पुरानी गाड़ी का हिसाब करने के लिए बताइए, वो कौन सी गाड़ी है, कौन सा साल है और कितने किलोमीटर चली है?
    PLAYED  (full)
T7  CLEAN   Swift दो हज़ार उन्नीस, बासठ हज़ार चली।
    LLM_IN  Swift 2019 62000 chali
    ⟶ get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2019, "km": 62000})  receipt=R2-662a8601
      ← {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
T8  SAY     जी, आपकी Swift 2019 का indicative exchange value दो लाख सतासी हज़ार रुपये आ रहा है, लेकिन ये गाड़ी की physical inspection के बाद ही final होगा। अगर आप loan लेना चाहें तो EMI भी बता सकता हूँ। उसके लिए बताइए, down payment कितना सोचा है?
    PLAYED  (full)
T9  CLEAN   तीन लाख रुपये down payment दूंगा, साठ महीने के लिए monthly EMI कितनी बनेगी?
    LLM_IN  3 lakh rupaye down payment doonga 68 mahine ke liye monthly EMI kitni banegi
T10  SAY     जी, 68 महीने का tenure नहीं मिलता, हमारे पास 36, 48, 60, 72 और 84 महीने के options हैं। आपके down payment, exchange value और exchange bonus के बाद loan करीब बारह लाख अस्सी हज़ार रुपये बनता है। इसमें 60 महीने या 72 महीने, कौन सा देखूँ?
    PLAYED  (full)
T11  CLEAN   साठ महीने।
    LLM_IN  60 mahine
    ⟶ get_emi_quote({"loan_amount": 1280000, "tenure_months": 60})  receipt=R3-4555ecb5
      ← {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
T12  SAY     जी, बारह लाख अस्सी हज़ार रुपये के loan पर साठ महीने की EMI करीब छब्बीस हज़ार छह सौ तैंतीस रुपये बनती है। Rate नौ दशमलव एक percent सालाना दिख रहा है और processing fee तीन हज़ार नौ सौ निन्यानवे रुपये है। ये सब indicative है और final credit approval lender के हाथ में है। क्या मैं ये सब आपके WhatsApp पर written quotation में भेज दूँ?
    PLAYED  (full)
T13  CLEAN   हाँ, WhatsApp पर भेज दीजिए बिल्कुल।
    LLM_IN  haan WhatsApp par bhej dijiye bilkul
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "exchange_value": 287000, "loan_amount": 1280000, "tenure_months": 60})  receipt=R4-a3ec010d
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T14  SAY     जी, quotation आपके WhatsApp पर भेज दी है। Creta SX(O), Swift का exchange और साठ महीने की EMI, सब उसमें है। कुछ और पूछना हो तो बताइए।
    PLAYED  (full)
T15  CLEAN   ठीक है, मिल गया। ये बताइए, Swift का जो exchange value बताया, वो inspection के बाद कितना कम हो सकता है?
    LLM_IN  theek hai mil gaya ye bataiye Swift jo exchange value bataya wo inspection ke baad kitna kam ho sakta hai
T16  SAY     ये मैं पहले से नहीं बता सकता कि कितना कम हो सकता है। Inspection में गाड़ी की condition देखी जाती है, उसके बाद ही final value तय होती है। अगर value कम आई तो loan amount और EMI थोड़ी बढ़ जाएगी। चाहें तो मैं sales team से बात करवा दूँ, वो inspection का time भी बता देगी।
    PLAYED  (full)
T17  CLEAN   नहीं, अभी बात नहीं करनी। मैं quotation देखकर खुद सोचकर बताता हूँ।
    LLM_IN  nahi abhi baat nahi karni main quotation dekhkar khud sochkar batata hoon
T18  SAY     जी बिल्कुल, आप आराम से quotation देखकर सोच लीजिए। कोई सवाल हो तो कभी भी call कर लीजिए। धन्यवाद, नमस्कार।
    PLAYED  (full)
T19  CLEAN   हाँ ठीक है, मैं देख लूँगा। नमस्कार।
    LLM_IN  haan theek hai main dekh loonga namaskar
```

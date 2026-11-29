```text
T1  CLEAN   हाँ, नमस्ते।
    LLM_IN  haan namaste
T2  SAY     नमस्ते, मैं रोहित बोल रहा हूँ, Awadh Motors लखनऊ से। बताइए, आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   Creta की जानकारी चाहिए थी।
    LLM_IN  creta ki jaankari chahiye thi
T4  SAY     जी, ज़रूर। Creta का कौन सा variant देख रहे हैं आप? मैं उसका on-road price बता देता हूँ।
    PLAYED  (full)
T5  CLEAN   SX देख रहे हैं, वैसे SX O भी बता सकते हैं तो ठीक रहेगा। और साथ में मुझे अपनी पुरानी Swift भी exchange करनी है, तो उसका कितना मिल जाएगा?
    LLM_IN  SX dekh rahe hain waise SX O bhi bata sakte hain to theek rahega Aur saath mein mujhe apni puraani Swift bhi exchange karni hai to uska kitna mil jaayega
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX", "city": "Lucknow"})  receipt=R1-01cdbf48
      ← {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})  receipt=R2-d461f7e2
      ← {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
T6  SAY     Creta SX का on-road price Lucknow में सोलह लाख इक्यानवे हज़ार रुपये है, और SX(O) का अठारह लाख बयानवे हज़ार रुपये। दोनों पर पच्चीस हज़ार का exchange bonus भी है। Swift का exchange value बताने के लिए मुझे उसका model year और अब तक कितने किलोमीटर चली है, ये बता दीजिए।
    PLAYED  (full)
T7  CLEAN   Swift दो हज़ार उन्नीस की है, साठ हज़ार चली है। वैसे आपकी workshop पुरानी Santro देख लेगी क्या? दीदी की गाड़ी में आवाज़ आ रही है।
    LLM_IN  Swift 2019 ki hai 60080 chali hai waise aapki workshop purani Santro dekh legi kya didi ki gaadi mein aawaz aa rahi hai
    ⟶ get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2019, "km": 60080})  receipt=R3-2f143410
      ← {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
T8  SAY     आपकी Swift का indicative exchange value दो लाख सतासी हज़ार रुपये आ रहा है, और ये inspection के बाद ही final होगा। उस पर पच्चीस हज़ार का exchange bonus अलग से मिलेगा।

Santro के बारे में मैं sales से हूँ, तो मुझे नहीं पता कि workshop में वो देखी जाएगी या नहीं। चाहें तो मैं आपको service advisor से connect कर दूँ। Creta पर आगे loan या EMI भी देखना है क्या?
    PLAYED  (full)
T9  CLEAN   हाँ, loan देखना है। बारह लाख का loan पाँच साल के लिए करवाएँ तो महीने की EMI कितनी आएगी?
    LLM_IN  haan loan dekhna hai 12 lakh ka loan 5 saal ke liye karwayen to mahine ki EMI kitni aayegi
    ⟶ get_emi_quote({"loan_amount": 1200000, "tenure_months": 60})  receipt=R4-8fce85a2
      ← {"loan_amount": 1200000, "tenure_months": 60, "rate_pa": 9.1, "emi": 24968, "processing_fee": 3999, "indicative": true}
T10  SAY     बारह लाख रुपये का loan साठ महीने के लिए, तो EMI क़रीब चौबीस हज़ार नौ सौ अड़सठ रुपये महीना आ रही है। ये indicative है, rate नौ दशमलव एक प्रतिशत सालाना है और processing fee तीन हज़ार नौ सौ निन्यानवे रुपये है। Loan की approval lender के credit check पर depend करती है।

ये loan आप SX पर लेना चाहते हैं या SX(O) पर? उसी हिसाब से मैं down payment पक्का कर लेता हूँ।
    PLAYED  (full)
T11  CLEAN   SX.
    LLM_IN  sx
T12  SAY     ठीक है, SX के साथ। on-road price में से exchange value और bonus घटाएँ तो तेरह लाख उन्यासी हज़ार रुपये बचते हैं। बारह लाख loan लेने पर आपको लगभग एक लाख उन्यासी हज़ार रुपये down payment देना होगा। क्या ये आपके हिसाब से ठीक है?
    PLAYED  (full)
T13  CLEAN   हाँ, ठीक है।
    LLM_IN  haan theek hai
T14  SAY     जी, बढ़िया। चाहें तो मैं SX का quotation आपके WhatsApp पर भेज दूँ, जिसमें price, exchange value और loan की details होंगी। भेज दूँ?
    PLAYED  (full)
T15  CLEAN   हाँ भेज दीजिए, मैं बुधवार तक देखकर बताती हूँ।
    LLM_IN  haan bhej dijiye main budhwaar tak dekhkar batati hoon
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 287000, "loan_amount": 1200000, "tenure_months": 60})  receipt=R5-196db7fe
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T16  SAY     जी, quotation आपके WhatsApp पर भेज दिया है। Price की validity तीस November तक है, तो बुधवार तक देखकर बता दीजिए, कोई जल्दी नहीं है। कुछ और पूछना हो तो बताइए।
    PLAYED  (full)
T17  CLEAN   बस, धन्यवाद। नमस्ते।
    LLM_IN  bas dhanyavaad namaste
T18  SAY     धन्यवाद, नमस्ते। Awadh Motors को call करने के लिए शुक्रिया।
    PLAYED  (full)
T19  CLEAN   हाँ, ठीक है, नमस्ते।
    LLM_IN  haan theek hai namaste
```

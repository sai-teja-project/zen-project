```text
T1  CLEAN   हाँ जी
    LLM_IN  haan ji
T2  SAY     नमस्ते हरीश जी, मैं रोहित बोल रहा हूँ, Awadh Motors लखनऊ से। बताइए, कौन सी गाड़ी के बारे में जानकारी चाहिए?
    PLAYED  (full)
T3  CLEAN   Creta के बारे में।
    LLM_IN  Creta ke baare mein
T4  SAY     जी, Creta बढ़िया choice है। कौन सा variant देख रहे हैं आप, petrol या diesel, और कौन सा trim?
    PLAYED  (full)
T5  CLEAN   SX और SX O petrol.
    LLM_IN  SX aur SX O petrol
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX Petrol", "city": "Lucknow"})  receipt=R1-d4c3dd35
      ← {"error": {"code": "NOT_FOUND", "message": "no price for that model/variant/city; priced variants: Creta SX (Lucknow), Creta SX(O) (Lucknow)", "http_status": 404}}
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX (O) Petrol", "city": "Lucknow"})  receipt=R2-acc6a066
      ← {"error": {"code": "NOT_FOUND", "message": "no price for that model/variant/city; priced variants: Creta SX (Lucknow), Creta SX(O) (Lucknow)", "http_status": 404}}
T6  SAY     Let me use the exact names listed.
    PLAYED  (full)
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX", "city": "Lucknow"})  receipt=R3-659ed35e
      ← {"model": "Creta", "variant": "SX", "city": "Lucknow", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})  receipt=R4-b3d99cce
      ← {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
T7  SAY     जी, Lucknow में Creta SX का on-road price सोलह लाख इक्यानवे हज़ार रुपये है। SX(O) का अठारह लाख बानवे हज़ार रुपये है। दोनों पर पच्चीस हज़ार का exchange bonus है, अगर आप गाड़ी exchange करते हैं। क्या आपके पास कोई पुरानी गाड़ी है exchange के लिए?
    PLAYED  (full)
T8  CLEAN   हाँ, Swift है।
    LLM_IN  haan Swift hai
T9  SAY     जी, Swift का value निकालने के लिए मुझे model year और अब तक कितने km चली है, ये बता दीजिए।
    PLAYED  (full)
T10  CLEAN   दो हज़ार उन्नीस की है, अड़सठ हज़ार चली है।
    LLM_IN  do aath ek nau ki hai adsath hazaar chali hai
T11  SAY     माफ़ कीजिए, Swift का year ठीक से सुनाई नहीं दिया। दो हज़ार उन्नीस है या दो हज़ार अठारह?
    PLAYED  (full)
T12  CLEAN   दो हज़ार उन्नीस।
    LLM_IN  do zero saat nau
T13  SAY     माफ़ कीजिए, वो year ठीक नहीं बैठ रहा, क्योंकि दो हज़ार उन्यासी तो आगे का साल है। Swift किस साल की है, एक बार "दो हज़ार..." बोलकर बता दीजिए।
    PLAYED  (full)
T14  CLEAN   अरे भाई, twenty nineteen, दो हज़ार उन्नीस।
    LLM_IN  arey bhai 2019 do hazaar unnees
    ⟶ get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2019, "km": 68000})  receipt=R5-589ceb5f
      ← {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
T15  SAY     जी, Swift का indicative exchange value दो लाख सतासी हज़ार रुपये आ रहा है, ऊपर से पच्चीस हज़ार का exchange bonus अलग। ये inspection के बाद final होगा। Loan के लिए सोच रहे हैं तो down payment कितना रखना चाहेंगे?
    PLAYED  जी, Swift का indicative exchange value दो लाख सतासी हज़ार रुपये आ रहा है,  [agent_reply_interrupted at_word=14 unspoken="ऊपर से पच्चीस हज़ार का exchange bonus अलग। ये inspection के बाद final होगा। Loan के लिए सोच रहे हैं तो down payment कितना रखना चाहेंगे?"]
T16  CLEAN   अच्छा, दो सत्तासी मतलब?
    LLM_IN  achha do sattasi matlab
T17  SAY     जी, दो लाख सतासी हज़ार रुपये, यानी दो सौ सतासी हज़ार। ये indicative है और गाड़ी की inspection के बाद final होगा।
    PLAYED  (full)
T18  CLEAN   अच्छा, ठीक है।
    LLM_IN  achha theek hai
T19  SAY     जी। एक बात और, उसके ऊपर पच्चीस हज़ार का exchange bonus भी है। अगर loan लेना हो तो down payment कितना रखना चाहेंगे?
    PLAYED  (full)
T20  CLEAN   तीन लाख रुपये।
    LLM_IN  do lakh rupaye
T21  SAY     जी, दो लाख down payment। Loan निकालने के लिए बताइए, SX लेना है या SX(O)?
    PLAYED  (full)
T22  CLEAN   दो नहीं, तीन लाख। आप पहले SX का बताइए।
    LLM_IN  do nahi teen lakh aap pehle SX ka bataiye
T23  SAY     जी, SX के लिए down payment तीन लाख, exchange दो लाख सतासी हज़ार और bonus पच्चीस हज़ार लगाकर loan दस लाख उन्यासी हज़ार रुपये बनता है। ये सही है? और tenure कितने महीने का देखें, छत्तीस, अड़तालीस, साठ, बहत्तर या चौरासी?
    PLAYED  (full)
T24  CLEAN   हाँ, साठ महीने।
    LLM_IN  haan saath maheene
    ⟶ get_emi_quote({"loan_amount": 1079000, "tenure_months": 60})  receipt=R6-c5e5a421
      ← {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
T25  SAY     जी, साठ महीने का indicative EMI बाईस हज़ार चार सौ इक्यावन रुपये बनता है। Rate नौ दशमलव एक प्रतिशत सालाना है और processing fee तीन हज़ार नौ सौ निन्यानवे रुपये है। ये credit approval के बाद ही final होगा। चाहें तो मैं written quotation आपके WhatsApp पर भेज दूँ?
    PLAYED  (full)
T26  CLEAN   हाँ, भेज दीजिए।
    LLM_IN  haan bhej dijiye
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 287000, "loan_amount": 1079000, "tenure_months": 60})  receipt=R7-729e66e7
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T27  SAY     जी, quotation आपके WhatsApp पर भेज दिया है। कुछ और जानना हो तो बताइए।
    PLAYED  (full)
T28  CLEAN   हाँ, मेरा travel agency का business है, तो कोई corporate discount भी मिलेगा क्या?
    LLM_IN  haan mera travel agency ka business hai to koi corporate discount bhi milega kya
T29  SAY     जी, price की जानकारी में corporate discount कोई listed नहीं है, सिर्फ़ पच्चीस हज़ार का exchange bonus है। इसलिए मैं अपनी तरफ़ से कोई discount नहीं बता सकता।
    PLAYED  (full)
T30  CLEAN   अच्छा, ठीक है।
    LLM_IN  achha theek hai
T31  SAY     जी, धन्यवाद हरीश जी। कोई भी सवाल हो तो Awadh Motors में call कर लीजिए।
    PLAYED  (full)
T32  CLEAN   ठीक है भैया, quotation देख कर बात करते हैं, नमस्ते।
    LLM_IN  theek hai bhaiya quotation dekh kar baat karte hain namaste
```

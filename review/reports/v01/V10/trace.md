```text
T1  CLEAN   हाँ नमस्कार, साधना बोल रही हूँ। मुझे Creta लेनी थी और अपनी पुरानी Swift exchange करनी है, उसी का EMI हिसाब जानना था।
    LLM_IN  haan namaskar sadhna bol rahi hoon mujhe Creta leni thi aur apni purani Swift exchange karni hai usi ka EMI hisaab jaanna tha
T2  SAY     नमस्कार Sadhna जी। Creta के लिए बताइए, कौन सा variant देख रहे हैं आप?
    PLAYED  (full)
T3  CLEAN   हाँ भैया, मैं SX और SX O में थोड़ा confuse हूँ।
    LLM_IN  haan bhaiya main SX aur SX O mein thoda confuse hoon
T4  SAY     जी, मैं दोनों variant की on-road price देख लेती हूँ।
    PLAYED  (full)
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX", "city": "Patna"})  receipt=R1-09fe6fe0
      ← {"model": "Creta", "variant": "SX", "city": "Patna", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Patna"})  receipt=R2-203efa19
      ← {"model": "Creta", "variant": "SX(O)", "city": "Patna", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
T5  SAY     जी, Patna में Creta SX की on-road price सोलह लाख इक्यानवे हज़ार रुपये है। SX O की अट्ठारह लाख बयानवे हज़ार रुपये है। दोनों पर पच्चीस हज़ार का exchange bonus है। आप कौन सा variant सोच रही हैं?
    PLAYED  (full)
T6  CLEAN   मुझे वही पहले वाला, मतलब SX ही ठीक लग रहा है।
    LLM_IN  mujhe wahi pehle wala matlab SX hi theek lag raha hai
T7  SAY     जी, SX ठीक रहेगी। अब आपकी Swift का exchange देखना है, वो कौन से साल की है और कितने किलोमीटर चली है?
    PLAYED  (full)
T8  CLEAN   दो हज़ार बीस की है, एक लाख चालीस हज़ार चली है।
    LLM_IN  do zero do zero ki hai ek lakh chalis thousand chali hai
    ⟶ get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2020, "km": 140000})  receipt=R3-2f5fa561
      ← {"indicative_value": 268000, "exchange_bonus": 25000, "subject_to_inspection": true}
T9  SAY     जी, Swift का indicative exchange value दो लाख अड़सठ हज़ार रुपये आ रहा है। ये physical inspection के बाद ही final होगा। अब बताइए, down payment कितना देना चाहेंगी?
    PLAYED  (full)
T10  CLEAN   चार लाख
    LLM_IN  char lakh
T11  SAY     जी। On-road में से चार लाख down payment, exchange और पच्चीस हज़ार का bonus घटाकर loan नौ लाख अट्ठानवे हज़ार रुपये बनता है। कितने महीने का tenure चाहिए आपको?
    PLAYED  (full)
T12  CLEAN   वही लगभग पांच साल के लिए देख लीजिए।
    LLM_IN  wahi lagbhag paanch saal ke liye dekh lijiye
    ⟶ get_emi_quote({"loan_amount": 998000, "tenure_months": 60})  receipt=R4-eb777b36
      ← {"loan_amount": 998000, "tenure_months": 60, "rate_pa": 9.1, "emi": 20765, "processing_fee": 3999, "indicative": true}
T13  SAY     साठ महीने के लिए indicative EMI बीस हज़ार सात सौ पैंसठ रुपये आ रही है। Rate नौ दशमलव एक परसेंट सालाना है और processing fee तीन हज़ार नौ सौ निन्यानवे रुपये लगेगी। ये credit approval पर depend करता है, final lender ही बताएगा। मैं आपको WhatsApp पर written quotation भेज दूँ?
    PLAYED  (full)
T14  CLEAN   हाँ WhatsApp पर भेज दीजिए, और एक बात पूछनी थी।
    LLM_IN  haan WhatsApp par bhej dijiye aur ek baat poochhni thi
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 268000, "loan_amount": 998000, "tenure_months": 60})  receipt=R5-5acd1707
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T15  SAY     जी, quotation आपके WhatsApp पर भेज दिया है। बताइए, क्या पूछना था?
    PLAYED  (full)
T16  CLEAN   दरअसल हमारा cab fleet है, तो corporate discount के बारे में जानना था।
    LLM_IN  dar-asal hamara cab fleet hai to corporate discount ke bare mein jaanna tha
T17  SAY     जी, corporate discount नहीं, सिर्फ़ exchange bonus है। Fleet का अलग से मैं नहीं बता सकती। चाहें तो sales team से जोड़ दूँ?
    PLAYED  (full)
T18  CLEAN   अभी नहीं, आप बुधवार शाम को दूसरी Swift के लिए callback करवा दीजिएगा।
    LLM_IN  abhi nahi aap budhwar shaam ko doosri Swift ke liye callback karwa dijiyega
T19  SAY     जी, बुधवार शाम को कर देंगे। कौन सा time ठीक रहेगा, जैसे पाँच बजे या छह बजे?
    PLAYED  (full)
T20  CLEAN   वही छह बजे के करीब करवा दीजिएगा, धन्यवाद।
    LLM_IN  wahi char baje ke kareeb karwa dijiyega dhanyawad
T21  SAY     जी। तो बुधवार, अट्ठारह November को शाम ठीक चार बजे call करवा दूँ?
    PLAYED  (full)
T22  CLEAN   छह
    LLM_IN  chhe
T23  SAY     जी, छह बजे कह रही हैं, चार बजे नहीं? बस एक बार बुधवार शाम छह बजे पक्का कर लूँ।
    PLAYED  (full)
T24  CLEAN   हाँ
    LLM_IN  haan
    ⟶ schedule_callback({"customer_id": "CUST-1003", "when": "2026-11-18T18:00:00+05:30", "note": "Second Swift exchange discussion; customer has cab fleet (asked about corporate discount, none listed)"})  receipt=R6-d2fa88df
      ← {"callback_id": "CB-0001", "when": "2026-11-18T18:00:00+05:30", "status": "scheduled"}
T25  SAY     जी, callback बुधवार शाम छह बजे के लिए schedule हो गया है। धन्यवाद Sadhna जी, नमस्कार।
    PLAYED  (full)
T26  CLEAN   ठीक है भैया, बहुत-बहुत धन्यवाद, नमस्कार।
    LLM_IN  theek hai bhaiya bahut bahut dhanyawad namaskar
```

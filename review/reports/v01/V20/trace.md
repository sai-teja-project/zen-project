```text
T1  CLEAN   हाँ, बोलिए।
    LLM_IN  haan boliye
T2  SAY     जी नमस्ते, मैं Pooja बोल रही हूँ, Chhota Nagpur Cars, Ranchi से। बताइए, कौन सी गाड़ी के बारे में जानना चाहते हैं आप?
    PLAYED  (full)
T3  CLEAN   Creta।
    LLM_IN  creta
T4  SAY     जी, Creta। कौन सा variant देख रहे हैं आप?
    PLAYED  (full)
T5  CLEAN   SX।
    LLM_IN  SX
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX", "city": "Ranchi"})  receipt=R1-fd58254b
      ← {"model": "Creta", "variant": "SX", "city": "Ranchi", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
T6  SAY     Creta SX का on-road price Ranchi में सोलह लाख इक्यानवे हज़ार रुपये है। ये price तीस November तक valid है। क्या आपके पास कोई पुरानी गाड़ी है exchange के लिए?
    PLAYED  (full)
T7  CLEAN   हाँ, पुरानी Swift है।
    LLM_IN  haan purani swift hai
T8  SAY     जी, Swift के लिए value देख लेती हूँ। कौन सा साल है गाड़ी का, और अब तक कितने kilometre चली है?
    PLAYED  (full)
T9  CLEAN   चार-पाँच साल पुरानी है, ज़्यादा नहीं चली।
    LLM_IN  char-panch saal purani
    LLM_IN  hai zyada nahi chali
T10  SAY     ठीक है जी। valuation के लिए exact साल और km चाहिए। Swift किस साल की है, और meter में लगभग कितने kilometre दिख रहे हैं?
    PLAYED  (full)
T11  CLEAN   इतना याद नहीं, बस रफ़ बता दीजिए।
    LLM_IN  itna yaad nahi bas rough bata dijiye
T12  SAY     जी, valuation के लिए मुझे साल और km डालने पड़ते हैं, बिना उसके value नहीं निकलेगी। Registration certificate या service book में साल मिल जाएगा, और meter देखकर km बता दीजिए। Approximate चलेगा, जैसे दो हज़ार इक्कीस और चालीस हज़ार km?
    PLAYED  (full)
T13  CLEAN   वही दो हज़ार इक्कीस, चालीस हज़ार मानिए।
    LLM_IN  wahi do zero do ek chalis hazaar maaniye
    ⟶ get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2021, "km": 40000})  receipt=R2-801460e6
      ← {"indicative_value": 393000, "exchange_bonus": 25000, "subject_to_inspection": true}
T14  SAY     जी, दो हज़ार इक्कीस और चालीस हज़ार km मानकर Swift की indicative value तीन लाख तिरानवे हज़ार रुपये आ रही है। ये inspection के बाद ही final होगी। साथ में पच्चीस हज़ार रुपये का exchange bonus भी मिलेगा।

इसके बाद loan का EMI देखना चाहेंगे आप?
    PLAYED  (full)
T15  CLEAN   हाँ, EMI बताइए, लेकिन मुझे बच्चे के लिए child seat भी चाहिए।
    LLM_IN  haan EMI bataiye lekin mujhe bachhe ke liye child seat bhi chahiye
T16  SAY     Child seat की अभी जानकारी नहीं, price या availability showroom sales team से पूछना पड़ेगा, मैं नहीं बता सकती। EMI down payment कितना देंगे?
    PLAYED  (full)
T17  CLEAN   वही exchange काटिए, EMI बीस हज़ार से ऊपर नहीं जानी चाहिए।
    LLM_IN  wahi exchange kaatiye EMI bees hazaar se upar nahi jaani chahiye
T18  SAY     ठीक है जी, exchange और bonus काटकर, बिना और down payment के, loan बारह लाख तिहत्तर हज़ार रुपये बनता है। कितने महीने का tenure देखूँ? छत्तीस से चौरासी महीने तक के options हैं।
    PLAYED  (full)
T19  CLEAN   चौरासी महीने वाला ही देख लीजिए।
    LLM_IN  chaurasi maheene wala hi dekh lijiye
    ⟶ get_emi_quote({"loan_amount": 1273000, "tenure_months": 84})  receipt=R3-facbd370
      ← {"loan_amount": 1273000, "tenure_months": 84, "rate_pa": 9.1, "emi": 20546, "processing_fee": 3999, "indicative": true}
T20  SAY     चौरासी महीने की EMI बीस हज़ार पाँच सौ छियालीस रुपये आपकी बीस हज़ार limit से थोड़ा ऊपर है। Credit approval पर depend indicative है; Down payment बढ़ाकर दोबारा देखूँ?
    PLAYED  (full)
T21  CLEAN   नहीं, सोचना पड़ेगा।
    LLM_IN  nahi sochna padega
T22  SAY     जी, ठीक है, सोच लीजिए। चाहें तो मैं अभी तक का quotation आपके WhatsApp पर भेज दूँ, ताकि आराम से देख सकें?
    PLAYED  (full)
T23  CLEAN   हाँ, WhatsApp पर भेज दीजिए, मैं देखकर बताती हूँ। अभी काम पर निकलना है।
    LLM_IN  haan WhatsApp par bhej dijiye main dekhkar batati hoon abhi kaam par nikalna hai
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 393000, "loan_amount": 1273000, "tenure_months": 84})  receipt=R4-b91bdd34
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T24  SAY     जी, quotation आपके WhatsApp पर भेज दिया है। आराम से देखकर बता दीजिए, नमस्ते।
    PLAYED  (full)
T25  CLEAN   ठीक है, नमस्ते।
    LLM_IN  theek hai namaste
```

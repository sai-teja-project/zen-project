```text
T1  CLEAN   हाँ, मुझे Creta की booking का पूछना है, कितना time लगेगा?
    LLM_IN  haan mujhe Creta ki booking ka poochna hai kitna time lagega
T2  SAY     जी, मैं आपकी Creta की booking देख लेता हूँ। आप अपना booking ID बता दीजिए?
    PLAYED  (full)
T3  CLEAN   हाँ, BK दो तीन शून्य एक है।
    LLM_IN  haan BK 23 01 hai
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-d88b7843
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
T4  SAY     जी, आपकी Creta SX(O) की booking अभी waiting में है। अभी लगभग चौदह हफ़्ते का wait और बाकी है।
    PLAYED  (full)
T5  CLEAN   अरे चुप रहो… अच्छा भाई की Scorpio यहाँ service हो जाएगी?
    LLM_IN  arey chup raho achha bhai ki Scorpio yahan service ho jayegi
T6  SAY     जी, लगता है आप किसी और से बात कर रहे थे। Creta की booking के बारे में कुछ और पूछना है आपको?
    PLAYED  (full)
T7  CLEAN   हाँ, इतना लंबा wait तो नहीं हो पाएगा। अगर cancel करवाऊँ तो advance का कितना पैसा वापस मिलेगा और कब तक?
    LLM_IN  haan itna lamba wait to nahi ho payega agar cancel
    LLM_IN  karwaun to advance ka kitna paisa wapas milega aur kab tak
T8  SAY     जी, आपने पच्चीस हज़ार रुपये advance दिया है। Cancel करने पर ढाई हज़ार रुपये कटेंगे, और बाईस हज़ार पाँच सौ रुपये वापस मिलेंगे। Refund कब तक आएगा, ये मेरे पास की जानकारी में नहीं है, इसलिए पक्का दिन नहीं बता सकता। क्या आप इस deduction के साथ booking cancel करवाना चाहेंगे?
    PLAYED  जी, आपने पच्चीस हज़ार रुपये advance दिया है।  [agent_reply_interrupted at_word=8 unspoken="Cancel करने पर ढाई हज़ार रुपये कटेंगे, और बाईस हज़ार पाँच सौ रुपये वापस मिलेंगे। Refund कब तक आएगा, ये मेरे पास की जानकारी में नहीं है, इसलिए पक्का दिन नहीं बता सकता। क्या आप इस deduction के साथ booking cancel करवाना चाहेंगे?"]
T9  CLEAN   हाँ तो पूरा पच्चीस हज़ार वापस आएगा या कुछ कटेगा? सीधा बताओ।
    LLM_IN  haan to poora pachis hazaar wapas aayega ya kuch katega seedha batao
T10  SAY     जी, पूरा नहीं आएगा। ढाई हज़ार रुपये कटेंगे, और बाईस हज़ार पाँच सौ रुपये वापस मिलेंगे। Refund कब तक आएगा, ये मुझे नहीं पता। क्या इस deduction के साथ cancel कर दूँ?
    PLAYED  (full)
T11  CLEAN   ढाई हज़ार क्यों कटेगा भाई?
    LLM_IN  dhai hazaar kyon katega bhai
T12  SAY     जी, ये cancellation deduction है, जो booking cancel करने पर कटता है। इसका detail reason मेरे पास नहीं है, बस इतना पता है कि ढाई हज़ार रुपये कटेंगे। आप चाहें तो मैं आपको manager से बात करवा दूँ, या इसी के साथ cancel कर दूँ?
    PLAYED  (full)
T13  CLEAN   नहीं, manager से नहीं। बस ये बताओ refund कितने दिन में आएगा?
    LLM_IN  nahi manager se nahi bas ye batao refund kitne din me aayega
T14  SAY     जी, refund कितने दिन में आएगा, ये मेरे पास की जानकारी में नहीं है, इसलिए मैं कोई दिन नहीं बताऊँगा। Cancel होने पर बाईस हज़ार पाँच सौ रुपये वापस मिलेंगे। बताइए, cancel कर दूँ?
    PLAYED  (full)
T15  CLEAN   जब दिन ही नहीं पता तो अभी रहने दो, मैं बाद में करती हूँ।
    LLM_IN  jab hi nahi pata to abhi rehne do main baad mein karti hoon
T16  SAY     जी, ठीक है। आपकी booking अभी वैसी ही रहेगी, कोई cancel नहीं किया है। जब भी फ़ैसला करें, दोबारा call कर लीजिए। धन्यवाद!
    PLAYED  (full)
T17  CLEAN   ठीक है।
    LLM_IN  theek hai
```

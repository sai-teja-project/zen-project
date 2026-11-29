```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Yusuf Rastogi जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, यूसुफ ही बोल रहा हूँ। अरे वो Baleno का पूछना था, पहले फोन आया था ब्रेक को लेके, तो उसमें क्या चढ़ा दिया आपने?
    LLM_IN  haan yusuf hi bol raha hoon arey wo Baleno ka poochna tha pehle phone aaya tha brake ko leke to usme kya chadha diya aapne
    ⟶ get_job_card({"job_card_id": "JC-7781"})  receipt=R2-6652e7fd
      ← {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
T3  SAY     जी Yusuf जी, अभी कुछ भी add नहीं हुआ है, दो items आपकी approval के लिए pending हैं। front brake pads के दो हज़ार आठ सौ रुपये, और front brake discs के तीन हज़ार छह सौ रुपये। अभी तक का approved estimate अठारह हज़ार पाँच सौ रुपये है। इनमें से आप क्या करवाना चाहेंगे?
    PLAYED  (full)
T4  CLEAN   brake pads बहुत ज़रूरी हैं क्या?
    LLM_IN  brake pads bahut zaroori hain kya
T5  SAY     जी, मेरे पास यहाँ pads कितने घिसे हैं, इसकी inspection की detail नहीं है, सिर्फ़ इतना दिख रहा है कि workshop ने इन्हें estimate में डाला है। आप चाहें तो मैं आपको service advisor से जोड़ दूँ, जो गाड़ी देखकर बता सकते हैं। या आप अभी तय कर लें कि pads करवाने हैं या नहीं?
    PLAYED  (full)
T6  CLEAN   pads कर दीजिए।
    LLM_IN  pads kar dijiye
    ⟶ get_delivery_estimate({"job_card_id": "JC-7781", "item_ids": ["I-2"]})  receipt=R3-8d8ffcec
      ← {"job_card_id": "JC-7781", "item_ids": ["I-2"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-16T19:00:00+05:30", "estimate_only": true}
T7  SAY     ठीक है। तो सिर्फ़ front brake pads, दो हज़ार आठ सौ रुपये, और revised total इक्कीस हज़ार तीन सौ रुपये होगा। इससे गाड़ी की delivery शाम छह बजे की जगह सात बजे हो जाएगी। क्या मैं यह approve कर दूँ?
    PLAYED  (full)
T8  CLEAN   हाँ, कर दीजिए, ठीक है।
    LLM_IN  haan kar dijiye theek hai
    ⟶ approve_estimate_items({"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-I-2-approval"})  receipt=R4-deaf708f
      ← {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300, "promised_delivery": "2026-11-16T19:00:00+05:30"}
T9  SAY     जी, front brake pads approve हो गए हैं। अब total इक्कीस हज़ार तीन सौ रुपये है और delivery आज शाम सात बजे तक की है। front brake discs आपने नहीं बोले, तो वो नहीं होंगे और गाड़ी उनके बिना मिलेगी। क्या मैं revised estimate आपको WhatsApp पर भेज दूँ?
    PLAYED  (full)
T10  CLEAN   अरे discs के बिना मतलब? पुराने वाले लगे रहेंगे ना गाड़ी में, बिना ब्रेक के थोड़ी ना दे देंगे?
    LLM_IN  arey ke bina matlab puraane waale lage rahenge na gaadi mein bina brake ke thodi na de denge
T11  SAY     जी बिल्कुल, brake तो रहेंगे ही। नए front brake pads लगेंगे और discs पुराने वाले ही रहेंगे। discs की condition के बारे में मेरे पास कोई detail नहीं है। आप चाहें तो बाद में भी उनके बारे में पूछ सकते हैं। क्या revised estimate WhatsApp पर भेज दूँ?
    PLAYED  जी बिल्कुल, brake तो रहेंगे ही।  [agent_reply_interrupted at_word=6 unspoken="नए front brake pads लगेंगे और discs पुराने वाले ही रहेंगे। discs की condition के बारे में मेरे पास कोई detail नहीं है। आप चाहें तो बाद में भी उनके बारे में पूछ सकते हैं। क्या revised estimate WhatsApp पर भेज दूँ?"]
T12  CLEAN   हाँ तो ठीक है, WhatsApp पर भेज दीजिए।
    LLM_IN  haan to theek hai WhatsApp par bhej dijiye
    ⟶ send_document({"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"})  receipt=R5-57166c8b
      ← {"error": {"code": "TIMEOUT", "message": "upstream did not respond"}}
T13  SAY     जी, WhatsApp भेजने में थोड़ी दिक्कत आ गई, और मैं confirm नहीं कर पा रहा कि estimate पहुँचा या नहीं। आपके phone पर आए तो ठीक, वरना बता दीजिए, मैं फिर से भेज दूँगा। इसके अलावा कुछ और पूछना है?
    PLAYED  (full)
T14  CLEAN   नहीं, बस और कुछ नहीं। बस सात बजे तक गाड़ी तैयार रखिएगा।
    LLM_IN  nahi bas aur kuch nahi bas 7 baje tak gaadi taiyar rakhiyega
T15  SAY     जी Yusuf जी, system में delivery सात बजे तक की है। धन्यवाद, आपका दिन अच्छा रहे।
    PLAYED  (full)
T16  CLEAN   हाँ ठीक है, हम सात बजे पहुँचते हैं। नमस्कार। अरे बेटा, नीचे उतरो उधर से!
    LLM_IN  haan theek hai hum 1 baje pahunchte hain namaskar are beta neeche utro udhar se
```

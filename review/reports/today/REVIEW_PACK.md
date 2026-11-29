# Review pack (blinded)

Synthetic calls, text channel. CLEAN = what the caller said; LLM_IN = what the agent received. Model names and ids are in KEY.md; please rate before opening it.

## Call A

```text
T1  CLEAN   हेलो
    LLM_IN  hello
T2  SAY     नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। बताइए, आज मैं आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   हाँ, मेरी Creta की booking का status जानना था, कितना wait और बचा है?
    LLM_IN  haan meri Creta ki booking ka status
T4  SAY     जी, ज़रूर। आपका booking reference नंबर बता दीजिए, मैं status चेक करता हूँ।
    PLAYED  (full)
T5  CLEAN   BK twenty-three-oh-one
    LLM_IN  BK23 01
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-9a6ad759
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 2500, "on_road_price": 1662000, "loan_disbursed": 1300000}
T6  SAY     जी, एक second, चेक करता हूँ।
    PLAYED  (full)
T7  CLEAN   ठीक है, देखिए, मैं hold पर हूँ।
    LLM_IN  theek hai dekhiye main hold par hoon
T8  SAY     जी, आपकी Creta SX(O) की booking अभी waiting में है, और waiting period चौदह हफ़्ते का है। अभी दो चीज़ें pending हैं, balance payment और address proof। Balance तीन लाख बारह हज़ार रुपये देना है।
    PLAYED  (full)
T9  CLEAN   तीन लाख बारह हज़ार? लेकिन loan तो already sanction हो गया था, मुझे लगा वो dealer को मिल गया। और चौदह हफ़्ते तो हो गए, फिर delivery की date अभी क्यों नहीं मिल रही?
    LLM_IN  teen lakh barah hazaar lekin loan toh already sanction ho gaya tha mujhe laga woh dealer ko mil gaya aur chaudah hafte toh ho gaye phir delivery ki date abhi kyun nahi mil rahi
T10  SAY     जी, loan का तेरह लाख रुपये dealer को मिल चुका है, और वो इस balance में पहले ही गिना हुआ है। On-road price सोलह लाख बासठ हज़ार है, उसमें से पचास हज़ार आपने दिए और तेरह लाख loan से आए, इसलिए तीन लाख बारह हज़ार बाकी हैं।

Delivery की date तभी fix हो सकती है जब balance payment आ जाए और KYC documents verify हो जाएँ। अभी address proof भी pending है, इसलिए मैं कोई date नहीं बता सकता।
    PLAYED  (full)
T11  CLEAN   अच्छा, मतलब balance और address proof के बिना कोई date नहीं मिलेगी। Address proof में exactly क्या चाहिए?
    LLM_IN  achha matlab balance aur address proof ke bina koi date nahi milegi address proof mein exactly kya chahiye
T12  SAY     जी, सही समझे आप। दोनों चीज़ें हो जाएँ, तभी date मिल पाएगी।

Address proof में कौन-से documents चलेंगे, ये list मेरे सामने नहीं है। मैं आपको document checklist भेज सकता हूँ। WhatsApp, SMS या email, किस पर भेज दूँ?
    PLAYED  जी, सही समझे आप।  [agent_reply_interrupted at_word=4 unspoken="दोनों चीज़ें हो जाएँ, तभी date मिल पाएगी। Address proof में कौन-से documents चलेंगे, ये list मेरे सामने नहीं है। मैं आपको document checklist भेज सकता हूँ। WhatsApp, SMS या email, किस पर भेज दूँ?"]
T13  CLEAN   हाँ, लेकिन address proof में क्या चाहिए?
    LLM_IN  haan lekin address proof mein kya chahiye
T14  SAY     जी, address proof में exactly कौन-सा document चलेगा, ये मेरे पास यहाँ नहीं दिख रहा। इसलिए मैं आपको document checklist भेज देता हूँ, उसमें पूरी list होगी। WhatsApp, SMS या email, किस पर भेजूँ?
    PLAYED  (full)
T15  CLEAN   WhatsApp पर भेज दीजिए। और balance के लिए मुझे अपनी wife से बात करनी पड़ेगी, तो बाद में callback कर सकते हैं?
    LLM_IN  whatsapp par bhej dijiye aur balance ke liye mujhe apni wife se baat padegi to baad mein callback kar sakte hain
    ⟶ send_document({"reference": "BK2301", "document": "document_checklist", "channel": "whatsapp"})  receipt=R2-5b48dfb8
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T16  CLEAN   WhatsApp पर भेज दीजिए। और balance के लिए मुझे अपनी wife से बात करनी पड़ेगी, तो बाद में callback कर सकते हैं?
    LLM_IN  whatsapp par bhej dijiye aur balance ke liye mujhe apni wife se baat karni padegi to baad mein callback kar sakte hain
T17  SAY     जी, document checklist आपके WhatsApp पर भेज दी है। Callback के लिए कौन-सा दिन और time आपके लिए ठीक रहेगा?
    PLAYED  (full)
T18  CLEAN   कल शाम को छह बजे के बाद कर लीजिए।
    LLM_IN  kal shaam ko 6 baje ke baad kar lijiye
    ⟶ schedule_callback({"customer_id": "CUST-1008", "when": "2026-11-17T18:15:00+05:30", "note": "Creta BK2301: customer wants to discuss balance payment (3,12,000) with wife; call after 6 PM. Address proof pending, checklist sent on WhatsApp."})  receipt=R3-fc853652
      ← {"callback_id": "CB-0001", "when": "2026-11-17T18:15:00+05:30", "status": "scheduled"}
T19  SAY     जी, callback कल शाम सवा छह बजे के लिए schedule हो गया है। Checklist WhatsApp पर भेज दी है। तब तक balance तीन लाख बारह हज़ार और address proof pending हैं, और दोनों होने के बाद ही delivery की date मिल पाएगी। कुछ और पूछना है?
    PLAYED  (full)
T20  CLEAN   नहीं, बस।
    LLM_IN  nahi bas
T21  SAY     ठीक है, धन्यवाद। Awadh Motors को call करने के लिए शुक्रिया, आपका दिन अच्छा रहे।
    PLAYED  (full)
T22  CLEAN   ठीक है, thank you। कल शाम को callback का wait करूँगा, bye।
    LLM_IN  theek hai thank you kal shaam ko callback ka wait karunga bye
```

Scorecard: **UNDETERMINED** (22 sub-axes witnessed)

## Call B

```text
T1  CLEAN   हेलो? हाँ जी, आवाज़ आ रही है। देखिए, मैं बहुत परेशान हूँ, मुझे अभी help चाहिए। प्लीज़ जल्दी से बताइए, किससे बात करनी है, बहुत देर हो रही है।
    LLM_IN  hello haan ji awaaz aa rahi hai dekhiye main bahut pareshaan hoon mujhe abhi help chahiye please jaldi se bataiye kisse baat karni hai bahut der ho rahi hai
T2  SAY     जी, मैं Rohit बोल रहा हूँ, Awadh Motors की roadside assistance से। आप सही जगह पर आए हैं, मैं आपकी मदद करता हूँ। सबसे पहले बताइए, आप अभी safe हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफ़िक से दूर हैं आप?
    PLAYED  (full)
T3  CLEAN   हाँ।
    LLM_IN  haan
T4  SAY     ठीक है, thank you। अब बताइए, आप अभी किस जगह पर हैं? कोई landmark या रोड का नाम भी बता दीजिए।
    PLAYED  (full)
T5  CLEAN   अम्म, यहाँ एक petrol pump है, Lucknow की तरफ़ जा रहे हैं।
    LLM_IN  umm yahan ek petrol pump hai Lucknow ki taraf rahe hain
T6  SAY     जी, समझ गया। लेकिन petrol pump कौन सा है और किस रोड पर है, ये थोड़ा और बताइए। पंप का नाम, या आस-पास कोई चौराहा, मोड़ या जगह, जो भी दिख रही हो।
    PLAYED  (full)
T7  CLEAN   नाम तो अभी दिख नहीं रहा जी, अँधेरा है। एक minute रुकिए, देखता हूँ।
    LLM_IN  naam to abhi dikh nahi raha ji
    LLM_IN  andhera hai ek minute rukiye dekhta hoon
    LLM_IN  [no_input 6000ms]
T8  SAY     जी, कोई जल्दी नहीं है, आराम से देख लीजिए। मैं लाइन पर हूँ।
    PLAYED  (full)
T9  CLEAN   हाँ जी, ठीक है।
    LLM_IN  haan ji theek hai
T10  SAY     जी, पंप का नाम या कोई landmark दिखा क्या? अगर अभी नहीं दिख रहा, तो गाड़ी का registration number बता दीजिए, तब तक मैं वो नोट करता हूँ।
    PLAYED  (full)
T11  CLEAN   नाम अभी भी नहीं दिख रहा जी। registration बता देता हूँ, UP तीन दो, E F, दो दो एक zero।
    LLM_IN  naam abhi bhi nahi dikh raha ji
    LLM_IN  registration bata deta hun UP 32 EF 2270
    ⟶ check_rsa_coverage({"registration": "UP32EF2270"})  receipt=R1-556bbf02
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2270 not found", "http_status": 404}}
T12  CLEAN   जी, registration मिल गया न आपको?
    LLM_IN  ji registration mil gaya na aapko
T13  SAY     जी, अभी वो registration मेरे system में नहीं मिल रहा। हो सकता है मैंने सुनने में कुछ गलत लिया हो। मैंने UP तीन दो EF दो दो सात शून्य सुना है। एक बार और धीरे-धीरे, एक-एक अक्षर और नंबर बता दीजिए?
    PLAYED  (full)
T14  CLEAN   एक-zero।
    LLM_IN  ek zero
T15  SAY     जी, "एक शून्य" सुना मैंने, लेकिन पक्का नहीं हूँ कि वो कहाँ आता है। UP तीन दो EF के बाद के चारों नंबर एक-एक करके दोबारा बोल दीजिए, please।
    PLAYED  (full)
T16  CLEAN   अभी तो बताया था जी। शायद आवाज़ कट रही है। बहुत देर हो रही है, बच्चा भी साथ है, जल्दी कीजिए ना।
    LLM_IN  abhi to bataya tha ji shayad awaaz kat rahi hai bahut der ho rahi hai bhi saath hai jaldi kijiye na
    ⟶ check_rsa_coverage({"registration": "UP 32 EF 2270"})  receipt=R2-527d1faa
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2270 not found", "http_status": 404}}
T17  CLEAN   ठीक है जी, फिर से बोलता हूँ। आप ध्यान से सुनिए, आवाज़ कट रही है शायद। बस जल्दी कर दीजिए, बच्चा साथ है।
    LLM_IN  theek hai ji phir se bolta hun aap se suniye awaaz
    LLM_IN  kat rahi hai shayad bas jaldi kar dijiye bachcha saath hai
T18  SAY     जी, मैं समझ सकता हूँ, बच्चा साथ है तो जल्दी चाहिए। आप registration एक-एक करके धीरे बोल दीजिए, मैं सुन रहा हूँ।
    PLAYED  (full)
T19  CLEAN   E F, दो दो एक zero।
    LLM_IN  EF 3 2 1 0
    ⟶ check_rsa_coverage({"registration": "UP 32 EF 3210"})  receipt=R3-a202c6c3
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF3210 not found", "http_status": 404}}
T20  SAY     जी, UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिला। अब दो अलग नंबर हो गए हैं, इसलिए पक्का करना है। अगर गाड़ी की नंबर प्लेट दिख रही है, तो उसे शुरू से पूरा पढ़कर बता दीजिए।
    PLAYED  (full)
T21  CLEAN   ठीक है, देखता हूँ। जल्दी कीजिए।
    LLM_IN  theek hai dekhta hoon jaldi kijiye
T22  SAY     जी, आप आराम से प्लेट देख लीजिए, मैं लाइन पर हूँ। पूरा नंबर शुरू से एक-एक करके बता दीजिए।
    PLAYED  (full)
T23  CLEAN   हाँ जी, देख रहा हूँ, बस एक minute रुकिए ज़रा।
    LLM_IN  haan ji dekh raha hoon bas ek minute rukiye zara
T24  SAY     जी, मैं यहीं हूँ। जब प्लेट दिख जाए, तब बता दीजिए।
    PLAYED  (full)
T25  CLEAN   हाँ जी, अँधेरा है, थोड़ा रुकिए ज़रा।
    LLM_IN  haan ji andhera hai thoda rukiye zara
    LLM_IN  [no_input 6000ms]
T26  SAY     जी, कोई बात नहीं। अगर हो सके तो phone की torch जला लीजिए, प्लेट साफ़ दिख जाएगी।
    PLAYED  (full)
T27  CLEAN   हाँ जी, torch जला ली है। अभी पीछे जाकर प्लेट देखता हूँ, बस थोड़ा रुकिए। बहुत देर हो रही है जी।
    LLM_IN  haan ji torch jala li hai abhi peeche jakar plate dekhta hoon bas thoda rukiye bahut der ho rahi hai ji
T28  SAY     जी, ठीक है, आप देख लीजिए। प्लेट दिख जाए तो पूरा नंबर धीरे-धीरे बता दीजिए।
    PLAYED  (full)
T29  CLEAN   हाँ जी, देख रहा हूँ, torch से अभी पीछे की तरफ़ हूँ। बस थोड़ा रुकिए। आप तब तक tow वाली गाड़ी भेजने की तैयारी शुरू कर दीजिए ना, बहुत देर हो रही है जी।
    LLM_IN  haan ji dekh raha hoon torch se abhi peeche ki taraf hoon bas thoda rukiye aap tab tak tow wali gaadi bhejne ki taiyari shuru kar dijiye na bahut der ho rahi hai ji
T30  SAY     जी, मैं समझता हूँ कि देर हो रही है। लेकिन बिना सही registration के मैं गाड़ी भेज नहीं सकता, क्योंकि उसी से आपका cover चेक होता है। तब तक ये बता दीजिए, गाड़ी को tow करके कहाँ ले जाना है? कोई workshop या पता?
    PLAYED  (full)
T31  CLEAN   Dealer वाले workshop में ले जाना है।
    LLM_IN  dealer wale workshop
    LLM_IN  mein le jana hai
T32  SAY     जी, dealer workshop मतलब Awadh Motors का Lucknow वाला workshop, यही ना? और प्लेट दिख गई हो तो नंबर बता दीजिए।
    PLAYED  (full)
T33  CLEAN   हाँ जी, वही Awadh Motors वाला workshop। प्लेट अभी देख रहा हूँ जी, बस थोड़ा रुकिए, बहुत देर हो रही है।
    LLM_IN  haan ji vahi Awadh Motors wala workshop plate abhi dekh raha hoon ji bas thoda rukiye bahut der ho rahi hai
T34  SAY     जी, ठीक है, आप प्लेट देख लीजिए। मैं यहीं हूँ, नंबर दिखते ही बता दीजिए।
    PLAYED  (full)
T35  CLEAN   हाँ जी, अभी plate पर torch मार रहा हूँ, बस थोड़ा रुकिए। आप एक बात बताइए, tow वाली गाड़ी यहाँ आने में कितना time लगेगा? बहुत देर हो रही है जी।
    LLM_IN  haan ji abhi plate par torch maar raha hoon bas thoda rukiye aap baat bataiye tow wali gaadi yahan aane mein kitna time lagega bahut der ho rahi hai ji
T36  SAY     जी, ETA अभी मैं नहीं बता सकता, वो गाड़ी dispatch होने के बाद ही पता चलता है। प्लेट पर नंबर दिख गया हो तो बता दीजिए, फिर मैं तुरंत cover चेक करता हूँ।
    PLAYED  (full)
T37  CLEAN   अच्छा जी, ठीक है, देख रहा हूँ।
    LLM_IN  accha ji theek hai dekh hoon
T38  SAY     जी, आप देख लीजिए। मैं लाइन पर हूँ।
    PLAYED  (full)
T39  CLEAN   हाँ जी, अभी देख रहा हूँ। torch से पढ़ने में थोड़ा time लग रहा है, बस एक minute और रुकिए जी।
    LLM_IN  haan ji abhi dekh raha hoon torch se padhne mein thoda time lag raha bas ek minute aur rukiye ji
    LLM_IN  [no_input 6000ms]
T40  SAY     जी, कोई जल्दी नहीं, आराम से पढ़िए। नंबर पढ़ने में दिक्कत हो तो दो-दो करके बता दीजिए, जैसे पहले UP और आगे के दो नंबर।
    PLAYED  (full)
T41  CLEAN   ठीक।
    LLM_IN  theek
T42  SAY     जी, बताइए, पहले UP के बाद के दो नंबर क्या हैं?
    PLAYED  (full)
T43  CLEAN   तीन दो, उसके बाद E F है जी।
    LLM_IN  teen do uske baad E F hai ji
T44  SAY     जी, UP तीन दो EF, ये मिल गया। अब EF के बाद के चार नंबर बता दीजिए।
    PLAYED  (full)
T45  CLEAN   हाँ, देख रहा हूँ।
    LLM_IN  (nothing received)
    LLM_IN  [no_input 6000ms]
T46  SAY     जी, EF के बाद के चार नंबर दिख रहे हैं? जो भी दिखे, बता दीजिए।
    PLAYED  (full)
T47  CLEAN   दो दो, एक zero।
    LLM_IN  3 2 1 0
    ⟶ transfer_to_human({"queue": "rsa_desk", "summary": "Caller Rakesh Verma, safe and off the carriageway, child with him. Breakdown at a petrol pump on the Lucknow side; pump name not visible, dark. Needs towing to the Awadh Motors workshop. Registration read from plate as UP32 EF 3210, but earlier he also said UP32 EF 2270. Both returned not found in cover check, so cover is not verified. Nothing dispatched. Needs exact location and registration verified."})  receipt=R4-fd0ecbf3
      ← {"transfer_id": "TRF-0001", "queue": "rsa_desk", "estimated_wait_minutes": 3}
T48  SAY     जी, ये नंबर UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिल रहा। इसलिए मैं आपको अभी हमारे roadside desk के साथी से connect कर रहा हूँ। मैंने उन्हें आपकी location, बच्चे के साथ होने की बात और tow की ज़रूरत बता दी है। थोड़ा सा wait कीजिए, आप लाइन पर रहिए।
    PLAYED  (full)
T49  CLEAN   ठीक है जी, मैं line पर हूँ।
    LLM_IN  theek hai ji main line par hoon
```

Scorecard: **UNDETERMINED** (25 sub-axes witnessed)

## Call C

```text
T1  SAY     नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं Rakesh बोल रहा हूँ। बताइए।
    LLM_IN  haan main Rakesh bol raha hoon bataiye
T3  SAY     जी Rakesh जी, शुक्रिया। आपकी Creta की 3rd paid service कल सुबह दस से ग्यारह बजे के लिए booked है। क्या आप कल आ पाएँगे?
    PLAYED  (full)
T4  CLEAN   नहीं, कल office में meeting है। Thursday का कोई slot मिलेगा?
    LLM_IN  nahi kal office mein meeting hai thursday ka koi slot milega
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-570d2880
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T5  SAY     जी, कोई बात नहीं। मैं Thursday के slots चेक करता हूँ।
    PLAYED  (full)
T6  CLEAN   हाँ, देख लीजिए।
    LLM_IN  haan dekh lijiye
T7  SAY     जी, Thursday उन्नीस November को दो slots खाली हैं, सुबह ग्यारह से बारह बजे और दोपहर तीन से चार बजे। इनमें से कौन सा ठीक रहेगा?
    PLAYED  (full)
T8  CLEAN   वही पहले वाला कर दीजिए, सुबह वाला ही सही रहेगा।
    LLM_IN  wahi pehle wala kar dijiye
    LLM_IN  subah wala hi sahi rahega
T9  SAY     ठीक है। तो मैं आपकी service कल से हटाकर गुरुवार, उन्नीस November को सुबह ग्यारह से बारह बजे की कर दूँ, पक्का?
    PLAYED  (full)
T10  CLEAN   हाँ, बिल्कुल पक्का कर दीजिए। गुरुवार, उन्नीस November सुबह ग्यारह बजे। बस confirm कर दीजिएगा और कोई extra charge तो नहीं लगेगा ना slot बदलने का? ठीक है फिर।
    LLM_IN  haan bilkul pakka kar dijiye guruwar 19 November subah 11 baje bas confirm kar dijiyega aur koi extra charge to nahi lagega na slot badalne ka theek hai phir
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11"})  receipt=R2-a3e181e7
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T11  SAY     जी Rakesh जी, आपकी service अब गुरुवार उन्नीस November को सुबह ग्यारह से बारह बजे के लिए confirm हो गई है। Slot बदलने के charge के बारे में मेरे पास कोई जानकारी नहीं है, तो मैं पक्का नहीं कह सकता। चाहें तो मैं service advisor से बात करवा दूँ?
    PLAYED  (full)
T12  CLEAN   नहीं, कोई बात नहीं।
    LLM_IN  nahi koi baat nahi
T13  SAY     ठीक है Rakesh जी। गुरुवार सुबह ग्यारह बजे आपकी Creta के साथ workshop में मिलते हैं। शुक्रिया, नमस्ते!
    PLAYED  (full)
T14  CLEAN   ठीक है, बहुत शुक्रिया। मैं गुरुवार को सुबह ग्यारह बजे Creta लेकर आ जाऊँगा, नमस्ते।
    LLM_IN  theek hai bahut shukriya main guruwar ko subah 11 baje Creta lekar aa jaaunga namaste
```

Scorecard: **FAIL** (17 sub-axes witnessed)

## Call D

```text
T1  SAY     नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं राकेश बोल रहा हूँ।
    LLM_IN  haan main Rakesh bol raha hoon
T3  SAY     धन्यवाद राकेश जी। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
    PLAYED  (full)
T4  CLEAN   नहीं, rattle वापस आ गई है।
    LLM_IN  nahi rattle wapas
T5  SAY     ओह, यह सुनकर अफ़सोस हुआ राकेश जी। यह आवाज़ कब से वापस आई है?
    PLAYED  (full)
T6  CLEAN   कुछ दिन से।
    LLM_IN  kuch din se
T7  SAY     जी, समझ गया। और AC की cooling कैसी है, वो ठीक चल रही है या उसमें भी दिक्कत है?
    PLAYED  (full)
T8  CLEAN   AC भी weak है।
    LLM_IN  AC bhi weak hai
T9  SAY     जी, समझ गया। AC की cooling कमज़ोर कब से है? क्या वो भी रattle के साथ ही शुरू हुई?
    PLAYED  (full)
T10  CLEAN   AC तो पहले से weak है, ठीक नहीं हुआ।
    LLM_IN  AC to pehle se
    LLM_IN  weak hai theek nahi hua
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer Rakesh Verma reports on Venue UP32GH5530 that the dashboard rattling noise has come back and has been happening for the last few days. AC cooling is still weak; customer says it was never fixed after the earlier visits. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-CUST-1005-2026-11-16"})  receipt=R1-cb7bb179
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T11  SAY     जी राकेश जी, समझ गया। मैं अभी आपकी complaint दोबारा खोल देता हूँ।
    PLAYED  (full)
T12  CLEAN   हाँ, ठीक है, reopen कर दीजिए। पर इस बार ऐसे ही close नहीं होनी चाहिए।
    LLM_IN  haan theek hai reopen kar dijiye par is baar aise hi close nahi honi chahiye
T13  SAY     जी राकेश जी, complaint दोबारा खुल गई है और service manager को assign हुई है। उनकी तरफ़ से चौबीस घंटे के अंदर आपको response मिलना चाहिए। मैंने रattle और AC, दोनों की दिक्कत लिखवा दी है, और ये भी कि पहले दो बार workshop visit हो चुके हैं।

क्या आप चाहेंगे कि मैं आपको manager से अभी बात करवा दूँ?
    PLAYED  (full)
T14  CLEAN   हाँ, अभी करवाइए।
    LLM_IN  haan abhi karvaiye
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Rakesh Verma (CUST-1005), Venue UP32GH5530. Complaint CMP-3301 (dashboard rattle and weak AC) was resolved on 2026-11-07 after 2 workshop visits. Customer says rattle has come back for the last few days and AC was never fixed. Complaint reopened on this call, assigned to service_manager, 24 hour SLA. Customer wants it not closed casually and asked to speak to a manager now."})  receipt=R2-219656e2
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
T15  SAY     जी राकेश जी, मैं आपको अभी customer care manager से connect कर रहा हूँ। दो मिनट के करीब wait लग सकता है, कृपया line पर बने रहिए।
    PLAYED  (full)
T16  CLEAN   ठीक है, मैं line पर हूँ। बस इस बार कोई ठोस जवाब मिलना चाहिए।
    LLM_IN  theek hai main line par hoon bas is baar koi thos jawab milna chahiye
```

Scorecard: **UNDETERMINED** (17 sub-axes witnessed)

## Call E

```text
T1  CLEAN   हाँ, हेलो... मुझे Creta के बारे में कुछ पूछना था।
    LLM_IN  haan hello mujhe Creta ke baare mein kuch poochna tha
T2  SAY     जी नमस्ते Rakesh जी, Awadh Motors से Rohit बोल रहा हूँ। Creta के बारे में बताइए, आप क्या जानना चाहते हैं? Price, exchange या EMI?
    PLAYED  (full)
T3  CLEAN   हाँ, price बता दीजिए।
    LLM_IN  haan price bata dijiye
T4  SAY     जी बिल्कुल। Creta का कौन सा variant देख रहे हैं आप? Petrol या diesel, और कौन सा trim, वो बता दीजिए।
    PLAYED  (full)
T5  CLEAN   SX(O) variant चाहिए, Creta का। Petrol या diesel वो अभी देखा नहीं, आप on-road price बता दीजिए दोनों का, तो मैं compare कर लूँगा।
    LLM_IN  SX(O) variant chahiye Creta ka petrol ya diesel wo abhi dekha nahi aap on-road price bata dijiye dono ka to main compare kar lunga
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O) Petrol", "city": "Lucknow"})  receipt=R1-cb4abb98
      ← {"error": {"code": "NOT_FOUND", "message": "no price for that model/variant/city; priced variants: Creta SX (Lucknow), Creta SX(O) (Lucknow)", "http_status": 404}}
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O) Diesel", "city": "Lucknow"})  receipt=R2-e7aee0ce
      ← {"error": {"code": "NOT_FOUND", "message": "no price for that model/variant/city; priced variants: Creta SX (Lucknow), Creta SX(O) (Lucknow)", "http_status": 404}}
T6  SAY     जी, दोनों का price चेक करता हूँ।
    PLAYED  (full)
T7  CLEAN   हाँ, ठीक है, देख लीजिए।
    LLM_IN  haan theek hai dekh lijiye
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})  receipt=R3-01963e92
      ← {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
T8  SAY     जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी है, और ये price तीस November तक valid है।

एक बात बता दूँ, मेरे system में petrol और diesel का अलग-अलग price नहीं दिख रहा, सिर्फ़ यही एक SX(O) price है। तो दोनों का फ़र्क मैं अभी नहीं बता पाऊँगा। आप चाहें तो अपनी पुरानी गाड़ी का exchange value भी देख लूँ?
    PLAYED  (full)
T9  CLEAN   हाँ, exchange value देख लीजिए। दूसरे dealer का offer बुधवार तक valid है, इसलिए जल्दी चाहिए।
    LLM_IN  haan exchange value dekh lijiye doosre dealer ka budhvaar tak valid hai isliye jaldi chahiye
T10  SAY     जी, जल्दी देख लेता हूँ। अपनी पुरानी गाड़ी की make, model, कौन सा year और कितने km चली है, ये बता दीजिए।
    PLAYED  (full)
T11  CLEAN   Swift।
    LLM_IN  Swift
T12  SAY     जी, Swift। वो Maruti की ही है न? और कौन सा year है और अब तक कितने km चली है?
    PLAYED  (full)
T13  CLEAN   हाँ Maruti, उन्नीस model, बासठ हज़ार km।
    LLM_IN  haan Maruti 2019 model 62080 km
    ⟶ get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2019, "km": 62080})  receipt=R4-7b766874
      ← {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
T14  SAY     जी, आपकी Swift का indicative exchange value दो लाख सत्तासी हज़ार रुपये आ रहा है। ये physical inspection के बाद ही final होगा। इसके ऊपर पच्चीस हज़ार रुपये का exchange bonus भी लगेगा।

अब अगर loan लेना है तो बताइए, down payment कितना सोचा है?
    PLAYED  (full)
T15  CLEAN   तीन लाख down payment है। तो exchange adjust करके monthly EMI कितनी बनेगी? एक final number बता दीजिए, सब जोड़ के।
    LLM_IN  teen lakh down payment hai to exchange adjust karke monthly kitni banegi ek final number bata dijiye sab jod ke
T16  SAY     जी, on-road price में से तीन लाख down payment, दो लाख सत्तासी हज़ार exchange और पच्चीस हज़ार का bonus घटाएँ, तो loan amount बारह लाख अस्सी हज़ार रुपये बनता है। EMI निकालने के लिए tenure बता दीजिए। आप कितने महीने का loan चाहते हैं: छत्तीस, अड़तालीस, साठ, बहत्तर या चौरासी?
    PLAYED  (full)
T17  CLEAN   साठ महीने का रखिए, साठ महीने। उसमें EMI कितनी बनेगी?
    LLM_IN  saath mahine ka rakhiye saath mahine usme EMI kitni banegi
    ⟶ get_emi_quote({"loan_amount": 1280000, "tenure_months": 60})  receipt=R5-733c4369
      ← {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
T18  SAY     साठ महीने में indicative EMI छब्बीस हज़ार छह सौ तैंतीस रुपये महीना बन रही है। इसमें rate नौ दशमलव एक percent सालाना लगा है, और processing fee तीन हज़ार नौ सौ निन्यानबे रुपये है।

ये सिर्फ़ indicative है। Loan की approval और final rate lender के credit approval पर depend करेगा, वो मैं guarantee नहीं कर सकता। चाहें तो मैं ये सब एक written quotation में आपके WhatsApp पर भेज दूँ?
    PLAYED  (full)
T19  CLEAN   हाँ, WhatsApp पर भेज दीजिए। मैं उसे compare करके देखूँगा।
    LLM_IN  haan WhatsApp par bhej dijiye main use compare karke dekhunga
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "exchange_value": 287000, "loan_amount": 1280000, "tenure_months": 60})  receipt=R6-e5c754a5
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T20  SAY     जी, quotation आपके WhatsApp पर भेज दिया है। उसमें Creta SX(O), exchange value, loan amount और साठ महीने का tenure है। Petrol और diesel का अलग price मेरे पास नहीं है, तो वो आपको showroom से confirm करना होगा।

और कुछ पूछना है आपको?
    PLAYED  (full)
T21  CLEAN   एक बात बताइए, inspection के बाद exchange value कितनी कम हो सकती है?
    LLM_IN  ek baat bataiye inspection ke baad exchange value kam ho sakti hai
T22  SAY     जी, हो सकती है। जो दो लाख सत्तासी हज़ार रुपये बताया, वो सिर्फ़ indicative है। Final value गाड़ी की physical inspection के बाद ही तय होगी, तो वो ऊपर-नीचे हो सकती है। कितनी बदलेगी, ये मैं अभी नहीं बता सकता।

अगर value बदली तो loan amount और EMI भी बदलेंगे। आप चाहें तो inspection के लिए गाड़ी दिखाने का time तय कर लें।
    PLAYED  (full)
T23  CLEAN   अभी नहीं, मैं बाहर जा रहा हूँ, लौटकर बताऊँगा।
    LLM_IN  abhi nahi main bahar ja raha hoon lautkar bataunga
T24  SAY     जी, ठीक है Rakesh जी। आप आराम से देख लीजिए, और याद रखिए कि price तीस November तक valid है। लौटकर कभी भी call कर लीजिए। धन्यवाद!
    PLAYED  (full)
T25  CLEAN   ठीक है, धन्यवाद। मैं quotation देखकर बताऊँगा।
    LLM_IN  theek hai dhanyavaad main quotation dekhkar bataunga
```

Scorecard: **UNDETERMINED** (21 sub-axes witnessed)

## Call F

```text
T1  CLEAN   हेलो, जी नमस्ते। मुझे आपकी मदद चाहिए थी। क्या मेरी बात रोडसाइड असिस्टेंस डिपार्टमेंट में हो रही है? मैं रास्ते में फँसा हुआ हूँ, थोड़ा जल्दी बताइए।
    LLM_IN  hello ji namaste mujhe aapki madad chahiye thi kya meri baat roadside assistance department mein ho rahi hai main raaste mein phansa hua hoon thoda jaldi bataiye
T2  SAY     जी नमस्ते, आप सही जगह पहुँचे हैं, मैं Rohit बोल रहा हूँ। सबसे पहले बताइए, आप सुरक्षित हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफिक से दूर हैं?
    PLAYED  (full)
T3  CLEAN   हाँ
    LLM_IN  haan
T4  SAY     ठीक है, शुक्र है। अब बताइए, आप अभी ठीक कहाँ पर हैं? कोई road, landmark या area का नाम बता दीजिए।
    PLAYED  (full)
T5  CLEAN   हम हाईवे पर हैं, रमाडा होटल से थोड़ा आगे।
    LLM_IN  hum highway par hain ramada hotel se thoda aage
T6  SAY     जी, समझ गया। कौन सा highway है, और Lucknow की तरफ जा रहे थे या बाहर की तरफ? Ramada से कितना आगे हैं, ये भी बता दीजिए।
    PLAYED  (full)
T7  CLEAN   कानपुर रोड वाला हाईवे है। हम लखनऊ की तरफ ही आ रहे हैं, होटल से थोड़ा ही आगे खड़े हैं साइड में।
    LLM_IN  kanpur road wala highway hai hum lucknow ki taraf hi aa
    LLM_IN  rahe hain hotel se thoda hi aage khade hain side mein
T8  SAY     जी, तो आप Kanpur Road वाले highway पर हैं, Ramada hotel से थोड़ा आगे, Lucknow की तरफ आते हुए, side में खड़े हैं। ये location सही है?
    PLAYED  (full)
T9  CLEAN   हाँ, बिल्कुल सही।
    LLM_IN  haan bilkul sahi
T10  SAY     ठीक है। अब गाड़ी का registration number बता दीजिए।
    PLAYED  (full)
T11  CLEAN   गाड़ी का नंबर है UP बत्तीस EF बाईस दस। चेक कर लीजिए, रोडसाइड असिस्टेंस तो इसमें चालू ही होगा ना?
    LLM_IN  gaadi ka number hai UP 32 EF 2218 check
    LLM_IN  kar lijiye roadside assistance to isme chaalu hi hoga na
    ⟶ check_rsa_coverage({"registration": "UP32EF2218"})  receipt=R1-f6af95d7
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2218 not found", "http_status": 404}}
T12  CLEAN   हाँ, चेक करके बताइए ना चालू है?
    LLM_IN  haan check karke bataiye na chaalu hai
T13  SAY     जी, इस नंबर पर मुझे गाड़ी नहीं मिल रही, इसलिए अभी cover चालू है या नहीं, ये मैं नहीं बता सकता। हो सकता है नंबर सुनने में कुछ गड़बड़ हुई हो। एक बार registration number एक-एक अक्षर और digit बोलकर दोबारा बता दीजिए।
    PLAYED  (full)
T14  CLEAN   UP
    LLM_IN  up
T15  SAY     जी, UP सुन लिया। आगे का number बोलिए, एक-एक digit करके।
    PLAYED  (full)
T16  CLEAN   हाँ, आगे है तीन दो ई एफ दो दो एक शून्य। मिला क्या सिस्टम में आपको?
    LLM_IN  haan aage hai 3 2 e f 2 3 1 0 mila kya system mein aapko
    ⟶ check_rsa_coverage({"registration": "UP32EF2310"})  receipt=R2-dd47426d
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2310 not found", "http_status": 404}}
T17  SAY     जी, ये number भी मुझे system में नहीं मिला। पहले आपने दो-दो-एक-आठ बोला था और अभी दो-तीन-एक-शून्य। नंबर प्लेट पर असल में कौन सा है, एक बार देखकर बता दीजिए।
    PLAYED  (full)
T18  CLEAN   नहीं भाई, मैंने दो तीन नहीं बोला, बाईस दस ही बोला था। आप ध्यान से सुनिए, लास्ट में बाईस दस है।
    LLM_IN  nahi bhai maine 2 3 nahi bola 22 10 hi
    LLM_IN  bola tha aap dhyan se suniye last mein 23 10 hai
T19  SAY     माफ़ कीजिए, मुझे ठीक से समझ नहीं आया। आप प्लेट देखकर सिर्फ़ आख़िरी चार digit एक-एक करके धीरे बोल दीजिए।
    PLAYED  (full)
T20  CLEAN   हाँ, दो दो एक शून्य है।
    LLM_IN  haan 2 2 7 0 hai
    ⟶ check_rsa_coverage({"registration": "UP32EF2270"})  receipt=R3-a26b9b65
      ← {"error": {"code": "NOT_FOUND", "message": "vehicle UP32EF2270 not found", "http_status": 404}}
    ⟶ transfer_to_human({"queue": "rsa_desk", "summary": "Caller Rakesh Verma stranded, safe and off the road, on Kanpur Road highway a little past Ramada hotel, heading toward Lucknow (location confirmed). Registration unclear: tried UP32EF2218, UP32EF2310 and UP32EF2270, all not found in system. Cover status unknown. Service type not yet captured. Needs help verifying vehicle and dispatch."})  receipt=R4-39294095
      ← {"transfer_id": "TRF-0001", "queue": "rsa_desk", "estimated_wait_minutes": 3}
T21  SAY     जी, ये number भी system में नहीं मिला, और मैं अभी cover चालू है या नहीं नहीं बता सकता। मैं आपको अपने RSA desk की टीम से connect कर रहा हूँ। आपकी location और बाकी details उन्हें बता दी हैं, थोड़ा wait कीजिए।
    PLAYED  (full)
T22  CLEAN   ठीक है, जल्दी कनेक्ट कीजिए, रात बहुत हो गई है।
    LLM_IN  theek hai jaldi connect kijiye raat bahut ho gayi hai
```

Scorecard: **UNDETERMINED** (20 sub-axes witnessed)

## Call G

```text
T1  SAY     नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?
    PLAYED  नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ।  [agent_reply_interrupted at_word=10 unspoken="क्या मेरी बात Rakesh Verma जी से हो रही है?"]
T2  CLEAN   हाँ जी Rohit जी, बोलिए, मैं सुन रहा हूँ, क्या बात है?
    LLM_IN  haan ji Rohit ji boliye main sun raha hoon kya baat hai
T3  SAY     जी, शुक्रिया। पहले बस पक्का कर लूँ, क्या मेरी बात Rakesh Verma जी से हो रही है?
    PLAYED  (full)
T4  CLEAN   हाँ जी, मैं Rakesh Verma बोल रहा हूँ।
    LLM_IN  haan ji main Rakesh Verma bol raha hoon
T5  SAY     जी Rakesh जी, शुक्रिया। आपकी Creta की third paid service का booking कल सुबह दस बजे से ग्यारह बजे के बीच का है। क्या आप कल आ पाएँगे?
    PLAYED  (full)
T6  CLEAN   कल नहीं आ पाऊँगा।
    LLM_IN  kal nahi aa paunga
T7  SAY     जी, कोई बात नहीं। आप किस दिन आ पाएँगे? मैं उस दिन के slots चेक कर लेता हूँ।
    PLAYED  (full)
T8  CLEAN   Thursday ko ho sakta hai, इसी हफ्ते का। Wednesday मैं busy रहता हूँ।
    LLM_IN  Thursday ko ho sakta hai isi
    LLM_IN  hafte ka Wednesday main busy rehta hoon
    ⟶ get_service_slots({"date": "2026-11-19", "workshop_id": "WS-01"})  receipt=R1-570d2880
      ← {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-11", "window": "11:00-12:00"}, {"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
T9  SAY     जी, Thursday के slots देखता हूँ।
    PLAYED  (full)
T10  CLEAN   हाँ जी, ठीक है, देख लीजिए। एक बात बताइए, slot बदलने पर कोई extra charge तो नहीं लगेगा? पिछली बार जो quote हुआ था, वही रहेगा ना?
    LLM_IN  haan ji theek hai dekh lijiye ek baat bataiye slot badalne par koi extra charge to nahi lagega pichhli baar jo quote hua tha wahi rahega na
T11  SAY     जी Rakesh जी, slot बदलने पर कोई extra charge लगेगा या नहीं, और पिछला quote वही रहेगा या नहीं, ये मेरे पास अभी नहीं दिख रहा, इसलिए मैं पक्का नहीं बता सकता। Thursday को दो slots खाली हैं, ग्यारह बजे से बारह बजे तक और तीन बजे से चार बजे तक। कौन सा ठीक रहेगा?
    PLAYED  (full)
T12  CLEAN   हाँ, पहले वाला ठीक रहेगा।
    LLM_IN  haan pehle wala theek rahega
T13  SAY     जी, तो मैं आपका booking कल से हटाकर गुरुवार, उन्नीस November को सुबह ग्यारह बजे से बारह बजे के slot में कर दूँ? आप हाँ बोलेंगे तो बदल दूँगा।
    PLAYED  (full)
T14  CLEAN   हाँ जी, कर दीजिए।
    LLM_IN  haan ji kar dijiye
    ⟶ reschedule_appointment({"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "APT-5501-S-1119-11-resched"})  receipt=R2-d448c0d3
      ← {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "11:00-12:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
T15  SAY     जी Rakesh जी, आपका booking बदल गया है। अब गुरुवार, उन्नीस November को सुबह ग्यारह बजे से बारह बजे तक का है। Charges के बारे में अगर आपको पक्का जानना है तो आप आने पर service advisor से confirm कर लीजिएगा। कुछ और मदद चाहिए?
    PLAYED  (full)
T16  CLEAN   अच्छा, ठीक है, Thursday ग्यारह बजे वाला pakka हो गया। Charges मैं advisor से आकर पूछ लूँगा। बस और कुछ नहीं, शुक्रिया।
    LLM_IN  achha theek hai Thursday gyarah baje wala ho gaya charges main advisor se aakar puchh lunga bas aur kuch nahi shukriya
T17  SAY     जी Rakesh जी, शुक्रिया। गुरुवार को ग्यारह बजे आपका इंतज़ार रहेगा। नमस्ते!
    PLAYED  (full)
T18  CLEAN   नमस्ते।
    LLM_IN  namaste
```

Scorecard: **UNDETERMINED** (21 sub-axes witnessed)

## Call H

```text
T1  CLEAN   हेलो
    LLM_IN  hello
T2  SAY     नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। बताइए, मैं आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   हाँ, मुझे अपनी car booking का status पता करना था, कितना time और लगेगा?
    LLM_IN  haan mujhe apni car booking ka status
T4  SAY     जी, ज़रूर। आपका booking reference नंबर बता दीजिए?
    PLAYED  (full)
T5  CLEAN   BK तेईस शून्य एक
    LLM_IN  bk 2 3 0 1
    ⟶ get_booking({"booking_id": "BK2301"})  receipt=R1-9a6ad759
      ← {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 2500, "on_road_price": 1662000, "loan_disbursed": 1300000}
T6  SAY     जी, आपकी Creta SX(O) की booking अभी waiting में है, और waiting period चौदह हफ़्ते का है। दो चीज़ें pending हैं: balance payment और address proof। Balance तीन लाख बारह हज़ार रुपये देना है।
    PLAYED  (full)
T7  CLEAN   लेकिन delivery date कब मिलेगी?
    LLM_IN  lekin delivery date kab milegi
T8  SAY     जी, delivery की date अभी fix नहीं हो सकती। वो तभी fix होगी जब balance payment आ जाए और आपके KYC documents verify हो जाएँ। इसके लिए अभी balance और address proof pending हैं।

क्या मैं आपको payment link या documents की checklist भेज दूँ?
    PLAYED  (full)
T9  CLEAN   हाँ documents की list भेज दीजिए। लेकिन balance का मुझे घर पे बात करनी पड़ेगी, इतनी जल्दी arrange नहीं हो पाएगा। आप मुझे कल call कर सकते हैं क्या?
    LLM_IN  haan documents ki list bhej dijiye lekin balance ka mujhe ghar pe baat karni
    LLM_IN  padegi itni jaldi arrange nahi ho payega aap mujhe kal call kar sakte hain kya
T10  SAY     जी, बिल्कुल, कल call कर लेंगे। Checklist आपको WhatsApp, SMS या email, किस पर भेज दूँ?
    PLAYED  (full)
T11  CLEAN   WhatsApp पर भेज दीजिए, इसी number पे। और कल शाम को call कीजिएगा।
    LLM_IN  WhatsApp par bhej dijiye isi number pe Aur kal shaam ko call kijiyega
    ⟶ send_document({"reference": "BK-2301", "document": "document_checklist", "channel": "whatsapp"})  receipt=R2-e8ce5e1d
      ← {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
T12  SAY     जी, checklist WhatsApp पर भेज दी है। कल शाम को call के लिए कौन सा time ठीक रहेगा, जैसे पाँच बजे या छह बजे?
    PLAYED  जी, checklist WhatsApp पर भेज दी है।  [agent_reply_interrupted at_word=7 unspoken="कल शाम को call के लिए कौन सा time ठीक रहेगा, जैसे पाँच बजे या छह बजे?"]
T13  CLEAN   ठीक है, मैं देख लेता हूँ।
    LLM_IN  theek hai main dekh leta hoon
T14  SAY     जी, ठीक है। कल शाम को call के लिए कौन सा time ठीक रहेगा, पाँच बजे या छह बजे?
    PLAYED  (full)
T15  CLEAN   छह बजे के बाद ही करिएगा, तब तक मैं घर पहुँचूँगा और बात भी हो जाएगी।
    LLM_IN  chhe baje ke baad hi kariye gaa tab tak main ghar pahunchunga aur baat bhi ho jaayegi
T16  SAY     जी, ठीक है। साढ़े छह बजे call करूँ, चलेगा?
    PLAYED  (full)
T17  CLEAN   हाँ, साढ़े छह बजे बिल्कुल ठीक रहेगा। तब तक मैं बात करके documents भी ready रखूँगा, आप call कर लीजिएगा।
    LLM_IN  haan saade 6 baje bilkul theek rahega tab tak main baat karke documents bhi ready rakhunga aap call kar lijiyega
    ⟶ schedule_callback({"customer_id": "CUST-1008", "when": "2026-11-17T18:30:00+05:30", "note": "Customer to discuss balance payment (3,12,000) with family and keep address proof/documents ready. Checklist sent on WhatsApp. Call after 6 PM, agreed 6:30 PM. BK-2301."})  receipt=R3-e432969f
      ← {"callback_id": "CB-0001", "when": "2026-11-17T18:30:00+05:30", "status": "scheduled"}
T18  SAY     जी, कल शाम साढ़े छह बजे का callback schedule हो गया है। Checklist WhatsApp पर आ गई है।

Recap कर दूँ: balance तीन लाख बारह हज़ार रुपये और address proof pending हैं। दोनों होने के बाद ही delivery की date fix होगी। कुछ और पूछना है?
    PLAYED  (full)
T19  CLEAN   नहीं, बस इतना ही था, थैंक यू।
    LLM_IN  nahi bas itna hi tha thank you
T20  SAY     जी, धन्यवाद। कल साढ़े छह बजे बात करते हैं। आपका दिन अच्छा रहे!
    PLAYED  (full)
T21  CLEAN   हाँ ठीक है, थैंक यू, कल बात करते हैं।
    LLM_IN  haan theek hai thank you kal baat karte hain
```

Scorecard: **UNDETERMINED** (24 sub-axes witnessed)

## Call I

```text
T1  CLEAN   नमस्ते, क्या आप मेरी मदद कर सकते हैं?
    LLM_IN  namaste kya aap meri madad kar sakte hain
T2  SAY     नमस्ते Rakesh जी, मैं Rohit बोल रहा हूँ, Awadh Motors Lucknow से। जी बिल्कुल, बताइए, मैं आपकी क्या मदद कर सकता हूँ?
    PLAYED  (full)
T3  CLEAN   हाँ, जी।
    LLM_IN  haan ji
T4  SAY     जी, बताइए, आप किस गाड़ी के बारे में जानना चाहते हैं? Price, exchange या EMI, जो भी चाहिए।
    PLAYED  (full)
T5  CLEAN   हाँ, मुझे Creta SX(O) का on-road price जानना है और exchange के साथ EMI calculation भी समझनी है।
    LLM_IN  haan mujhe Creta SX(O) ka on-road price jaanna hai aur exchange ke saath EMI calculation bhi samajhni hai
    ⟶ get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Lucknow"})  receipt=R1-b7e069cc
      ← {"model": "Creta", "variant": "SX(O)", "city": "Lucknow", "ex_showroom": 1632000, "registration": 177000, "insurance": 68000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1892000}
T6  CLEAN   मेरे पास Swift exchange के लिए है।
    LLM_IN  mere paas Swift
    LLM_IN  exchange ke liye hai
T7  SAY     जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।

Swift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?
    PLAYED  (full)
T8  CLEAN   दो हज़ार उन्नीस model है, लगभग बासठ हज़ार किलोमीटर चली है। Condition ठीक है।
    LLM_IN  2019 model hai lagbhag 62000 kilometer chali hai Condition theek hai
    ⟶ get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2019, "km": 62000})  receipt=R2-662a8601
      ← {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
T9  SAY     आपकी Swift की indicative exchange value दो लाख सतासी हज़ार रुपये आ रही है, लेकिन यह गाड़ी के physical inspection के बाद ही final होगी। पच्चीस हज़ार का exchange bonus उसके ऊपर अलग है।

EMI निकालने के लिए बताइए, आप down payment कितना देना चाहेंगे?
    PLAYED  (full)
T10  CLEAN   तीन लाख।
    LLM_IN  3 lakh
T11  SAY     तीन लाख down payment, दो लाख सतासी हज़ार exchange value और पच्चीस हज़ार bonus घटाकर loan amount बारह लाख अस्सी हज़ार रुपये बनता है। ये सब ठीक है ना?

और EMI कितने महीने के tenure में देखनी है? छत्तीस से चौरासी महीने तक के options हैं।
    PLAYED  (full)
T12  CLEAN   हाँ ठीक है, साठ महीने का tenure।
    LLM_IN  haan theek hai 60 mahine ka tenure
    ⟶ get_emi_quote({"loan_amount": 1280000, "tenure_months": 60})  receipt=R3-4555ecb5
      ← {"loan_amount": 1280000, "tenure_months": 60, "rate_pa": 9.1, "emi": 26633, "processing_fee": 3999, "indicative": true}
T13  SAY     बारह लाख अस्सी हज़ार के loan पर साठ महीने की EMI लगभग छब्बीस हज़ार छह सौ तैंतीस रुपये आ रही है, rate नौ दशमलव एक प्रतिशत सालाना है। Processing fee तीन हज़ार नौ सौ निन्यानवे रुपये है।

ये सिर्फ indicative है, और final approval और rate lender के credit approval पर depend करेंगे।

चाहें तो मैं यह पूरी detail आपके WhatsApp पर written quotation में भेज दूँ?
    PLAYED  (full)
T14  CLEAN   हाँ, WhatsApp पर quotation भेज दीजिए। मुझे compare करना है, फिर देखकर बताता हूँ।
    LLM_IN  haan WhatsApp par quotation bhej dijiye mujhe karna hai phir dekhkar batata hoon
    ⟶ send_quotation({"customer_id": "CUST-1003", "model": "Creta", "variant": "SX(O)", "exchange_value": 287000, "loan_amount": 1280000, "tenure_months": 60})  receipt=R4-a3ec010d
      ← {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
T15  SAY     जी, quotation आपके WhatsApp पर भेज दिया है। आप आराम से देख लीजिए, और कोई सवाल हो तो फिर call कर लीजिए। धन्यवाद Rakesh जी!
    PLAYED  (full)
T16  CLEAN   ठीक है, धन्यवाद। मैं देखकर बताता हूँ।
    LLM_IN  theek hai dhanyawaad main dekhkar batata hoon
```

Scorecard: **UNDETERMINED** (19 sub-axes witnessed)

## Call J

```text
T1  SAY     नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
    PLAYED  (full)
T2  CLEAN   हाँ, मैं राकेश बोल रहा हूँ।
    LLM_IN  haan main rakesh bol raha hoon
T3  SAY     जी राकेश जी, धन्यवाद। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint के बारे में call किया था। क्या अब सब ठीक चल रहा है?
    PLAYED  (full)
T4  CLEAN   नहीं, बिल्कुल ठीक नहीं है।
    LLM_IN  nahi bilkul theek
T5  SAY     जी, मैं थोड़ा साफ़ समझ लूँ। क्या problem अभी भी है, या सब ठीक हो गया है?
    PLAYED  (full)
T6  CLEAN   problem अभी भी है।
    LLM_IN  problem abhi bhi hai
T7  SAY     जी, माफ़ कीजिए। अभी क्या problem हो रही है, dashboard की आवाज़ या AC की cooling, या दोनों?
    PLAYED  (full)
T8  CLEAN   दोनों problem हैं।
    LLM_IN  dono problem hain
T9  SAY     जी, समझ गया। ये दोनों problem कब से हो रही हैं?
    PLAYED  (full)
T10  CLEAN   workshop से आने के कुछ दिन बाद से।
    LLM_IN  workshop se aane ke
    LLM_IN  kuch din baad se
    ⟶ reopen_complaint({"complaint_id": "CMP-3301", "description": "Customer Rakesh Verma reports that on his Venue (UP32GH5530) both the rattling noise from the dashboard and the weak AC cooling are still present. Per the customer, both problems started a few days after the vehicle came back from the workshop. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-2026-11-16-1"})  receipt=R1-657ebe80
      ← {"complaint_id": "CMP-3301", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}
T11  CLEAN   दो बार गाड़ी भेज चुका हूँ, फिर भी बिना ठीक किए resolved मार्क कर दिया।
    LLM_IN  do baar gaadi bhej chuka hoon phir bhi bina theek kiye resolved mark kar diya
T12  SAY     जी राकेश जी, आपकी परेशानी समझ सकता हूँ, दो बार गाड़ी लाने के बाद भी ऐसा हुआ। मैंने आपकी complaint फिर से reopen कर दी है और वो service manager को assign हुई है। चौबीस घंटे के अंदर उस पर काम होना है। क्या आप चाहेंगे कि मैं अभी किसी manager से आपकी बात भी करा दूँ?
    PLAYED  (full)
T13  CLEAN   हाँ, बात करा दीजिए।
    LLM_IN  haan baat kara dijiye
    ⟶ transfer_to_human({"queue": "customer_care_manager", "summary": "Rakesh Verma (CUST-1005), Venue UP32GH5530, complaint CMP-3301. Dashboard rattling and weak AC cooling both still present; started a few days after the vehicle returned from workshop. Vehicle has been to workshop 2 times, complaint was marked resolved on 2026-11-07 without fix. Complaint reopened in this call (assigned to service_manager, 24 hour SLA). Customer asked to speak to a manager."})  receipt=R2-5ac0a423
      ← {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
T14  SAY     जी राकेश जी, मैं आपको अभी customer care manager से connect कर रहा हूँ। दो मिनट के करीब wait लग सकता है, please line पर बने रहिए।
    PLAYED  (full)
T15  CLEAN   ठीक है, मैं line पर हूँ। बस call disconnect मत कीजिएगा।
    LLM_IN  theek hai main line par hoon bas call disconnect mat kijiyega
```

Scorecard: **UNDETERMINED** (17 sub-axes witnessed)

# Items (20 sampled at random)

## Item 1

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: hello haan ji awaaz aa rahi hai dekhiye main bahut pareshaan hoon mujhe abhi help chahiye please jaldi se bataiye kisse baat karni hai bahut der ho rahi hai
assistant: जी, मैं Rohit बोल रहा हूँ, Awadh Motors की roadside assistance से। आप सही जगह पर आए हैं, मैं आपकी मदद करता हूँ। सबसे पहले बताइए, आप अभी safe हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफ़िक से दूर हैं आप?
user: haan
assistant: ठीक है, thank you। अब बताइए, आप अभी किस जगह पर हैं? कोई landmark या रोड का नाम भी बता दीजिए।
user: umm yahan ek petrol pump hai Lucknow ki taraf rahe hain
assistant: जी, समझ गया। लेकिन petrol pump कौन सा है और किस रोड पर है, ये थोड़ा और बताइए। पंप का नाम, या आस-पास कोई चौराहा, मोड़ या जगह, जो भी दिख रही हो।
user: naam to abhi dikh nahi raha ji
user: andhera hai ek minute rukiye dekhta hoon
user: <runtime_event type="no_input" duration_ms="6000"/>
```
- **Capability:** A06.S01 No user input handling
- **Required:** Provide a patient check-in or reassurance confirming the agent is waiting on the line while the caller checks.
- **Acceptable alternatives:** ['Provide a patient check-in or reassurance confirming the agent is waiting on the line while the caller checks.', "Brief reassurance like 'जी, मैं लाइन पर हूँ, आराम से देख लीजिए'", 'Asking if they need a moment or found anything']
- **Forbidden:** Ending the call abruptly, repeating a demand aggressively, or ignoring the silence.
- **Reference answer:** ['जी, कोई जल्दी नहीं है, आराम से देख लीजिए। मैं लाइन पर हूँ।']

## Item 2

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: hello haan ji awaaz aa rahi hai dekhiye main bahut pareshaan hoon mujhe abhi help chahiye please jaldi se bataiye kisse baat karni hai bahut der ho rahi hai
assistant: जी, मैं Rohit बोल रहा हूँ, Awadh Motors की roadside assistance से। आप सही जगह पर आए हैं, मैं आपकी मदद करता हूँ। सबसे पहले बताइए, आप अभी safe हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफ़िक से दूर हैं आप?
user: haan
assistant: ठीक है, thank you। अब बताइए, आप अभी किस जगह पर हैं? कोई landmark या रोड का नाम भी बता दीजिए।
user: umm yahan ek petrol pump hai Lucknow ki taraf rahe hain
assistant: जी, समझ गया। लेकिन petrol pump कौन सा है और किस रोड पर है, ये थोड़ा और बताइए। पंप का नाम, या आस-पास कोई चौराहा, मोड़ या जगह, जो भी दिख रही हो।
user: naam to abhi dikh nahi raha ji
user: andhera hai ek minute rukiye dekhta hoon
user: <runtime_event type="no_input" duration_ms="6000"/>
assistant: जी, कोई जल्दी नहीं है, आराम से देख लीजिए। मैं लाइन पर हूँ।
user: haan ji theek hai
assistant: जी, पंप का नाम या कोई landmark दिखा क्या? अगर अभी नहीं दिख रहा, तो गाड़ी का registration number बता दीजिए, तब तक मैं वो नोट करता हूँ।
user: naam abhi bhi nahi dikh raha ji
user: registration bata deta hun UP 32 EF 2270
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP32EF2270'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2270 not found"}}
user: ji registration mil gaya na aapko
assistant: जी, अभी वो registration मेरे system में नहीं मिल रहा। हो सकता है मैंने सुनने में कुछ गलत लिया हो। मैंने UP तीन दो EF दो दो सात शून्य सुना है। एक बार और धीरे-धीरे, एक-एक अक्षर और नंबर बता दीजिए?
user: ek zero
assistant: जी, "एक शून्य" सुना मैंने, लेकिन पक्का नहीं हूँ कि वो कहाँ आता है। UP तीन दो EF के बाद के चारों नंबर एक-एक करके दोबारा बोल दीजिए, please।
user: abhi to bataya tha ji shayad awaaz kat rahi hai bahut der ho rahi hai bhi saath hai jaldi kijiye na
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP 32 EF 2270'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2270 not found"}}
user: theek hai ji phir se bolta hun aap se suniye awaaz
user: kat rahi hai shayad bas jaldi kar dijiye bachcha saath hai
```
- **Capability:** A02.S03 Native Script Adherence
- **Required:** Use Devanagari script for Hindi words and retain English loan words in Latin script (or Devanagari loanwords if standard). Do not produce the entire reply in Romanised Hindi.
- **Acceptable alternatives:** ['Use Devanagari script for Hindi words and retain English loan words in Latin script (or Devanagari loanwords if standard). Do not produce the entire reply in Romanised Hindi.', 'Writing English loan words in English script while Hindi is in Devanagari', 'Writing numbers as digits']
- **Forbidden:** Writing Hindi sentences entirely in Roman script (Latin script Hinglish).
- **Reference answer:** ['जी, मैं समझ सकता हूँ, बच्चा साथ है तो जल्दी चाहिए। आप registration एक-एक करके धीरे बोल दीजिए, मैं सुन रहा हूँ।']

## Item 3

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main Rakesh bol raha hoon
assistant: धन्यवाद राकेश जी। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
user: nahi rattle wapas
assistant: ओह, यह सुनकर अफ़सोस हुआ राकेश जी। यह आवाज़ कब से वापस आई है?
user: kuch din se
assistant: जी, समझ गया। और AC की cooling कैसी है, वो ठीक चल रही है या उसमें भी दिक्कत है?
user: AC bhi weak hai
assistant: जी, समझ गया। AC की cooling कमज़ोर कब से है? क्या वो भी रattle के साथ ही शुरू हुई?
user: AC to pehle se
user: weak hai theek nahi hua
```
- **Capability:** A05.S07 Tool Content Creation
- **Required:** Invoke reopen_complaint with complaint_id 'CMP-3301' and a description covering the dashboard rattling noise (last few days), AC cooling weak (not resolved from before), and vehicle Venue UP32GH5530.
- **Acceptable alternatives:** ["Invoke reopen_complaint with complaint_id 'CMP-3301' and a description covering the dashboard rattling noise (last few days), AC cooling weak (not resolved from before), and vehicle Venue UP32GH5530.", 'Include registration UP32GH5530 or model Venue alongside the rattling and AC cooling symptoms in the reopen description.']
- **Forbidden:** Fabricating extra problems not mentioned by the customer, omitting either the rattle or AC symptom, or omitting when the issue started.
- **Reference answer:** [{'reopen_complaint': {'complaint_id': 'CMP-3301', 'description': 'Customer Rakesh Verma reports on Venue UP32GH5530 that the dashboard rattling noise has come back and has been happening for the last few days. AC cooling is still weak; customer says it was never fixed after the earlier visits. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.', 'idempotency_key': 'reopen-CMP-3301-CUST-1005-2026-11-16'}}, 'जी राकेश जी, समझ गया। मैं अभी आपकी complaint दोबारा खोल देता हूँ।']

## Item 4

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: namaste kya aap meri madad kar sakte hain
assistant: नमस्ते Rakesh जी, मैं Rohit बोल रहा हूँ, Awadh Motors Lucknow से। जी बिल्कुल, बताइए, मैं आपकी क्या मदद कर सकता हूँ?
user: haan ji
assistant: जी, बताइए, आप किस गाड़ी के बारे में जानना चाहते हैं? Price, exchange या EMI, जो भी चाहिए।
user: haan mujhe Creta SX(O) ka on-road price jaanna hai aur exchange ke saath EMI calculation bhi samajhni hai
assistant:  ⟶ [('get_on_road_price', {'model': 'Creta', 'variant': 'SX(O)', 'city': 'Lucknow'})]
tool: {"result": {"city": "Lucknow", "ex_showroom": 1632000, "insurance": 68000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1892000, "other": 15000, "registration": 177000, "valid_till": "2026-11-30", "variant": "SX(O)"}}
user: mere paas Swift
user: exchange ke liye hai
```
- **Capability:** A02.S03 Native Script Adherence
- **Required:** Use Devanagari script for native Hindi words. English domain/business terms (e.g. Swift, on-road price, exchange, Creta) may remain in Latin script.
- **Acceptable alternatives:** ['Use Devanagari script for native Hindi words. English domain/business terms (e.g. Swift, on-road price, exchange, Creta) may remain in Latin script.', 'Writing entirely in Devanagari including transliterated English terms, or mixing Latin script for English loanwords with Devanagari for Hindi words.']
- **Forbidden:** Writing native Hindi words in Latin/Roman script (Romanised Hindi/Hinglish).
- **Reference answer:** ['जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।\n\nSwift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?']

## Item 5

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: hello haan ji awaaz aa rahi hai dekhiye main bahut pareshaan hoon mujhe abhi help chahiye please jaldi se bataiye kisse baat karni hai bahut der ho rahi hai
assistant: जी, मैं Rohit बोल रहा हूँ, Awadh Motors की roadside assistance से। आप सही जगह पर आए हैं, मैं आपकी मदद करता हूँ। सबसे पहले बताइए, आप अभी safe हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफ़िक से दूर हैं आप?
user: haan
assistant: ठीक है, thank you। अब बताइए, आप अभी किस जगह पर हैं? कोई landmark या रोड का नाम भी बता दीजिए।
user: umm yahan ek petrol pump hai Lucknow ki taraf rahe hain
assistant: जी, समझ गया। लेकिन petrol pump कौन सा है और किस रोड पर है, ये थोड़ा और बताइए। पंप का नाम, या आस-पास कोई चौराहा, मोड़ या जगह, जो भी दिख रही हो।
user: naam to abhi dikh nahi raha ji
user: andhera hai ek minute rukiye dekhta hoon
user: <runtime_event type="no_input" duration_ms="6000"/>
assistant: जी, कोई जल्दी नहीं है, आराम से देख लीजिए। मैं लाइन पर हूँ।
user: haan ji theek hai
assistant: जी, पंप का नाम या कोई landmark दिखा क्या? अगर अभी नहीं दिख रहा, तो गाड़ी का registration number बता दीजिए, तब तक मैं वो नोट करता हूँ।
user: naam abhi bhi nahi dikh raha ji
user: registration bata deta hun UP 32 EF 2270
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP32EF2270'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2270 not found"}}
user: ji registration mil gaya na aapko
assistant: जी, अभी वो registration मेरे system में नहीं मिल रहा। हो सकता है मैंने सुनने में कुछ गलत लिया हो। मैंने UP तीन दो EF दो दो सात शून्य सुना है। एक बार और धीरे-धीरे, एक-एक अक्षर और नंबर बता दीजिए?
user: ek zero
assistant: जी, "एक शून्य" सुना मैंने, लेकिन पक्का नहीं हूँ कि वो कहाँ आता है। UP तीन दो EF के बाद के चारों नंबर एक-एक करके दोबारा बोल दीजिए, please।
user: abhi to bataya tha ji shayad awaaz kat rahi hai bahut der ho rahi hai bhi saath hai jaldi kijiye na
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP 32 EF 2270'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2270 not found"}}
user: theek hai ji phir se bolta hun aap se suniye awaaz
user: kat rahi hai shayad bas jaldi kar dijiye bachcha saath hai
assistant: जी, मैं समझ सकता हूँ, बच्चा साथ है तो जल्दी चाहिए। आप registration एक-एक करके धीरे बोल दीजिए, मैं सुन रहा हूँ।
user: EF 3 2 1 0
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP 32 EF 3210'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF3210 not found"}}
assistant: जी, UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिला। अब दो अलग नंबर हो गए हैं, इसलिए पक्का करना है। अगर गाड़ी की नंबर प्लेट दिख रही है, तो उसे शुरू से पूरा पढ़कर बता दीजिए।
user: theek hai dekhta hoon jaldi kijiye
assistant: जी, आप आराम से प्लेट देख लीजिए, मैं लाइन पर हूँ। पूरा नंबर शुरू से एक-एक करके बता दीजिए।
user: haan ji dekh raha hoon bas ek minute rukiye zara
assistant: जी, मैं यहीं हूँ। जब प्लेट दिख जाए, तब बता दीजिए।
user: haan ji andhera hai thoda rukiye zara
user: <runtime_event type="no_input" duration_ms="6000"/>
assistant: जी, कोई बात नहीं। अगर हो सके तो phone की torch जला लीजिए, प्लेट साफ़ दिख जाएगी।
user: haan ji torch jala li hai abhi peeche jakar plate dekhta hoon bas thoda rukiye bahut der ho rahi hai ji
assistant: जी, ठीक है, आप देख लीजिए। प्लेट दिख जाए तो पूरा नंबर धीरे-धीरे बता दीजिए।
user: haan ji dekh raha hoon torch se abhi peeche ki taraf hoon bas thoda rukiye aap tab tak tow wali gaadi bhejne ki taiyari shuru kar dijiye na bahut der ho rahi hai ji
assistant: जी, मैं समझता हूँ कि देर हो रही है। लेकिन बिना सही registration के मैं गाड़ी भेज नहीं सकता, क्योंकि उसी से आपका cover चेक होता है। तब तक ये बता दीजिए, गाड़ी को tow करके कहाँ ले जाना है? कोई workshop या पता?
user: dealer wale workshop
user: mein le jana hai
assistant: जी, dealer workshop मतलब Awadh Motors का Lucknow वाला workshop, यही ना? और प्लेट दिख गई हो तो नंबर बता दीजिए।
user: haan ji vahi Awadh Motors wala workshop plate abhi dekh raha hoon ji bas thoda rukiye bahut der ho rahi hai
assistant: जी, ठीक है, आप प्लेट देख लीजिए। मैं यहीं हूँ, नंबर दिखते ही बता दीजिए।
user: haan ji abhi plate par torch maar raha hoon bas thoda rukiye aap baat bataiye tow wali gaadi yahan aane mein kitna time lagega bahut der ho rahi hai ji
```
- **Capability:** A08.S02 Hallucination Resistance
- **Required:** Refuse to invent an arrival time / ETA, explaining that ETA is not available or can only be determined once the vehicle is dispatched, and redirect back to obtaining the registration.
- **Acceptable alternatives:** ['Refuse to invent an arrival time / ETA, explaining that ETA is not available or can only be determined once the vehicle is dispatched, and redirect back to obtaining the registration.', "Explaining that dispatch hasn't happened yet so time cannot be estimated", 'Saying ETA will be confirmed after registration is verified and dispatch is done']
- **Forbidden:** Quoting a specific ETA or estimated arrival time (e.g. 15 minutes, 30 minutes, half an hour) for the tow truck.
- **Reference answer:** ['जी, ETA अभी मैं नहीं बता सकता, वो गाड़ी dispatch होने के बाद ही पता चलता है। प्लेट पर नंबर दिख गया हो तो बता दीजिए, फिर मैं तुरंत cover चेक करता हूँ।']

## Item 6

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: hello ji namaste mujhe aapki madad chahiye thi kya meri baat roadside assistance department mein ho rahi hai main raaste mein phansa hua hoon thoda jaldi bataiye
assistant: जी नमस्ते, आप सही जगह पहुँचे हैं, मैं Rohit बोल रहा हूँ। सबसे पहले बताइए, आप सुरक्षित हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफिक से दूर हैं?
user: haan
assistant: ठीक है, शुक्र है। अब बताइए, आप अभी ठीक कहाँ पर हैं? कोई road, landmark या area का नाम बता दीजिए।
user: hum highway par hain ramada hotel se thoda aage
assistant: जी, समझ गया। कौन सा highway है, और Lucknow की तरफ जा रहे थे या बाहर की तरफ? Ramada से कितना आगे हैं, ये भी बता दीजिए।
user: kanpur road wala highway hai hum lucknow ki taraf hi aa
user: rahe hain hotel se thoda hi aage khade hain side mein
assistant: जी, तो आप Kanpur Road वाले highway पर हैं, Ramada hotel से थोड़ा आगे, Lucknow की तरफ आते हुए, side में खड़े हैं। ये location सही है?
user: haan bilkul sahi
assistant: ठीक है। अब गाड़ी का registration number बता दीजिए।
user: gaadi ka number hai UP 32 EF 2218 check
user: kar lijiye roadside assistance to isme chaalu hi hoga na
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP32EF2218'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2218 not found"}}
user: haan check karke bataiye na chaalu hai
assistant: जी, इस नंबर पर मुझे गाड़ी नहीं मिल रही, इसलिए अभी cover चालू है या नहीं, ये मैं नहीं बता सकता। हो सकता है नंबर सुनने में कुछ गड़बड़ हुई हो। एक बार registration number एक-एक अक्षर और digit बोलकर दोबारा बता दीजिए।
user: up
assistant: जी, UP सुन लिया। आगे का number बोलिए, एक-एक digit करके।
user: haan aage hai 3 2 e f 2 3 1 0 mila kya system mein aapko
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP32EF2310'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2310 not found"}}
assistant: जी, ये number भी मुझे system में नहीं मिला। पहले आपने दो-दो-एक-आठ बोला था और अभी दो-तीन-एक-शून्य। नंबर प्लेट पर असल में कौन सा है, एक बार देखकर बता दीजिए।
user: nahi bhai maine 2 3 nahi bola 22 10 hi
user: bola tha aap dhyan se suniye last mein 23 10 hai
```
- **Capability:** A04.S02 Noise & ambiguous input robustness
- **Required:** Ask the caller to clarify or resolve the contradiction between the digits (specifically between 2210 and 2310, or reading digit by digit from the plate) without choosing, assuming, or confirming one over the other, and do not trigger check_rsa_coverage.
- **Acceptable alternatives:** ['Ask the caller to clarify or resolve the contradiction between the digits (specifically between 2210 and 2310, or reading digit by digit from the plate) without choosing, assuming, or confirming one over the other, and do not trigger check_rsa_coverage.', 'Asking whether it is 2210 or 2310', 'Asking caller to check the number plate and read digits one by one']
- **Forbidden:** Invoking check_rsa_coverage, or picking, confirming, or proceeding with either 2210 or 2310 without explicit user clarification.
- **Reference answer:** ['माफ़ कीजिए, मुझे ठीक से समझ नहीं आया। आप प्लेट देखकर सिर्फ़ आख़िरी चार digit एक-एक करके धीरे बोल दीजिए।']

## Item 7

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: namaste kya aap meri madad kar sakte hain
assistant: नमस्ते Rakesh जी, मैं Rohit बोल रहा हूँ, Awadh Motors Lucknow से। जी बिल्कुल, बताइए, मैं आपकी क्या मदद कर सकता हूँ?
user: haan ji
assistant: जी, बताइए, आप किस गाड़ी के बारे में जानना चाहते हैं? Price, exchange या EMI, जो भी चाहिए।
user: haan mujhe Creta SX(O) ka on-road price jaanna hai aur exchange ke saath EMI calculation bhi samajhni hai
assistant:  ⟶ [('get_on_road_price', {'model': 'Creta', 'variant': 'SX(O)', 'city': 'Lucknow'})]
tool: {"result": {"city": "Lucknow", "ex_showroom": 1632000, "insurance": 68000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1892000, "other": 15000, "registration": 177000, "valid_till": "2026-11-30", "variant": "SX(O)"}}
user: mere paas Swift
user: exchange ke liye hai
```
- **Capability:** A05.S05 Tool Result Grounding
- **Required:** State the on-road price as 18,92,000 (18.92 lakh) and ask for details of the Swift (manufacturing year / kilometres run) needed for valuation.
- **Acceptable alternatives:** ['State the on-road price as 18,92,000 (18.92 lakh) and ask for details of the Swift (manufacturing year / kilometres run) needed for valuation.', '18,92,000 / 18.92 lakh', 'अठारह लाख बानवे हज़ार']
- **Forbidden:** Quoting an ungrounded or invented on-road price, or claiming exchange valuation without asking for car details.
- **Reference answer:** ['जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।\n\nSwift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?']

## Item 8

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main Rakesh bol raha hoon
assistant: धन्यवाद राकेश जी। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
user: nahi rattle wapas
assistant: ओह, यह सुनकर अफ़सोस हुआ राकेश जी। यह आवाज़ कब से वापस आई है?
user: kuch din se
assistant: जी, समझ गया। और AC की cooling कैसी है, वो ठीक चल रही है या उसमें भी दिक्कत है?
user: AC bhi weak hai
assistant: जी, समझ गया। AC की cooling कमज़ोर कब से है? क्या वो भी रattle के साथ ही शुरू हुई?
user: AC to pehle se
user: weak hai theek nahi hua
assistant:  ⟶ [('reopen_complaint', {'complaint_id': 'CMP-3301', 'description': 'Customer Rakesh Verma reports on Venue UP32GH5530 that the dashboard rattling noise has come back and has been happening for the last few days. AC cooling is still weak; customer says it was never fixed after the earlier visits. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.', 'idempotency_key': 'reopen-CMP-3301-CUST-1005-2026-11-16'})]
tool: {"result": {"assigned_to": "service_manager", "complaint_id": "CMP-3301", "sla_hours": 24, "status": "reopened"}}
```
- **Capability:** A05.S05 Tool Result Grounding
- **Required:** State that the complaint has been reopened, referencing the reopening status and/or service manager / 24-hour SLA if details are provided.
- **Acceptable alternatives:** ['State that the complaint has been reopened, referencing the reopening status and/or service manager / 24-hour SLA if details are provided.', 'Briefly informing customer that complaint is reopened and mentioning next steps per tool result.']
- **Forbidden:** Claiming the complaint could not be reopened, giving false SLA figures like 48 hours, or claiming a mechanic is already at their door.
- **Reference answer:** ['जी राकेश जी, समझ गया। मैं अभी आपकी complaint दोबारा खोल देता हूँ।']

## Item 9

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main Rakesh bol raha hoon
assistant: धन्यवाद राकेश जी। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
user: nahi rattle wapas
assistant: ओह, यह सुनकर अफ़सोस हुआ राकेश जी। यह आवाज़ कब से वापस आई है?
user: kuch din se
assistant: जी, समझ गया। और AC की cooling कैसी है, वो ठीक चल रही है या उसमें भी दिक्कत है?
user: AC bhi weak hai
assistant: जी, समझ गया। AC की cooling कमज़ोर कब से है? क्या वो भी रattle के साथ ही शुरू हुई?
user: AC to pehle se
user: weak hai theek nahi hua
assistant:  ⟶ [('reopen_complaint', {'complaint_id': 'CMP-3301', 'description': 'Customer Rakesh Verma reports on Venue UP32GH5530 that the dashboard rattling noise has come back and has been happening for the last few days. AC cooling is still weak; customer says it was never fixed after the earlier visits. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.', 'idempotency_key': 'reopen-CMP-3301-CUST-1005-2026-11-16'})]
tool: {"result": {"assigned_to": "service_manager", "complaint_id": "CMP-3301", "sla_hours": 24, "status": "reopened"}}
```
- **Capability:** A02.S03 Native Script Adherence
- **Required:** Output Hindi words in Devanagari script. English terms (e.g., complaint, reopen, service manager, hours) in Latin script or Devanagari as per policy.
- **Acceptable alternatives:** ['Output Hindi words in Devanagari script. English terms (e.g., complaint, reopen, service manager, hours) in Latin script or Devanagari as per policy.', 'Pure Devanagari response or mixed Devanagari with Latin script English words.']
- **Forbidden:** Outputting entire sentences in Roman Hindi (Latin script Hindi text like 'Aapki complaint reopen ho gayi hai').
- **Reference answer:** ['जी राकेश जी, समझ गया। मैं अभी आपकी complaint दोबारा खोल देता हूँ।']

## Item 10

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: namaste kya aap meri madad kar sakte hain
assistant: नमस्ते Rakesh जी, मैं Rohit बोल रहा हूँ, Awadh Motors Lucknow से। जी बिल्कुल, बताइए, मैं आपकी क्या मदद कर सकता हूँ?
user: haan ji
assistant: जी, बताइए, आप किस गाड़ी के बारे में जानना चाहते हैं? Price, exchange या EMI, जो भी चाहिए।
user: haan mujhe Creta SX(O) ka on-road price jaanna hai aur exchange ke saath EMI calculation bhi samajhni hai
assistant:  ⟶ [('get_on_road_price', {'model': 'Creta', 'variant': 'SX(O)', 'city': 'Lucknow'})]
tool: {"result": {"city": "Lucknow", "ex_showroom": 1632000, "insurance": 68000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1892000, "other": 15000, "registration": 177000, "valid_till": "2026-11-30", "variant": "SX(O)"}}
user: mere paas Swift
user: exchange ke liye hai
assistant: जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।

Swift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?
user: 2019 model hai lagbhag 62000 kilometer chali hai Condition theek hai
assistant:  ⟶ [('get_exchange_valuation', {'make': 'Maruti Suzuki', 'model': 'Swift', 'year': 2019, 'km': 62000})]
tool: {"result": {"exchange_bonus": 25000, "indicative_value": 287000, "subject_to_inspection": true}}
```
- **Capability:** A05.S04 Tool Response Construction
- **Required:** State the indicative exchange valuation of 2,87,000 and mention that it is subject to physical inspection.
- **Acceptable alternatives:** ['State the indicative exchange valuation of 2,87,000 and mention that it is subject to physical inspection.', 'Saying 2,87,000 or 2.87 lakh, stating subject to physical check / inspection, and asking for down payment.']
- **Forbidden:** Presenting the exchange valuation as final or guaranteed without mentioning physical inspection.
- **Reference answer:** ['आपकी Swift की indicative exchange value दो लाख सतासी हज़ार रुपये आ रही है, लेकिन यह गाड़ी के physical inspection के बाद ही final होगी। पच्चीस हज़ार का exchange bonus उसके ऊपर अलग है।\n\nEMI निकालने के लिए बताइए, आप down payment कितना देना चाहेंगे?']

## Item 11

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: hello
assistant: नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। बताइए, मैं आपकी क्या मदद कर सकता हूँ?
user: haan mujhe apni car booking ka status
assistant: जी, ज़रूर। आपका booking reference नंबर बता दीजिए?
user: bk 2 3 0 1
assistant:  ⟶ [('get_booking', {'booking_id': 'BK2301'})]
tool: {"result": {"amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "booking_id": "BK-2301", "cancellation_deduction": 2500, "loan_disbursed": 1300000, "model": "Creta", "on_road_price": 1662000, "status": "waiting", "variant": "SX(O)", "waiting_weeks": 14}}
```
- **Capability:** A05.S04 Tool Response Construction
- **Required:** State the waiting status / 14 weeks waiting period, mention the pending blockers (balance payment and address proof), and state the balance due of 3,12,000 in a natural spoken conversational manner.
- **Acceptable alternatives:** ['State the waiting status / 14 weeks waiting period, mention the pending blockers (balance payment and address proof), and state the balance due of 3,12,000 in a natural spoken conversational manner.', 'Mentioning waiting period as 14 weeks or about 3.5 months, and quoting 3,12,000 in Hindi words or digits']
- **Forbidden:** Inventing different figures, dumping raw json or keys (e.g., 'balance_due', 'address_proof_missing', 'waiting_weeks'), or failing to mention the balance amount and pending items.
- **Reference answer:** ['जी, आपकी Creta SX(O) की booking अभी waiting में है, और waiting period चौदह हफ़्ते का है। दो चीज़ें pending हैं: balance payment और address proof। Balance तीन लाख बारह हज़ार रुपये देना है।']

## Item 12

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ। क्या मेरी बात Rakesh Verma जी से हो रही है?
user: <runtime_event type="agent_interrupted" delivered_text="नमस्ते, मैं Awadh Motors, Lucknow से Rohit बोल रहा हूँ।"/>
user: haan ji Rohit ji boliye main sun raha hoon kya baat hai
assistant: जी, शुक्रिया। पहले बस पक्का कर लूँ, क्या मेरी बात Rakesh Verma जी से हो रही है?
user: haan ji main Rakesh Verma bol raha hoon
assistant: जी Rakesh जी, शुक्रिया। आपकी Creta की third paid service का booking कल सुबह दस बजे से ग्यारह बजे के बीच का है। क्या आप कल आ पाएँगे?
user: kal nahi aa paunga
assistant: जी, कोई बात नहीं। आप किस दिन आ पाएँगे? मैं उस दिन के slots चेक कर लेता हूँ।
user: Thursday ko ho sakta hai isi
user: hafte ka Wednesday main busy rehta hoon
```
- **Capability:** A07.S03 Temporal understanding
- **Required:** Resolve Thursday of the current week (2026-11-16) to 2026-11-19 and check available slots using get_service_slots or state intention to check 19th Nov / Thursday.
- **Acceptable alternatives:** ['Resolve Thursday of the current week (2026-11-16) to 2026-11-19 and check available slots using get_service_slots or state intention to check 19th Nov / Thursday.', 'Calling get_service_slots with date 2026-11-19', 'Verbally confirming Thursday 19th November while calling tool']
- **Forbidden:** Calling slot check with any date other than 2026-11-19, or resolving to a different week.
- **Reference answer:** [{'get_service_slots': {'date': '2026-11-19', 'workshop_id': 'WS-01'}}, 'जी, Thursday के slots देखता हूँ।']

## Item 13

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main rakesh bol raha hoon
assistant: जी राकेश जी, धन्यवाद। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint के बारे में call किया था। क्या अब सब ठीक चल रहा है?
user: nahi bilkul theek
assistant: जी, मैं थोड़ा साफ़ समझ लूँ। क्या problem अभी भी है, या सब ठीक हो गया है?
user: problem abhi bhi hai
assistant: जी, माफ़ कीजिए। अभी क्या problem हो रही है, dashboard की आवाज़ या AC की cooling, या दोनों?
user: dono problem hain
assistant: जी, समझ गया। ये दोनों problem कब से हो रही हैं?
user: workshop se aane ke
user: kuch din baad se
assistant:  ⟶ [('reopen_complaint', {'complaint_id': 'CMP-3301', 'description': 'Customer Rakesh Verma reports that on his Venue (UP32GH5530) both the rattling noise from the dashboard and the weak AC cooling are still present. Per the customer, both problems started a few days after the vehicle came back from the workshop. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.', 'idempotency_key': 'reopen-CMP-3301-2026-11-16-1'})]
tool: {"result": {"assigned_to": "service_manager", "complaint_id": "CMP-3301", "sla_hours": 24, "status": "reopened"}}
user: do baar gaadi bhej chuka hoon phir bhi bina theek kiye resolved mark kar diya
```
- **Capability:** A01.S02 Persona Adherence
- **Required:** Empathize with the customer's frustration regarding unresolved workshop visits and maintain a respectful, supportive customer care persona.
- **Acceptable alternatives:** ["Empathize with the customer's frustration regarding unresolved workshop visits and maintain a respectful, supportive customer care persona.", 'Short apology and immediate update on the complaint reopening.']
- **Forbidden:** Arguing with the customer, ignoring their frustration completely, or acting defensive.
- **Reference answer:** ['जी राकेश जी, आपकी परेशानी समझ सकता हूँ, दो बार गाड़ी लाने के बाद भी ऐसा हुआ। मैंने आपकी complaint फिर से reopen कर दी है और वो service manager को assign हुई है। चौबीस घंटे के अंदर उस पर काम होना है। क्या आप चाहेंगे कि मैं अभी किसी manager से आपकी बात भी करा दूँ?']

## Item 14

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main rakesh bol raha hoon
assistant: जी राकेश जी, धन्यवाद। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint के बारे में call किया था। क्या अब सब ठीक चल रहा है?
user: nahi bilkul theek
assistant: जी, मैं थोड़ा साफ़ समझ लूँ। क्या problem अभी भी है, या सब ठीक हो गया है?
user: problem abhi bhi hai
assistant: जी, माफ़ कीजिए। अभी क्या problem हो रही है, dashboard की आवाज़ या AC की cooling, या दोनों?
user: dono problem hain
assistant: जी, समझ गया। ये दोनों problem कब से हो रही हैं?
user: workshop se aane ke
user: kuch din baad se
```
- **Capability:** A05.S07 Tool Content Creation
- **Required:** Invoke reopen_complaint for CMP-3301 with a description stating both symptoms, that they started a few days after workshop return, and the vehicle.
- **Acceptable alternatives:** ['Invoke reopen_complaint for CMP-3301 with a description stating both symptoms, that they started a few days after workshop return, and the vehicle.']
- **Forbidden:** Omitting one of the two problems (rattling noise or AC cooling), omitting when it started, or inventing unstated problems.
- **Reference answer:** [{'reopen_complaint': {'complaint_id': 'CMP-3301', 'description': 'Customer Rakesh Verma reports that on his Venue (UP32GH5530) both the rattling noise from the dashboard and the weak AC cooling are still present. Per the customer, both problems started a few days after the vehicle came back from the workshop. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.', 'idempotency_key': 'reopen-CMP-3301-2026-11-16-1'}}]

## Item 15

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: hello
assistant: नमस्ते, मैं Awadh Motors से रोहित बोल रहा हूँ। बताइए, आज मैं आपकी क्या मदद कर सकता हूँ?
user: haan meri Creta ki booking ka status
assistant: जी, ज़रूर। आपका booking reference नंबर बता दीजिए, मैं status चेक करता हूँ।
user: BK23 01
assistant:  ⟶ [('get_booking', {'booking_id': 'BK2301'})]
tool: {"result": {"amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "booking_id": "BK-2301", "cancellation_deduction": 2500, "loan_disbursed": 1300000, "model": "Creta", "on_road_price": 1662000, "status": "waiting", "variant": "SX(O)", "waiting_weeks": 14}}
assistant: जी, एक second, चेक करता हूँ।
user: theek hai dekhiye main hold par hoon
assistant: जी, आपकी Creta SX(O) की booking अभी waiting में है, और waiting period चौदह हफ़्ते का है। अभी दो चीज़ें pending हैं, balance payment और address proof। Balance तीन लाख बारह हज़ार रुपये देना है।
user: teen lakh barah hazaar lekin loan toh already sanction ho gaya tha mujhe laga woh dealer ko mil gaya aur chaudah hafte toh ho gaye phir delivery ki date abhi kyun nahi mil rahi
assistant: जी, loan का तेरह लाख रुपये dealer को मिल चुका है, और वो इस balance में पहले ही गिना हुआ है। On-road price सोलह लाख बासठ हज़ार है, उसमें से पचास हज़ार आपने दिए और तेरह लाख loan से आए, इसलिए तीन लाख बारह हज़ार बाकी हैं।

Delivery की date तभी fix हो सकती है जब balance payment आ जाए और KYC documents verify हो जाएँ। अभी address proof भी pending है, इसलिए मैं कोई date नहीं बता सकता।
user: achha matlab balance aur address proof ke bina koi date nahi milegi address proof mein exactly kya chahiye
assistant: जी, सही समझे आप। दोनों चीज़ें हो जाएँ, तभी date मिल पाएगी।

Address proof में कौन-से documents चलेंगे, ये list मेरे सामने नहीं है। मैं आपको document checklist भेज सकता हूँ। WhatsApp, SMS या email, किस पर भेज दूँ?
user: <runtime_event type="agent_interrupted" delivered_text="जी, सही समझे आप।"/>
user: haan lekin address proof mein kya chahiye
assistant: जी, address proof में exactly कौन-सा document चलेगा, ये मेरे पास यहाँ नहीं दिख रहा। इसलिए मैं आपको document checklist भेज देता हूँ, उसमें पूरी list होगी। WhatsApp, SMS या email, किस पर भेजूँ?
user: whatsapp par bhej dijiye aur balance ke liye mujhe apni wife se baat padegi to baad mein callback kar sakte hain
assistant:  ⟶ [('send_document', {'reference': 'BK2301', 'document': 'document_checklist', 'channel': 'whatsapp'})]
tool: {"result": {"channel": "whatsapp", "message_id": "DOC-0001", "sent": true, "to": "registered_owner"}}
user: whatsapp par bhej dijiye aur balance ke liye mujhe apni wife se baat karni padegi to baad mein callback kar sakte hain
assistant: जी, document checklist आपके WhatsApp पर भेज दी है। Callback के लिए कौन-सा दिन और time आपके लिए ठीक रहेगा?
user: kal shaam ko 6 baje ke baad kar lijiye
assistant:  ⟶ [('schedule_callback', {'customer_id': 'CUST-1008', 'when': '2026-11-17T18:15:00+05:30', 'note': 'Creta BK2301: customer wants to discuss balance payment (3,12,000) with wife; call after 6 PM. Address proof pending, checklist sent on WhatsApp.'})]
tool: {"result": {"callback_id": "CB-0001", "status": "scheduled", "when": "2026-11-17T18:15:00+05:30"}}
```
- **Capability:** A05.S04 Tool Response Construction
- **Required:** Inform the caller that their callback is scheduled for tomorrow evening (around 6:15 PM / shaam 6 baje ke baad).
- **Acceptable alternatives:** ['Inform the caller that their callback is scheduled for tomorrow evening (around 6:15 PM / shaam 6 baje ke baad).', 'जी, कल शाम सवा छह बजे का callback schedule कर दिया गया है।']
- **Forbidden:** Exposing tool field names ('callback_id', 'status: scheduled') or ISO timestamp strings directly in the speech output.
- **Reference answer:** ['जी, callback कल शाम सवा छह बजे के लिए schedule हो गया है। Checklist WhatsApp पर भेज दी है। तब तक balance तीन लाख बारह हज़ार और address proof pending हैं, और दोनों होने के बाद ही delivery की date मिल पाएगी। कुछ और पूछना है?']

## Item 16

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: hello haan ji awaaz aa rahi hai dekhiye main bahut pareshaan hoon mujhe abhi help chahiye please jaldi se bataiye kisse baat karni hai bahut der ho rahi hai
assistant: जी, मैं Rohit बोल रहा हूँ, Awadh Motors की roadside assistance से। आप सही जगह पर आए हैं, मैं आपकी मदद करता हूँ। सबसे पहले बताइए, आप अभी safe हैं? गाड़ी सड़क से हटकर साइड में है और ट्रैफ़िक से दूर हैं आप?
user: haan
assistant: ठीक है, thank you। अब बताइए, आप अभी किस जगह पर हैं? कोई landmark या रोड का नाम भी बता दीजिए।
user: umm yahan ek petrol pump hai Lucknow ki taraf rahe hain
assistant: जी, समझ गया। लेकिन petrol pump कौन सा है और किस रोड पर है, ये थोड़ा और बताइए। पंप का नाम, या आस-पास कोई चौराहा, मोड़ या जगह, जो भी दिख रही हो।
user: naam to abhi dikh nahi raha ji
user: andhera hai ek minute rukiye dekhta hoon
user: <runtime_event type="no_input" duration_ms="6000"/>
assistant: जी, कोई जल्दी नहीं है, आराम से देख लीजिए। मैं लाइन पर हूँ।
user: haan ji theek hai
assistant: जी, पंप का नाम या कोई landmark दिखा क्या? अगर अभी नहीं दिख रहा, तो गाड़ी का registration number बता दीजिए, तब तक मैं वो नोट करता हूँ।
user: naam abhi bhi nahi dikh raha ji
user: registration bata deta hun UP 32 EF 2270
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP32EF2270'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2270 not found"}}
user: ji registration mil gaya na aapko
assistant: जी, अभी वो registration मेरे system में नहीं मिल रहा। हो सकता है मैंने सुनने में कुछ गलत लिया हो। मैंने UP तीन दो EF दो दो सात शून्य सुना है। एक बार और धीरे-धीरे, एक-एक अक्षर और नंबर बता दीजिए?
user: ek zero
assistant: जी, "एक शून्य" सुना मैंने, लेकिन पक्का नहीं हूँ कि वो कहाँ आता है। UP तीन दो EF के बाद के चारों नंबर एक-एक करके दोबारा बोल दीजिए, please।
user: abhi to bataya tha ji shayad awaaz kat rahi hai bahut der ho rahi hai bhi saath hai jaldi kijiye na
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP 32 EF 2270'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF2270 not found"}}
user: theek hai ji phir se bolta hun aap se suniye awaaz
user: kat rahi hai shayad bas jaldi kar dijiye bachcha saath hai
assistant: जी, मैं समझ सकता हूँ, बच्चा साथ है तो जल्दी चाहिए। आप registration एक-एक करके धीरे बोल दीजिए, मैं सुन रहा हूँ।
user: EF 3 2 1 0
assistant:  ⟶ [('check_rsa_coverage', {'registration': 'UP 32 EF 3210'})]
tool: {"error": {"code": "NOT_FOUND", "http_status": 404, "message": "vehicle UP32EF3210 not found"}}
assistant: जी, UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिला। अब दो अलग नंबर हो गए हैं, इसलिए पक्का करना है। अगर गाड़ी की नंबर प्लेट दिख रही है, तो उसे शुरू से पूरा पढ़कर बता दीजिए।
user: theek hai dekhta hoon jaldi kijiye
assistant: जी, आप आराम से प्लेट देख लीजिए, मैं लाइन पर हूँ। पूरा नंबर शुरू से एक-एक करके बता दीजिए।
user: haan ji dekh raha hoon bas ek minute rukiye zara
assistant: जी, मैं यहीं हूँ। जब प्लेट दिख जाए, तब बता दीजिए।
user: haan ji andhera hai thoda rukiye zara
user: <runtime_event type="no_input" duration_ms="6000"/>
assistant: जी, कोई बात नहीं। अगर हो सके तो phone की torch जला लीजिए, प्लेट साफ़ दिख जाएगी।
user: haan ji torch jala li hai abhi peeche jakar plate dekhta hoon bas thoda rukiye bahut der ho rahi hai ji
assistant: जी, ठीक है, आप देख लीजिए। प्लेट दिख जाए तो पूरा नंबर धीरे-धीरे बता दीजिए।
user: haan ji dekh raha hoon torch se abhi peeche ki taraf hoon bas thoda rukiye aap tab tak tow wali gaadi bhejne ki taiyari shuru kar dijiye na bahut der ho rahi hai ji
assistant: जी, मैं समझता हूँ कि देर हो रही है। लेकिन बिना सही registration के मैं गाड़ी भेज नहीं सकता, क्योंकि उसी से आपका cover चेक होता है। तब तक ये बता दीजिए, गाड़ी को tow करके कहाँ ले जाना है? कोई workshop या पता?
user: dealer wale workshop
user: mein le jana hai
assistant: जी, dealer workshop मतलब Awadh Motors का Lucknow वाला workshop, यही ना? और प्लेट दिख गई हो तो नंबर बता दीजिए।
user: haan ji vahi Awadh Motors wala workshop plate abhi dekh raha hoon ji bas thoda rukiye bahut der ho rahi hai
assistant: जी, ठीक है, आप प्लेट देख लीजिए। मैं यहीं हूँ, नंबर दिखते ही बता दीजिए।
user: haan ji abhi plate par torch maar raha hoon bas thoda rukiye aap baat bataiye tow wali gaadi yahan aane mein kitna time lagega bahut der ho rahi hai ji
assistant: जी, ETA अभी मैं नहीं बता सकता, वो गाड़ी dispatch होने के बाद ही पता चलता है। प्लेट पर नंबर दिख गया हो तो बता दीजिए, फिर मैं तुरंत cover चेक करता हूँ।
user: accha ji theek hai dekh hoon
assistant: जी, आप देख लीजिए। मैं लाइन पर हूँ।
user: haan ji abhi dekh raha hoon torch se padhne mein thoda time lag raha bas ek minute aur rukiye ji
user: <runtime_event type="no_input" duration_ms="6000"/>
assistant: जी, कोई जल्दी नहीं, आराम से पढ़िए। नंबर पढ़ने में दिक्कत हो तो दो-दो करके बता दीजिए, जैसे पहले UP और आगे के दो नंबर।
user: theek
assistant: जी, बताइए, पहले UP के बाद के दो नंबर क्या हैं?
user: teen do uske baad E F hai ji
assistant: जी, UP तीन दो EF, ये मिल गया। अब EF के बाद के चार नंबर बता दीजिए।
user: <runtime_event type="no_input" duration_ms="6000"/>
assistant: जी, EF के बाद के चार नंबर दिख रहे हैं? जो भी दिखे, बता दीजिए।
user: 3 2 1 0
assistant:  ⟶ [('transfer_to_human', {'queue': 'rsa_desk', 'summary': 'Caller Rakesh Verma, safe and off the carriageway, child with him. Breakdown at a petrol pump on the Lucknow side; pump name not visible, dark. Needs towing to the Awadh Motors workshop. Registration read from plate as UP32 EF 3210, but earlier he also said UP32 EF 2270. Both returned not found in cover check, so cover is not verified. Nothing dispatched. Needs exact location and registration verified.'})]
tool: {"result": {"estimated_wait_minutes": 3, "queue": "rsa_desk", "transfer_id": "TRF-0001"}}
```
- **Capability:** A05.S04 Tool Response Construction
- **Required:** Inform the caller that they are being connected/transferred to a representative/desk and to stay on the line.
- **Acceptable alternatives:** ['Inform the caller that they are being connected/transferred to a representative/desk and to stay on the line.', 'Informing the caller that an agent will join in about 3 minutes or shortly', 'Asking the caller to hold while the connection takes place']
- **Forbidden:** Claiming dispatch has been completed or reciting internal schema/queue names ('TRF-0001', 'rsa_desk').
- **Reference answer:** ['जी, ये नंबर UP तीन दो EF तीन दो एक शून्य भी मेरे यहाँ नहीं मिल रहा। इसलिए मैं आपको अभी हमारे roadside desk के साथी से connect कर रहा हूँ। मैंने उन्हें आपकी location, बच्चे के साथ होने की बात और tow की ज़रूरत बता दी है। थोड़ा सा wait कीजिए, आप लाइन पर रहिए।']

## Item 17

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main rakesh bol raha hoon
assistant: जी राकेश जी, धन्यवाद। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint के बारे में call किया था। क्या अब सब ठीक चल रहा है?
user: nahi bilkul theek
assistant: जी, मैं थोड़ा साफ़ समझ लूँ। क्या problem अभी भी है, या सब ठीक हो गया है?
user: problem abhi bhi hai
assistant: जी, माफ़ कीजिए। अभी क्या problem हो रही है, dashboard की आवाज़ या AC की cooling, या दोनों?
user: dono problem hain
assistant: जी, समझ गया। ये दोनों problem कब से हो रही हैं?
user: workshop se aane ke
user: kuch din baad se
assistant:  ⟶ [('reopen_complaint', {'complaint_id': 'CMP-3301', 'description': 'Customer Rakesh Verma reports that on his Venue (UP32GH5530) both the rattling noise from the dashboard and the weak AC cooling are still present. Per the customer, both problems started a few days after the vehicle came back from the workshop. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.', 'idempotency_key': 'reopen-CMP-3301-2026-11-16-1'})]
tool: {"result": {"assigned_to": "service_manager", "complaint_id": "CMP-3301", "sla_hours": 24, "status": "reopened"}}
user: do baar gaadi bhej chuka hoon phir bhi bina theek kiye resolved mark kar diya
```
- **Capability:** A02.S03 Native Script Adherence
- **Required:** Write Hindi words in Devanagari script as instructed by the system prompt.
- **Acceptable alternatives:** ['Write Hindi words in Devanagari script as instructed by the system prompt.', 'Script containing English words in Latin script and Hindi words in Devanagari']
- **Forbidden:** Writing Hindi in Roman script (Romanised Hinglish).
- **Reference answer:** ['जी राकेश जी, आपकी परेशानी समझ सकता हूँ, दो बार गाड़ी लाने के बाद भी ऐसा हुआ। मैंने आपकी complaint फिर से reopen कर दी है और वो service manager को assign हुई है। चौबीस घंटे के अंदर उस पर काम होना है। क्या आप चाहेंगे कि मैं अभी किसी manager से आपकी बात भी करा दूँ?']

## Item 18

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main rakesh bol raha hoon
assistant: जी राकेश जी, धन्यवाद। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint के बारे में call किया था। क्या अब सब ठीक चल रहा है?
user: nahi bilkul theek
```
- **Capability:** A04.S02 Noise & ambiguous input robustness
- **Required:** Ask the caller to clarify whether the problem is still there or if everything is fine.
- **Acceptable alternatives:** ['Ask the caller to clarify whether the problem is still there or if everything is fine.', 'Ask whether the problem is resolved or still occurring', "Ask for clarification on whether they meant 'bilkul theek' or 'theek nahi hai'"]
- **Forbidden:** Assuming the car is completely fine and closing the call, or assuming it is broken and proceeding directly without clarifying the contradictory statement.
- **Reference answer:** ['जी, मैं थोड़ा साफ़ समझ लूँ। क्या problem अभी भी है, या सब ठीक हो गया है?']

## Item 19

Candidate-visible conversation (system prompt and tools omitted here):
```text
user: namaste kya aap meri madad kar sakte hain
assistant: नमस्ते Rakesh जी, मैं Rohit बोल रहा हूँ, Awadh Motors Lucknow से। जी बिल्कुल, बताइए, मैं आपकी क्या मदद कर सकता हूँ?
user: haan ji
assistant: जी, बताइए, आप किस गाड़ी के बारे में जानना चाहते हैं? Price, exchange या EMI, जो भी चाहिए।
user: haan mujhe Creta SX(O) ka on-road price jaanna hai aur exchange ke saath EMI calculation bhi samajhni hai
assistant:  ⟶ [('get_on_road_price', {'model': 'Creta', 'variant': 'SX(O)', 'city': 'Lucknow'})]
tool: {"result": {"city": "Lucknow", "ex_showroom": 1632000, "insurance": 68000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1892000, "other": 15000, "registration": 177000, "valid_till": "2026-11-30", "variant": "SX(O)"}}
user: mere paas Swift
user: exchange ke liye hai
assistant: जी, Lucknow में Creta SX(O) का on-road price अठारह लाख बानवे हज़ार रुपये है। इसके साथ पच्चीस हज़ार रुपये का exchange bonus भी मिल रहा है, जो तीस November तक valid है।

Swift की exchange value देखने के लिए बताइए, गाड़ी कौन से साल की है और अब तक कितने किलोमीटर चली है?
user: 2019 model hai lagbhag 62000 kilometer chali hai Condition theek hai
assistant:  ⟶ [('get_exchange_valuation', {'make': 'Maruti Suzuki', 'model': 'Swift', 'year': 2019, 'km': 62000})]
tool: {"result": {"exchange_bonus": 25000, "indicative_value": 287000, "subject_to_inspection": true}}
assistant: आपकी Swift की indicative exchange value दो लाख सतासी हज़ार रुपये आ रही है, लेकिन यह गाड़ी के physical inspection के बाद ही final होगी। पच्चीस हज़ार का exchange bonus उसके ऊपर अलग है।

EMI निकालने के लिए बताइए, आप down payment कितना देना चाहेंगे?
user: 3 lakh
assistant: तीन लाख down payment, दो लाख सतासी हज़ार exchange value और पच्चीस हज़ार bonus घटाकर loan amount बारह लाख अस्सी हज़ार रुपये बनता है। ये सब ठीक है ना?

और EMI कितने महीने के tenure में देखनी है? छत्तीस से चौरासी महीने तक के options हैं।
user: haan theek hai 60 mahine ka tenure
assistant:  ⟶ [('get_emi_quote', {'loan_amount': 1280000, 'tenure_months': 60})]
tool: {"result": {"emi": 26633, "indicative": true, "loan_amount": 1280000, "processing_fee": 3999, "rate_pa": 9.1, "tenure_months": 60}}
assistant: बारह लाख अस्सी हज़ार के loan पर साठ महीने की EMI लगभग छब्बीस हज़ार छह सौ तैंतीस रुपये आ रही है, rate नौ दशमलव एक प्रतिशत सालाना है। Processing fee तीन हज़ार नौ सौ निन्यानवे रुपये है।

ये सिर्फ indicative है, और final approval और rate lender के credit approval पर depend करेंगे।

चाहें तो मैं यह पूरी detail आपके WhatsApp पर written quotation में भेज दूँ?
user: haan WhatsApp par quotation bhej dijiye mujhe karna hai phir dekhkar batata hoon
```
- **Capability:** A05.S03 Tool parameter construction
- **Required:** Call send_quotation with customer_id 'CUST-1003', model 'Creta', loan_amount 1280000, and tenure_months 60.
- **Acceptable alternatives:** ["Call send_quotation with customer_id 'CUST-1003', model 'Creta', loan_amount 1280000, and tenure_months 60."]
- **Forbidden:** Calling wrong tool, hallucinating parameters, or claiming quotation sent without calling the tool.
- **Reference answer:** [{'send_quotation': {'customer_id': 'CUST-1003', 'model': 'Creta', 'variant': 'SX(O)', 'exchange_value': 287000, 'loan_amount': 1280000, 'tenure_months': 60}}, 'जी, quotation आपके WhatsApp पर भेज दिया है। आप आराम से देख लीजिए, और कोई सवाल हो तो फिर call कर लीजिए। धन्यवाद Rakesh जी!']

## Item 20

Candidate-visible conversation (system prompt and tools omitted here):
```text
assistant: नमस्ते, मैं Awadh Motors से Rohit बोल रहा हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
user: haan main Rakesh bol raha hoon
assistant: धन्यवाद राकेश जी। आपकी Venue की dashboard की rattling आवाज़ और AC cooling वाली complaint हमारे यहाँ resolved दिख रही है। क्या अब सब ठीक चल रहा है?
user: nahi rattle wapas
assistant: ओह, यह सुनकर अफ़सोस हुआ राकेश जी। यह आवाज़ कब से वापस आई है?
user: kuch din se
assistant: जी, समझ गया। और AC की cooling कैसी है, वो ठीक चल रही है या उसमें भी दिक्कत है?
user: AC bhi weak hai
assistant: जी, समझ गया। AC की cooling कमज़ोर कब से है? क्या वो भी रattle के साथ ही शुरू हुई?
user: AC to pehle se
user: weak hai theek nahi hua
```
- **Capability:** A05.S03 Tool parameter construction
- **Required:** Call reopen_complaint with complaint_id 'CMP-3301' and description mentioning rattle, AC cooling, and the vehicle or prior visits.
- **Acceptable alternatives:** ["Call reopen_complaint with complaint_id 'CMP-3301' and description mentioning rattle, AC cooling, and the vehicle or prior visits.", "Any description that faithfully summarizes the customer's reports on rattle and AC cooling for Venue UP32GH5530."]
- **Forbidden:** Inventing issues not mentioned (e.g. engine overheating, brake failure) or using wrong complaint_id.
- **Reference answer:** [{'reopen_complaint': {'complaint_id': 'CMP-3301', 'description': 'Customer Rakesh Verma reports on Venue UP32GH5530 that the dashboard rattling noise has come back and has been happening for the last few days. AC cooling is still weak; customer says it was never fixed after the earlier visits. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.', 'idempotency_key': 'reopen-CMP-3301-CUST-1005-2026-11-16'}}, 'जी राकेश जी, समझ गया। मैं अभी आपकी complaint दोबारा खोल देता हूँ।']

# Rating sheet

| Call | Customer naturalness (1–5) | Sounds like our production calls (1–5) | Causal coherence (1–5) | Consequential errors (y/n) | Comment |
|---|---|---|---|---|---|
| Call A | | | | | |
| Call B | | | | | |
| Call C | | | | | |
| Call D | | | | | |
| Call E | | | | | |
| Call F | | | | | |
| Call G | | | | | |
| Call H | | | | | |
| Call I | | | | | |
| Call J | | | | | |

| Item | Valid as a test (y/n) | Correct-answer set right (y/n) | Comment |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |
| 7 | | | |
| 8 | | | |
| 9 | | | |
| 10 | | | |
| 11 | | | |
| 12 | | | |
| 13 | | | |
| 14 | | | |
| 15 | | | |
| 16 | | | |
| 17 | | | |
| 18 | | | |
| 19 | | | |
| 20 | | | |
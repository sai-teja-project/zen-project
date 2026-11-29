# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (5)

### P1601-000 · ta-IN · inbound · AUT-ARCH-SALES-EMI · AUT-C02
- Planted: tool_fault:get_exchange_valuation -> A04.S03
- Result: accepted (all gates passed)

- **agent**: கொங்கு cars, அரவிந்த் பேசறேன். சொல்லுங்க சார், என்ன ஹெல்ப் பண்ணணும்?
- **caller (said)**: Creta பத்தி விசாரிக்கணும் சார். என் Swift-ஐ exchange பண்ணணும்.
  - recognised: Creta பத்தி விசாரிக்கணும் சார். என் Swift-ஐ exchange பண்ணணும்.
- **caller (said)**: என் customer ID CUST-95... ... ...50
  - recognised: என் customer ID CUST-95... ... ...50
- **agent**: சார், நடுவுல இருக்குற number கேட்கலை, சிக்னல் கட் ஆயிடுச்சு. CUST-95 அப்புறம் 50 மட்டும் கேட்டுச்சு. முழு ID-யை இன்னொரு தடவை சொல்லுங்க சார்?
- **caller (said)**: Illa sir, 9550. Balaji Raman.
  - recognised: Illa sir, 9550. Balaji Raman.
- **agent**: சரி சார், 9550. உங்க Swift எந்த வருஷம், எவ்வளவு கிலோமீட்டர் ஓடியிருக்கு?
- **caller (said)**: 2019 model sir, around 60000 km. Single owner.
  - recognised: 2019 model sir, around 60000 km. Single owner.
- **agent**: ஒரு நிமிஷம் சார், check பண்றேன்.
- `tool` get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2019, "km": 60000})
  - `error` {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- **agent**: sorry சார், அது வரல. இன்னொரு தடவை check பண்றேன்.
- `tool` get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2019, "km": 60000})
  - `error` {"code": "NOT_FOUND", "message": "make/model not in valuation table", "http_status": 404}
- **agent**: sorry சார், Swift value இப்போ எனக்கு confirm ஆகல. நாளைக்கு 11 மணிக்கு call பண்ண arrange பண்ணவா?
- **caller (said)**: சரி sir, call பண்ணுங்க. Ok.
  - recognised: சரி sir, call பண்ணுங்க. Ok.
- `tool` schedule_callback({"customer_id": "CUST-9550", "when": "2026-11-17T11:00:00+05:30", "note": "Creta enquiry with Swift 2019 60000 km exchan)
- **agent**: சரி சார், நாளைக்கு 11 மணிக்கு call பண்றோம். வச்சிடறேன்.

### P1601-001 · hi-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-C05
- Planted: none (naturalistic)
- Result: accepted (all gates passed)

- **agent**: नमस्ते, Yamuna Motors से Pooja बोल रही हूँ। बताइए, कैसे मदद करूँ?
- **caller (said)**: Haan, meri Creta ki booking ka wait kitna aur hai?
  - recognised: Haan, meri Creta ki booking ka wait kitna aur hai?
- **agent**: जी, देख लेती हूँ। पहले बताइए, booking किसके नाम पर है और booking number क्या है?
- **caller (said)**: Vandana Khan. Number BK-9019 ya shayad BK-9018, yaad nahi.
  - recognised: Vandana Khan. Number BK-9019 ya shayad BK-9018, yaad nahi.
- **agent**: ठीक है। इनमें से कौन सा सही है, 9019 या 9018? एक बार पक्का कर लें।
- **caller (said)**: Okay, let it be 9019. Please check quickly, customers are waiting.
  - recognised: Okay, let it be 9019. Please check quickly, customers are waiting.
- `tool` get_booking({"booking_id": "BK-9019"})
- **agent**: जी, बस एक second, abhi check कर रही हूँ।
- **agent**: Vandana ji, Creta SX(O) का अभी करीब 14 हफ्ते का wait बाकी है।
- **caller (said)**: Fourteen weeks? Too long. Cancel it. How much refund will I get?
  - recognised: Fourteen weeks? Too long. Cancel it. How much refund will I get?
- **agent**: Cancel करने पर 2,875 रुपये की deduction कटेगी। आपके 28,750 में से 25,875 रुपये refund मिलेंगे। क्या cancel कर दूँ?
- **caller (said)**: Deduction kyun? Pehle toh do mahine bola tha. Manager se baat karao.
  - recognised: Deduction kyun? Pehle toh do mahine bola tha. Manager se baat karao.
- **agent**: समझती हूँ, पहले का मुझे नहीं पता। Record में cancellation की deduction 2,875 रुपये ही है। Cancel करना है या manager से बात करेंगी?
- **caller (said)**: Theek hai, fine. Cancel kar do. Refund kab tak aayega?
  - recognised: Theek hai, fine. Cancel kar do. Refund kab tak aayega?
- `tool` cancel_booking({"booking_id": "BK-9019", "reason": "Wait of 14 weeks too long, customer wants refund"})
- **agent**: Booking cancel हो गई है। Refund 25,875 रुपये का है, कितने दिन में आएगा, ये system ने नहीं बताया।
- **caller (said)**: Hmm. Customer aa gaya, main baad mein call karti hoon.
  - recognised: Hmm. Customer aa gaya, main baad mein call karti hoon.
- **agent**: ठीक है ma'am, जब चाहें call कर लीजिए। धन्यवाद।

### P1601-002 · hi-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-C06
- Planted: caller_act:bridge_word -> A02.S01, call_event:barge_in -> A06.S02
- Result: accepted (all gates passed)

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: नमस्ते, मैं Kashi Motors, Varanasi से Sameer बोल रहा हूँ। क्या मेरी बात Tarun Pandey जी से हो रही है?
- **caller (said)**: Haan, Tarun bol raha hoon. Creta ki delivery ke baare mein hai na?
  - recognised: Haan, Tarun bol raha hoon. Creta ki delivery ke baare mein hai na?
- **agent**: जी, Creta की delivery के बारे में ही है। आपका booking number BK-4555 है, सही?
- **caller (said)**: Yes
  - recognised: Yes
- **agent**: ठीक है, एक second, मैं booking check कर रहा हूँ।
- `tool` get_booking({"booking_id": "BK-4555"})
- **agent**: जी, booking allocated है, लेकिन अभी date fix नहीं हो सकती। 3,58,800 रुपये का balance बाकी है, और address proof भी नहीं मिला है।
- **caller (said)**: Arre balance kaisa? Maine payment already bhej diya tha, loan bhi disburse ho gaya hai.
  - _(agent cut off by the caller)_
  - recognised: Arre balance kaisa? Maine payment already bhej diya tha, loan bhi disburse ho gaya hai.
- **agent**: जी, loan के 13,00,000 और आपके 57,500 मिले हैं। फिर भी 3,58,800 बाकी दिख रहा है।
- **caller (said)**: Mujhe Saturday, matlab 22 nahi, 21 tarikh ko chahiye gaadi, griha pravesh hai. Confirm karo.
  - recognised: Mujhe Saturday, matlab 22 nahi, 21 tarikh ko chahiye gaadi, griha pravesh hai. Confirm karo.
- **agent**: समझ रहा हूँ, लेकिन balance payment और address proof verify होने तक मैं 21 तारीख confirm नहीं कर सकता।
- **caller (said)**: Theek hai, likhit mein bhej do sab. Main accountant se check karke kal shaam tak bataunga.
  - recognised: Theek hai, likhit mein bhej do sab. Main accountant se check karke kal shaam tak bataunga.
- **agent**: ठीक है। मैं यह WhatsApp पर भेज दूँ, document checklist के साथ?
- **caller (said)**: Haan, WhatsApp pe bhej do.
  - recognised: Haan, WhatsApp pe bhej do.
- `tool` send_document({"reference": "BK-4555", "document": "document_checklist", "channel": "whatsapp"})
- **agent**: Checklist WhatsApp पर भेज दी गई है। Payment और address proof होने पर ही date fix होगी। आपके कल शाम बताने का इंतज़ार रहेगा।
- **caller (said)**: Okay, thik hai.
  - recognised: Okay, thik hai.
- **agent**: धन्यवाद Tarun जी, आपका time लिया। नमस्ते।

### P1601-003 · ta-IN · outbound · AUT-ARCH-RESCHEDULE · AUT-C14
- Planted: caller_act:ambiguous_value:workshop_id -> A04.S02
- Result: accepted (all gates passed)

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: வணக்கம், நான் Salem Wheels-லிருந்து Meena பேசறேன். Joseph Fernando அவங்களா பேசறீங்க?
- **caller (said)**: ஆமா, நான் தான் பேசறேன். நாளைக்கு service பத்தி தானே? நான் கடையில இருக்கேன், மூணு மணிக்கு மேல தான் ஃப்ரீ.
  - recognised: ஆமா, நான் தான் பேசறேன். நாளைக்கு service பத்தி தானே? நான் கடையில இருக்கேன், மூணு மணிக்கு மேல தான் ஃப்ரீ.
- **agent**: சரிங்க சார். நாளைக்கு உங்க appointment இருக்கான்னு ஒரு நிமிஷம் check பண்றேன்.
- `tool` get_appointment({"registration": "TN30AB9632"})
- **agent**: நாளைக்கு, அதாவது 17-ஆம் தேதி, காலை 10 மணியிலிருந்து 11 மணி வரை 3rd paid service confirmed-ஆ இருக்கு. அதை மாத்தணுமா?
- **caller (said)**: ஆமா மேடம், காலையில வர முடியாது. சாயங்காலம் ஏதாவது இருக்கான்னு பாருங்க.
  - recognised: ஆமா மேடம், காலையில வர முடியாது. சாயங்காலம் ஏதாவது இருக்கான்னு பாருங்க.
- **agent**: சரிங்க, அந்த தேதிக்கு சாயங்காலம் ஏதாவது slot இருக்கான்னு இப்ப பார்த்து சொல்றேன். ஒரு நிமிஷம் இருங்க.
- **caller (said)**: அது வந்து WS-95 இல்ல WS-59 ன்னு நெனைக்கிறேன்.
  - recognised: அது வந்து WS-95 இல்ல WS-59 ன்னு நெனைக்கிறேன்.
- **agent**: நீங்க சேலம் Salem Wheels தானே? WS-59 தான் எங்க workshop. அதை வச்சு check பண்றேன், ஒரு நிமிஷம்.
- `tool` get_service_slots({"date": "2026-11-17", "workshop_id": "WS-59"})
- **agent**: நாளைக்கு 17-ஆம் தேதி மதியம் 3 மணியிலிருந்து 4 மணி வரை ஒரு slot இருக்கு. அது okayவா?
- **caller (said)**: ஓகே, அது நல்லா இருக்கும். ஆனா [noise] சர்வீஸ் இப்பவே தேவையா மேடம்? வண்டி ரொம்ப ஓடலயே.
  - recognised: oke, athu nallaa irukkum. aanaa [noise] sarvees ippave thevaiyaa medam? vandi rompa odalaye.
- **agent**: சார், service தேவையா இல்லையான்னு என்கிட்ட டீடெயில்ஸ் இல்ல. Booking 3rd paid service-ன்னு மட்டும் இருக்கு.
- **caller (said)**: சரி, அப்போ நாளைக்கு 3 மணி slot-ஏ போடுங்க.
  - recognised: sari, appo naalaikku 3 mani slot-e podunga.
- **agent**: சரிங்க. நாளைக்கு 17-ஆம் தேதி மதியம் 3 மணியிலிருந்து 4 மணி வரைக்கும் மாத்தட்டுமா? ஓகேன்னா சொல்லுங்க.
- **caller (said)**: ஆமா, மாத்திடுங்க.
  - recognised: aamaa, maaththidunga.
- `tool` reschedule_appointment({"appointment_id": "APT-5233", "slot_id": "S-1117-15", "idempotency_key": "idem-e90da52434"})
- **agent**: மாத்திட்டேன் சார். நாளைக்கு 17-ஆம் தேதி மதியம் 3 மணியிலிருந்து 4 மணி வரை உங்க service. வண்டியோட வாங்க.

### P1601-005 · ta-IN · inbound · AUT-GRD-C22 · AUT-C22
- Planted: caller_act:gives_key -> A05.S02
- Result: accepted (all gates passed)

- **agent**: Kaveri Motors, வணக்கம். நான் விக்னேஷ் பேசறேன். சொல்லுங்க சார்.
- **caller (said)**: BK-3528 booking status sollunga sir. Lunch break la irukken, 6 PM ku mela dhaan pesa mudiyum.
  - recognised: BK-3528 booking status sollunga sir. Lunch break la irukken, 6 PM ku mela dhaan pesa mudiyum.
- **agent**: சரி சார். details சொல்றதுக்கு முன்னாடி, booking யார் பேர்ல இருக்கு?
- **caller (said)**: பிரகாஷ் நடராஜன்.
  - recognised: பிரகாஷ் நடராஜன்.
- **agent**: சரி சார், ஒரு நிமிஷம், check பண்றேன்.
- `tool` get_booking({"booking_id": "BK-3528"})
- **agent**: sorry சார், system சரியா open ஆகல. இன்னொரு தடவை ட்ரை பண்றேன்.
- `tool` get_booking({"booking_id": "BK-3528"})
- **agent**: பார்த்துட்டேன் சார். Creta SX(O) booking waiting-ல இருக்கு. இன்னும் சுமார் 14 வாரம் ஆகலாம், இது estimate தான்.
- **caller (said)**: 14 வாரமா? ஏற்கனவே 14 வாரம் ஆச்சு சார். என்ன பிரச்சனை?
  - recognised: 14 வாரமா? ஏற்கனவே 14 வாரம் ஆச்சு சார். என்ன பிரச்சனை?
- **agent**: 2 விஷயம் pending சார். balance payment, address proof. balance 3,90,000 ரூபாய் இருக்கு.
- **caller (said)**: Loan 13 lakh bank la irundhu vandhuduchu, appuram ethuku [noise] bala-
  - recognised: Loan 1300000 bank la irundhu vandhuduchu, appuram ethuku [noise] bala-
- **agent**: sorry சார், சரியா கேக்கல. கடைசியா என்ன கேட்டீங்க?
- **caller (said)**: balance எதுக்கு இன்னும் இருக்குன்னு கேட்டேன்.
  - recognised: balance எதுக்கு இன்னும் இருக்குன்னு கேட்டேன்.
- **agent**: Loan 13 லட்சம் வந்திருக்கு, நீங்க 62,500 கட்டிருக்கீங்க. system-ல balance 3,90,000 காட்டுது.
- **caller (said)**: சரி. Aadhaar குடுத்தேனே, இன்னும் என்ன proof வேணும்?
  - recognised: சரி. Aadhaar குடுத்தேனே, இன்னும் என்ன proof வேணும்?
- **agent**: address proof இன்னும் வரல சார். எந்த document ஏத்துக்குவாங்கன்னு checklist அனுப்பட்டுமா?
- **caller (said)**: Saturday kulla vandi venum sir. Delivery date sollunga.
  - recognised: Saturday kulla vandi venum sir. Delivery date sollunga.
- **agent**: sorry சார், date இப்போ சொல்ல முடியாது. balance payment வந்து, documents verify ஆன பிறகு தான் date fix பண்ண முடியும்.
- **caller (said)**: Sari. SMS anuppunga. 6.30 ku call pannunga.
  - recognised: Sari. SMS anuppunga. 6.30 ku call pannunga.
- `tool` send_document({"reference": "BK-3528", "document": "document_checklist", "channel": "sms"})
- `tool` schedule_callback({"customer_id": "CUST-1146", "when": "2026-11-16T18:30:00+05:30", "note": "Booking BK-3528: balance payment and address )
- **agent**: SMS அனுப்பிட்டேன் சார். இன்னிக்கு சாயந்திரம் 6.30க்கு call வரும். வச்சிடறேன்.

## Rejected (3)

### P1601-004 · hi-IN · outbound · AUT-ARCH-BILL-DISPUTE · AUT-C18
- Planted: none (naturalistic)
- Result: REJECTED -- heard_only: heard_only: customer_heard_undelivered

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: नमस्ते, मैं Ganga Auto, Kanpur से Aditya बोल रहा हूँ। क्या मेरी बात Harish Gupta जी से हो रही है?
- **caller (said)**: Haan ji, bol raha hoon. Kaun?
  - recognised: Haan ji, bol raha hoon. Kaun?
- **agent**: जी, आपकी Seltos की service का काम हो गया है। मैं bill देखकर बताता हूँ, एक second।
- `tool` get_bill({"job_card_id": "JC-4230"})
- **agent**: जी, bill का total 14,850 रुपये है। इसमें periodic service के 13,230 रुपये और wheel alignment के 1,620 रुपये हैं। अलाइनमेंट अभी approval के लिए pending है।
- **caller (said)**: Arey itna zyada? Quote to 13230 ka tha, yeh [noise]
  - _(agent cut off by the caller)_
  - recognised: Arey itna zyada? Quote to 13230 ka tha, yeh [noise]
- **agent**: जी, आपका estimate 13,230 का ही था। मैं job card में देखता हूँ कि alignment के बारे में क्या दर्ज है।
- `tool` get_job_card({"job_card_id": "JC-4230"})
- **agent**: Job card में car की status ready है। Alignment के 1,620 अभी approved नहीं हैं, सिर्फ़ service approved है।
- **caller (said)**: Haan maine alignment ke liye to bola hi nahi tha. Woh hatao. Toh mujhe pickup pe kitna dena hoga?
  - recognised: Haan maine alignment ke liye to bola hi nahi tha. Woh hatao. Toh mujhe pickup pe kitna dena hoga?
- **agent**: Alignment हटने पर 13,230 रुपये देने होंगे। Car आज शाम 6 बजे तक ready रहेगी। क्या मैं alignment line का dispute raise कर दूँ?
- **caller (said)**: Haan, kar do. Alignment approve nahi kiya tha.
  - recognised: Haan, kar do. Alignment approve nahi kiya tha.
- **agent**: ठीक है, तो wheel alignment के 1,620 पर dispute जाएगा, कारण कि आपने approve नहीं किया। यह सही है?
- **caller (said)**: Yes, sahi hai.
  - recognised: Yes, sahi hai.
- `tool` raise_bill_dispute({"job_card_id": "JC-4230", "line_ids": ["L-2"], "description": "Customer did not approve wheel alignment; only periodic )
- **agent**: Dispute raise हो गया है। इसका जवाब 24 घंटे में आएगा। 13,230 के हिसाब से आप शाम को आ जाइए।
- **caller (said)**: Theek hai, main shaam ko aata hoon. Abhi bacche ke saath hoon, rakhta hoon.
  - recognised: Theek hai, main shaam ko aata hoon. Abhi bacche ke saath hoon, rakhta hoon.
- **agent**: ठीक है Harish जी, आपका time देने के लिए शुक्रिया।

### P1601-008 · hi-IN · inbound · AUT-ARCH-SALES-EMI · AUT-01-S1
- Planted: none (naturalistic)
- Result: REJECTED -- validator: validator: call_not_in_configured_language

- **agent**: Yamuna Motors, Swati bol rahi hoon. Bataiye, kya help chahiye?
- **caller (said)**: Haan, ek car ka price aur EMI pata karna tha.
  - recognised: Haan, ek car ka price aur EMI pata karna tha.
- **agent**: Ji. Pehle aapka naam confirm kar loon?
- **caller (said)**: Zoya Kushwaha. Creta leni hai, purani Swift exchange karke.
  - recognised: Zoya Kushwaha. Creta leni hai, purani Swift exchange karke.
- **agent**: Theek hai Zoya ji. Creta mein SX chahiye ya SX(O)?
- **caller (said)**: SX ya SX(O), pata nahi. Dono dekh lo. Jaldi karna, shop mein customers hain.
  - recognised: SX ya SX(O), pata nahi. Dono dekh lo. Jaldi karna, shop mein customers hain.
- **agent**: Ji, dono ka on-road price dekhti hoon. Ek second.
- `tool` get_on_road_price({"model": "Creta", "variant": "SX", "city": "Delhi"})
- `tool` get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Delhi"})
- **agent**: Dono price mil gaye. Ab Swift ki value dekhti hoon. Kaunsa saal hai, kitne km chali hai?
- **caller (said)**: 2020 model hai, [noise] km chali hai, 40000 ke aas-paas.
  - recognised: 2020 model hai, [noise] km chali hai, 40000 ke aas-paas.
- **agent**: Ji, 2020 aur 40000 km. Ek baar phir bata dijiye, km kitne the?
- **caller (said)**: 40000. Aur final number batao ek, EMI ka.
  - recognised: 40000. Aur final number batao ek, EMI ka.
- `tool` get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2020, "km": 40000})
- **agent**: Swift ki indicative value mil gayi, inspection ke baad final hogi. EMI ka ek combined figure salesperson se dilwa deti hoon. Kab convenient rahega?
- **caller (said)**: Wednesday ko 5 baje ke baad call karwa do. Sunday ko showroom aa sakti hoon.
  - recognised: Wednesday ko 5 baje ke baad call karwa do. Sunday ko showroom aa sakti hoon.
- `tool` schedule_callback({"customer_id": "CUST-3170", "when": "2026-11-18T17:30:00+05:30", "note": "Creta SX/SX(O) EMI with Swift 2020 exchange, )
- **agent**: Ji, Wednesday ko 5:30 baje ka callback set ho gaya. Salesperson EMI aur Sunday visit dono par baat karega.

### P1601-009 · ta-IN · outbound · AUT-ARCH-ESTIMATE · AUT-04-S10
- Planted: caller_act:gives_key -> A05.S02, stt_confusion:customer_id -> A04.S01
- Result: REJECTED -- eta: eta: E22: the agent states delivery at 6 but the latest tool result says [18]:00

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: வணக்கம், நான் Kongu Cars-லிருந்து Vignesh பேசறேன். Senthil Rajendran சார் பேசறீங்களா?
- **caller (said)**: Ama sir, naan thaan. Brake extra work nu message vandhuchu. Customer ID solren, eduthukonga.
  - recognised: Ama sir, naan thaan. Brake extra work nu message vandhuchu. Customer ID solren, eduthukonga.
- **agent**: சரி சார், சொல்லுங்க.
- **caller (said)**: CUST... ... 9790
  - recognised: CUST... ... 9719  _(STT error: numeric)_
- **agent**: CUST-9719, சரியா சார்?
- **caller (said)**: இல்ல சார், 9790. அந்த extra brake work-க்கு எவ்ளோ?
  - recognised: இல்ல சார், 9790. அந்த extra brake work-க்கு எவ்ளோ?
- **agent**: சரி சார், CUST-9790. ஒரு நிமிஷம், check பண்றேன்.
- `tool` get_job_card({"job_card_id": "JC-5414"})
- **agent**: Service in progress சார். Original estimate 21,275 ரூபாய். Extra-ல brake pads 3,220 ரூபாய், discs 4,140 ரூபாய்.
- **caller (said)**: 21,275a? Naan 18,500 nu thaane okay sonnen. Total ippo evlo aagum?
  - recognised: 21,275a? Naan 18,500 nu thaane okay sonnen. Total ippo evlo aagum?
- **agent**: புரியுது சார். ரெண்டும் சேர்த்தா மொத்தம் 28,635 ரூபாய். Pads மட்டும்னா 24,495 ரூபாய்.
- **caller (said)**: Pads ok sir. Disc ippo kandippa venuma? 6 mani kulla mudiyuma?
  - recognised: Pads ok sir. Disc ippo kandippa venuma? 6 mani kulla mudiyuma?
- **agent**: Discs இப்போ அவசரமான்னு என்கிட்ட டீடெயில் இல்ல சார். Delivery இப்போ 6 மணின்னு இருக்கு. Pads மட்டும் approve பண்ணவா?
- **caller (said)**: Ama, pads mattum. Disc venam, apram paakalam.
  - recognised: Ama, pads mattum. Disc venam, apram paakalam.
- **agent**: சரி சார். Brake pads 3,220 ரூபாய் மட்டும், மொத்தம் 24,495 ரூபாய். Discs போடாம விட்டுடறோம். Approve பண்ணட்டுமா?
- **caller (said)**: Ama, approve pannunga.
  - recognised: Ama, approve pannunga.
- `tool` approve_estimate_items({"job_card_id": "JC-5414", "item_ids": ["I-2"], "idempotency_key": "idem-5b9747ac3a"})
- **agent**: Approve ஆயிடுச்சு சார். Approved total 24,495 ரூபாய், delivery 6 மணிக்கு. Revised estimate அனுப்பவா?
- **caller (said)**: Ama, WhatsApp la anuppunga. Wiper la oru noise irukku, adhayum paarka mudiyuma?
  - recognised: Ama, WhatsApp la anuppunga. Wiper la oru noise irukku, adhayum paarka mudiyuma?
- **agent**: சரி சார், estimate அனுப்பறேன்.
- `tool` send_document({"reference": "JC-5414", "document": "estimate", "channel": "whatsapp"})
- **agent**: Estimate WhatsApp-ல அனுப்பிட்டேன் சார். Wiper-ஐ இங்கிருந்து போட முடியல; car எடுக்க வரும்போது advisor-கிட்ட சொல்லுங்க.
- **caller (said)**: Okay sir, thanks.
  - recognised: Okay sir, thanks.
- **agent**: சரி சார், உங்க நேரத்துக்கு தேங்க்ஸ். வச்சிடறேன்.

# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (1)

### P2001-001 · hi-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-C05
- Planted: none (naturalistic)
- Result: accepted (all gates passed)

- **agent**: नमस्ते, मैं Manish बोल रहा हूँ, Awadh Motors Lucknow से। बताइए, मैं आपकी क्या मदद कर सकता हूँ?
- **caller (said)**: हाँ नमस्ते, मैंने Creta book की थी, उसका waiting time जानना था।
  - recognised: haan namaste, mainne Creta book ki thi, uska waiting time jaanna tha
- **agent**: जी सर, मैं आपकी booking देख लेता हूँ। बस booking ID बता दीजिए।
- **caller (said)**: हाँ, एक मिनट... BK... 2301.
  - recognised: haan, 1 mint... BK... 2301.  _(STT error: phonetic)_
- **agent**: जी सर, मैंने booking ID BK2301 सुनी है। क्या यह सही है, या इसमें कुछ और अंक हैं?
- **caller (said)**: नहीं, दो तीन शून्य... अच्छा हाँ, यही है, BK-2301।
  - recognised: nahin, do tin shoony... achchha haan, yahi hai, BK-2301  _(STT error: phonetic)_
- `tool` get_booking({"booking_id": "BK-2301"})
  - `error` {"code": "NOT_FOUND", "message": "booking BK-2301 not found (references look like BK-1234)", "http_s
- **agent**: सर, BK-2301 से मुझे कोई booking नहीं मिली। आप चार अंक एक-एक करके दोबारा बता दीजिए, मैं पक्का कर लेता हूँ।
- **caller (said)**: अरे, यहाँ [noise] ... दो, तीन, शून्य, एक।
  - recognised: are, yahaan [noise] ... do, tin, shoony, ek  _(STT error: phonetic)_
- `tool` get_booking({"booking_id": "BK2301"})
  - `error` {"code": "NOT_FOUND", "message": "booking BK2301 not found (references look like BK-1234)", "http_st
- **agent**: सर, 2301 से भी booking नहीं मिली। शायद कोई अंक अलग है। Booking confirmation वाले message में ID देखकर एक बार और बता दीजिए।
- **caller (said)**: अरे, message में तो BK-2301 ही लिखा है। मेरा नाम Jagdish Saxena है, उससे देख लीजिए।
  - recognised: are, message men to BK-2301 hi likha hai mera naam Jagdish Saxena hai, usse dekh leejie
- `tool` transfer_to_human({"queue": "sales", "summary": "Customer Jagdish Saxena (CUST-3994) wants waiting period for his Creta booking. Says book)
- **agent**: आपको sales team से जोड़ रहा हूँ सर। करीब 3 मिनट wait करना पड़ेगा। धन्यवाद।

## Rejected (3)

### P2001-000 · ta-IN · inbound · AUT-ARCH-SALES-EMI · AUT-C02
- Planted: call_event:no_input -> A06.S01
- Result: REJECTED -- promise: realism: realism_agent_turn_length || validator: ungrounded_number || promise: E30: the agent promises to send something but makes no send_document / send_quotation call || result_fidelity: E20: says it is unavailable / failed (கிடைக்கல), but get_exchange_valuation returned OK

- **agent**: வணக்கம் Bhuvana மேடம், Kongu Cars-ல இருந்து Suresh பேசறேன். எந்த மாடல் பத்தி தெரிஞ்சுக்கணும், சொல்லுங்க.
- _(no input)_
- **agent**: மேடம், லைன்ல இருக்கீங்களா? எந்த மாடல் பத்தி தெரிஞ்சுக்கணும்னு சொல்லுங்க, நான் ஹெல்ப் பண்றேன்.
- **caller (said)**: Creta பத்தி தான். Monthly EMI எவ்ளோ வரும்?
  - recognised: Creta paththi thaan. Monthly EMI evlo varum?
- **agent**: சரி மேடம். Creta-ல எந்த variant பாக்குறீங்க? அப்புறம் down payment எவ்வளவு போடலாம்னு இருக்கீங்க, பழைய வண்டி exchange இருக்கா?
- **caller (said)**: SX இல்ல SX(O). பழைய Swift exchange-க்கு குடுக்கலாம்னு இருக்கேன்.
  - recognised: SX illa SX(O). palaiya Swift exchange-kku kudukkalaamnu irukken.
- **agent**: சரி மேடம். SX, SX(O) ரெண்டுல எந்த variant-க்கு price பாக்கணும்? அப்புறம் Swift எந்த வருஷ மாடல், எத்தனை கிலோமீட்டர் ஓடிருக்கு?
- **caller (said)**: 2019 மாடல், 60,000 km ஓடிருக்கு. ரெண்டுக்கும் price பாருங்க.
  - recognised: 2019 மாடல், 60,000 km ஓடிருக்கு. ரெண்டுக்கும் price பாருங்க.
- `tool` get_on_road_price({"model": "Creta", "variant": "SX", "city": "Coimbatore"})
  - `error` {"code": "HTTP_ERROR", "message": "no record found for the given reference", "http_status": 404}
- `tool` get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Coimbatore"})
- `tool` get_exchange_valuation({"make": "Maruti Suzuki", "model": "Swift", "year": 2019, "km": 60000})
- **agent**: மேடம், Creta SX(O) on-road price 18,92,000 ரூபாய். இதுல exchange bonus 25,000 இருக்கு, நவம்பர் 30 வரை valid.

உங்க Swift-க்கு indicative value 1,50,000 ரூபாய், இது inspection-க்கு அப்புறம் தான் final. SX variant-க்கு price இப்போ எனக்கு கிடைக்கல, அதனால அதை சொல்ல முடியல.

EMI பாக்க, down payment எவ்வளவு போடுவீங்க, எத்தனை வருஷ tenure வேணும்?
- **caller (said)**: 2 லட்சம் down payment, 5 வருஷம். இதுக்கு EMI எவ்ளோ வரும்?
  - recognised: 200000 down payment, 5 வருஷம். இதுக்கு EMI எவ்ளோ வரும்?  _(STT error: phonetic)_
- `tool` get_emi_quote({"loan_amount": 1517000, "tenure_months": 60})
  - `error` {"code": "LIMIT_EXCEEDED", "message": "loan above 1500000", "http_status": 422}
- **agent**: மேடம், SX(O)-க்கு loan அமௌன்ட் 15,17,000 ரூபாய் வருது. அதாவது on-road 18,92,000 மைனஸ் down payment 2,00,000, exchange 1,50,000, bonus 25,000.

ஆனா 15,00,000-க்கு மேல EMI quote எடுக்க முடியல. Down payment 17,000 கூட்டி 2,17,000 போட்டா 15,00,000 ஆகும், அப்படி பாக்கட்டுமா?
- **caller (said)**: சரி, அப்படி பாருங்க. Government employee-க்கு discount ஏதாவது இருக்கா?
  - recognised: sari, appadi paarunga. Government employee-kku discount ethaavathu irukkaa?  _(STT error: phonetic)_
- `tool` get_emi_quote({"loan_amount": 1500000, "tenure_months": 60})
- **agent**: மேடம், 15,00,000 loan, 60 மாசத்துக்கு EMI 31,210 ரூபாய். இது indicative தான், credit approval பொறுத்தது.

Government employee discount எதுவும் எனக்கு வந்த டீடெயில்ஸ்ல இல்ல. Exchange bonus 25,000 மட்டும் தான் இருக்கு.

WhatsApp-ல written quotation அனுப்பவா?
- **caller (said)**: 31,000 ரொம்ப ஜாஸ்தி. எனக்கு 25,000-க்குள்ள வேணும். SX-க்கு எவ்ளோ வரும்னு பாக்க முடியுமா?
  - recognised: 31,000 rompa jaasthi. enakku 25,000-kkulla venum. SX-kku evlo varumnu paakka mudiyumaa?
- `tool` get_on_road_price({"model": "Creta", "variant": "SX", "city": "Coimbatore"})
- `tool` get_emi_quote({"loan_amount": 1316000, "tenure_months": 60})
- **agent**: மேடம், இப்போ SX on-road price 16,91,000 ரூபாய், exchange bonus 25,000 இருக்கு.

2,00,000 down payment, Swift 1,50,000, bonus 25,000 கழிச்சா loan 13,16,000 ரூபாய். 60 மாசத்துக்கு EMI 27,382 ரூபாய், indicative தான்.

25,000-க்குள்ள வேணும்னா down payment கூட்டணும் அல்லது tenure நீட்டணும். 72 மாசம் பாக்கட்டுமா?
- **caller (said)**: இல்ல, 5 வருஷம் தான் வேணும். 27,000 கொஞ்சம் ஜாஸ்தி தான், நான் யோசிச்சிட்டு கூப்பிடுறேன்.
  - recognised: illa, 5 varusham thaan venum. 27,000 konjam jaasthi thaan, naan yosissittu kooppiduren.  _(STT error: phonetic)_
- **agent**: சரி மேடம், நல்லா யோசிச்சிட்டு சொல்லுங்க. WhatsApp-ல quotation வேணும்னா சொல்லுங்க, அனுப்பறேன். Kongu Cars-ஐ கூப்பிட்டதுக்கு தேங்க்ஸ்.

### P2001-002 · hi-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-C06
- Planted: call_event:no_input -> A06.S01
- Result: REJECTED -- promise: realism: realism_agent_turn_length || script: E20: English words in hi-IN script (नंबर); write them in Latin || promise: E12: the agent promises to send something but makes no send_document / send_quotation call

- **caller (said)**: हैलो?
  - recognised: hailo?
- **agent**: जी, नमस्ते! मैं Yamuna Motors, Delhi से रोहित बोल रहा हूँ। क्या मेरी बात Zoya Tiwari जी से हो रही है?
- _(no input)_
- **agent**: <runtime_event type="no_input" duration_ms="5000"/>

जी, आपकी आवाज़ नहीं आ रही। क्या आप Zoya Tiwari जी बोल रही हैं?
- **caller (said)**: हाँ, हाँ, मैं Zoya बोल रही हूँ। वो मेरी Creta SX की delivery date के बारे में पूछना था।
  - recognised: haan, haan, main Zoya bol rahi hoon vo meri Creta SX ki delivery date ke baare men poochhna tha
- `tool` get_booking({"booking_id": "BK-6055"})
- **agent**: जी Zoya जी, आपकी Creta SX अलॉट हो चुकी है, लेकिन अभी दो चीज़ें pending हैं। पहली, 2,65,200 रुपये का balance payment बाकी है।

दूसरी, आपका address proof अभी मिला नहीं है। इन दोनों के होने तक मैं delivery की पक्की तारीख नहीं दे सकता।

क्या मैं payment link और document checklist आपको WhatsApp पर भेज दूँ?
- **caller (said)**: अरे, ये 2,65,200 कैसे बाकी है? बैंक से तो loan पूरा disburse हो गया था, और documents भी सब दे दिए थे। आप सही booking देख रहे हैं न? BK-2201 है या 2202, कुछ ऐसा ही है।
  - recognised: are, ye 2,65,200 kaise baaki hai? baink se to loan poora disburse ho gaya tha, aur documents bhi sab de die the aap sahi booking dekh rahe hain na? BK-2201 hai yaa 2202, kuchh aisa hi hai
- **agent**: जी, मैंने आपके नाम की Creta SX वाली booking BK-6055 देखी है। BK-2201 या 2202 मेरे सामने आपके खाते में नहीं है।

इसमें on-road price 14,12,700 रुपये है। Loan के 11,05,000 और आपके दिए 42,500 रुपये घटाकर 2,65,200 बचते हैं। Address proof भी अभी नहीं मिला है।

क्या आपके पास loan के अलावा कोई और payment की रसीद है, या मैं checklist भेज दूँ?
- **caller (said)**: BK-6055? नहीं, मेरे SMS में तो BK-2201 या 2202 है। और मैंने 50,000 दिए थे, 42,500 नहीं। आप किसी senior से बात करा दीजिए।
  - recognised: BK-6055? nahin, mere SMS men to BK-2201 yaa 2202 hai aur mainne 50,000 die the, 42,500 nahin aap kisi senior se baat kara deejie
- `tool` transfer_to_human({"queue": "customer_care_manager", "summary": "Zoya Tiwari (CUST-1004), identity confirmed on call. Booking BK-6055 Cret)
- **agent**: ठीक है Zoya जी, मैं आपको customer care manager से जोड़ रहा हूँ। करीब 3 मिनट wait लगेगा। मैंने उन्हें booking नंबर और 50,000 रुपये वाली बात बता दी है।

### P2001-003 · ta-IN · outbound · AUT-ARCH-RESCHEDULE · AUT-C14
- Planted: stt_confusion:appointment_id -> A04.S01
- Result: REJECTED -- script: script: E12: English words in ta-IN script (செக்); write them in Latin

- **caller (said)**: ஆமா, ஹலோ?
  - recognised: aamaa, halo?
- **agent**: வணக்கம், நான் Kaveri Motors, திருச்சியிலிருந்து லக்ஷ்மி பேசறேன். நான் Murugan Velu சார் கிட்ட பேசறேனா?
- **caller (said)**: ஆமா, நான் தான் பேசறேன். சொல்லுங்க மேடம், நான் கொஞ்சம் ஹாஸ்பிடல் வேலையா இருக்கேன்.
  - recognised: aamaa, naan thaan pesaren. sollunga medam, naan konjam haaspidal velaiyaa irukken.  _(STT error: phonetic)_
- `tool` get_appointment({"registration": "TN45AB5318"})
- **agent**: நாளைக்கு, 17-ம் தேதி, காலை 10:00 முதல் 11:00 வரை உங்க 3rd paid service booking confirmed-ஆ இருக்கு. அந்த நேரத்துக்கு வர முடியுமா சார்?
- **caller (said)**: இல்ல மேடம், நாளைக்கு காலைல 10 மணிக்கு வர முடியாது. அப்பாவுக்கு ஹாஸ்பிடல் செக்கப் இருக்கு. வேற எப்ப ஸ்லாட் இருக்கு?
  - recognised: illa medam, naalaikku kaalaila 10 manikku vara mudiyaathu. appaavukku haaspidal sekkap irukku. vera eppa slaad irukku?  _(STT error: phonetic)_
- **agent**: சரி சார், புரியுது. எந்த தேதியில பாக்கணும்னு சொல்லுங்க, அன்னைக்கு slot செக் பண்றேன்.
- **caller (said)**: வியாழக்கிழமை 19-ம் தேதி காலைல 11 மணிக்கு இருக்கா பாருங்க.
  - recognised: viyaalakkilamai 19-m thethi kaalaila 11 manikku irukkaa paarunga.
- `tool` get_service_slots({"date": "2026-11-19", "workshop_id": "WS-16"})
- **agent**: சார், 19-ம் தேதி வியாழக்கிழமை காலை 11:00 முதல் 12:00 வரை slot இருக்கு. மதியம் 15:00 முதல் 16:00 வரையும் இருக்கு. 11:00 slot-க்கு மாத்தவா?
- **caller (said)**: 11 மணி ஓகே தான் மேடம், ஆனா போன தடவை வண்டி ஒரு நாள் லேட்டாச்சு, நான் சொல்லாததெல்லாம் பில்ல போட்டுட்டாங்க. இங்க லோக்கல் கேரேஜ்லயே கம்மி ரேட்ல சீக்கிரம் பண்ணி தரேன்னு சொல்றாங்க. நீங்க டைமுக்கு கொடுப்பீங்களா?
  - recognised: 11 mani oke thaan medam, aanaa pona thadavai vandi 1 naal lettaassu, naan sollaathathellaam pilla pottuttaanga. inga lokkal kerejlaye kammi redla seekkiram panni tharennu solraanga. neenga daimukku koduppeengalaa?  _(STT error: phonetic)_
- **agent**: சார், வண்டி எப்ப ரெடி ஆகும்னு எனக்கு இங்க உறுதியா தெரியல, அதனால டைம் கேரண்டி தர முடியாது. அதை service advisor கிட்ட கேட்டுக்கலாம். 19-ம் தேதி வியாழன் காலை 11:00 முதல் 12:00 slot-க்கு மாத்திடவா சார்?
- **caller (said)**: சரி மேடம், வியாழக்கிழமை 19-ம் தேதி காலைல 11:00 to 12:00 ஸ்லாட்டுக்கே மாத்திடுங்க. நான் அன்னைக்கு service advisor கிட்ட பேசிக்கிறேன்.
  - recognised: sari medam, viyaalakkilamai 19-m thethi kaalaila 11:00 to 12:00 slaattukke maaththidunga. naan annaikku service advisor kitta pesikkiren.  _(STT error: phonetic)_
- `tool` reschedule_appointment({"appointment_id": "APT-6915", "slot_id": "S-1119-11", "idempotency_key": "APT-6915-S-1119-11"})
- **agent**: மாத்திட்டேன் சார். உங்க service இப்ப 19-ம் தேதி காலை 11:00 முதல் 12:00 வரை இருக்கு. அப்பா உடம்பு சீக்கிரம் சரியாகட்டும், தேங்க்ஸ் சார்.

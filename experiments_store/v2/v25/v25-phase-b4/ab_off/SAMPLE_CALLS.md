# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (1)

### P1801-002 · hi-IN · inbound · AUT-GRD-C22 · AUT-C22
- Planted: stt_confusion:booking_id -> A04.S01, caller_act:ambiguous_value:customer_id -> A04.S02
- Result: accepted (all gates passed)

- **agent**: नमस्ते, Kashi Motors से Sameer बोल रहा हूँ। बताइए, कैसे मदद करूँ?
- **caller (said)**: Haan bhaiya, meri Creta ki booking ka status janna tha, kitna time aur lagega.
  - recognised: Haan bhaiya, meri Creta ki booking ka status janna tha, kitna time aur lagega.
- **agent**: जी, ज़रूर। आपके पास booking number है? वो बता दीजिए।
- **caller (said)**: Haan ruko... BK... ... 1018 hai.
  - recognised: Haan ruko... BK... ... 1080 hai.  _(STT error: numeric)_
- **agent**: ठीक है, एक second, मैं check करता हूँ।
- `tool` get_booking({"booking_id": "BK-1080"})
  - `error` {"code": "NOT_FOUND", "message": "booking BK-1080 not found (references look like BK-1234)", "http_s
- **agent**: सर, BK-1080 से booking नहीं मिली। क्या number BK-1018 है? एक बार फिर बता दीजिए।
- **caller (said)**: Nahi nahi, BK-1018, ek zero one eight.
  - recognised: Nahi nahi, BK-1018, ek 18.
- **agent**: ठीक है, BK-1018 देखता हूँ। उससे पहले, booking किसके नाम पर है?
- **caller (said)**: Yusuf Kushwaha ke naam pe hai.
  - recognised: Yusuf Kushwaha ke naam pe hai.
- `tool` get_booking({"booking_id": "BK-1018"})
- **agent**: जी Yusuf जी, booking अभी waiting में है। अंदाज़न 14 हफ़्ते और लगेंगे, अगर pending चीज़ें जल्दी पूरी हों।
- **caller (said)**: 14 hafte? Pending kya hai bhaiya, saaf bolo.
  - recognised: 14 hafte? Pending kya hai bhaiya, saaf bolo.
- **agent**: दो चीज़ें pending हैं: balance payment 3,43,200 रुपये, और address proof। ये 14 हफ़्ते सिर्फ़ अंदाज़ा है, date नहीं।
- **caller (said)**: Date kab pakki milegi? Paisa PF ka next month start mein aayega. Aur address proof pe gaon wala pata hai.
  - recognised: Date kab pakki milegi? Paisa PF ka next month start mein aayega. Aur address proof pe gaon wala pata hai.
- **agent**: सर, date balance payment आने और KYC verify होने के बाद ही fix होगी। अभी date नहीं दे सकता।
- **caller (said)**: Theek hai. Ek baat, 50,000 ki receipt kho gayi, woh bhej do. Pehle callback bhi nahi aaya tha.
  - recognised: Theek hai. Ek baat, 50,000 ki receipt kho gayi, woh bhej do. Pehle callback bhi nahi aaya tha.
- **agent**: माफ़ कीजिए सर। Receipt किस पर भेजूँ, WhatsApp, SMS या email?
- **caller (said)**: WhatsApp pe bhej do.
  - recognised: WhatsApp pe bhej do.
- `tool` send_document({"reference": "BK-1018", "document": "rsa_receipt", "channel": "whatsapp"})
- **agent**: सर, भेज दिया है, whatsapp पर मिल जाएगा। बाकी बातें आप महीने की शुरुआत में PF आने पर देख लीजिए।
- **caller (said)**: Theek hai, shukriya.
  - recognised: Theek hai, shukriya.
- **agent**: धन्यवाद सर, नमस्ते।

## Rejected (3)

### P1801-000 · ta-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-C05
- Planted: call_event:barge_in -> A06.S02, caller_act:gives_key -> A05.S02
- Result: REJECTED -- leaks: leaks: E13: unfilled placeholder ⟦net_refund⟧ in agent speech

- **agent**: வணக்கம், Kaveri Motors, திருச்சி. நான் Senthil பேசறேன். என்ன உதவி வேணும்?
- **caller (said)**: Sir, en Creta booking-oda wait evlo naalaagum nu theriyanum. Booking number BK-7794.
  - recognised: Sir, en Creta booking-oda wait evlo naalaagum nu theriyanum. Booking number BK-7794.
- **agent**: சரிங்க சார். details சொல்றதுக்கு முன்னாடி, booking யார் பேர்ல இருக்கு?
- **caller (said)**: Murugan Velu, Anna Nagar Chennai.
  - recognised: Murugan 1000, Anna Nagar Chennai.
- `tool` get_booking({"booking_id": "BK-7794"})
- **agent**: நன்றி சார். உங்க Creta SX(O) booking-க்கு இன்னும் 14 வாரம் காத்திருக்கணும். இப்போ status waiting-ல இருக்கு. இதுக்கு மேல ஏதாவது check பண்ணணுமா?
- **caller (said)**: Ayyo 14 weeks aa? Appo cancel pannidunga sir. Pazhaiya dealer paNam [noise] kodukkave illa, adhaan bayam.
  - recognised: Ayyo 14 weeks aa? Appo cancel pannidunga sir. Pazhaiya dealer paNam [noise] kodukkave illa, adhaan bayam.
- **agent**: புரியுது சார். cancel பண்ணா 2,000 ரூபாய் deduction இருக்கு. நீங்க கட்டினது 20,000 ரூபாய், அதனால refund ⟦net_refund⟧ ரூபாய் வரும். booking BK-7794 cancel பண்ணலாமா?
- **caller (said)**: Deduction aa? Edhukku sir? Ek minute... Adhukku munnaadi, bank loan document kekkuranga, adhaiyum neenga paathukkunga.
  - _(agent cut off by the caller)_
  - recognised: Deduction aa? Edhukku sir? 1 minute... Adhukku munnaadi, bank loan document kekkuranga, adhaiyum neenga paathukkunga.
- **agent**: சார், loan document bank சம்பந்தப்பட்டது, அதை நான் இங்க கையாள முடியாது. deduction cancellation charge சார், அது policy-ல இருக்கு. இந்த refund தொகைக்கு சம்மதமா?
- **caller (said)**: Hmm, 2000 thaane, paravalla. Sari, ⟦refund⟧ 18000 confirm, cancel pannunga.
  - recognised: Hmm, 2000 thaane, paravalla. Sari, ⟦refund⟧ 18000 confirm, cancel pannunga.
- `tool` cancel_booking({"booking_id": "BK-7794", "reason": "Waiting period of 14 weeks is too long for the customer"})
- **agent**: cancel ஆயிடுச்சு சார். 18,000 ரூபாய் 7 நாள்ல உங்களுக்கு வந்துடும்.
- **caller (said)**: Sari sir, idhukku ethavadhu writing-la anupunga, nambikkai illa.
  - recognised: Sari sir, idhukku ethavadhu writing-la anupunga, nambikkai illa.
- `tool` send_document({"reference": "BK-7794", "document": "booking_confirmation", "channel": "whatsapp"})
- **agent**: அனுப்பிட்டேன் சார், whatsapp-ல வந்திருக்கும். வேற ஏதாவது வேணுமா?
- **caller (said)**: Illa sir, nandri.
  - recognised: Illa sir, nandri.
- **agent**: நன்றி சார், வணக்கம்.

### P1801-001 · hi-IN · outbound · AUT-ARCH-BILL-DISPUTE · AUT-C18
- Planted: none (naturalistic)
- Result: REJECTED -- arg_agreement: arg_agreement: E24: raise_bill_dispute names ['L-2'] but the dialogue disputes ['L-1']

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: नमस्ते, मैं Kashi Motors से Anjali बोल रही हूँ। क्या मेरी बात Bhavna Maurya जी से हो रही है?
- **caller (said)**: Haan ji, bol rahi hoon. Kya hua?
  - recognised: Haan ji, bol rahi hoon. Kya hua?
- **agent**: जी, आपकी Baleno की service पूरी हो गई है। मैं bill देख लेती हूँ, एक second।
- `tool` get_bill({"job_card_id": "JC-7114"})
- **agent**: आपका कुल bill 9,350 रुपये बना है। इसमें periodic service और wheel alignment की line है।
- **caller (said)**: Itna kaise? Maine toh sirf service bola tha, takreeban 9800 ka. Pichli baar bhi aise hi extra laga diya tha, koi senior se baat karao.
  - _(agent cut off by the caller)_
  - recognised: Itna kaise? Maine toh sirf service bola tha, takreeban 9800 ka. Pichli baar bhi aise hi extra laga diya tha, koi senior se baat karao.
- **agent**: जी, समझ सकती हूँ। मैं senior से बात की request note कर रही हूँ। Service 8,330 रुपये की approved है, alignment 1,020 रुपये का pending है।
- `tool` get_job_card({"job_card_id": "JC-7114"})
- **agent**: आपकी service का original estimate 8,330 रुपये था, status ready है। Alignment की approval pending है, आपने नहीं दी।
- **caller (said)**: Haan toh woh [noise] mujhe nahi dena. 1200 ka lagaya hai na usne? Nahi, 1020 ka.
  - recognised: Haan toh woh [noise] mujhe nahi dena. 1200 ka lagaya hai na usne? Nahi, 1020 ka.
- **agent**: जी, alignment की line 1020 रुपये की है। मैं इसे dispute में डाल दूँ, कि आपने यह approve नहीं किया था?
- **caller (said)**: Haan, daal do. Bas service ka hi dungi.
  - recognised: Haan, daal do. Bas service ka hi dungi.
- `tool` raise_bill_dispute({"job_card_id": "JC-7114", "line_ids": ["L-2"], "description": "Customer did not approve wheel alignment of 1020 rupees;)
- **agent**: जी, dispute दर्ज हो गया है। 48 घंटे में इसका जवाब मिलेगा। आप service का ही payment करके गाड़ी ले सकती हैं।
- **caller (said)**: Theek hai, abhi time nahi hai, kal aati hoon. Rakhti hoon.
  - recognised: Theek hai, abhi time nahi hai, kal aati hoon. Rakhti hoon.
- **agent**: ठीक है जी, धन्यवाद। आपका दिन शुभ हो।

### P1801-003 · ta-IN · inbound · AUT-ARCH-SALES-EMI · AUT-01-S3
- Planted: caller_act:ambiguous_value:customer_id -> A04.S02
- Result: REJECTED -- validator: validator: tool_arg_unsupported

- **agent**: வணக்கம், Kaveri Motors, திருச்சி. நான் Priya பேசுறேன். எப்படி உதவலாம்?
- **caller (said)**: Creta SX, SX(O) price kettu theriyanum madam. EMI 22,000 kulla irukkanum, 4.30 varaikkum than pesa mudiyum.
  - recognised: Creta SX, SX(O) price kettu theriyanum madam. EMI 22,000 kulla irukkanum, 4.30 varaikkum than pesa mudiyum.
- **agent**: சரிங்க, 22,000 குள்ள, 4.30 வரை. முதல்ல உங்க customer id சொல்ல முடியுமா?
- **caller (said)**: Id.. 4335 nu nenaikiren, illa 4353 ah irukkalam. Theriyala madam.
  - recognised: Id.. 4335 nu nenaikiren, illa 4353 ah irukkalam. Theriyala madam.
- **agent**: பரவாயில்லைங்க. 4335 ஆ, 4353 ஆ? உங்க பேரும் சொல்லுங்க.
- **caller (said)**: லக்ஷ்மி சுந்தரம். 4335 தான் மேடம்.
  - recognised: லக்ஷ்மி சுந்தரம். 4335 தான் மேடம்.
- **agent**: சரிங்க, நன்றி. விலை check பண்றேன், ஒரு நிமிஷம்.
- `tool` get_on_road_price({"model": "Creta", "variant": "SX", "city": "Tiruchirappalli"})
- `tool` get_on_road_price({"model": "Creta", "variant": "SX(O)", "city": "Tiruchirappalli"})
- **agent**: Creta SX on-road 18,92,000 ரூபாய். SX(O) on-road 18,92,000 ரூபாய்.
- **caller (said)**: ஓ சரி. Swift exchange evlo kidaikkum? [noise] ennum offer irukka?
  - recognised: o sari. Swift exchange evlo kidaikkum? [noise] ennum offer irukka?
- **agent**: Swift exchange பார்க்கிறேன். எந்த வருஷ model, எவ்வளவு km ஓடியிருக்கு?
- **caller (said)**: 2017 model, oru 80,000 km irukkum madam.
  - recognised: 2017 model, oru 80,000 km irukkum madam.
- `tool` get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2017, "km": 80000})
- **agent**: Swift-க்கு indicative value 3,44,000 ரூபாய். இது inspection பொறுத்தது.
- **caller (said)**: சரி. அப்படின்னா EMI எவ்வளவு வரும்?
  - recognised: sari. appadinnaa EMI evvalavu varum?
- **agent**: Down payment எவ்வளவு போடுவீங்க? அது தெரிஞ்சா loan amount கணக்கு போடலாம்.
- **caller (said)**: Down payment 2 lakh. Seekiram sollunga madam.
  - recognised: Down payment 200000. Seekiram sollunga madam.
- **agent**: சரிங்க, கணக்கு check பண்றேன்.
- `tool` get_emi_quote({"loan_amount": 1500000, "tenure_months": 60})
- **agent**: 60 மாசத்துக்கு EMI 31,210 ரூபாய், indicative தான். Credit approval பொறுத்தது. வேற ஏதாவது தெரிஞ்சுக்கணுமா?
- **caller (said)**: சரி, அனுப்புங்க. நான் அப்புறம் பார்க்கிறேன்.
  - recognised: சரி, அனுப்புங்க. நான் அப்புறம் பார்க்கிறேன்.
- **agent**: சரிங்க மேடம், நன்றி.

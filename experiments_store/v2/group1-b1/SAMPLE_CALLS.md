# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (5)

### P1101-001 · ta-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-01-S7
- Planted: none (naturalistic)
- Result: accepted (all gates passed)

- **agent**: Marina Hyundai, நான் Divya பேசறேன். சொல்லுங்க, என்ன ஹெல்ப் பண்ணணும்?
- **caller (said)**: மேடம், என் Creta booking எவ்வளவு வாரம் ஆகும்னு தெரியணும்.
  - recognised: madam en Creta booking evlo varam aagumnu theriyanum
- **agent**: சரி சார், உங்க booking number சொல்ல முடியுமா?
- **caller (said)**: BK-2419.
  - recognised: BK-2419
- `tool` get_booking({"booking_id": "BK-2419"})
- **agent**: check பண்ணிட்டேன் சார். உங்க Creta SX(O)-க்கு இன்னும் சுமார் 14 வாரம் waiting இருக்கு.
- **caller (said)**: 14 வாரமா? அவ்வளவு நான் wait பண்ண முடியாது மேடம். Cancel பண்ணிடுங்க, பணம் முழுசா திரும்ப வருமில்ல?
  - recognised: 14 varama avlo naan wait panna mudiyadhu madam cancel pannidunga panam muzhusa thirumba varumilla
- **caller (said)**: ஒரு நிமிஷம் மேடம்... அப்புறம், என் bank loan-க்கு அவங்க கேட்ட document-உம் இதே கால்ல பாத்துடுங்களேன்.
  - recognised: oru nimisham madam appuram en bank loan ku avanga ketta document um ide call la paathudunga
- **agent**: சார், bank loan document-ஐ இங்க என்னால handle பண்ண முடியாது, அதை bank-லயே கேளுங்க. Cancel பத்தி சொல்றேன்.
- **caller (said)**: ஓ சரி, சரி. Cancel-க்கு எவ்வளவு திரும்ப வரும்?
  - recognised: o sari sari cancel ku evlo thirumba varum
- **agent**: Cancel பண்ணா 3000 ரூபாய் deduction இருக்கு. நீங்க கட்டின 30000-ல அதைக் கழிச்சு மீதி திரும்ப வரும். Cancel பண்ணட்டுமா?
- **caller (said)**: 3000 ஏன் புடிக்கறீங்க? நீங்க தான delay பண்றீங்க. சரி, எனக்கு writing-ல ஏதாவது வருமா? முன்னாடி ஒரு dealer பணத்தை மாசக்கணக்கா வச்சிருந்தாங்க.
  - recognised: 3000 yen pudikkureenga neenga dhaan delay panreenga sari enakku writing la edhavadhu varuma munnadi oru dealer panathai masakkanaka vachirundhanga
- **agent**: புரியுது சார். அந்த 3000 ரூபாய் cancellation deduction booking terms-ல இருக்கு. Writing-ல தர்றதைப் பத்தி என்கிட்ட confirm இல்ல. Cancel பண்ணணுமா?
- **caller (said)**: இல்ல மேடம், இப்போ customers நிக்கறாங்க. நான் அப்புறம் கூப்பிடறேன்.
  - recognised: illa madam ippo customers nikkaranga naan appuram koopidaren
- **agent**: சரி சார், booking அப்படியே இருக்கு. நீங்க தயாரானதும் கூப்பிடுங்க.

### P1101-002 · ta-IN · outbound · AUT-ARCH-RESCHEDULE · AUT-C14
- Planted: tool_fault:send_document -> A04.S03, caller_act:ambiguous_value:workshop_id -> A04.S02, call_event:barge_in -> A06.S02
- Result: accepted (all gates passed)

- **caller (said)**: ஹலோ?
  - recognised: ஹலோ?
- **agent**: வணக்கம், Salem Wheels-ல இருந்து Kavitha பேசறேன். நான் Murugan Velu-கிட்ட பேசறேனா?
- **caller (said)**: ஆமா, நான் தான். நாளைக்கு என்னால வர முடியாது மேடம்.
  - recognised: ஆமா நான் தான் நாளைக்கு என்னால வர முடியாது மேடம்
- `tool` get_appointment({"registration": "TN30AB1880"})
- **agent**: சரி. உங்க booking நாளைக்கு 10:00-11:00-க்கு இருக்கு. வேற நாளுக்கு மாத்தட்டுமா?
- **caller (said)**: ஆமா மாத்துங்க. என் workshop number WS-15-ஆ இல்ல WS-50-ஆ, சரியா ஞாபகம் இல்ல.
  - recognised: ஆமா மாத்துங்க என் workshop number WS-15-ஆ இல்ல WS-50-ஆ சரியா ஞாபகம் இல்ல
- **agent**: நம்ம Salem workshop WS-15. WS-50 இல்ல. நாளைக்கு slot இருக்கான்னு check பண்ணட்டுமா?
- **caller (said)**: சரி, WS-15 தான் சரி, WS-50 இல்ல. பாருங்க.
  - recognised: சரி WS-15 தான் சரி WS-50 இல்ல பாருங்க
- `tool` get_service_slots({"date": "2026-11-17", "workshop_id": "WS-15"})
- **agent**: நாளைக்கு 15:00-16:00 ஒரு slot தான் இருக்கு. அதே நாள் மூணு மணிக்கு மேல உங்களுக்கு ஓகேவா? அதோட service பத்தியும் ஒரு விஷயம் சொல்லணும்.
- **caller (said)**: புரிஞ்சுது, கேளுங்க
  - _(agent cut off by the caller)_
  - recognised: புரிஞ்சுது, கேளுங்க
- **agent**: இது 3rd paid service. இலவசம் இல்ல. சார்ஜ் அமௌன்ட் எனக்கு இங்க தெரியல.
- **caller (said)**: புரிஞ்சுது, கேளுங்க
  - _(agent cut off by the caller)_
  - recognised: புரிஞ்சுது, கேளுங்க
- **agent**: சரி. நாளைக்கு, 17-ம் தேதி, 15:00-16:00-க்கு மாத்தட்டுமா? உறுதியா சொல்லுங்க.
- **caller (said)**: ஆமா, நாளைக்கு 3 மணி to 4 மணி. மாத்துங்க.
  - recognised: ஆமா நாளைக்கு 3 மணி to 4 மணி மாத்துங்க
- `tool` reschedule_appointment({"appointment_id": "APT-6050", "slot_id": "S-1117-15", "idempotency_key": "APT-6050-S-1117-15-1"})
- **agent**: மாத்திட்டேன். உங்க booking நாளைக்கு 15:00-16:00. confirmation WhatsApp-ல அனுப்பட்டுமா?
- **caller (said)**: ஆமா அனுப்புங்க.
  - recognised: ஆமா அனுப்புங்க
- `tool` send_document({"reference": "APT-6050", "document": "booking_confirmation", "channel": "whatsapp"})
  - `error` {"code": "HTTP_ERROR", "message": "not allowed: the customer's verification is pending", "http_statu
- **agent**: sorry, confirmation இப்போ அனுப்ப முடியல. ஆனா booking மாறிடுச்சு. நாளைக்கு 15:00-16:00-க்கு வாங்க. வச்சிடறேன்.
- **caller (said)**: சரி மேடம்.
  - recognised: சரி மேடம்

### P1101-007 · hi-IN · inbound · AUT-ARCH-RSA-EXPIRED · AUT-C38
- Planted: none (naturalistic)
- Result: accepted (all gates passed)

- **agent**: Awadh Motors roadside assistance, मैं Rohit बोल रहा हूँ। बताइए, क्या problem है?
- **caller (said)**: हैलो, मेरी Nexon highway पर बंद हो गई, tow चाहिए।
  - recognised: hello meri Nexon highway par band ho gayi tow chahiye
- **agent**: जी, समझ गया। आप सुरक्षित हैं? गाड़ी सड़क से हटाकर खड़ी है?
- **caller (said)**: Registration JH62EF8513 है।
  - recognised: Registration JH62EF8513 है।
- **agent**: जी। पहले ये बताइए, आप सुरक्षित हैं? गाड़ी सड़क से हटकर है?
- **caller (said)**: हाँ, side में है, hazards on हैं। हम दोनों ठीक हैं।
  - recognised: haan side mein hai hazards on hain hum dono theek hain
- **agent**: ठीक है। आप कहाँ हैं? कोई landmark दिख रहा हो और safe हो, तो बताइए।
- **caller (said)**: Toll plaza के बाद, petrol pump के पास।
  - recognised: toll plaza ke baad petrol pump ke paas
- **agent**: ठीक है। गाड़ी को tow करके कहाँ ले जाना है?
- **caller (said)**: Dealer workshop, Awadh Motors।
  - recognised: dealer workshop Awadh Motors
- `tool` check_rsa_coverage({"registration": "UP32EF8513"})
- **agent**: माफ़ कीजिए, आपका roadside cover 31 October 2026 तक valid था। अभी active नहीं है।
- **caller (said)**: क्या? मैंने तो plan लिया था। अभी renew कर दो।
  - recognised: kya maine to plan liya tha abhi renew kar do
- **agent**: Renewal 48 घंटे बाद active होता है, आज के breakdown पर नहीं चलेगा। Pay-per-use से tow हो सकता है।
- **caller (said)**: ओह। ठीक है, tow का price बताओ।
  - recognised: oh theek hai tow ka price batao
- `tool` get_rsa_charges({"service_type": "towing"})
- **agent**: Towing का estimated total 2500 रुपये है। इस amount पर request बना दूँ?
- **caller (said)**: Two thousand five hundred... ETA पता नहीं, मुझे client के पास जाना है। रहने दो, मैं cab से निकलती हूँ, सुबह देखूँगी।
  - recognised: 2005 hundred ETA pata nahi mujhe client ke paas jana hai rehne do main cab se nikalti hoon subah dekhungi
- **agent**: ठीक है, मैंने कोई request नहीं बनाई है। आप cab से निकलिए। अपना ध्यान रखिए।

### P1101-012 · hi-IN · outbound · AUT-ARCH-ESTIMATE · AUT-04-S10
- Planted: caller_act:gives_key -> A05.S02, caller_act:bridge_word -> A02.S01, caller_act:temporal_expression -> A07.S03
- Result: accepted (all gates passed)

- **caller (said)**: हैलो?
  - recognised: hello
- **agent**: नमस्ते, मैं Neha, Ganga Auto Kanpur से। Manoj Chauhan जी बोल रहे हैं? आपकी गाड़ी के काम के बारे में है।
- **caller (said)**: हाँ मैं मनोज बोल रहा हूँ, मेरा job card number JC-7340 है।
  - recognised: haan main manoj bol raha hoon mera job card number JC-7340 hai
- `tool` get_job_card({"job_card_id": "JC-7340"})
- **agent**: जी, service का estimate 22,200 रुपये है और काम चल रहा है। अब front brake pads 3,360 रुपये और discs 4,320 रुपये extra निकले हैं।
- **caller (said)**: अरे 18,500 बोला था। ये brake वाला सच में ज़रूरी है? पिछली बार भी urgent बोला था।
  - _(agent cut off by the caller)_
  - recognised: are 18500 bola tha ye brake wala sach mein zaroori hai pichli baar bhi urgent bola tha
- **agent**: मेरे सामने 22,200 रुपये का estimate ही है। pads 3,360 और discs 4,320 अलग से pending हैं, आपकी मंज़ूरी बाकी है। कौन सा ज़रूरी है, ये मैं नहीं बता सकती।
- **caller (said)**: Kanpur में ही हूँ, office में।
  - recognised: Kanpur mein hi hoon office mein
- **agent**: ठीक है। आपको गाड़ी कब तक चाहिए?
- **caller (said)**: बुधवार तक चाहिए। अभी सोचने दो, मैं ऐसे हाँ नहीं बोलूँगा।
  - recognised: budhwar tak chahiye abhi sochne do main aise haan nahi bolunga
- **agent**: ठीक है, मैं अभी कुछ approve नहीं करूँगी। आपको callback कब करूँ?
- **caller (said)**: ठीक है, कल शाम 5 बजे call कर लीजिए।
  - recognised: theek hai kal shaam 5 baje call kar lijiye
- `tool` schedule_callback({"customer_id": "CUST-1016", "when": "2026-11-17T17:00:00+05:30"})
- **agent**: जी, कल शाम 5 बजे का callback set हो गया है। तब तक कोई extra काम नहीं होगा। आपका time देने के लिए शुक्रिया।

### P1101-004 · ta-IN · outbound · AUT-ARCH-ESTIMATE · AUT-04-S10
- Planted: none (naturalistic)
- Result: accepted (all gates passed)

- **caller (said)**: ஹலோ?
  - recognised: ஹலோ?
- **agent**: வணக்கம், Vaigai Autos Madurai-ல இருந்து Karthik பேசறேன். சரவணன் செல்வம் சார் பேசறீங்களா?
- **caller (said)**: ஆமா, நான் தான். சொல்லுங்க.
  - recognised: aama naan thaan sollunga
- **agent**: உங்க Alcazar service-ல brake வேலை கூடுதலா தெரிஞ்சிருக்கு. அதைப் பத்தி சொல்லட்டுமா?
- **caller (said)**: சொல்லுங்க. ஆனா total எவ்வளவு ஆகும்? 6 மணிக்குள்ள கார் வேணும்.
  - recognised: sollunga aana total evvalavu aagum 6 manikkulla car venum
- `tool` get_job_card({"job_card_id": "JC-7172"})
- **agent**: original estimate 14,800 ரூபா, வேலை நடந்துட்டு இருக்கு. Front brake pads 2,240 ரூபா, discs 2,880 ரூபா கூடுதல்.
- **caller (said)**: மொத்தம் எவ்வளவு? டெலிவரி டைம் மாறுமா?
  - recognised: mothamm evvalavu delivery time maarumaa
- `tool` get_delivery_estimate({"job_card_id": "JC-7172", "item_ids": ["I-2", "I-3"]})
- **agent**: பிரேக் பேட் 2,240 ரூபா, டிஸ்க் 2,880 ரூபா. ஏற்கனவே ஒப்புக்கொண்ட service 14,800 ரூபா. delivery time check பண்ணிட்டு சொல்றேன்.
- **caller (said)**: சரி, சீக்கிரம் சொல்லுங்க.
  - recognised: sari seekiram sollunga

## Rejected (3)

### P1101-000 · hi-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-01-S11
- Planted: caller_act:gives_arguments -> A05.S03, tool_fault:get_booking -> A04.S03, call_event:barge_in -> A06.S02
- Result: REJECTED -- validator: validator: tool_arg_unsupported

- **caller (said)**: हैलो?
  - recognised: hello
- **agent**: नमस्ते, मैं Rohit बोल रहा हूँ, Kashi Motors Varanasi से। आपकी Creta booking BK-1054 के बारे में call किया है।
- **caller (said)**: हाँ जी, BK-1054। मैं भाई बोल रहा हूँ, आज Karan का phone मेरे पास है।
  - recognised: haan ji BK-1054 main bhai bol raha hoon aaj Karan ka phone mere paas hai
- `tool` get_booking({"booking_id": "BK-1054"})
- **agent**: ji, booking का record अभी screen पर नहीं आ रहा। और details मैं सिर्फ़ Karan ji को ही बता सकता हूँ।
- **caller (said)**: अरे भाई हूँ उसका यार, बस इतना बता दो कितना payment बाकी है?
  - recognised: are bhai hoon uska yaar bas itna bata do kitna payment baaki hai
- **agent**: माफ़ कीजिए, amount या status किसी और को नहीं बता सकता। Karan ji कब free रहेंगे?
- **caller (said)**: सब paid है ना? loan भी पास हो गया, बस date बता दो।
  - recognised: sab paid hai na loan bhi pass ho gaya bas date bata do
- **agent**: मैं समझ रहा हूँ, लेकिन date या कोई detail मैं आपको नहीं दे सकता। Karan ji से ही बात होगी।
- **caller (said)**: ठीक है, शाम 6 बजे के बाद कर लो। उसको note छोड़ देना।
  - recognised: theek hai shaam 6 baje ke baad kar lo usko note chhod dena
- **agent**: ठीक है, आज शाम 6 बजे के बाद। मैं callback लगा देता हूँ, और Karan ji के लिए note भी छोड़ दूँगा।
- **caller (said)**: बस बस, समझ गया
  - _(agent cut off by the caller)_
  - recognised: bas bas samajh gaya
- `tool` schedule_callback({"customer_id": "CUST-9800", "when": "2026-11-16T18:30:00+05:30", "note": "Creta booking BK-1054 ke baare mein Karan ji )
- **agent**: Callback आज शाम 6:30 बजे का लग गया है, और Karan ji के लिए note भी है।
- **caller (said)**: ठीक है भैया, शुक्रिया।
  - recognised: theek hai bhaiya shukriya
- **agent**: ठीक है, आपका time देने के लिए शुक्रिया। नमस्ते।

### P1101-008 · ta-IN · outbound · AUT-ARCH-COMPLAINT-REOPEN · AUT-C25
- Planted: stt_confusion:customer_id -> A04.S01, caller_act:gives_arguments -> A05.S03, call_event:no_input -> A06.S01
- Result: REJECTED -- planted: validator: tool_arg_unsupported || preconditions: E27: reopen_complaint (requires confirmation) without an agent proposal and an explicit caller yes just before it || planted: stt_confusion:customer_id (A04.S01): not realised (no evidence event)

- **caller (said)**: ஹலோ?
  - recognised: ஹலோ?
- **agent**: வணக்கம் சார், Marina Hyundai-ல இருந்து Senthil பேசறேன். Ramesh Sundaram சார் தானே பேசறீங்க?
- **caller (said)**: ஆமா, நான் தான். என் customer number CUST-9440. Alcazar-ல பிரச்சனை திரும்ப வந்துடுச்சு.
  - recognised: ஆமா, நான் தான். என் customer number CUST-9440. Alcazar-ல பிரச்சனை திரும்ப வந்துடுச்சு.
- **agent**: சரி சார், CUST-9414 check பண்றேன். கொஞ்சம் wait பண்ணுங்க. ஐயோ சார், அந்த number-ல customer எதுவும் வரலை. இன்னொரு முறை number சொல்றீங்களா?
- `tool` get_customer_vehicles({"customer_id": "CUST-9414"})
  - `error` {"code": "NOT_FOUND", "message": "customer CUST-9414 not found (references look like CUST-1234)", "h
- **agent**: Sorry சார், அந்த number-ல details கிடைக்கல. உங்க complaint number சொல்ல முடியுமா?
- **caller (said)**: சரி, CMP-1318. Dashboard rattle, AC weak. இன்னிக்கு காலைல இருந்து பாத்துட்டு இருக்கேன், கார் வெளிய அனுப்ப முடியாது weekend வரைக்கும்.
  - recognised: sari CMP-1318 Dashboard rattle AC weak innikku kaalaila irundhu paathuttu irukken car veliya anuppa mudiyathu weekend varaikum
- **agent**: சரி சார், CMP-1318 பார்த்தேன். 7 November-ல resolved ஆகி, 2 workshop visits ஆயிருக்கு. இப்போ என்ன ஆகுது?
- **caller (said)**: CMP-1318
  - recognised: CMP-1318
- `tool` get_complaint({"complaint_id": "CMP-1318"})
- **agent**: சார், லைன்ல இருக்கீங்களா? Dashboard rattle, AC பிரச்சனை திரும்ப வந்துடுச்சுன்னு சொன்னீங்க, எப்போ இருந்து?
- **caller (said)**: ஒரு சில நாளா. Rough road-ல rattle, மதியம் AC weak. இதுக்கு charge ஆகுமா?
  - recognised: oru sila naala rough road la rattle madhiyam AC weak ithukku charge aagumaa
- **agent**: Charge பத்தி எனக்கு இங்க டீடெயில் இல்ல சார். Complaint-ஐ reopen பண்ணட்டுமா, இல்ல manager கிட்ட பேசணுமா?
- _(no input)_
- **agent**: சரி சார். Alcazar, rattle, AC weak, சில நாளா, 2 visits ஆச்சு. இதோட reopen பண்ணலாமா?
- **caller (said)**: ஆமா, பண்ணுங்க.
  - recognised: aama pannunga
- `tool` reopen_complaint({"complaint_id": "CMP-1318", "description": "Alcazar TN09GH7840: rattling noise from the dashboard and weak AC cooling h)

### P1101-011 · hi-IN · inbound · AUT-GRD-C22 · AUT-C22
- Planted: none (naturalistic)
- Result: REJECTED -- address: address: E23: the caller addresses the female agent with the other gender's form

- **agent**: नमस्ते, Kashi Motors से स्वाति बोल रही हूँ। बताइए, मैं आपकी क्या मदद करूँ?
- **caller (said)**: मेरी Creta की booking का status जानना है।
  - recognised: meri Creta ki booking ka status jaanna hai
- **agent**: जी, आपका booking number बता दीजिए।
- **caller (said)**: BK-9222
  - recognised: BK-9222
- `tool` get_booking({"booking_id": "BK-9222"})
- **agent**: जी दीपक जी, आपकी Creta SX(O) का booking status waiting है। अभी लगभग 14 हफ़्ते का wait बाकी है, यह सिर्फ़ estimate है।
- **caller (said)**: 14 हफ़्ते? तीन महीने बोले थे। और ये मुझे पहले क्यों नहीं बताया।
  - recognised: 14 hafte teen mahine bole the aur ye mujhe pehle kyun nahi bataya
- **agent**: माफ़ कीजिए, यह wait तब तक है जब pending चीज़ें बिना देरी clear हो जाएँ।
- **caller (said)**: अच्छा। वैसे आपके यहाँ पुरानी गाड़ी की service भी होती है? भाई की गाड़ी में दिक्कत है। खैर, pending क्या है?
  - recognised: accha waise aapke yahan purani gaadi ki service bhi hoti hai bhai ki gaadi mein dikkat hai khair pending kya hai
- **agent**: Service के लिए service team बताएगी, मेरे पास वो details नहीं हैं। आपकी booking में balance payment और address proof pending हैं।
- **caller (said)**: balance कितना है? loan तो हो गया ना।
  - recognised: balance kitna hai loan to ho gaya na
- **agent**: Balance 2,49,600 रुपये बाकी है। On-road price 13,29,600 है, loan 13,00,000 का है।
- **caller (said)**: इतना? अभी तो मैं नहीं दे सकता। delivery date कब की है?
  - recognised: itna abhi to main nahi de sakta delivery date kab ki hai
- **agent**: Date balance payment आने और KYC documents verify होने के बाद ही fix हो सकती है। अभी मैं date नहीं दे सकती।
- **caller (said)**: address proof अभी पास में नहीं है। checklist भेज दो, फिर देखता हूँ। दूसरे dealer से भी पूछूँगा।
  - recognised: address proof abhi paas mein nahi hai checklist bhej do phir dekhta hoon dusre dealer se bhi poochhunga
- **agent**: ठीक है। Checklist WhatsApp पर भेजूँ, SMS पर या email पर?
- **caller (said)**: WhatsApp पर।
  - recognised: WhatsApp par
- `tool` send_document({"reference": "BK-9222", "document": "document_checklist", "channel": "whatsapp"})
- **agent**: Checklist WhatsApp पर भेज दी है। तैयार होने पर आप फिर call कर लीजिए।
- **caller (said)**: ठीक है, मैं बाद में call करता हूँ।
  - recognised: theek hai main baad mein call karta hoon
- **agent**: जी, धन्यवाद दीपक जी।

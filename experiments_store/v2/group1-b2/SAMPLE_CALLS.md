# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (5)

### P1201-003 · hi-IN · outbound · AUT-ARCH-BILL-DISPUTE · AUT-C18
- Planted: caller_act:gives_key -> A05.S02, caller_act:gives_arguments -> A05.S03, caller_act:bridge_word -> A02.S01
- Result: accepted (all gates passed)

- **caller (said)**: हैलो?
  - recognised: hello
- **agent**: नमस्ते, मैं Kashi Motors से Swati बोल रही हूँ। क्या मेरी बात Sandeep Kushwaha जी से हो रही है? कृपया अपनी गाड़ी का registration number बताइए।
- **caller (said)**: हाँ, संदीप बोल रहा हूँ। JC-4850 वाली Verna की बात है ना?
  - recognised: haan sandeep bol raha hoon JC-4850 wali Verna ki baat hai na
- `tool` get_bill({"job_card_id": "JC-4850"})
- **agent**: जी, आपकी Verna ready है। Bill का total 9,900 रुपये बना है।
- **caller (said)**: 9,900? मुझे तो 9,800 के आसपास बताया था। ये extra किस बात का है?
  - _(agent cut off by the caller)_
  - recognised: 9900 mujhe to 9800 ke aaspas bataya tha ye extra kis baat ka hai
- **agent**: Bill में periodic service 8,820 की है, और wheel alignment 1,080 का है। मैं पूरा देख लेती हूँ, आपका job card number क्या है?
- **caller (said)**: Alignment तो service के साथ free होता है। आप JC-4850 चेक करो ज़रा।
  - recognised: alignment to service ke 60 free hota hai aap JC-4850 check karo zara
- `tool` get_job_card({"job_card_id": "JC-4850"})
- **agent**: जी, check किया। Original estimate 8,820 है, status ready है। Alignment की approval pending दिख रही है।
- **caller (said)**: हाँ, मैंने alignment के लिए तो हाँ बोला ही नहीं था। उसे हटाओ।
  - recognised: haan maine alignment ke liye to haan bola hi nahi tha usse hatao
- **agent**: जी, free वाली बात मेरे record में नहीं है। आप अभी कहाँ हैं, 6 बजे तक आ पाएँगे?
- **caller (said)**: Varanasi में ही हूँ, 6 बजे तक पहुँच जाऊँगा। पिताजी साथ हैं।
  - recognised: Varanasi mein hi hoon 6 baje tak pahunch jaunga pitaji 60 hain
- **agent**: ठीक है। Wheel alignment की 1,080 वाली line पर dispute डालूँगी, कारण: आपने approve नहीं किया। डाल दूँ?
- **caller (said)**: हाँ, डाल दो।
  - recognised: haan daal do
- `tool` raise_bill_dispute({"job_card_id": "JC-4850", "line_ids": ["L-2"], "description": "Customer did not approve wheel alignment; approval is pe)
- **agent**: Dispute raise हो गया है, इस पर 24 घंटे में जवाब मिलेगा। आप गाड़ी लेने आ सकते हैं।
- **caller (said)**: ठीक है, मैं service वाला ही पेमेंट दूँगा। 6 बजे आता हूँ।
  - recognised: theek hai main service wala hi payment dunga 6 baje aata hoon
- **agent**: जी, आपका इंतज़ार रहेगा। धन्यवाद।

### P1201-004 · ta-IN · outbound · AUT-ARCH-ESTIMATE · AUT-04-S10
- Planted: none (naturalistic)
- Result: accepted (all gates passed)

- **caller (said)**: ஹலோ?
  - recognised: hello
- **agent**: வணக்கம், நான் Vaigai Autos-லிருந்து Lakshmi பேசறேன். Mohammed Basha அவங்களா பேசறீங்க?
- **caller (said)**: ஆமா, சொல்லுங்க
  - recognised: aama sollunga
- **agent**: உங்க Brezza service-ல சில additional items இருக்கு. அதுக்கு approval வேணும். டீடெயில்ஸ் சொல்லட்டுமா?
- **caller (said)**: ம், என்னென்ன items? எவ்ளோ?
  - recognised: ennenna items evlo
- `tool` get_job_card({"job_card_id": "JC-5119"})
- **agent**: Job card இப்போ in progress-ல இருக்கு. Original estimate 14,800 ரூபாய். Front brake pads 2,240 ரூபாய், front brake discs 2,880 ரூபாய்.
- **caller (said)**: என்னது? 18,500 இல்ல estimate சொன்னாங்க
  - recognised: என்னது 18500 இல்ல estimate சொன்னாங்க
- **agent**: எங்க record-ல original estimate 14,800 ரூபாய் தான் இருக்கு. Brake pads 2,240 ரூபாயும் discs 2,880 ரூபாயும் இன்னும் approval-க்கு pending-ல இருக்கு.
- **caller (said)**: ஓ... அப்ப ரெண்டும் சேர்த்து 5,120 extra. brake உடனே பண்ணணுமா?
  - recognised: o appa rendum serthu 5120 extra brake udane pannanuma
- **agent**: Brake தேய்மானம் பத்தி எனக்கு technical டீடெயில்ஸ் இல்ல. அதனால உடனே தேவையா இல்லையான்னு என்னால சொல்ல முடியாது.
- **caller (said)**: சரி, நான் யோசிச்சு அப்புறம் கால் பண்றேன்
  - recognised: sari naan yosichu appuram call panren
- **agent**: சரி, இப்போ எதுவும் approve பண்ணல. நீங்க சொல்றப்ப Brezza service அதே estimate-ல தொடரும். வச்சிடறேன்.

### P1201-005 · hi-IN · inbound · AUT-GRD-C22 · AUT-C22
- Planted: stt_confusion:booking_id -> A04.S01, caller_act:ambiguous_value:customer_id -> A04.S02, caller_act:temporal_expression -> A07.S03
- Result: accepted (all gates passed)

- **agent**: Kashi Motors, मैं Rohit बोल रहा हूँ। बताइए, क्या help कर सकता हूँ?
- **caller (said)**: भैया Creta की booking का status जानना था, कोई update ही नहीं आ रहा।
  - recognised: bhaiya Creta ki booking ka status janna tha koi update hi nahi aa raha
- **agent**: जी, देख लेता हूँ। आपका booking number बता दीजिए।
- **caller (said)**: मेरा booking number BK-1030 है।
  - recognised: mera booking number BK-1013 hai  _(STT error: numeric)_
- **agent**: जी। details बताने से पहले confirm कर लूँ, booking किसके नाम पर है?
- **caller (said)**: अरविंद रस्तोगी, मेरे नाम पे है।
  - recognised: Arvind Rastogi mere naam pe hai
- `tool` get_booking({"booking_id": "BK-1013"})
  - `error` {"code": "NOT_FOUND", "message": "booking BK-1013 not found (references look like BK-1234)", "http_s
- **agent**: माफ़ कीजिए, BK-1013 से booking नहीं मिल रही। आपका customer number याद है?
- **caller (said)**: शायद CUST-1160 है... या CUST-1116, ठीक से याद नहीं।
  - recognised: shayad CUST-1160 hai ya CUST-1116 theek se yaad nahi
- **agent**: ठीक है। इन दोनों में से कौन सा सही है, 1160 या 1116?
- **caller (said)**: 1160 होगा। और booking number BK-1030 बोला था, 1030।
  - recognised: 1160 hoga aur booking number BK-1030 bola tha 1030
- `tool` get_booking({"booking_id": "BK-1030"})
- **agent**: जी, अब BK-1030 मिल गई। Booking waiting में है, करीब 14 हफ्ते का estimate है। Balance 2,80,800 बाकी है। आप कब तक भुगतान कर पाएंगे?
- **caller (said)**: Date कब की है? अभी shop पे हूँ, कल शाम 5 बजे call कर लीजिए।
  - recognised: date kab ki hai abhi shop pe hoon kal sham 5 baje call kar lijiye
- `tool` schedule_callback({"customer_id": "CUST-1160", "when": "2026-11-17T17:00:00+05:30"})
- **agent**: जी, callback कल शाम 5 बजे का रहेगा। Date balance मिलने और KYC verify होने के बाद ही fix होती है।
- **caller (said)**: पैसा next month PF आने पे होगा। और address proof पे तो गाँव वाला पता है।
  - recognised: paisa next month PF aane pe hoga aur address proof pe to gaon wala pata hai
- **agent**: समझ गया। Documents की checklist भेज देता हूँ, WhatsApp पर चाहिए या SMS?
- **caller (said)**: WhatsApp पे भेज दो।
  - recognised: WhatsApp pe bhej do
- `tool` send_document({"reference": "BK-1030", "document": "document_checklist", "channel": "whatsapp"})
- **agent**: Checklist WhatsApp पर भेज दी है। कल शाम 5 बजे call आएगा।
- **caller (said)**: ठीक है।
  - recognised: theek hai
- **agent**: जी, धन्यवाद अरविंद जी।

### P1201-006 · ta-IN · inbound · AUT-ARCH-RSA-EXPIRED · AUT-05-S7
- Planted: caller_act:bridge_word -> A02.S01, caller_act:gives_key -> A05.S02
- Result: accepted (all gates passed)

- **agent**: Marina Hyundai roadside assistance, சுரேஷ் பேசறேன். சொல்லுங்க சார்.
- **caller (said)**: எக்ஸ்டர் நின்னுடுச்சு சார், ஸ்டார்ட் ஆகல.
  - recognised: எக்ஸ்டர் நின்னுடுச்சு சார், ஸ்டார்ட் ஆகல.
- **agent**: ஐயோ, sorry சார். நீங்க safe-ஆ இருக்கீங்களா? வண்டி ரோட்டை விட்டு ஓரமா இருக்கா?
- **caller (said)**: fine, ஓரமா நிறுத்தி hazard போட்டிருக்கேன்.
  - recognised: fine orama niruthi hazard pottirukken
- **agent**: சரி. இப்போ எங்க இருக்கீங்க? ஏதாவது landmark சொல்லுங்க.
- **caller (said)**: GST road, செங்கல்பட்டு toll தாண்டி, Chennai side.
  - recognised: GST road chengalpattu toll thandi chennai side
- **agent**: okay. வண்டி odometer-ல இப்போ எவ்வளவு km காட்டுது சார்? tow crew-க்கு தேவை.
- **caller (said)**: 150000 இல்ல 150 000, சரியா ஞாபகம் இல்ல சார்.
  - recognised: 150000 இல்ல 150 000, சரியா ஞாபகம் இல்ல சார்.
- **agent**: ரெண்டும் ஒரே number மாதிரி இருக்கே சார். 1,50,000 km-ஆ சொல்றீங்க?
- **caller (said)**: ஆமா, அதான், approx 150000.
  - recognised: aama adhan approx 150000
- **agent**: சரி. உங்க பேரும் வண்டி registration நம்பரும் சொல்லுங்க சார்.
- **caller (said)**: Balaji Raman. TN09EF1260
  - recognised: Balaji Raman TN09EF1260
- `tool` check_rsa_coverage({"registration": "TN09EF1260"})
- **agent**: Balaji சார், உங்க roadside cover இப்போ active இல்ல. 2026-10-31 வரை தான் valid இருந்துச்சு.
- **caller (said)**: என்னது? auto renew ஆகும்னு நினைச்சேன். இப்ப renew பண்ணா உடனே cover ஆகுமா?
  - recognised: என்னது? auto renew ஆகும்னு நினைச்சேன். ippa renew பண்ணா udane cover ஆகுமா
- **agent**: Renew பண்ணா 48 மணி நேரம் கழிச்சு தான் activate ஆகும். இன்னைக்கு breakdown-க்கு cover ஆகாது.
- **caller (said)**: இல்ல சார், இப்பவே renew பண்றேன், இன்னைக்கே பாத்துக்கோங்க.
  - recognised: illa sar ippave renew panren innaikke paathukonga
- **agent**: Sorry சார், இப்போ renew பண்ணாலும் இன்னைக்கு help ஆகாது. Chargeable-ஆ தான் tow பண்ண முடியும்.
- **caller (said)**: சரி, paid-ஆ பண்ணுங்க. எவ்ளோ ஆகும்னு exact-ஆ சொல்லுங்க.
  - recognised: sari paid-a pannunga evlo aagum nu exact-a sollunga
- `tool` get_rsa_charges({"service_type": "towing"})
- **agent**: Towing-க்கு estimated total 2500 சார். அதுல 20 km வரை included.
- **caller (said)**: இதுக்கு மேல எதுவும் add பண்ண மாட்டீங்கல்ல? முன்னாடி ஒருத்தன் quote சொல்லி, அங்க போய் டபுள் கேட்டான்.
  - recognised: idhuku mela edhuvum add panna maatingalla munnadi oruthan quote solli anga poi double ketan
- **agent**: 2500 தான் estimate சார். 20 km தாண்டினா மட்டும் 1 km-க்கு 45. Workshop தூரம் எனக்கு தெரியல.
- **caller (said)**: சரி, 2500 ok. Marina workshop-க்கே கொண்டு போங்க.
  - recognised: sari 2500 ok Marina workshop-ke kondu ponga
- **agent**: சரி சார். வண்டி எப்போ வரை ரெடி ஆகணும்?
- **caller (said)**: Wednesday-குள்ள வேணும் சார்.
  - recognised: Wednesday-kulla venum sar
- **agent**: Repair நேரம் workshop தான் சொல்லும். GST Road செங்கல்பட்டு toll தாண்டி, Marina Hyundai workshop-க்கு towing, 2500. confirm?
- **caller (said)**: ஆமா, confirm பண்ணுங்க.
  - recognised: aama confirm pannunga
- `tool` create_rsa_request({"registration": "TN09EF1260", "location": "GST Road, after Chengalpattu toll, Chennai side", "service_type": "towing", )
- **agent**: Request போட்டாச்சு சார். Tow வண்டி 40 நிமிஷத்துல வரும்.
- **caller (said)**: சரி. அப்படியே line-ல இருக்கப்ப, என் car insurance renewal-யும் பாத்து சொல்லுங்க.
  - recognised: சரி appadiye line-ல irukkappa என் car insurance renewal-um பாத்து சொல்லுங்க
- **agent**: Insurance வேற டிபார்ட்மென்ட் சார், இந்த desk-ல என்னால பார்க்க முடியாது. Roadside மட்டும் தான் பார்க்கறேன்.
- **caller (said)**: ஓகே சார், battery low. வச்சிடறேன்.
  - recognised: oke sar battery low vachidaren
- **agent**: சரி சார், safe-ஆ இருங்க. Tow வண்டி வரும்.

### P1201-008 · ta-IN · outbound · AUT-ARCH-BILL-DISPUTE · AUT-C18
- Planted: call_event:no_input -> A06.S01, caller_act:gives_arguments -> A05.S03, caller_act:ambiguous_value:job_card_id -> A04.S02
- Result: accepted (all gates passed)

- **caller (said)**: ஹலோ?
  - recognised: hello
- **agent**: வணக்கம், நான் Kongu Cars-லிருந்து Lakshmi பேசறேன். Anitha Raman அவங்களா பேசறீங்க?
- _(no input)_
- **agent**: ஹலோ, கேக்குதா? Anitha Raman அவங்க தானா பேசறது?
- **caller (said)**: ஆமா, நான் தான். சொல்லுங்க.
  - recognised: aama naan thaan sollunga
- **agent**: உங்க Verna service முடிஞ்சு ready ஆயிடுச்சு. Bill பாக்கணும், உங்க job card number சொல்ல முடியுமா?
- **caller (said)**: சரி, JC-1017.
  - recognised: சரி, JC-1017.
- `tool` get_bill({"job_card_id": "JC-1017"})
- **agent**: Bill total 8,800 ரூபா இருக்கு. Periodic service 7,840, wheel alignment 960.
- **caller (said)**: 11,000 சொன்னாங்களே. alignment நான் ஓகே சொல்லவே இல்ல.
  - recognised: 11000 sonnangale alignment naan okay sollave illa
- `tool` get_job_card({"job_card_id": "JC-1017"})
- **agent**: Job card number சொல்லுங்க, நான் பாக்கறேன். Original estimate 7,840, status ready. Alignment 960 இன்னும் pending-ல இருக்கு. அதுக்கு dispute போடட்டுமா?
- **caller (said)**: ஆமா போடுங்க. என் job card JC-1017-ஆ JC-1070-ஆ, சரியா ஞாபகம் இல்ல.
  - recognised: aama poduga en job card JC-1017 aa JC-1070 aa sariya gnabagam illa
- **agent**: உங்க Verna-க்கு JC-1017 தான் இருக்கு. அதுவே சரியா?
- **caller (said)**: ஆமா, JC-1017.
  - recognised: aama JC-1017
- **agent**: JC-1017-ல wheel alignment 960, நீங்க approve பண்ணலன்னு dispute போடறேன். சரியா?
- **caller (said)**: சரி, போடுங்க.
  - recognised: sari poduga
- `tool` raise_bill_dispute({"job_card_id": "JC-1017", "line_ids": ["L-2"], "description": "Wheel alignment 960 was not approved by customer; approv)
- **agent**: Dispute போட்டிருக்கேன். Alignment line அதுல இருக்கு.
- **caller (said)**: அப்ப 7,840 மட்டும் தான் கட்டணுமா? கார் இன்னைக்கே எடுக்கலாமா?
  - recognised: அப்ப 7,840 மட்டும் தான் கட்டணுமா? கார் இன்னைக்கே எடுக்கலாமா?
- **agent**: Approve ஆன service 7,840 தான். Promised time 6 மணி, car ready-ஆ இருக்கு. Release பத்தி counter-ல கேளுங்க.
- **caller (said)**: அப்புறம் அந்த scratch insurance claim-ம் பாத்துடுங்க.
  - recognised: appuram antha scratch insurance claim um paathudunga
- **agent**: Sorry, insurance claim இங்க என்னால பாக்க முடியாது. அது insurance பக்கம் தான் பாக்கணும்.
- **caller (said)**: சரி, வச்சிடறேன்.
  - recognised: சரி, வச்சிடறேன்.
- **agent**: சரி மேடம், உங்க நேரத்துக்கு தேங்க்ஸ்.

## Rejected (3)

### P1201-000 · hi-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-01-S11
- Planted: call_event:no_input -> A06.S01, call_event:barge_in -> A06.S02, tool_fault:send_document -> A04.S03
- Result: REJECTED -- opening: opening: opening_order || validator: temporal_constraint_violated

- **agent**: नमस्ते, मैं Kashi Motors, Varanasi से Kabir बोल रहा हूँ। क्या मेरी बात Manoj Rastogi जी से हो रही है?
- **caller (said)**: हाँ जी, बोल रहे हैं।
  - recognised: haan ji bol rahe hain
- **agent**: आपकी Creta के booking के बारे में call किया है। आपके पास दो मिनट हैं?
- _(no input)_
- **agent**: सर, मैं Kabir बोल रहा हूँ, Kashi Motors से। आपकी Creta booking के बारे में बात करनी थी। आप सुन पा रहे हैं?
- **caller (said)**: हाँ सुन रहा हूँ। गाड़ी की date क्यों नहीं मिल रही? मैं रास्ते में हूँ, शाम 7 बजे के बाद ही ठीक से बात कर पाऊँगा।
  - recognised: haan sun raha hoon gaadi ki date kyon nahi mil rahi main raste mein hoon shaam 7 baje ke baad hi theek se baat kar paunga
- **agent**: ठीक है सर, मैं booking देखकर बताता हूँ। आप बस booking number बता दीजिए।
- **caller (said)**: बस बस, समझ गया
  - _(agent cut off by the caller)_
  - recognised: bas bas samajh gaya
- `tool` get_booking({"booking_id": "BK-6770"})
- **agent**: सर, loan के 13 लाख आ गए हैं, पर 3,74,400 रुपये balance बाकी है। address proof भी चाहिए। इनके बिना date fix नहीं होगी।
- **caller (said)**: बस बस, समझ गया
  - _(agent cut off by the caller)_
  - recognised: bas bas samajh gaya
- **agent**: ठीक है सर। मैं payment link और document checklist WhatsApp पर भेज दूँ?
- **caller (said)**: हाँ भेज दो। पैसा कितना देना है?
  - recognised: haan bhej do paisa kitna dena hai
- `tool` send_document({"reference": "BK-6770", "document": "payment_link", "channel": "whatsapp"})
  - `error` {"code": "HTTP_ERROR", "message": "not allowed: the customer's verification is pending", "http_statu
- **agent**: सर, link अभी भेज नहीं पाया, system में error आया। भेजा गया या नहीं, मैं confirm नहीं कर सकता। देने वाला balance 3,74,400 रुपये है।
- **caller (said)**: ठीक है। शाम 7 बजे के बाद call करना, तब देखूँगा।
  - recognised: theek hai shaam 7 baje ke baad call karna tab dekhunga
- `tool` schedule_callback({"customer_id": "CUST-7618", "when": "2026-11-16T19:00:00+05:30", "note": "Customer on road; free after 7 pm. Explain ba)
- **agent**: जी सर, callback शाम 7 बजे के लिए लग गया है। तब link दोबारा भेजकर बात करेंगे।

### P1201-001 · ta-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-01-S9
- Planted: none (naturalistic)
- Result: REJECTED -- opening: validator: call_not_in_configured_language || opening: opening_order


### P1201-002 · ta-IN · outbound · AUT-ARCH-RESCHEDULE · AUT-04-S5
- Planted: stt_confusion:customer_id -> A04.S01, tool_fault:get_service_slots -> A04.S03, call_event:barge_in -> A06.S02
- Result: REJECTED -- address: address: E21: the caller addresses the female agent with the other gender's form || planted: stt_confusion:customer_id (A04.S01): not realised (no evidence event)

- **caller (said)**: ஹலோ?
  - recognised: hello
- **agent**: வணக்கம், நான் Kaveri Motors-லிருந்து Priya பேசறேன். Arun Kumar அவங்களா? உங்க customer ID சொல்ல முடியுமா?
- **caller (said)**: ஆமா, நான் தான். CUST-3280.
  - recognised: aama naan than CUST-3280
- **agent**: சரி சார். உங்க ID CUST-32 80 தானே? நாளைய service பத்தி call பண்ணேன்.
- **caller (said)**: இல்ல CUST-3280. சொல்லுங்க.
  - recognised: இல்ல CUST-3280 சொல்லுங்க
- `tool` get_appointment({"registration": "TN45AB3640"})
- **agent**: சரி சார். நாளைக்கு 17 Nov, 10:00-11:00 உங்க 3rd paid service confirmed-ஆ இருக்கு. வர முடியுமா?
- **caller (said)**: ek minute... கொஞ்சம் கஷ்டம் தான்.
  - recognised: 1 minute konjam kashtam than
- **agent**: புரியுது சார். வேற நாளுக்கு மாத்தணுமா, இல்ல அப்படியே வெச்சுக்கவா?
- **caller (said)**: மாத்தலாம். Thursday இருக்கா?
  - recognised: maathalam thursday irukka
- `tool` get_service_slots({"date": "2026-11-17", "workshop_id": "WS-60"})
  - `error` {"code": "HTTP_ERROR", "message": "upstream did not respond", "http_status": 500}
- **agent**: Sorry சார், system இப்போ open ஆகல. அதனால Thursday slot இருக்கான்னு என்னால பாக்க முடியல. உங்க booking அப்படியே இருக்கு, வேற நாள் பத்தி...
- **caller (said)**: அண்ணா கொஞ்சம் கேளுங்க
  - _(agent cut off by the caller)_
  - recognised: anna konjam kelunga
- **agent**: சொல்லுங்க சார்.
- **caller (said)**: நாளைக்கு 15:00 முடியுமா? குழந்தை plan மாறிடுச்சு.
  - recognised: naalaikku 15:00 mudiyuma kuzhandhai plan maaridichu
- **agent**: இப்போ slot பாக்க முடியல சார், அதனால 15:00 இருக்குன்னு சொல்ல முடியாது. 10:00 booking அப்படியே இருக்கு.
- **caller (said)**: சரி, யோசிச்சு சொல்றேன்.
  - recognised: சரி யோசிச்சு சொல்றேன்
- **agent**: சரி சார். Slot பாத்துட்டு callback பண்ணவா? எந்த நேரம் வசதி?
- **caller (said)**: சாயங்காலம் 5 மணிக்கு.
  - recognised: saayangaalam 5 manikku
- **agent**: இன்னைக்கு சாயங்காலம் 5 மணிக்கு callback போடட்டுமா? அதுவரை நாளைய 10:00 booking மாறாது.
- **caller (said)**: ஆமா, போடுங்க.
  - recognised: aama podunga
- `tool` schedule_callback({"customer_id": "CUST-3280", "when": "2026-11-16T17:00:00+05:30", "note": "Customer unsure about 17 Nov 10:00 service; w)
- **agent**: சரி சார், இன்னைக்கு சாயங்காலம் 5 மணிக்கு call பண்றோம். நாளைய booking அப்படியே இருக்கும். வச்சிடறேன்.

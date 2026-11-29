# SAMPLE_CALLS (synthetic v2 calls; no production text)

## Accepted (2)

### P1301-003 · ta-IN · outbound · AUT-ARCH-COMPLAINT-REOPEN · AUT-06-S4
- Planted: caller_act:temporal_expression -> A07.S03
- Result: accepted (all gates passed)

- **caller (said)**: ஹலோ?
  - recognised: ஹலோ?
- **agent**: வணக்கம், நான் Kaveri Motors-லிருந்து Meena பேசறேன். Prakash Natarajan பேசறீங்களா?
- **caller (said)**: ஆமா. என் Nexon complaint close ஆயிடுச்சுன்னு மெசேஜ் வந்துச்சு, ஆனா இன்னும் சரியாகல.
  - recognised: ஆமா. என் Nexon complaint close ஆயிடுச்சுன்னு மெசேஜ் வந்துச்சு, ஆனா இன்னும் சரியாகல.
- **agent**: sorry சார், கேட்டு வருத்தமா இருக்கு. உங்க customer ID சொல்ல முடியுமா?
- **caller (said)**: CUST-2719... இல்ல, CUST-2791-ஆ இருக்கும். சரியா ஞாபகம் இல்ல.
  - recognised: CUST-2719... இல்ல, CUST-2791-ஆ இருக்கும். சரியா ஞாபகம் இல்ல.
- **agent**: ரெண்டுல எது சரியான ID-னு சொல்லுங்க, confirm பண்ணிக்கறேன்.
- **caller (said)**: 2719 தான்.
  - recognised: 2719 தான்.
- **agent**: சரி. உங்க complaint number சொல்லுங்க சார்.
- **caller (said)**: CMP... ... 1080
  - recognised: CMP... ... 1080
- **agent**: CMP-1080 தானே சார்? சரியா இருக்கான்னு confirm பண்ணிக்கறேன்.
- **caller (said)**: illa illa, 1080. CMP-1080.
  - recognised: illa illa, 1080. CMP-1080.
- **agent**: சரி, ஒரு second, check பண்றேன்.
- `tool` get_complaint({"complaint_id": "CMP-1080"})
- **agent**: பார்த்துட்டேன் சார், 7 Nov-ல resolved-னு போட்டிருக்கு. இப்ப என்ன பிரச்சனை இருக்கு?
- **caller (said)**: dashboard-la rattle sound varudhu, AC cooling [noise] boo-
  - recognised: dashboard-la rattle sound varudhu, AC cooling [noise] boo-
- **agent**: AC பத்தி முழுசா கேக்கல சார். மறுபடி சொல்ல முடியுமா, எப்போலிருந்து?
- **caller (said)**: AC cooling வீக் ஆ தான் இருக்கு. 7 க்கு அப்புறம் கொஞ்ச நாள்ல ரெண்டும் திரும்ப வந்துச்சு.
  - recognised: AC cooling வீக் ஆ தான் இருக்கு. 7 க்கு அப்புறம் கொஞ்ச நாள்ல ரெண்டும் திரும்ப வந்துச்சு.
- **agent**: சரி. Nexon-ல dashboard rattle, weak AC cooling, 7 Nov-க்கு சில நாள் அப்புறம் திரும்ப வந்துச்சு, 2 visits ஆயிருக்கு. Reopen பண்ணட்டுமா?
- **caller (said)**: ஆமா, பண்ணுங்க. அப்புறம் manager கிட்ட பேசணும்.
  - recognised: ஆமா, பண்ணுங்க. அப்புறம் manager கிட்ட பேசணும்.
- `tool` reopen_complaint({"complaint_id": "CMP-1080", "description": "Customer reports rattling noise from the dashboard and weak AC cooling on t)
- **agent**: Complaint reopen ஆயிடுச்சு சார், {sla_hours} மணி நேரத்துக்குள்ள பாப்பாங்க. Manager-கிட்ட இப்பவே transfer பண்ணவா, இல்ல callback வேணுமா?
- **caller (said)**: ippa break konja neram dhan. naalaikku saayanthiram 6 mani ku mela manager callback pannach sollunga.
  - recognised: ippa break konja neram dhan. naalaikku saayanthiram 6 mani ku mela manager callback pannach sollunga.
- `tool` schedule_callback({"customer_id": "CUST-2719", "when": "2026-11-17T18:00:00+05:30", "note": "Customer asked for manager callback after 6 p)
- **agent**: சரி சார், callback {when} க்கு schedule ஆயிடுச்சு. நாளைக்கு சாயந்திரம் manager call பண்ணுவாங்க. வச்சிடறேன்.

### P1301-004 · hi-IN · outbound · AUT-ARCH-ESTIMATE · AUT-04-S10
- Planted: none (naturalistic)
- Result: accepted (all gates passed)

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: नमस्ते, मैं Ganga Auto से Swati बोल रही हूँ। क्या मेरी बात Sandeep Gupta जी से हो रही है?
- **caller (said)**: Haan ji, bol raha hoon
  - recognised: Haan ji, bol raha hoon
- **agent**: जी Sandeep जी, आपकी i20 की service चल रही है और brake का extra काम निकला है। मैं job card देखती हूँ, एक second।
- `tool` get_job_card({"job_card_id": "JC-6714"})
- **agent**: System थोड़ा slow है, एक बार और देखती हूँ।
- `tool` get_job_card({"job_card_id": "JC-6714"})
- **agent**: Job card में original estimate 14,800 रुपये है और काम अभी in progress है।
- **caller (said)**: Mujhe to 18,500 bola tha, ya 14,800, pata nahi
  - recognised: Mujhe to 18,500 bola tha, ya 14,800, pata nahi
- **agent**: आपके हिसाब से कौन सा सही है, 18,500 या 14,800?
- **caller (said)**: 14,500... nahi nahi, 14,800
  - recognised: 14,500... nahi nahi, 14,800
- **agent**: ठीक है, 14,800। इसके ऊपर दो brake items हैं: front brake pads 2,240 रुपये और front discs 2,880 रुपये।
- **caller (said)**: total kitna hua?
  - _(agent cut off by the caller)_
  - recognised: total kitna hua?
- **agent**: अगर दोनों brake items जुड़ें तो कुल 19,920 रुपये होगा। अभी approved सिर्फ 14,800 है। Brake का काम करवाना है क्या?
- **caller (said)**: Budget tight hai, pehle wala hi, boo-[noise] 6 baje tak chahiye
  - recognised: Budget tight hai, pehle wala hi, boo-[noise] 6 baje tak chahiye
- **agent**: पहले वाला मतलब front brake pads, 2,240 रुपये, सही? Discs छोड़ दें?
- **caller (said)**: Haan wahi
  - recognised: Haan wahi
- **agent**: ठीक है। सिर्फ front brake pads 2,240 रुपये, discs नहीं। ये 14,800 के ऊपर जुड़ेंगे। मैं pads approve कर दूँ?
- **caller (said)**: Hello? Awaaz nahi aa rahi, baad mein baat karta hoon
  - recognised: Hello? Awaaz nahi aa rahi, baad mein baat karta hoon
- **agent**: ठीक है Sandeep जी। अभी मैंने कुछ approve नहीं किया है, आप फिर बात कर लीजिए।

## Rejected (3)

### P1301-000 · ta-IN · inbound · AUT-ARCH-BOOKING-CANCEL · AUT-01-S7
- Planted: call_event:barge_in -> A06.S02, call_event:no_input -> A06.S01
- Result: REJECTED -- authority: validator: ungrounded_identifier || authority: E25: presents the customer's claim 25000 as verified (G1 authority: customer claim)

- **agent**: வணக்கம், Kaveri Motors, நான் Vignesh பேசறேன். சொல்லுங்க, என்ன ஹெல்ப் பண்ணணும்?
- **caller (said)**: Booking status venum, Creta booking.
  - recognised: Booking status venum, Creta booking.
- **agent**: சரி மேடம். details சொல்றதுக்கு முன்னாடி, booking யார் பேர்ல இருக்கு?
- **caller (said)**: ம்... Gayathri.
  - recognised: ம்... Gayathri.
- **agent**: சரி Gayathri மேடம். உங்க booking number சொல்லுங்க.
- **caller (said)**: BK... ... 8002
  - recognised: BK... ... 8002
- **agent**: ஒரு நிமிஷம், system-ல check பண்றேன்.
- `tool` get_booking({"booking_id": "BK-8002"})
- **agent**: உங்க Creta SX(O) booking-க்கு இன்னும் 14 வாரம் ஆகும். Balance due எதுவும் இல்ல.
- **caller (said)**: 14 weeks aa? Ithu romba jaasthi. Cancel pannunga.
  - _(agent cut off by the caller)_
  - recognised: 14 weeks aa? Ithu romba jaasthi. Cancel pannunga.
- **agent**: சரி மேடம். cancel பண்றதுக்கு முன்னாடி, 2000 ரூபா deduction இருக்கு. நீங்க 20000 கட்டிருக்கீங்க. cancel பண்ணட்டுமா?
- _(no input)_
- **agent**: மேடம், லைன்ல இருக்கீங்களா?
- **caller (said)**: Haan, bolo. Deduction enga? Full amount tharanum, naan 25000 katnen.
  - recognised: Haan, bolo. Deduction enga? Full amount tharanum, naan 25000 katnen.
- **agent**: நீங்க கட்டினது 20000 ன்னு record-ல இருக்கு மேடம், 25000 இல்ல. cancellation-க்கு 2000 deduction உண்டு, அது போக மீதி refund வரும்.
- **caller (said)**: Hmm okay. Seri, cancel pannunga.
  - recognised: Hmm okay. Seri, cancel pannunga.
- **agent**: சரி, 2000 deduction-உடன் cancel பண்றேன்.
- `tool` cancel_booking({"booking_id": "BK-8002", "reason": "customer request"})

### P1301-001 · hi-IN · outbound · AUT-ARCH-RESCHEDULE · AUT-C14
- Planted: none (naturalistic)
- Result: REJECTED -- validator: validator: temporal_constraint_violated

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: नमस्ते, मैं Awadh Motors से Ritika बोल रही हूँ। क्या मेरी बात Mohit Gupta जी से हो रही है?
- **caller (said)**: Haan ji, boliye, main gaadi chala raha hoon.
  - recognised: Haan ji, boliye, main gaadi chala raha hoon.
- **agent**: जी, आपकी Creta की service का reminder था। मैं appointment देख लेती हूँ।
- `tool` get_appointment({"registration": "UP32AB6370"})
- **agent**: कल 17 नवंबर, सुबह 10 से 11 बजे आपकी 3rd paid service का slot confirmed है। क्या आप आ पाएँगे?
- **caller (said)**: Are kal nahi ho payega, kal subah client review hai. Ise aage kar do.
  - recognised: Are kal nahi ho payega, kal subah client review hai. Ise aage kar do.
- **agent**: ठीक है, कौन सा दिन या time आपके लिए ठीक रहेगा?
- **caller (said)**: Wo... parson nahi, uske agle din, ... matlab 5... nahi nahi, 6 tareekh... matlab Shaniwar tak karwana hai bas.
  - recognised: Wo... parson nahi, uske agle din, ... matlab 5... nahi nahi, 6 tareekh... matlab Shaniwar tak karwana hai bas.
- **agent**: जी, शनिवार 21 नवंबर है। मैं पहले वो slots देख लेती हूँ जो खुले हैं, एक second।
- `tool` get_service_slots({"date": "2026-11-17", "workshop_id": "WS-60"})
- **agent**: माफ़ कीजिए, मैंने कल की date देखी। कल सिर्फ़ 15:00 से 16:00 का slot खुला है। आप दूसरे दिन के लिए बताइए, किस तारीख को देखूँ?
- **caller (said)**: Kal toh [noise] nahi... mujhe boo- abhi baat nahi ho payegi, meeting hai. Shaam ko call kar lena.
  - recognised: Kal toh [noise] nahi... mujhe boo- abhi baat nahi ho payegi, meeting hai. Shaam ko call kar lena.
- **agent**: ठीक है, मौजूदा booking वैसी ही रहेगी। शाम को किस time call करूँ?
- **caller (said)**: 6 baje ke baad kar lena.
  - recognised: 6 baje ke baad kar lena.
- **agent**: ठीक है, मैं 6 बजे का callback लगा देती हूँ।
- `tool` schedule_callback({"customer_id": "CUST-5313", "when": "2026-11-16T18:00:00+05:30", "note": "Customer wants to reschedule APT-2330 from 17)
- **agent**: Callback आज 6 बजे शाम का लग गया है। तब तक कल की booking वैसी ही रहेगी।

### P1301-002 · hi-IN · outbound · AUT-ARCH-DELIVERY-BLOCKED · AUT-01-S11
- Planted: caller_act:gives_arguments -> A05.S03, tool_fault:schedule_callback -> A04.S03
- Result: REJECTED -- promise: script: E18: English words in hi-IN script (नंबर); write them in Latin || promise: E18: the agent promises to send something but makes no send_document / send_quotation call

- **caller (said)**: Hello?
  - recognised: Hello?
- **agent**: नमस्ते, मैं Ganga Auto, Kanpur से Anjali बोल रही हूँ। क्या मेरी बात Mohit Gupta जी से हो रही है?
- **caller (said)**: Haan ji Mohit bol raha hu. Creta ki delivery Saturday 21 ko chahiye, loan toh ho gaya.
  - recognised: Haan ji Mohit bol raha hu. Creta ki delivery Saturday 21 ko chahiye, loan toh ho gaya.
- **agent**: जी Mohit जी, मैं आपकी booking देख लेती हूँ। आपका booking number BK-1080 ही है न?
- **caller (said)**: Yes
  - recognised: Yes
- `tool` get_booking({"booking_id": "BK-1080"})
- **agent**: जी, car allocate हो गई है। लेकिन अभी 4,05,600 का balance बाकी है और address proof भी pending है। इसलिए date अभी fix नहीं कर सकती।
- **caller (said)**: Arre loan toh disburse ho gaya na, aur 50000 booking ka bhi diya tha.
  - recognised: Arre loan toh disburse ho gaya na, aur 50000 booking ka bhi diya tha.
- **agent**: जी, loan के 13,00,000 आए हैं और आपके 65,000 जमा हैं। On-road price 21,60,600 है, तो 4,05,600 बाकी रहते हैं।
- **caller (said)**: Hmm ok. Toh kya karna hai mujhe, jaldi bata do. Number 98... nahi nahi, 97 wale pe bhej do.
  - recognised: Hmm ok. Toh kya karna hai mujhe, jaldi bata do. Number 98... nahi nahi, 97 wale pe bhej do.
- **agent**: आपको 4,05,600 का balance payment करना है और address proof देना है। मैं अभी कुछ भेज नहीं सकती, इसलिए किसी नंबर पर भेजने का वादा नहीं कर सकती। ये दोनों चीज़ें dealership में जमा करनी होंगी।
- **caller (said)**: Rehne do abhi, main kal shaam ko free hounga, tab call kar lena.
  - recognised: Rehne do abhi, main kal shaam ko free hounga, tab call kar lena.
- **agent**: ठीक है, मैं callback लगा देती हूँ। कल शाम मतलब 17 नवंबर, लगभग 6 बजे ठीक रहेगा?
- **caller (said)**: Haan 6 baje theek hai.
  - recognised: Haan 6 baje theek hai.
- `tool` schedule_callback({"customer_id": "CUST-1417", "when": "2026-11-17T18:00:00+05:30", "note": "Delivery date: balance 4,05,600 and address p)
  - `error` {"code": "HTTP_ERROR", "message": "not allowed: the customer's verification is pending", "http_statu
- **agent**: ek second, still checking, system थोड़ा slow है।
- `tool` schedule_callback({"customer_id": "CUST-1417", "when": "2026-11-17T18:00:00+05:30", "note": "Delivery date: balance 4,05,600 and address p)
- **agent**: माफ़ कीजिए, callback confirm नहीं हो पाया। मैं पक्का नहीं कह सकती कि लगा या नहीं, team आपको कल शाम call करने की कोशिश करेगी।
- **caller (said)**: Theek hai, chalo.
  - recognised: Theek hai, chalo.
- **agent**: ठीक है Mohit जी, आपका time देने के लिए शुक्रिया। नमस्ते।

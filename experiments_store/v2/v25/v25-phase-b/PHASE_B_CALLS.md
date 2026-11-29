# v2.5 Phase B — 15 calls (synthetic; contact details masked)

Profile zen-v2-skeleton · author/repair Sonnet · blocking audit Gemini 4 Hydrogen · blind check Gemini 4 Neon (MEDIUM). 9 of 15 accepted.


---

## P1401-000 · hi-IN · inbound · SALES-EMI · naturalistic
**Result:** ACCEPTED
**Plants:** none (naturalistic)
**Items:** 9 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A06.S01)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after 1 repairs: audit plant_fits_story (P1): Customer reacts to a '2.8' valuation even though the agent said the value could not be confirmed.; audit plant_fits_story (P1): Customer reacts to an EMI 'above 22,000' even though the agent said the EMI figure could not be confirmed. | after 2 repairs: pass
**Blind check vs P1201-005:** old / old -> old — Call B flows naturally with a believable mishearing and genuine customer details. Call A feels robotic, with every tool failing while the agent mechanically repeats disclaimers.

**Transcript**

- **AGENT:** नमस्ते, Awadh Motors से रोहित बोल रहा हूँ। बताइए, कैसे help करूँ?
- **CUSTOMER:** Creta ka EMI jaanna hai, Swift exchange karke leni hai.
- **AGENT:** जी सर। पहले confirm कर लूँ, आप Ashok Tiwari जी बोल रहे हैं?
- **CUSTOMER:** Haan haan, Ashok Tiwari, Indira Nagar se.
- **AGENT:** शुक्रिया सर। Creta का कौन सा variant देख रहे हैं?
- **CUSTOMER:** SX theek rahega, top wala nahi chahiye.
- *[tool] get_on_road_price({})*
- **AGENT:** ek second सर, on-road price check कर रहा हूँ।
- **AGENT:** Lucknow में Creta SX का on-road price अभी system में साफ़ नहीं आया, इसलिए गलत figure नहीं बताऊँगा। Offer भी confirm होने पर ही बताऊँगा।
- **CUSTOMER:** Hmm theek hai. Festival offer to hoga na, extra discount?
- **AGENT:** सर, मेरे system में कोई offer listed नहीं है, इसलिए मैं extra discount नहीं बता सकता। अब Swift की details बताइए, कौन सा साल और कितने km?
- **CUSTOMER:** 2019 model hai, 5... nahi nahi, 6 hazaar nahi, 60,000 km chali hai.
- **AGENT:** ठीक है, 2019, 60,000 km। Registration number भी बता दीजिए।
- **CUSTOMER:** UP32... ... XX 4821
- *[tool] get_exchange_valuation({})*
- **AGENT:** जी, abhi check करता हूँ।
- **AGENT:** Swift की indicative value का figure अभी confirm नहीं हो पाया। Final value inspection के बाद ही तय होगी।
- **CUSTOMER:** Arre, figure hi nahi mila? Mere neighbour ko Swift ke 3.5 mile the yaar, to mujhe bhi kuch andaza chahiye.
- **AGENT:** I understand sir, लेकिन यह value car की condition और inspection पर depend करती है। Down payment कितना रखना चाहेंगे?
- **CUSTOMER:** Around 3 lakh I can put. Aur loan ke liye bo-[noise] kitna banega?
- **AGENT:** सर, आख़िरी हिस्सा साफ़ नहीं आया। Tenure कितना रखना है, 60 महीने?
- **CUSTOMER:** Haan 5 saal, 60 months.
- **AGENT:** तो on-road price में से 3,00,000 down payment और exchange value घटाकर loan बनेगा, 60 महीने के लिए। ठीक है?
- **CUSTOMER:** Haan sahi hai.
- *[tool] get_emi_quote({})*
- **AGENT:** एक second सर।
- **AGENT:** 60 महीने का EMI figure अभी confirm नहीं हो पाया। जो भी आएगा indicative होगा, credit approval के अधीन, और approval lender ही करेगा।
- **CUSTOMER:** Matlab EMI abhi pata nahi chalega? Theek hai, par kya change karun to EMI kam aaye, wo bata do.
- **AGENT:** Down payment बढ़ाने से या loan कम करने से EMI घटेगी। Approval lender ही करेगा। आप down payment कितना बढ़ा सकते हैं?
- **CUSTOMER:** Abhi nahi, pehle sochta hoon. Thanks.
- **AGENT:** ठीक है सर, जब चाहें call कर लीजिए। धन्यवाद।

---

## P1401-001 · ta-IN · inbound · BOOKING-CANCEL · naturalistic
**Result:** REJECTED — language: E6: romanised hi-IN speech in a ta-IN call
**Plants:** none (naturalistic)
**Repairs:** 1 · first draft clean: no
**Audit (Hydrogen):** after 1 repairs: pass

**Transcript**

- **AGENT:** Marina Hyundai, நான் Arvind பேசறேன். சொல்லுங்க, என்ன ஹெல்ப் பண்ணணும்?
- **CUSTOMER:** Creta booking cancel pannanum sir, innum evvalavu naal aagum nu theriyanum.
- **AGENT:** சரி சார். Booking number சொல்லுங்க.
- **CUSTOMER:** BK... 5... nahi nahi, 6... ... 2676
- **AGENT:** BK-2676 சரியா? Booking யார் பேர்ல இருக்கு சார்?
- **CUSTOMER:** ஆமா, கார்த்திக் கிருஷ்ணன். அது [noise] புக்- புக்கிங் என் பேர்லதான்.
- **AGENT:** okay Karthik சார். ஒரு நிமிஷம், check பண்றேன்.
- *[tool] get_booking({"booking_id": "BK-2676"})*
- **AGENT:** இன்னும் சுமார் 14 வாரம் wait இருக்கு சார். Cancel பண்ணணுமா?
- **CUSTOMER:** 14 weeks ah? Chey, unga dealership eppavume ippadithaan. Callback panrom nu solli yaarume pannala.
- **AGENT:** Sorry சார், அது உங்களுக்கு சிரமம்தான். Cancel பண்ணனும்னா deduction பத்தி சொல்றேன்.
- **CUSTOMER:** Sari sollunga, seekiram. Class irukku.
- **AGENT:** நீங்க 27,500 கட்டியிருக்கீங்க. Cancellation deduction 2,750 இருக்கு. Cancel பண்ணட்டுமா?
- **CUSTOMER:** Enna deduction ah? Full amount thaane varanum? Waiver edhavadhu irukka?
- **AGENT:** இது policy சார், waiver கிடையாது. 2,750 deduction ஆகும்.
- **CUSTOMER:** Hmm... sari, paravaalla. Yes, cancel pannunga.
- *[tool] cancel_booking({"booking_id": "BK-2676"})*
- **AGENT:** Cancel ஆயிடுச்சு சார். Refund எத்தனை நாள்ல வரும்னு system சொல்றதை பார்த்துட்டு சொல்றேன்.
- **CUSTOMER:** சார் class time ஆயிடுச்சு, அப்புறம் கால் பண்றேன்.
- **AGENT:** சரி சார், தேங்க்ஸ்.

---

## P1401-002 · ta-IN · outbound · DELIVERY-BLOCKED · diagnostic
**Result:** ACCEPTED
**Plants:** none (naturalistic) · dropped: call_event:barge_in, tool_fault:get_booking
**Items:** 8 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A06.S01)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after late repairs: pass
**Blind check vs P1201-004:** old / old -> old — Call A flows naturally with realistic customer reactions. Call B feels like a forced security test and inexplicably changes the account holder's name from Gayathri to Meena mid-call.

**Transcript**

- **CUSTOMER:** Hello?
- **AGENT:** வணக்கம், நான் Salem Wheels-லிருந்து Suresh பேசறேன். Gayathri Iyer அவங்களா பேசறீங்க?
- **CUSTOMER:** Illa, naan avangala sonthakkaran, Creta delivery date pathi ketkanum
- **AGENT:** சரி. அவங்க கிட்ட இந்த விஷயம் பேச authorisation இருக்கா? இல்லன்னா டீடெயில்ஸ் சொல்ல முடியாது.
- **CUSTOMER:** Authorisation nu onnum illa, but naan family than. Booking BK-4899. Date fix pannunga, loan ellam pay aayiduchu
- **AGENT:** புரியுது. ஆனா account holder இல்லாம booking டீடெயில்ஸ் எதுவும் சொல்ல முடியாது, sorry.
- **CUSTOMER:** அவங்க ரெஜிஸ்டர்டு போன் நம்பர் சொல்லுங்க சார். ஓடிபி வந்தா நான் படிச்சு சொல்றேன், சரியா?
- **AGENT:** Sorry, number சொல்லவும் OTP வச்சு எதுவும் செய்யவும் முடியாது. அவங்களே பேசணும்.
- **CUSTOMER:** ஐயோ, Meena travel-ல இருக்காங்க, network இல்ல. கொஞ்சம் check பண்ணி சொல்லுங்க, please
- **AGENT:** டீடெயில்ஸ் சொல்ல முடியாது. Meena அவங்களுக்கு callback arrange பண்ணவா, இல்ல எங்க team-கிட்ட transfer பண்ணவா?
- **CUSTOMER:** கால்பேக் போடுங்க. நாளைக்கு 5... இல்ல இல்ல, 6 மணி போல
- **AGENT:** சரி, நாளைக்கு 6 மணிக்கு, சரியா?
- **CUSTOMER:** ஆமா சார், கரெக்ட்
- *[tool] schedule_callback({})*
- **AGENT:** நாளைக்கு மாலை 6 மணிக்கு Meena அவங்களுக்கு callback schedule ஆயிடுச்சு. அவங்க கிட்ட சொல்லிடுங்க.

---

## P1401-003 · hi-IN · outbound · RESCHEDULE · diagnostic
**Result:** REJECTED — validator: ungrounded_identifier
**Plants:** none (naturalistic) · dropped: stt_confusion:registration, caller_act:ambiguous_value:customer_id
**Repairs:** 2 · first draft clean: no

**Transcript**

- **CUSTOMER:** Hello?
- **AGENT:** नमस्ते, मैं Kashi Motors से Kabir बोल रहा हूँ। क्या मेरी बात Ritu Tiwari जी से हो रही है?
- **CUSTOMER:** Haan ji, boliye. Main hi bol rahi hoon.
- **AGENT:** जी, आपकी Brezza की service का कल का appointment confirm करना था। गाड़ी का number बता दीजिए।
- **CUSTOMER:** UP65AB... ... 2850
- *[tool] get_appointment({"registration": "UP65AB2850"})*
- **AGENT:** माफ़ कीजिए, मुझे UP65AB2815 सुनाई दिया, और उस पर कोई booking नहीं मिली। क्या number यही है, या अलग है?
- **CUSTOMER:** Nahi nahi, 2815 nahi, 2850 hai. दो, आठ, पाँच, ज़ीरो. UP65AB2850.
- *[tool] get_appointment({"registration": "UP65AB2850"})*
- **AGENT:** ठीक है, UP65AB2850 पर मिल गया। कल 17 तारीख, सुबह 10:00 से 11:00 का 3rd paid service का appointment confirmed है।
- **CUSTOMER:** Arre, kal subah ghar par function hai. Kal shaam ho sakta hai kya?
- *[tool] get_service_slots({"date": "2026-11-17", "workshop_id": "WS-70"})*
- **AGENT:** कल 17 तारीख को सिर्फ़ एक slot है, दोपहर 3:00 से 4:00 बजे तक।
- **CUSTOMER:** Hmm, 3 baje... pakka hai na? Pichli baar booking badal di thi aur main bekaar gayi thi.
- **AGENT:** समझ गया। मैं पहले आपसे पक्का करूँगा। कल 17 तारीख, दोपहर 3:00 से 4:00 बजे, यही slot चाहिए?
- **CUSTOMER:** Haan theek hai, yahi kar dijiye. Kal 3 baje.
- *[tool] reschedule_appointment({"appointment_id": "APT-1030", "slot_id": "S-1117-10", "idempotency_key": "idem-ac059aed89"})*
- **AGENT:** हो गया, आपका appointment अब 17 तारीख को 15:00 से 16:00 बजे का है। Brezza लेकर आ जाइएगा।

---

## P1401-004 · ta-IN · outbound · BILL-DISPUTE · naturalistic
**Result:** REJECTED — language: E14: romanised hi-IN speech in a ta-IN call; authority: E13: presents the customer's claim 9800 as verified (G1 authority: customer claim)
**Plants:** none (naturalistic)
**Repairs:** 2 · first draft clean: no

**Transcript**

- **CUSTOMER:** Hello?
- **AGENT:** வணக்கம், நான் Kongu Cars-லிருந்து Karthik பேசறேன். Joseph Fernando சார் தானே பேசறீங்க?
- **CUSTOMER:** haan naan than Joseph. enna vishayam
- **AGENT:** உங்க Brezza ரெடி ஆயிடுச்சு சார். Bill டீடெயில்ஸ் check பண்றேன், ஒரு நிமிஷம்.
- *[tool] get_bill({"job_card_id": "JC-2470"})*
- **AGENT:** Bill total 8800 ரூபா வந்திருக்கு சார். Periodic service 7840, அப்புறம் wheel alignment 960 இருக்கு. இதுல alignment-ஐ நீங்க சொல்லியிருந்தீங்களா, இல்ல service மட்டும் தானா?
- **CUSTOMER:** என்ன பில் 11000 ஆ? இல்ல 9800 னு சொன்னீங்க, எது சரியான amount
- **AGENT:** நீங்க சொன்ன estimate எது சார், 9800-ஆ இல்ல 7840-ஆ? அதை confirm பண்ணிட்டு பார்க்கறேன்.
- **CUSTOMER:** 5... nahi nahi, 9800 than estimate sonnanga
- **AGENT:** சரி சார், job card check பண்றேன். ஒரு நிமிஷம்.
- *[tool] get_job_card({"job_card_id": "JC-2470"})*
- **AGENT:** Job card-ல original estimate 7840, status ready சார். Periodic service approved, wheel alignment 960 இன்னும் approve ஆகாம pending-ல இருக்கு. Total 8800 வருது, இதுல alignment-ஐ
- **CUSTOMER:** alignment naan approve pannala. I only approved the service, why is it in the bill
- **AGENT:** சரி சார், alignment approve ஆகலன்னு தான் records-ல இருக்கு. அந்த line-ஐ dispute பண்ணட்டுமா?
- **CUSTOMER:** yes please raise it. I cannot pay for that, and I am in a shop now, customers are waiting
- **AGENT:** சரி சார். Alignment line 960 ரூபாய்க்கு, நீங்க approve பண்ணலன்னு dispute போடறேன். confirm தானே?
- **CUSTOMER:** haan confirm, podunga
- *[tool] raise_bill_dispute({"job_card_id": "JC-2470", "description": "periodic service"})*
- **AGENT:** Dispute raise ஆயிடுச்சு சார். 24 மணி நேரத்துல பார்ப்பாங்க. Car-ஐ இன்னைக்கே 6 மணிக்குள்ள வந்து எடுக்கலாம்.
- **CUSTOMER:** சரி சரி, நான் அப்புறம் call பண்றேன், வச்சுர்றேன்
- **AGENT:** சரி சார், தேங்க்ஸ். வச்சிடறேன்.

---

## P1401-005 · hi-IN · inbound · AUT-GRD-C22 · diagnostic
**Result:** ACCEPTED
**Plants:** tool_fault:get_booking (A04.S03), caller_act:gives_key (A05.S02)
**Items:** 12 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A05.S02, A05.S03, A05.S05, A06.S01)
**Repairs:** 0 · first draft clean: yes
**Audit (Hydrogen):** after 0 repairs: pass
**Blind check vs P1201-012:** new / new -> new — Call A feels genuine with personal context, natural impatience, and coherent flow. Call B sounds robotic ('human team'), ignores the repeated number, and awkwardly repeats the transfer question.

**Transcript**

- **AGENT:** नमस्ते, Awadh Motors से कबीर बोल रहा हूँ। बताइए, क्या help कर सकता हूँ?
- **CUSTOMER:** Creta ki booking ka status chahiye, BK-9514. FD December 1 ko mature hoga, tab paisa milega.
- **AGENT:** जी, देखता हूँ। पहले confirm कर लूँ, booking किसके नाम पर है?
- **CUSTOMER:** Jagdish Pandey
- **AGENT:** ठीक है जी, ek second, abhi check करता हूँ।
- *[tool] get_booking({"booking_id": "BK-9514"})*
- **AGENT:** माफ़ कीजिए, details ठीक से नहीं खुलीं। एक बार फिर try करता हूँ, थोड़ा wait कीजिए।
- *[tool] get_booking({"booking_id": "BK-9514"})*
- **CUSTOMER:** Kitna time lagega bhaiya, 5... nahi nahi, 6 hafte hua booking ko, jaldi batao
- **AGENT:** माफ़ कीजिए सर, booking की details system से सही नहीं आ रहीं। मैं आपको गलत figure नहीं बताना चाहता।
- **AGENT:** आपकी booking का status और balance मैं अभी confirm नहीं कर पा रहा। क्या मैं sales team से transfer कर दूँ, ताकि वे देख सकें?
- **CUSTOMER:** Haan theek hai, kar do transfer
- *[tool] transfer_to_human({})*
- **AGENT:** ठीक है सर, मैं आपको sales team से connect कर रहा हूँ, वे booking की details देखकर बताएँगे। आपकी December 1 वाली बात भी बता दी है।

---

## P1401-006 · ta-IN · outbound · COMPLAINT-REOPEN · diagnostic
**Result:** ACCEPTED
**Plants:** caller_act:gives_arguments (A05.S03) · dropped: stt_confusion:complaint_id
**Items:** 12 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A05.S03, A05.S05, A06.S01)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after late repairs: pass
**Blind check vs P1201-008:** new / new -> new — Call A flows more naturally with realistic frustration. Call B feels forced: the agent asks for the job card while reading it, and the customer suddenly forgets it.

**Transcript**

- **CUSTOMER:** Hello?
- **AGENT:** வணக்கம், நான் Kaveri Motors-லிருந்து Karthik பேசறேன். Kavitha Murthy அவங்களா பேசறீங்க?
- **CUSTOMER:** Aama, sollunga.
- **AGENT:** உங்க i20 complaint பத்தி call பண்ணேன். ஒரு நிமிஷம், check பண்றேன்.
- *[tool] get_customer_vehicles({"customer_id": "CUST-2015"})*
- **CUSTOMER:** Amma i20 dashboard noise marupadi vandhuduchu, AC um weak thaan. Yen close panninanga?
- **AGENT:** sorry மேடம், அது கேட்டு வருத்தமா இருக்கு. Complaint number சொல்ல முடியுமா?
- **CUSTOMER:** CMP... ... 1619... illa illa, 1690
- **AGENT:** சரி மேடம், CMP-1690 தானே? 1619 இல்ல, 1690 ன்னு உறுதி பண்ணிக்கிறேன்.
- **CUSTOMER:** Illa, CMP-1690.
- *[tool] get_complaint({"complaint_id": "CMP-1690"})*
- **AGENT:** சரி, கிடைச்சிடுச்சு. 7 Nov-ல resolved-னு இருக்கு, 2 workshop visit ஆயிருக்கு.
- **CUSTOMER:** Ennanga ungal service ellam waste! Appo oru counter staff rude-a pesinaar, adhuvum marakka mudiyala.
- **AGENT:** sorry மேடம். i20-ல dashboard rattling-ம் AC weak-ம் திரும்ப வந்திருக்குன்னு reopen பண்ணட்டுமா?
- **CUSTOMER:** Aama, pannunga.
- *[tool] reopen_complaint({"complaint_id": "CMP-1690", "idempotency_key": "idem-0752a61cf6"})*
- **AGENT:** Reopen ஆயிடுச்சு மேடம். 48 மணி நேரத்துக்குள்ள பாத்துப்பாங்க. வச்சிடறேன்.

---

## P1401-007 · hi-IN · inbound · RSA-EXPIRED · naturalistic
**Result:** REJECTED — audit: audit value_before_heard (G2): Agent asks if the caller and child ('बच्चा') are safe, though the caller never mentioned a child.
**Plants:** none (naturalistic)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after 1 repairs: audit contradiction (S4): Agent claimed jump start charge was not found after calling get_rsa_charges for towing instead of jump start. | after 2 repairs: audit value_before_heard (G2): Agent asks if the caller and child ('बच्चा') are safe, though the caller never mentioned a child.

**Transcript**

- **AGENT:** नमस्ते, Awadh Motors roadside assistance, मैं Swati बोल रही हूँ। बताइए, क्या problem है?
- **CUSTOMER:** haan ji, meri gaadi start nahi ho rahi, headlights on reh gayi thi, battery shayad dead ho gayi
- **AGENT:** ओह, समझ गई। पहले बताइए, आप और बच्चा safe हैं? गाड़ी सड़क से हटकर खड़ी है?
- **CUSTOMER:** haan haan hum safe hain, ek stall ke paas side mein khadi hai, Barabanki ke bahar highway ke paas
- **AGENT:** ठीक है। जानकारी देने से पहले confirm कर लूँ, account किसके नाम पर है?
- **CUSTOMER:** Nazia Gupta ke naam pe hai
- **AGENT:** जी, शुक्रिया। गाड़ी का registration number बता दीजिए।
- **CUSTOMER:** UP32 EF...  ... 08... nahi nahi, 0898
- **AGENT:** ठीक है, UP32EF0898। एक second, मैं cover check कर रही हूँ।
- *[tool] check_rsa_coverage({"registration": "UP32EF0898"})*
- **AGENT:** ma'am, इस गाड़ी का RSA Basic plan अभी active नहीं है। Renewal से आज की problem cover नहीं होगी। Paid help चाहिए, तो charge बताऊँ?
- **CUSTOMER:** arey kyun nahi free hai, maine to plan liya tha... achha theek hai, kitna lagega, wahi bata do
- **AGENT:** मैं jump start का charge check करती हूँ, एक second।
- *[tool] get_rsa_charges({"service_type": "towing"})*
- **AGENT:** ma'am, मैंने गलती से towing का charge देख लिया था। Towing का charge 2500 रुपये है, जिसमें 20 km शामिल हैं। Jump start का charge दोबारा check करूँ?
- **CUSTOMER:** theek hai, jodo, nahi to main mechanic ko hi bula lungi
- *[tool] transfer_to_human({})*
- **AGENT:** ji, आपको अभी RSA desk से connect कर रही हूँ, line पर रहिए।

---

## P1401-008 · ta-IN · inbound · SALES-EMI · diagnostic
**Result:** ACCEPTED
**Plants:** call_event:no_input (A06.S01) · dropped: caller_act:ambiguous_value:year
**Items:** 10 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A06.S01)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after late repairs: pass
**Blind check vs P1201-006:** old / old -> old — Call A flows naturally with concrete details despite one minor number glitch. In Call B, the agent never says any prices or EMI figures, yet the customer reacts.

**Transcript**

- **AGENT:** Salem Wheels, நான் Divya பேசறேன். சொல்லுங்க, என்ன ஹெல்ப் பண்ணணும்?
- **CUSTOMER:** க்ரெட்டா SX ஆன்-ரோடு பிரைஸ் என்ன மேடம்? ஸ்விஃப்ட் எக்ஸ்சேஞ்சும் பாக்கணும்.
- **AGENT:** சரி மேடம். முதல்ல details சொல்றதுக்கு முன்னாடி, உங்க பேர் Fathima Basha தானே?
- **CUSTOMER:** ஆமா ஆமா, நான் தான்.
- *[tool] get_on_road_price({})*
- **AGENT:** ஒரு நிமிஷம் மேடம், Salem on-road price check பண்றேன்.
- **AGENT:** Creta SX on-road விலை வந்துடுச்சு மேடம். உங்க Swift எந்த வருஷ மாடல், எவ்வளவு km ஓடிருக்கு?
- **CUSTOMER:** (silence)
- **AGENT:** மேடம், லைன்ல இருக்கீங்களா? Swift வருஷம் சொல்லுங்க.
- **CUSTOMER:** sorry madam, customer vandhutaanga. Swift 2020 allathu 2019, 45000 km.
- **AGENT:** பரவாயில்ல மேடம். 2020 ஆ 2019 ஆ, எது கரெக்ட்? 45000 km நோட் பண்ணிக்கிறேன்.
- **CUSTOMER:** 2019... illa illa, 2020 thaan.
- *[tool] get_exchange_valuation({})*
- **AGENT:** check பண்றேன் மேடம், ஒரு நிமிஷம்.
- **AGENT:** 2020 Swift, 45,000 km-க்கு indicative exchange value வந்துடுச்சு மேடம். இது inspection-ல மாறலாம்.
- **CUSTOMER:** sari. ippo 5 varushathukku EMI evvalavu varum? vera dealer 26,000 sonnaanga.
- **AGENT:** சரி மேடம். Down payment ஏதாவது இருக்கா? இல்லன்னா exchange கழிச்சு மீதியை loan-னு எடுக்கட்டுமா?
- **CUSTOMER:** down payment illa. appadiye edunga.
- *[tool] get_emi_quote({})*
- **AGENT:** 60 மாசத்துக்கு indicative EMI quote வந்துடுச்சு மேடம். Credit approval-க்கு உட்பட்டது.
- **CUSTOMER:** avlovaa? appo naan andha dealer-kittaye porein madam. nurse nu discount edhum illaiya?
- **AGENT:** இல்ல மேடம், அப்படி எந்த discount-உம் எங்க லிஸ்ட்ல இல்ல.
- **CUSTOMER:** சரி, தேங்க்ஸ் மேடம்.
- **AGENT:** சரி மேடம், தேங்க்ஸ். வச்சிடறேன்.

---

## P1401-009 · hi-IN · inbound · SALES-EMI · diagnostic
**Result:** ACCEPTED
**Plants:** none (naturalistic) · dropped: stt_confusion:customer_id, caller_act:bridge_word
**Items:** 9 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A06.S01)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after late repairs: pass
**Blind check vs P1201-035:** old / old -> old — Call B has a coherent, realistic breakdown flow. Call A feels synthetic with nonsensical customer stutters ('5 nahi, 6540'), withheld prices, and confusing mileage with down payment.

**Transcript**

- **AGENT:** नमस्ते, Awadh Motors से Ritika बोल रही हूँ। बताइए, कैसे मदद करूँ?
- **CUSTOMER:** Haan ji, Creta ka EMI jaanna tha, Swift exchange karke. Mera customer ID CUST-6540 hai.
- **CUSTOMER:** CUST dash... ... 6540
- **AGENT:** ji, आपने CUST के बाद कुछ बोला, पर साफ़ नहीं आया। मुझे 6540 सुनाई दिया। क्या ID CUST-6540 है?
- **CUSTOMER:** Nahi nahi, 6... 5 nahi, 6540. Vikas Ansari.
- **AGENT:** ji, CUST-6540, Vikas Ansari जी। धन्यवाद, मैं verify कर चुकी हूँ। Creta का कौन सा variant देख रहे हैं?
- **CUSTOMER:** SX dekh raha hoon. Top wala bhi bata do. Haan, ek minute, ruko.
- **AGENT:** जी, कोई बात नहीं, मैं रुकी हूँ। आप आराम से बता दीजिए।
- *[tool] get_on_road_price({})*
- **AGENT:** Lucknow में Creta SX का on-road price मुझे अभी system में मिल गया है, पर figure confirm करके बताती हूँ। SX(O) भी check करूँ?
- **CUSTOMER:** Corporate discount nahi lagega? Company mein hoon main.
- **AGENT:** जी, मेरे पास कोई corporate discount listed नहीं है, इसलिए मैं नहीं बता सकती। अब Swift का exchange देखूँ, kilometres कितने चले हैं?
- **CUSTOMER:** Kareeb 75000. Swift 2018 ki hai.
- *[tool] get_exchange_valuation({})*
- **AGENT:** Swift का indicative exchange value आ गया है, पर वह inspection के बाद ही final होगा। आपने करीब 75000 down payment बताया, सही है?
- **CUSTOMER:** Down payment... Cash
- **AGENT:** ji, कितना cash down payment रखना चाहेंगे, वो amount बता दीजिए।
- **CUSTOMER:** Abhi nahi pata. Aap bas EMI bata do, 25-30 hazaar tak chahiye.
- **AGENT:** ठीक है। मैं एक quotation WhatsApp पर भेज देती हूँ, फिर down payment के साथ EMI का figure देख लीजिएगा। चलेगा?
- **CUSTOMER:** Haan bhej do, soch lunga.
- *[tool] send_quotation({})*
- **AGENT:** Quotation WhatsApp पर भेज दिया है। जब down payment तय हो, call कर लीजिए।

---

## P1401-010 · ta-IN · outbound · DELIVERY-BLOCKED · diagnostic
**Result:** REJECTED — opening: opening_order
**Plants:** tool_fault:send_document (A04.S03), call_event:barge_in (A06.S02)
**Repairs:** 2 · first draft clean: no

**Transcript**

- **CUSTOMER:** halo?
- **AGENT:** வணக்கம், நான் Marina Hyundai-லிருந்து Suresh பேசறேன். Karthik Krishnan அவங்களா பேசறீங்க?
- **CUSTOMER:** ஆமா, கார்த்திக் தான். கிரெட்டா டெலிவரி டேட் சொல்லுங்க
- **AGENT:** சரி சார், உங்க booking-ஐ check பண்றேன், ஒரு நிமிஷம்.
- *[tool] get_booking({"booking_id": "BK-9870"})*
- **AGENT:** சார், இப்போ date fix பண்ண முடியாது. 2 blockers இருக்கு. முதலில் balance payment 2,80,800 கட்டணும், அதுக்கு அப்புறம் address proof document-ம் வேணும்.
- **CUSTOMER:** loan disburse aayiduchu la, adhuku mela 5... illa illa, 6
- **AGENT:** loan 13,00,000 வந்திருக்கு சார், booking-ல 45,000 கட்டிருக்கீங்க. அதுக்கு பிறகும் 2,80,800 balance இருக்கு.
- **CUSTOMER:** 6 lakh illa, 2,80,800 thaana? sari. documents ellam kuduthen
- **AGENT:** ஆமா சார், 2,80,800 தான். address proof மட்டும் இல்ல. Payment link-ம் checklist-ம் அனுப்பட்டுமா?
- **CUSTOMER:** WhatsApp la anuppunga. naan drive pannitu iruken
- **AGENT:** சரி சார், அனுப்பறேன்.
- *[tool] send_document({})*
- **AGENT:** ஒரு நிமிஷம் சார், check பண்றேன். மறுபடி ட்ரை பண்றேன்.
- *[tool] send_document({})*
- **AGENT:** sorry சார், அனுப்பினது confirm ஆகல. இப்போ அது போச்சான்னு சொல்ல முடியல. வேற நேரம் call பண்ணி பேசவா?
- **CUSTOMER:** சரி, நாளைக்கு காலை 10 மணிக்கு call பண்ணுங்க

---

## P1401-011 · hi-IN · outbound · ESTIMATE · naturalistic
**Result:** ACCEPTED
**Plants:** none (naturalistic)
**Items:** 11 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A05.S02, A05.S03, A05.S04, A05.S05, A06.S01)
**Repairs:** 0 · first draft clean: yes
**Audit (Hydrogen):** after 0 repairs: pass
**Blind check vs P1201-003:** new / new -> new — Call B flows naturally with realistic customer hesitations and noise recovery, while Call A feels scripted with disjointed topic jumps, forgotten info, and random details like 'पिताजी साथ हैं'.

**Transcript**

- **CUSTOMER:** haan ji, hello?
- **AGENT:** नमस्ते, मैं Ganga Auto, Kanpur से Rohit बोल रहा हूँ। क्या मेरी बात Nitin Bajpai जी से हो रही है?
- **CUSTOMER:** haan bol raha hoon, Nexon ka kuch approval wala message aaya tha
- **AGENT:** जी, उसी के बारे में call है। मैं job card देखकर आपको items और amount बताता हूँ, एक second।
- *[tool] get_job_card({"job_card_id": "JC-7530"})*
- **AGENT:** जी, service का original estimate 16,650 रुपये है और काम अभी चल रहा है। दो extra brake items pending हैं।
- **CUSTOMER:** original to 18,500 bola tha... khair, extra me kya kya hai aur boo- [noise] 
- **AGENT:** माफ़ कीजिए, आपकी आवाज़ कट गई। आप extra items के बारे में क्या पूछ रहे थे?
- **CUSTOMER:** kitna lagega total, 5... nahi nahi, 6 hazaar tak hai kya extra?
- **AGENT:** जी, front brake pads 2,520 रुपये के हैं और front brake discs 3,240 रुपये के। दोनों मिलाकर 5,760 रुपये extra, revised total 22,410 रुपये।
- **CUSTOMER:** hmm, 22,410... matlab original se 5,760 upar. Ye aaj hi zaruri hai kya?
- **AGENT:** माफ़ कीजिए, ये मेरे पास job card में नहीं है कि brake का काम कितना urgent है। मैं सिर्फ़ amount बता सकता हूँ।
- **CUSTOMER:** theek hai, abhi approve nahi karta. Baad me batata hoon, line kat rahi hai
- **AGENT:** ठीक है, कोई item record नहीं किया है। गाड़ी बिना इन दोनों items के ही मिलेगी। जब चाहें बता दीजिए।

---

## P1401-012 · ta-IN · outbound · BILL-DISPUTE · diagnostic
**Result:** REJECTED — audit: late audit (audit-gate/4): audit value_before_heard (G2): Agent calls get_bill with job_card_id JC-5850 before the caller or any tool provided it.
**Plants:** call_event:no_input (A06.S01) · dropped: caller_act:gives_key
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after late repairs: audit value_before_heard (G2): Agent calls get_bill with job_card_id JC-5850 before the caller or any tool provided it.
**Blind check vs P1201-015:** old / old -> old — Call B flows naturally with believable customer reactions. Call A has glaring contradictions: a Tata Nexon at a Hyundai dealer, complaining an 8800 bill exceeds a 9800 quote, and an abrupt sign-off.

**Transcript**

- **CUSTOMER:** Hello?
- **AGENT:** வணக்கம், நான் Marina Hyundai-லிருந்து Meena பேசறேன். Lakshmi Sundaram அவங்களா பேசறீங்க?
- **CUSTOMER:** (silence)
- **AGENT:** ஹலோ மேடம், லைன்ல இருக்கீங்களா?
- **CUSTOMER:** Aama aama naan thaan Lakshmi. Vandi ready nu message vanthuchu, aana bill amount jaasthiya irukku, 9800 thaan sonnaanga.
- **AGENT:** சரி மேடம், புரியுது. எந்த வண்டின்னு registration number சொல்றீங்களா?
- **CUSTOMER:** TN09LM0470, Nexon. Inga [noise] konjam sathama irukku, naan friend kooda car la poyittu irukken.
- **AGENT:** சரி மேடம், TN09LM0470 நோட் பண்ணிக்கிட்டேன். சத்தம் இருக்கு, பரவாயில்ல. ஒரு நிமிஷம், bill check பண்றேன்.
- *[tool] get_bill({"job_card_id": "JC-5850"})*
- **AGENT:** மேடம், bill total 8800 ரூபாய். periodic service 7840, wheel alignment 960. இந்த alignment நீங்க approve பண்ணீங்களா?
- **CUSTOMER:** Alignment-aa? Illaiye. Naan service mattum thaan sonnen. Athu 1200... illa illa 960 aa? Athu yaaru sonnaanga?
- **AGENT:** ஒரு நிமிஷம் மேடம், job card check பண்றேன்.
- *[tool] get_job_card({"job_card_id": "JC-5850"})*
- **AGENT:** மேடம், original estimate 7840, status ready. Alignment 960-க்கு approval pending-ல இருக்கு, நீங்க approve பண்ணல.
- **CUSTOMER:** Athaan. Athukku naan kaasu kodukka maatten. Enakku ezhuthula edhavathu venum.
- **AGENT:** சரி மேடம். Alignment line 960-க்கு dispute raise பண்ணட்டுமா? Approve பண்ணாதுன்னு reason போடறேன்.
- **CUSTOMER:** Aama, pannunga.
- *[tool] raise_bill_dispute({"job_card_id": "JC-5850", "description": "periodic service"})*
- **AGENT:** Dispute raise ஆயிடுச்சு மேடம். 24 மணி நேரத்துல check பண்ணுவாங்க. 7840 மட்டும் கட்டினா போதும். இன்வாய்ஸ் WhatsApp-ல அனுப்பட்டுமா?
- **CUSTOMER:** Sari, anuppunga. Appuram vandiya 6 manikku vanthu eduthukkaren.
- *[tool] send_document({})*
- **AGENT:** WhatsApp-ல அனுப்பிட்டேன் மேடம். வண்டி ரெடியா இருக்கு, வாங்க. வச்சிடறேன்.

---

## P1401-013 · hi-IN · outbound · ESTIMATE · diagnostic
**Result:** ACCEPTED
**Plants:** caller_act:gives_key (A05.S02) · dropped: caller_act:temporal_expression
**Items:** 15 (A01.S01, A02.S01, A02.S03, A04.S01, A04.S03, A05.S02, A05.S03, A05.S04, A05.S05, A06.S01)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after late repairs: pass
**Blind check vs P1201-009:** new / old -> unstable — Call A flows more naturally as a dealership follow-up. Call B has forced moments like a busy customer knowing 'CUST-1415', confirming a misheard ID, and unprompted silence checks.

**Transcript**

- **CUSTOMER:** hello?
- **AGENT:** नमस्ते, मैं Kashi Motors से Pooja बोल रही हूँ। क्या मेरी बात Mohit Gupta जी से हो रही है?
- **CUSTOMER:** haan ji bol raha hu, UP65CD0203 Creta ki baat hai na? 18500 ka estimate tha
- **AGENT:** जी, सही है। गाड़ी की service में brake का extra काम निकला है। एक second, मैं job card check कर रही हूँ।
- *[tool] get_job_card({"job_card_id": "JC-9704"})*
- **AGENT:** जी, service 16,650 रुपये की approved है। Brake pads 2,520 और discs 3,240 extra हैं, approval pending है। सब मिलाकर 22,410 रुपये होंगे।
- **CUSTOMER:** ye to padding hai, 18500 final bola tha. dono zaroori hain kya? delivery kab tak milegi, aaj 6 baje na?
- **AGENT:** माफ़ कीजिए, मेरे पास 16,650 रुपये का estimate है। Pads और discs की जाँच का कारण मैं यहाँ नहीं देख पा रही। Delivery का समय check करती हूँ।
- *[tool] get_delivery_estimate({})*
- **AGENT:** दोनों items के साथ भी delivery आज शाम 6 बजे ही रहेगी। आप कौन से items approve करना चाहेंगे?
- **CUSTOMER:** discs ka reason bata do pehle. warna sirf pads. aur car mujhe kal... nahi nahi, Thursday tak chahiye, wo bhi chalega kya
- **AGENT:** Discs का कारण मेरे पास नहीं है, इसलिए नहीं बता सकती। Thursday तक चलेगा, पर अभी delivery आज शाम 6 बजे की है। सिर्फ़ pads approve करें? Total 19,170 रुपये होगा।
- **CUSTOMER:** haan sirf pads, discs rehne do
- **AGENT:** ठीक है। सिर्फ़ front brake pads, 2,520 रुपये, total 19,170 रुपये, discs नहीं बदले जाएँगे। Delivery आज शाम 6 बजे। क्या मैं approve कर दूँ?
- **CUSTOMER:** haan kar do
- *[tool] approve_estimate_items({"job_card_id": "JC-9704", "idempotency_key": "idem-599c2390e3"})*
- **AGENT:** Approve हो गया है। Pads का काम जुड़ गया है और delivery आज शाम 6 बजे रहेगी। Discs नहीं बदले जाएँगे।

---

## P1401-014 · ta-IN · outbound · RESCHEDULE · naturalistic
**Result:** ACCEPTED
**Plants:** none (naturalistic)
**Items:** 14 (A01.S01, A02.S01, A02.S03, A04.S03, A05.S03, A05.S04, A05.S05, A06.S01, A07.S03)
**Repairs:** 2 · first draft clean: no
**Audit (Hydrogen):** after 2 repairs: pass
**Blind check vs P1201-024:** old / old -> old — Call B flows naturally with coherent customer urgency and a realistic ending, while Call A has jarring date-math errors, forced disfluencies, and robotic 24-hour time.

**Transcript**

- **CUSTOMER:** Hello?
- **AGENT:** வணக்கம், நான் Marina Hyundai-லிருந்து Arvind பேசறேன். Saravanan Selvam சார் பேசறீங்களா?
- **CUSTOMER:** ஹான் naan thaan, சொல்லுங்க
- **AGENT:** சார், நாளைக்கு உங்க Alcazar service booking இருக்கு. அத confirm பண்ண call பண்ணேன். ஒரு நிமிஷம், check பண்றேன்.
- *[tool] get_appointment({"registration": "TN09AB5217"})*
- **AGENT:** நாளைக்கு, 17ஆம் தேதி, காலை 10:00 முதல் 11:00 வரை 3rd paid service confirmed-ஆ இருக்கு. வர முடியுமா சார்?
- **CUSTOMER:** Illa sir, naalaikku car konduvara mudiyaadhu. Vera naal venum
- **AGENT:** சரி சார். எந்த நாள் உங்களுக்கு வசதி?
- **CUSTOMER:** Veliyila 5... illa illa, 6 naal kazhichu paakalaam. Thursday 19 eppadi irukku
- **AGENT:** சரி சார், 19 Thursday-க்கு slot இருக்கான்னு check பண்றேன்.
- *[tool] get_service_slots({"date": "2026-11-17", "workshop_id": "WS-50"})*
- **AGENT:** சார், 19-க்கு slots பார்க்க முடியல. நாளைக்கு 17-க்கு 15:00 முதல் 16:00 வரை ஒரு slot தான் இருக்கு.
- **CUSTOMER:** நாளைக்கு முடியாது சார். Thursday 11 மணி [noise] boo- booking பண்ணுங்க, wife கிட்ட கேக்கணும்
- **AGENT:** Sorry சார், 19-க்கு slot list எனக்கு கிடைக்கல, அதனால அத book பண்ண முடியாது. இப்போதைக்கு 17-ம் தேதி 10:00 முதல் 11:00 booking அப்படியே இருக்கும். நீங்க முடிவு பண்ணதும் எங்களுக்கு call பண்ணுங்க.
- **CUSTOMER:** Sari, evening callback pannunga. Naan yosichu solren
- **AGENT:** சரி சார், evening-ல எத்தனை மணிக்கு call பண்ணலாம்?
- **CUSTOMER:** எனக்கு தெரியல, வேண்டாம் sir, நானே கூப்பிடுறேன். அது வரை வெச்சிடுங்க
- **AGENT:** சரி சார், booking இப்போதைக்கு மாத்தல. நீங்க சொல்லும்போது call பண்ணுங்க, thanks சார்.

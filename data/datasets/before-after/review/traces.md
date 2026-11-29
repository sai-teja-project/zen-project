## TR-3a91f946c41d · hi-IN · AUT-ARCH-ESTIMATE · outcome: completed
intended complexity: simple · observed: moderate (customer turns 6, phenomena {'stt_error': 1, 'background_speech': 1})
faults: none

- P1a PRE-CALL TOOL CALL get_job_card {"job_card_id": "JC-7781"}
- P1b PRE-CALL TOOL RESULT {"job_card_id": "JC-7781", "registration": "UP32CD9014", "status": "in_progress", "original_estimate": 18500, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 18500, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 2800, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3600, "approval": "pending"}], "approved_total": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30"}
- E1 CALL_STARTED
- E2 AGENT: नमस्ते, Sunita जी? मैं Neha, Awadh Motors workshop से। आपकी Baleno की service के बारे में call किया था, अभी दो minute बात हो सकती है?
- E3 CUSTOMER SAID [hidden from agent]: हाँ बोलिए, मैं market में हूँ, ज़रा जल्दी बताइए।
- E4 BACKGROUND [hidden]: भैया, धनिया कितने का?
- E5 AGENT RECEIVED (stt of E3): हाँ बोलिए, मैं market में हूँ, ज़रा जल्दी बताइए।
- E6 AGENT: जी, service चल रही है। Technician को front brake pads घिसे हुए मिले हैं और brake discs पर भी निशान हैं। Pads का ₹2,800 और discs का ₹3,600 extra लगेगा।
- E7 CUSTOMER SAID [hidden from agent]: Extra? Service तो ₹18,500 बोली थी ना, वही final था।
- E8 AGENT RECEIVED (stt of E7): Extra? Service तो ₹18,500 बोली थी ना, वही final था।
- E9 AGENT: जी, ₹18,500 service का estimate वैसा ही है। ये दोनों extra काम हैं, आपकी approval के बिना नहीं होंगे।
- E10 CUSTOMER SAID [hidden from agent]: Pads ज़रूरी हैं क्या? बाकी बाद में देख लेंगे।
- E11 AGENT RECEIVED (stt of E10): पास ज़रूरी हैं क्या? बाकी बाद में देख लेंगे।
    STT ERROR phonetic: said «Pads» -> heard «पास»; recoverability=from_context; ‘pads’ heard as the Hindi word ‘पास’; the brake-pad discussion makes it recoverable
- E12 AGENT: Technician के हिसाब से pads घिस चुके हैं, इसलिए उन्हें बदलने की सलाह है। Discs अभी रुक सकती हैं। Pads करवा दें?
- E13 CUSTOMER SAID [hidden from agent]: ठीक है, सिर्फ़ pads कर दीजिए। Discs बाद में।
- E14 AGENT RECEIVED (stt of E13): ठीक है, सिर्फ़ pads कर दीजिए। Discs बाद में।
- E15 AGENT: ठीक है, सिर्फ़ front brake pads ₹2,800, discs नहीं। नया total ₹21,300 होगा। ये record कर दूँ?
- E16 CUSTOMER SAID [hidden from agent]: हाँ।
- E17 AGENT RECEIVED (stt of E16): हाँ।
- E18 TOOL CALL approve_estimate_items {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-APPR-1"}
- E19 TOOL RESULT {"job_card_id": "JC-7781", "approved_item_ids": ["I-2"], "approved_total": 21300}
- E20 AGENT: Record हो गया। गाड़ी आज शाम 6 बजे तक ready होगी।
- E21 CUSTOMER SAID [hidden from agent]: ठीक है, नया bill WhatsApp कर देना।
- E22 AGENT RECEIVED (stt of E21): ठीक है, नया bill WhatsApp कर देना।
- E23 TOOL CALL send_document {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}
- E24 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E25 AGENT: Revised estimate WhatsApp पर भेज दिया है। धन्यवाद Sunita जी। <end_call/>
- E26 CALL_ENDED

## TR-aba731c2b439 · ta-IN · AUT-ARCH-DELIVERY-BLOCKED · outcome: deferred
intended complexity: messy · observed: moderate (customer turns 5, phenomena {'stt_error': 2, 'interruption': 1, 'background_speech': 1, 'split_utterance': 1})
faults: none

- P1a PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P1b PRE-CALL TOOL RESULT {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 AGENT: வணக்கம், Lakshmi-ங்களா? Kaveri Motors-ல இருந்து Karthik பேசுறேன், உங்க Creta delivery பத்தி. இப்போ பேசலாமா?
- E3 CUSTOMER SAID [hidden from agent]: நான் வண்டி ஓட்டிட்டு இருக்கேன்... speaker-ல இருக்கு, சொல்லுங்க, சீக்கிரம்.
- E4 BACKGROUND [hidden]: [horn]
- E5 AGENT RECEIVED (stt of E3): நான் வண்டி ஓட்டிட்டு இருக்கேன்... speaker-ல இருக்கு, சொல்லுங்க, சீக்கிரம்.
- E6 AGENT: சரி, சுருக்கமா சொல்றேன். உங்க Creta SX allocate ஆயிடுச்சு. ⟦NOT HEARD: Delivery date fix பண்ண ₹3,12,000 balance payment-உம், address proof-உம் இன்னும் வரணும்.⟧
- E7 CUSTOMER SAID (over E6) [hidden from agent]: அப்போ எப்போ தருவீங்க? ரெண்டு மாசமா காத்திருக்கேன்!
- E8 BARGE-IN caused by E7
- E9 PLAYBACK CUT of E6 (agent sees: delivered text only)
- E10 AGENT RECEIVED (stt of E7): அப்போ எப்போ தருவீங்க? ரெண்டு மாசமா காத்திருக்கேன்!
- E11 AGENT: புரியுது. Date fix பண்ண முடியல, ஏன்னா ரெண்டு விஷயம் pending: ₹3,12,000 balance, அப்புறம் address proof. இது வந்ததும் உடனே date சொல்றோம்.
- E12 CUSTOMER SAID [hidden from agent]: Corporate discount கழிச்சு தானே அந்த balance? நான் ஒரு IT company-ல வேலை பாக்குறேன், discount உண்டுன்னு சொன்னாங்க.
- E13 AGENT RECEIVED (stt of E12): Corporate discount கழிச்சு தானே அந்த balance? நான் ஒரு ... company-ல வேலை பாக்குறேன், discount உண்டுன்னு சொன்னாங்க.
    STT ERROR dropped_words: said «IT» -> heard «...»; recoverability=from_context; line drop removed one word; not needed to answer
- E14 AGENT: Booking record-ல corporate discount எதுவும் இல்லைங்க, அதனால balance ₹3,12,000 தான். Sales team கிட்ட check பண்ணி சொல்லட்டுமா?
- E15 CUSTOMER SAID [hidden from agent]: சரி, அதையும் கேளுங்க. இப்போ ஓட்டிட்டு இருக்கேன், ஆறு மணிக்கு அப்புறம் call பண்ணுங்க. Payment link-ஐ இப்பவே WhatsApp பண்ணிடுங்க.
- E16 AGENT RECEIVED segment 0 (stt of E15): சரி, அதையும் கேளுங்க. இப்போ ஓட்டிட்டு இருக்கேன், ஆறு மணிக்கு அப்புறம்
    STT ERROR premature_endpoint: said «ஆறு மணிக்கு அப்புறம் call பண்ணுங்க» -> heard «ஆறு மணிக்கு அப்புறம்»; recoverability=from_context; endpointer cut after ‘after six’; the rest arrived as a second segment
- E17 AGENT RECEIVED segment 1 (stt of E15): call பண்ணுங்க. Payment link-ஐ இப்பவே WhatsApp பண்ணிடுங்க.
- E18 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E19 TOOL RESULT {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E20 AGENT: Payment link WhatsApp-க்கு அனுப்பிட்டேன். ஆறு மணிக்கு அப்புறம், எத்தனை மணிக்கு call பண்ணட்டும்?
- E21 CUSTOMER SAID [hidden from agent]: ஏழு மணிக்கு பண்ணுங்க.
- E22 AGENT RECEIVED (stt of E21): ஏழு மணிக்கு பண்ணுங்க.
- E23 TOOL CALL schedule_callback {"customer_id": "CUST-1006", "when": "2026-11-16T19:00:00+05:30", "note": "BK-2201: payment link sent; balance 3,12,000 and address proof pending; customer asked about a corporate discount (none on record) - check with sales."}
- E24 TOOL RESULT {"callback_id": "CB-0001", "when": "2026-11-16T19:00:00+05:30", "status": "scheduled"}
- E25 AGENT: சரி, இன்னைக்கு ராத்திரி 7 மணிக்கு call பண்றோம். Address proof list-உம் அப்போ சொல்றோம். பத்திரமா ஓட்டுங்க. <end_call/>
- E26 CALL_ENDED

## TR-2d51fcc0cbb0 · mr-IN · AUT-ARCH-RSA-EXPIRED · outcome: completed
intended complexity: messy · observed: messy (customer turns 6, phenomena {'stt_error': 1, 'interruption': 1, 'background_speech': 1, 'backchannel': 1})
faults: none

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो, माझी गाडी बंद पडली आहे, Pune-Solapur road वर, Loni Kalbhor toll च्या पुढे. काहीच start होत नाही.
- E3 BACKGROUND [hidden]: [truck passing]
- E4 AGENT RECEIVED (stt of E2): हॅलो, माझी गाडी बंद पडली आहे, Pune-Solapur road वर, Loni Kalbhor toll च्या पुढे. काहीच start होत नाही.
- E5 AGENT: तुम्ही सुरक्षित आहात ना? गाडी रस्त्याच्या कडेला आहे का, आणि तुम्ही traffic पासून लांब उभे आहात का?
- E6 CUSTOMER SAID [hidden from agent]: गाडीचा number हवा आहे का? MH 12 EF 2210.
- E7 AGENT RECEIVED (stt of E6): गाडीचा number हवा आहे का? MH 12 SF 2210.
    STT ERROR entity: said «EF» -> heard «SF»; recoverability=needs_confirmation; letter E heard as S in road noise
- E8 AGENT: आधी सांगा, तुम्ही सुरक्षित ठिकाणी आहात ना? आणि number MH 12 SF 2210 ऐकू आला, बरोबर?
- E9 CUSTOMER SAID [hidden from agent]: हो, मी बाजूला उभा आहे, गाडी कडेला आहे. Number E F आहे, MH 12 EF 2210.
- E10 AGENT RECEIVED (stt of E9): हो, मी बाजूला उभा आहे, गाडी कडेला आहे. Number E F आहे, MH 12 EF 2210.
- E11 TOOL CALL check_rsa_coverage {"registration": "MH12EF2210"}
- E12 TOOL RESULT {"registration": "MH12EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E13 AGENT: तुमचं roadside cover 31 October 2026 ला संपलं आहे, त्यामुळे ही मदत paid असेल. ⟦NOT HEARD: Renewal ₹1,499 चं आहे पण ते 48 तासांनी सुरू होतं, आजच्या breakdown ला लागू होणार नाही.⟧
- E14 CUSTOMER SAID (over E13) [hidden from agent]: मग आत्ता renew करतो, किती लागतात? ते करा.
- E15 BARGE-IN caused by E14
- E16 PLAYBACK CUT of E13 (agent sees: delivered text only)
- E17 AGENT RECEIVED (stt of E14): मग आत्ता renew करतो, किती लागतात? ते करा.
- E18 AGENT: Renewal करू शकता, पण ते 48 तासांनी सुरू होतं, आजच्या मदतीला चालणार नाही. आज towing चा वेगळा charge लागेल. गाडी कुठे न्यायची आहे?
- E19 CUSTOMER SAID [hidden from agent]: अरे... ठीक आहे. Hadapsar मधल्या Sahyadri workshop ला. इथून साधारण 18 km आहे.
- E20 AGENT RECEIVED (stt of E19): अरे... ठीक आहे. Hadapsar मधल्या Sahyadri workshop ला. इथून साधारण 18 km आहे.
- E21 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 18}
- E22 TOOL RESULT {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
- E23 AGENT: Towing चा charge ₹2,500 आहे, पहिले 20 km त्यात येतात, त्यामुळे 18 km साठी ₹2,500 च. Location Loni Kalbhor toll च्या पुढे, Pune-Solapur road, आणि गाडी Hadapsar च्या Sahyadri workshop ला. पाठवू का?
- E24 BACKCHANNEL (over E23) [hidden from agent]: हं
- E25 CUSTOMER SAID [hidden from agent]: हो, पाठवा.
- E26 AGENT RECEIVED (stt of E25): हो, पाठवा.
- E27 TOOL CALL create_rsa_request {"registration": "MH12EF2210", "location": "Pune-Solapur road, beyond Loni Kalbhor toll", "destination": "Sahyadri Motors workshop, Hadapsar", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "RSA-MH12EF2210-1"}
- E28 TOOL RESULT {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E29 AGENT: Request confirm झाली, number RSA-0001. Truck साधारण 50 minute मध्ये पोहोचेल. तोपर्यंत गाडीपासून लांब, सुरक्षित ठिकाणी थांबा. <end_call/>
- E30 CALL_ENDED

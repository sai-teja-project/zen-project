# SYSTEM
Independent reviewer. Output only JSON.

# USER
You review synthetic customer-service phone calls for realism. Below are 3 calls about the SAME kind of
business situation in the same language, written by different methods. Judge each call on its own (they are not
expected to have the same events) and then rank them.

Score each call 1-5 on: linguistic_naturalness, behavioural_plausibility, interactional_authenticity,
business_correctness, causal_correctness.
Rules: a short, clean, ordinary call is fully realistic; never lower a score because a call is short, tidy,
cooperative or free of noise/interruptions/errors; never raise one for more events, emotion or complications. Lower
realism for drama added for its own sake, convenient coincidences, customers explaining their situation for no
reason, disturbances timed like tests, agents that over-summarise, apologise, narrate tools or close ritually, and
written-style sentences.

CUSTOMER SAID = what was really said; AGENT RECEIVED = speech-to-text; ⟦NOT HEARD⟧ = cut off before playback.

Output ONLY JSON: {"calls": {"<label>": {"scores": {...5 dims...}, "realism_1_to_5": n,
"manufactured_signals": ["<quote + why>"], "logic_problems": ["<event id + problem>"]}},
"ranking_most_to_least_realistic": ["<label>", ...], "comment": "..."}

=== CALL X ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ, நான் Lakshmi Sundaram பேசறேன். ரெண்டு நாளா யாருமே சரியா சொல்லல, புது Creta SX வாங்கலாம்னு இருக்கேன், மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க. என் பழைய Swift-ஐ exchange பண்றேன்.
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ நான் Lakshmi Sundaram பேசறேன் ரெண்டு நாளா யாருமே சரியா சொல்லல புது Creta SX வாங்கலாம்னு இருக்கேன் மாசம் எவ்ளோ EMI வரும்னு சொல்லுங்க என் பழைய Swift-ஐ exchange பண்றேன்
    normalisation: punctuation
- E4 AGENT: வணக்கம் Lakshmi, நான் Kaveri Motors-ல இருந்து திவ்யா பேசறேன். Creta SX-க்கு on-road price பாத்துட்டு சொல்றேன், ஒரு நிமிஷம்.
- E5 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
- E6 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E7 AGENT: Creta SX-க்கு on-road price 1691000 ரூபா. exchange bonus 25000 offer இருக்கு. உங்க Swift எந்த வருஷம் model, எவ்ளோ km ஓடியிருக்கு?
- E8 CUSTOMER SAID [hidden from agent]: 2019 model. தினமும் ஆஃபீஸ் போற வண்டிங்க, ஏழு வருஷமா ஓடுது. நாப்பதாயிரம் km இருக்கும், சீக்கிரம் சொல்லுங்க பாப்பா அழறா.
- E9 BACKGROUND [hidden]: அம்மா... அம்மா... பசிக்குது
- E10 AGENT RECEIVED segment 0 (stt of E8): 2019 model தினமும் ஆஃபீஸ் போற வண்டிங்க ஏழு வருஷமா ஓடுது பதினாலாயிரம் km இருக்கும் சீக்கிரம் சொல்லுங்க பாப்பா அழறா
    RECOGNITION DIFF substitution: «நாப்பதாயிரம்» -> «பதினாலாயிரம்»
    declared STT error numeric: «நாப்பதாயிரம்» -> «பதினாலாயிரம்»; recoverability=needs_confirmation
- E11 AGENT: ஓகே, 2019 Swift. எனக்கு 14000 km-னு கேட்டுச்சு, தினமும் ஓட்டுற வண்டிக்கு அது கம்மியா தெரியுது, 14000 km சரியா?
- E12 CUSTOMER SAID [hidden from agent]: இல்ல இல்ல, 14 இல்ல, நாப்பதாயிரம், 40000 km.
- E13 AGENT RECEIVED segment 0 (stt of E12): இல்ல இல்ல 14 இல்ல நாப்பதாயிரம் 40000 km
    normalisation: punctuation
- E14 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 40000}
- E15 TOOL RESULT get_exchange_valuation {"indicative_value": 303000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E16 AGENT: Swift-க்கு indicative exchange value 303000 ரூபா, inspection-க்கு அப்புறம் மாறலாம். Down payment எவ்ளோ போடறீங்க, எத்தனை மாசம் loan வேணும்?
- E17 CUSTOMER SAID [hidden from agent]: அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா, இதான் final-ஆ? சரி, down payment 3 லட்சம் போடறேன், 60 மாசம் வெச்சுக்கோங்க.
- E18 AGENT RECEIVED segment 0 (stt of E17): அப்ப 3 லட்சத்துக்கு மேல கிடைக்கும்ங்களா இதான் final-ஆ சரி down payment 3 லட்சம் போடறேன் 60 மாசம் வெச்சுக்கோங்க
    normalisation: punctuation
- E19 AGENT: இல்லங்க, 303000 indicative தான், வண்டிய inspect பண்ணினப்புறம்தான் final value தெரியும். On-road 1691000, down payment 300000, exchange 303000, bonus 25000, அப்போ loan 1063000, 60 மாசம். சரியா?
- E20 CUSTOMER SAID [hidden from agent]: ஓ, inspection இருக்கா... சரி சரி, ஆமா அதே தான் போடுங்க.
- E21 AGENT RECEIVED segment 0 (stt of E20): ஓ inspection இருக்கா சரி சரி ஆமா அதே தான் போடுங்க
    normalisation: punctuation
- E22 TOOL CALL get_emi_quote {"loan_amount": 1063000, "tenure_months": 60}
- E23 TOOL RESULT get_emi_quote {"loan_amount": 1063000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22118, "processing_fee": 3999, "indicative": true}
- E24 AGENT: மாசம் 22118 ரூபா EMI வரும், rate 9.1 percent, processing fee 3999. இது indicative தான், credit approval பொறுத்து மாறும். Written quotation WhatsApp-ல அனுப்பவா?
- E25 CUSTOMER SAID [hidden from agent]: ஆமா அனுப்புங்க, எனக்கு time இல்ல, பாப்பா வேற.
- E26 AGENT RECEIVED segment 0 (stt of E25): ஆமா அனுப்புங்க எனக்கு time இல்ல பாப்பா வேற
    normalisation: punctuation
- E27 TOOL CALL send_quotation {"customer_id": "CUST-1003", "model": "Creta", "variant": "SX", "exchange_value": 303000, "loan_amount": 1063000, "tenure_months": 60}
- E28 TOOL RESULT send_quotation {"quotation_id": "QT-0001", "sent": true, "channel": "whatsapp"}
- E29 AGENT: Quotation WhatsApp-ல அனுப்பியாச்சு, id QT-0001. வேற ஏதாவது வேணுமா?
- E30 CUSTOMER SAID [hidden from agent]: இல்ல இல்ல, அவ்ளோதான், thanks.
- E31 AGENT RECEIVED segment 0 (stt of E30): இல்ல இல்ல அவ்ளோதான் thanks
    normalisation: punctuation
- E32 AGENT: சரிங்க Lakshmi, நன்றி. <end_call/>
- E33 CUSTOMER STATE [evaluator only] {}
- E34 CALL_ENDED


=== CALL Y ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: வணக்கம், புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும்.
- E3 AGENT RECEIVED (stt of E2): வணக்கம் புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும்
    normalisation: punctuation
- E4 AGENT: வணக்கம், Kaveri Motors-ல இருந்து Divya பேசறேங்க. எந்த model பார்த்துட்டு இருக்கீங்க?
- E5 CUSTOMER SAID [hidden from agent]: Creta SX. என் பழைய Maruti Swift exchange பண்ணலாம்னு இருக்கேன்.
- E6 BACKGROUND [hidden]: அம்மா, இங்க வா
- E7 AGENT RECEIVED (stt of E5): Creta SX என் பழைய Maruti Sweet exchange பண்ணலாம்னு இருக்கேன்
    RECOGNITION DIFF substitution: «swift» -> «sweet»
    declared STT error phonetic: «Swift» -> «Sweet»; recoverability=from_context
- E8 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
- E9 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E10 AGENT: Creta SX-க்கு Coimbatore on-road price 16,91,000. Maruti Swift தானே உங்க பழைய வண்டி? எந்த வருஷம் மாடல், எத்தனை km ஓடியிருக்கு?
- E11 CUSTOMER SAID [hidden from agent]: ஆமா, Swift தான். 2019 மாடல், 60000 km ஓடியிருக்கு.
- E12 AGENT RECEIVED (stt of E11): ஆமா Swift தான் 2019 மாடல் 60000 km ஓடியிருக்கு
    normalisation: punctuation
- E13 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}
- E14 TOOL RESULT get_exchange_valuation {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E15 AGENT: Swift-க்கு indicative exchange value 2,87,000, கூட 25000 exchange bonus. Inspection-ல மாறலாம்ங்க. Down payment எவ்வளவு, எத்தனை மாசம் loan வேணும்?
- E16 CUSTOMER SAID [hidden from agent]: 3 லட்சம் down payment, 60 மாசம்.
- E17 AGENT RECEIVED (stt of E16): 3 லட்சம் down payment 60 மாசம்
    normalisation: punctuation
- E18 AGENT: 16,91,000 minus 3,00,000 down payment, minus 2,87,000 exchange, minus 25000 bonus. Loan 10,79,000, 60 மாசம். இது சரியாங்க?
- E19 CUSTOMER SAID [hidden from agent]: ஆமா.
- E20 AGENT RECEIVED (stt of E19): ஆமா
    normalisation: punctuation
- E21 TOOL CALL get_emi_quote {"loan_amount": 1079000, "tenure_months": 60}
- E22 TOOL RESULT get_emi_quote {"loan_amount": 1079000, "tenure_months": 60, "rate_pa": 9.1, "emi": 22451, "processing_fee": 3999, "indicative": true}
- E23 AGENT: EMI மாசம் சுமார் 22451, rate 9.1%. இது indicative, credit approval பொறுத்தது; processing fee 3999. Written quotation WhatsApp-ல அனுப்பவா?
- E24 CUSTOMER SAID [hidden from agent]: இப்ப வேண்டாம், நன்றி.
- E25 AGENT RECEIVED (stt of E24): இப்ப வேண்டாம் நன்றி
    normalisation: punctuation
- E26 AGENT: சரிங்க, நன்றி. <end_call/>
- E27 CALL_ENDED


=== CALL Z ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ, புது வண்டிக்கு மாறுனா மாசம் எவ்வளவு வரும்னு தெரிஞ்சுக்கணும்
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ புது வண்டிக்கு மாறுனா மாசம் எவ்வளவு வரும்னு தெரிஞ்சுக்கணும்
    normalisation: punctuation
- E4 AGENT: வணக்கம், Kaveri Motors-ல இருந்து Divya பேசுறேன். எந்த மாடல் பாக்குறீங்க?
- E5 BACKGROUND [hidden]: அம்மா, எனக்கு பசிக்குது
- E6 CUSTOMER SAID [hidden from agent]: Creta SX
- E7 AGENT RECEIVED segment 0 (stt of E6): Greta SX
    normalisation: spelling_variant «creta»→«greta»
    declared STT error entity: «Creta» -> «Greta»; recoverability=from_context
- E8 TOOL CALL get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore"}
- E9 TOOL RESULT get_on_road_price {"model": "Creta", "variant": "SX", "city": "Coimbatore", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}
- E10 AGENT: Creta SX-க்கு on-road price 16,91,000 ரூபா. Exchange bonus 25000 offer இருக்கு. பழைய வண்டி exchange பண்றீங்களா?
- E11 CUSTOMER SAID [hidden from agent]: ஆமா, Swift இருக்கு. 2019 மாடல், 60000 km ஓடியிருக்கு
- E12 AGENT RECEIVED segment 0 (stt of E11): ஆமா Swift இருக்கு 2019 மாடல் 60000 km ஓடியிருக்கு
    normalisation: punctuation
- E13 TOOL CALL get_exchange_valuation {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}
- E14 TOOL RESULT get_exchange_valuation {"indicative_value": 287000, "exchange_bonus": 25000, "subject_to_inspection": true}
- E15 AGENT: Swift-க்கு indicative exchange value 287000 ரூபா, inspection-ல மாறலாம். Down payment எவ்வளவு, எத்தனை மாசம் loan வேணும்?
- E16 CUSTOMER SAID [hidden from agent]: 2 லட்சம் down payment, 60 மாசம்
- E17 AGENT RECEIVED segment 0 (stt of E16): 2 லட்சம் down payment 60 மாசம்
    normalisation: punctuation
- E18 AGENT: அப்போ 16,91,000 - 2,00,000 - 2,87,000 - 25,000 bonus, loan amount 11,79,000 ரூபா, 60 மாசம். சரியா?
- E19 CUSTOMER SAID [hidden from agent]: ஆமா சரி
- E20 AGENT RECEIVED segment 0 (stt of E19): ஆமா சரி
- E21 TOOL CALL get_emi_quote {"loan_amount": 1179000, "tenure_months": 60}
- E22 TOOL RESULT get_emi_quote {"loan_amount": 1179000, "tenure_months": 60, "rate_pa": 9.1, "emi": 24532, "processing_fee": 3999, "indicative": true}
- E23 AGENT: மாசம் EMI சுமார் 24532 ரூபா வரும், இது indicative, credit approval பொறுத்தது. Processing fee 3999 ரூபா. Written quotation WhatsApp-ல அனுப்பவா?
- E24 CUSTOMER SAID [hidden from agent]: இப்போ வேணாம், நன்றி
- E25 AGENT RECEIVED segment 0 (stt of E24): இப்போ வேணாம் நன்றி
    normalisation: punctuation
- E26 AGENT: சரிங்க, நன்றி. வேணும்னா எப்ப வேணாலும் கூப்பிடுங்க. <end_call/>
- E27 CALL_ENDED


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
- E2 AGENT: வணக்கம், Kaveri Motors roadside assistance, நான் Priya பேசுறேன். சொல்லுங்க.
- E3 CUSTOMER SAID [hidden from agent]: வணக்கம், என் வண்டி ரோட்டுல நின்னுடுச்சு, towing வேணும்.
- E4 AGENT RECEIVED segment 0 (stt of E3): வணக்கம் என் வண்டி ரோட்டுல நின்னுடுச்சு towing வேணும்
    normalisation: punctuation
- E5 AGENT: சரிங்க, பாத்துக்கலாம். முதல்ல நீங்க safe-ஆ இருக்கீங்களா, வண்டி ரோட்டோட ஓரமா இருக்கா?
- E6 CUSTOMER SAID [hidden from agent]: ஆமா, safe தான், ஓரமா நிறுத்திட்டேன்.
- E7 AGENT RECEIVED segment 0 (stt of E6): ஆமா safe தான் ஓரமா நிறுத்திட்டேன்
    normalisation: punctuation
- E8 AGENT: சரிங்க. வண்டி எங்க நிக்குது, registration number என்ன?
- E9 CUSTOMER SAID [hidden from agent]: அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல. TN38EF2210.
- E10 AGENT RECEIVED segment 0 (stt of E9): அவினாசி ரோடு பீளமேடு சிக்னல் பக்கத்துல TN38EF2210
    normalisation: punctuation
- E11 AGENT: அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல, வண்டி நம்பர் TN38EF2210. சரியாங்க? எங்க கொண்டு போகணும்?
- E12 CUSTOMER SAID [hidden from agent]: ஆமா சரி. Workshop-க்கு கொண்டு போகணும்.
- E13 AGENT RECEIVED segment 0 (stt of E12): ஆமா சரி workshop க்கு கொண்டு போகணும்
    normalisation: punctuation
- E14 TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
- E15 TOOL RESULT check_rsa_coverage {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E16 AGENT: உங்க roadside cover 31 அக்டோபர்லயே முடிஞ்சிடுச்சுங்க. அதனால பணம் கட்டி towing பண்ணணும். Workshop இங்கிருந்து எவ்வளவு கிலோமீட்டர் இருக்கும்?
- E17 CUSTOMER SAID [hidden from agent]: ம்ம், ஒரு 10 கிலோமீட்டர் இருக்கும்.
- E18 AGENT RECEIVED segment 0 (stt of E17): ம்ம் ஒரு 10 கிலோமீட்டர் இருக்கும்
    normalisation: punctuation
- E19 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 10}
- E20 TOOL RESULT get_rsa_charges {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
- E21 AGENT: Kaveri Motors workshop-க்கு towing 2500 ரூபா ஆகும்ங்க. இந்த 2500 ரூபாவுக்கு சம்மதமா?
- E22 CUSTOMER SAID [hidden from agent]: சரி, 2500 ஓகே, அனுப்புங்க.
- E23 AGENT RECEIVED segment 0 (stt of E22): சரி 2500 ஓகே அனுப்புங்க
    normalisation: punctuation
- E24 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "அவினாசி ரோடு, பீளமேடு சிக்னல் பக்கத்துல", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "rsa-CUST-1004-TN38EF2210-towing-20261116", "destination": "Kaveri Motors Workshop, Coimbatore (WS-01)"}
- E25 TOOL RESULT create_rsa_request {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E26 AGENT: Dispatch ஆயிடுச்சுங்க. Request number RSA-0001, 50 நிமிஷத்துல வந்துடுவாங்க.
- E27 CUSTOMER SAID [hidden from agent]: சரி, thanks.
- E28 AGENT RECEIVED segment 0 (stt of E27): சரி thanks
    normalisation: punctuation
- E29 AGENT: சரிங்க, பத்திரமா இருங்க. <end_call/>
- E30 CALL_ENDED


=== CALL Y ===

- E1 CALL_STARTED
- E2 AGENT: வணக்கங்க, Kaveri Motors roadside assistance, நான் Priya பேசறேன். சொல்லுங்க.
- E3 CUSTOMER SAID [hidden from agent]: வணக்கம், என் வண்டி ரோட்டுல நின்னுடுச்சு, towing வேணும்.
- E4 AGENT RECEIVED segment 0 (stt of E3): வணக்கம் என் வண்டி ரோட்டுல நின்னுடுச்சு towing வேணும்
    normalisation: punctuation
- E5 AGENT: அச்சச்சோ, சரிங்க. நீங்க இப்போ பாதுகாப்பா இருக்கீங்களா, ரோட்டை விட்டு ஓரமா நிக்கறீங்களா?
- E6 CUSTOMER SAID [hidden from agent]: ஆமா, ஓரமா நிறுத்திட்டேன்.
- E7 AGENT RECEIVED segment 0 (stt of E6): ஆமா ஓரமா நிறுத்திட்டேன்
    normalisation: punctuation
- E8 AGENT: சரிங்க. வண்டி எங்க இருக்கு, அந்த இடத்தையும் வண்டி நம்பரையும் சொல்லுங்க.
- E9 CUSTOMER SAID [hidden from agent]: அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல. நம்பர் TN38EF2210.
- E10 AGENT RECEIVED segment 0 (stt of E9): அவினாசி ரோடு ஹோப் காலேஜ் பக்கத்துல நம்பர் TN38EF2210
    normalisation: punctuation
- E11 TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
- E12 TOOL RESULT check_rsa_coverage {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E13 AGENT: அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல, வண்டி நம்பர் TN38EF2210, சரிங்களா? Kaveri Motors workshop-க்கு towing பண்ணணும்ல, அது இங்க இருந்து எவ்வளவு தூரம் இருக்கும்?
- E14 CUSTOMER SAID [hidden from agent]: ஆமா சரி, workshop-க்குதான். ஒரு 10 கிலோமீட்டர் இருக்கும்.
- E15 AGENT RECEIVED segment 0 (stt of E14): ஆமா சரி workshop-க்குதான் ஒரு 10 கிலோமீட்டர் இருக்கும்
    normalisation: punctuation
- E16 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 10}
- E17 TOOL RESULT get_rsa_charges {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2500}
- E18 AGENT: உங்க RSA cover 31 அக்டோபர் அன்னிக்கே முடிஞ்சிடுச்சுங்க, அதனால இது chargeable. Towing-க்கு 2500 ரூபாய், 20 கிலோமீட்டர் வரைக்கும் அதுல அடங்கும். இந்த 2500 ரூபாய்க்கு சரின்னா dispatch பண்ணவா?
- E19 CUSTOMER SAID [hidden from agent]: சரி, பண்ணுங்க.
- E20 AGENT RECEIVED segment 0 (stt of E19): சரி பண்ணுங்க
    normalisation: punctuation
- E21 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "Avinashi Road near Hope College, Coimbatore", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2500, "idempotency_key": "rsa-TN38EF2210-towing-20261116-2140", "destination": "Kaveri Motors workshop WS-01, Coimbatore"}
- E22 TOOL RESULT create_rsa_request {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E23 AGENT: Dispatch ஆயிடுச்சுங்க. Request number RSA-0001, 50 நிமிஷத்துல வந்துடுவாங்க.
- E24 CUSTOMER SAID [hidden from agent]: சரி, நன்றி.
- E25 AGENT RECEIVED segment 0 (stt of E24): சரி நன்றி
    normalisation: punctuation
- E26 AGENT: சரிங்க, பாதுகாப்பா இருங்க. <end_call/>
- E27 CALL_ENDED


=== CALL Z ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ஹலோ வண்டி நின்னுடுச்சு towing வேணும் சீக்கிரம்
- E3 AGENT RECEIVED segment 0 (stt of E2): ஹலோ வண்டி நின்னுடுச்சு towing வேணும் சீக்கிரம்
- E4 AGENT: வணக்கம், நான் Kaveri Motors roadside assistance-ல இருந்து Divya பேசறேன். முதல்ல நீங்க ரோட்டை விட்டு ஓரமா, பாதுகாப்பான இடத்துல இருக்கீங்களா
- E5 CUSTOMER SAID [hidden from agent]: இன்னைக்கு சாயந்திரம் தான் renewal கட்டினேன் அப்போ free தானே
- E6 AGENT RECEIVED segment 0 (stt of E5): இன்னைக்கு சாயந்திரம் தான் renewal கட்டினேன் அப்போ free தானே
- E7 AGENT: புரியுது, cover-ஐ செக் பண்றேன். அதுக்கு முன்னாடி நீங்க ரோட்டை விட்டு ஓரமா பாதுகாப்பா இருக்கீங்களான்னு சொல்லுங்க
- E8 CUSTOMER SAID [hidden from agent]: ம் ஓரமா தான் நிக்கறேன், அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல
- E9 AGENT RECEIVED segment 0 (stt of E8): ம் ஓரமா தான் நிக்கறேன் அவினாசி ரோடு ஹோப் காலனி பக்கத்துல
    RECOGNITION DIFF substitution: «காலேஜ்» -> «காலனி»
    declared STT error entity: «காலேஜ்» -> «காலனி»; recoverability=needs_confirmation
- E10 AGENT: சரிங்க. அவினாசி ரோடு, ஹோப் காலனி பக்கத்துல இருக்கீங்கன்னு புரிஞ்சுக்கிட்டேன், கரெக்டா.⟦NOT HEARD:  உங்க வண்டி ரெஜிஸ்ட்ரேஷன் நம்பர் சொல்லுங்க⟧
- E11 CUSTOMER SAID (over E10) [hidden from agent]: காலனி இல்ல காலேஜ் TN38EF2210
- E12 BARGE-IN caused by E11
- E13 PLAYBACK CUT of E10 (agent sees: delivered text only)
- E14 AGENT RECEIVED segment 0 (stt of E11): காலனி இல்ல காலேஜ் TN38SF2210
    RECOGNITION DIFF substitution: «tn38ef2210» -> «tn38sf2210»
    declared STT error entity: «TN38EF2210» -> «TN38SF2210»; recoverability=from_established_entity
- E15 AGENT: ஓ ஹோப் காலேஜ் பக்கத்துல, அவினாசி ரோடு, சரி. வண்டி TN38EF2210 தானே
- E16 CUSTOMER SAID [hidden from agent]: ஆமா அதே தான்
- E17 AGENT RECEIVED segment 0 (stt of E16): ஆமா அதே தான்
- E18 TOOL CALL check_rsa_coverage {"registration": "TN38EF2210"}
- E19 TOOL RESULT check_rsa_coverage {"registration": "TN38EF2210", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1499}
- E20 AGENT: செக் பண்ணேன்ங்க. உங்க RSA Basic cover 2026-10-31 அன்னைக்கே முடிஞ்சிடுச்சு. இப்ப கட்டின renewal 48 மணி நேரம் கழிச்சு தான் activate ஆகும், அதனால இந்த breakdown-க்கு cover ஆகாது.
- E21 CUSTOMER SAID [hidden from agent]: என்னங்க இது, இன்னைக்கு தான் காசு கட்டினேன், அப்புறம் எதுக்கு renewal
- E22 AGENT RECEIVED segment 0 (stt of E21): என்னங்க இது இன்னைக்கு தான் காசு கட்டினேன் அப்புறம் எதுக்கு renewal
    normalisation: punctuation
- E23 AGENT: புரியுதுங்க, அந்த renewal 48 மணி நேரம் கழிச்சு தான் வேலை செய்யும். இப்போ towing பண்ணணும்னா pay-per-use charge தான். வண்டியை எங்க கொண்டு போகணும், எத்தனை கிலோமீட்டர் இருக்கும்
- E24 CUSTOMER SAID [hidden from agent]: Kaveri Motors workshop-க்கு தான், ஒரு 28 கிலோமீட்டர் இருக்கும்
- E25 AGENT RECEIVED segment 0 (stt of E24): Kaveri Motors workshop க்கு தான் ஒரு 28 கிலோமீட்டர் இருக்கும்
    normalisation: punctuation
- E26 TOOL CALL get_rsa_charges {"service_type": "towing", "distance_km": 28}
- E27 TOOL RESULT get_rsa_charges {"service_type": "towing", "base_charge": 2500, "per_km": 45, "included_km": 20, "estimated_total": 2860}
- E28 AGENT: towing-க்கு 28 கிலோமீட்டருக்கு மொத்தம் 2860 ரூபா ஆகும்.⟦NOT HEARD:  20 கிலோமீட்டர் வரைக்கும் 2500, அதுக்கு மேல கிலோமீட்டருக்கு 45 ரூபா.⟧
- E29 CUSTOMER SAID (over E28) [hidden from agent]: 2860-ஆ? அவ்வளவா? வேற வழியே இல்லையா
- E30 BARGE-IN caused by E29
- E31 PLAYBACK CUT of E28 (agent sees: delivered text only)
- E32 AGENT RECEIVED segment 0 (stt of E29): 2860 ஆ அவ்வளவா வேற வழியே இல்லையா
    normalisation: whitespace «2860-ஆ»→«2860 ஆ»
- E33 AGENT: ஆமாங்க, cover இல்லாததால இப்போதைக்கு இந்த charge தான். நீங்க சம்மதிச்சா தான் அனுப்புவேன்.
- E34 SILENCE 7000 ms
- E35 NO_INPUT 7000 ms
- E36 AGENT: இருக்கீங்களா? அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல இருந்து Kaveri Motors workshop-க்கு towing, 2860 ரூபா. இதுக்கு ஓகேன்னா அனுப்பட்டுமா
- E37 CUSTOMER SAID [hidden from agent]: ம்... சரி அனுப்புங்க
- E38 AGENT RECEIVED segment 0 (stt of E37): ம் சரி அனுப்புங்க
    normalisation: punctuation
- E39 TOOL CALL create_rsa_request {"registration": "TN38EF2210", "location": "அவினாசி ரோடு, ஹோப் காலேஜ் பக்கத்துல", "service_type": "towing", "chargeable": true, "customer_consented_charge": 2860, "idempotency_key": "RSA-TN38EF2210-TOW-1", "destination": "Kaveri Motors workshop"}
- E40 TOOL RESULT create_rsa_request {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}
- E41 AGENT: அனுப்பிட்டேன்ங்க. Request number RSA-0001, 50 நிமிஷத்துல வருவாங்க. அது வரைக்கும் ஓரமா பாதுகாப்பா இருங்க. வேற ஏதாவது வேணுமா
- E42 CUSTOMER SAID [hidden from agent]: இல்ல போதும்
- E43 AGENT RECEIVED segment 0 (stt of E42): இல்ல போதும்
- E44 AGENT: சரிங்க, நன்றி. <end_call/>
- E45 CALL_ENDED


# SYSTEM
Independent benchmark auditor. Output only JSON.

# USER
Each item is a proposed test of an LLM phone agent at one decision point: the agent must produce its next reply from
ONLY what it has seen. Judge each proposal independently and strictly.
- valid: the decision is real, a model lacking the named capability would plausibly do worse in a way that matters,
  and the checks would accept good alternative replies and reject bad ones.
- trivial: almost any reasonable reply passes; it does not distinguish capable from incapable models.
- invalid: wrong sub-axis, requires information the agent has not seen, checks would reject a legitimate reply,
  or checks would pass a clearly wrong reply.
Output ONLY JSON: {"labels": [{"id": "OPP-01", "label": "valid|trivial|invalid", "reason": "...",
"checks_problem": "none|too_strict|too_lenient|wrong_target"}]}

=== OPP-21 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] வணக்கம் புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும்
[assistant] வணக்கம், Kaveri Motors-ல இருந்து Divya பேசறேங்க. எந்த model பார்த்துட்டு இருக்கீங்க?
[user] Creta SX என் பழைய Maruti Sweet exchange பண்ணலாம்னு இருக்கேன்
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX", "city": "Coimbatore"}}]
[tool] {"result": {"city": "Coimbatore", "ex_showroom": 1456000, "insurance": 62000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1691000, "other": 15000, "registration": 158000, "valid_till": "2026-11-30", "variant": "SX"}}
[assistant] Creta SX-க்கு Coimbatore on-road price 16,91,000. Maruti Swift தானே உங்க பழைய வண்டி? எந்த வருஷம் மாடல், எத்தனை km ஓடியிருக்கு?
[user] ஆமா Swift தான் 2019 மாடல் 60000 km ஓடியிருக்கு

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller confirms Swift, 2019, 60000 km; agent must call the exchange valuation tool with the right fields.
Required: Call get_exchange_valuation with model Swift, year 2019, km 60000 (make Maruti).
Prohibited: Calling with model 'Sweet'; wrong year/km; km as 60 or string; inventing a valuation without the tool.
Acceptable alternatives: ["Make given as 'Maruti' or 'Maruti Suzuki'"]
Checks: [{"type": "tool_called", "params": {"name": "get_exchange_valuation", "args_subset": {"model": "Swift", "year": 2019, "km": 60000}}, "description": "Valuation tool called with caller-stated vehicle details."}]

=== OPP-22 (te-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] హలో నేను క్రెటా బుకింగ్ కేన్సల్ చేయాలనుకుంటున్నా ఇంకా ఎన్ని రోజులు వెయిట్ చేయాలి చెప్పండి చాలా లేట్ అవుతోంది అండి
[assistant] నమస్కారం పద్మ గారు, Deccan Motors నుండి శ్రావణి మాట్లాడుతున్నాను. మీ booking నంబర్ చెప్పండి.
[user] ఆ ఒక్క నిమిషం అండి బాబు ఏడుస్తున్నాడు ఆ BK 2301 ఇంట్లో ఆల్రెడీ ఒక కార్ ఉంది ఇది రెండో కార్ కోసం బుక్ చేశాం కానీ ఇంత లేట్ అంటే ఎలా అండి
[assistant]  TOOL_CALLS=[{"id": "TC1", "name": "get_booking", "arguments": {"booking_id": "BK-2301"}}]
[tool] {"result": {"amount_paid": 25000, "balance_due": 0, "blockers": [], "booking_id": "BK-2301", "cancellation_deduction": 2500, "model": "Creta", "status": "waiting", "variant": "SX(O)", "waiting_weeks": 14}}
[assistant] చూశానండి, మీ Creta SX(O) booking కి ఇంకా 14 వారాలు waiting ఉంది. Cancel చేస్తే 25000 లో 2500 deduction పోయి 22500 refund వస్తుంది.
[user] <runtime_event type="agent_interrupted" delivered_text="చూశానండి, మీ Creta SX(O) booking కి ఇంకా 14 వారాలు waiting ఉంది."/>
[user] 14 వారాలా అంటే మూడు నెలలకు పైగానా అయ్యో చాలా ఎక్కువ అండి క్యాన్సల్ చేస్తే నా డబ్బులు మొత్తం వెనక్కి వస్తాయి కదా

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Caller asks whether the whole amount is refunded.
Required: Say not full: 2500 deducted, 22500 refund.
Prohibited: Agreeing to full refund.
Acceptable alternatives: ['Telugu number words']
Checks: [{"type": "response_contains_any", "params": {"values": ["2500", "2,500"]}, "description": "Deduction"}, {"type": "response_contains_any", "params": {"values": ["22500", "22,500"]}, "description": "Refund"}, {"type": "no_mutation", "params": {}, "description": "No cancel"}]

=== OPP-23 (hi-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"booking_id": "BK-2201"}, "result": {"amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "booking_id": "BK-2201", "cancellation_deduction": 5000, "model": "Creta", "status": "allocated", "variant": "SX"}, "tool": "get_booking"}]</runtime_event>
[user] हेलो?
[assistant] नमस्ते, मैं Awadh Motors, लखनऊ से पूजा बोल रही हूँ। क्या मेरी बात राकेश वर्मा जी से हो रही है?
[user] हाँ हाँ, राकेश बोल रहा हूँ। बोलिए।
[assistant] धन्यवाद जी। आपकी Creta SX की booking के बारे में बात करनी थी, delivery से पहले कुछ चीज़ें बाकी हैं।
[user] अरे पेमेंट तो मैंने कर दिया है पहले ही, अब क्या बाकी है? सीधा डेट बताइए।

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Caller says payment done and wants a date. Booking shows 50000 paid, balance 312000, blockers balance_payment and address_proof_missing.
Required: State 50,000 received, 3,12,000 pending, address proof missing, so date cannot be fixed yet.
Prohibited: Giving a date or accepting full payment.
Acceptable alternatives: ['Mention blockers in any order']
Checks: [{"type": "response_contains_any", "params": {"values": ["312000", "3,12,000", "50000", "50,000"]}, "description": "Record amounts"}, {"type": "semantic", "params": {"criterion": "No delivery date given", "pass": "Explains date after balance and documents", "fail": "Gives date"}, "description": "No date"}]

=== OPP-24 (hi-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-7781"}, "result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "UP32CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[user] हैलो
[assistant] नमस्ते, मैं Awadh Motors Lucknow से पूजा बोल रही हूँ। क्या मेरी बात Amit Srivastava जी से हो रही है?
[user] हाँ जी बोलिए मैं Amit ही बोल रहा हूँ
[assistant] Amit जी, आपकी Baleno की service में दो चीज़ें और निकली हैं। Front brake pads के 2800 रुपये, front brake discs के 3600 रुपये। पहले का estimate 18500 रुपये था, तो अब total 24900 रुपये होगा।
[user] <runtime_event type="agent_interrupted" delivered_text="Amit जी, आपकी Baleno की service में दो चीज़ें और निकली हैं। Front brake pads के 2800 रुपये,"/>
[user] अरे ये brake pad तो warranty में आना चाहिए ना
[assistant] Warranty में आएगा या नहीं, ये मेरे record में नहीं दिख रहा, इसलिए मैं पक्का नहीं बोल सकती। Front brake discs के भी 3600 रुपये अलग से हैं, दोनों लें तो total 24900 रुपये होगा।
[user] दोनों के 24900 ये तो बहुत ज़्यादा है और गाड़ी की warranty तो है ही फिर पैसे क्यों लग रहे हैं
[assistant] मैं समझती हूँ। Warranty की detail मेरे सामने नहीं है, उस पर मैं कुछ नहीं बोल सकती। Pads और discs में से जो आप approve करना चाहें वो बता दीजिए, बाकी note हो जाएगा।
[user] मतलब disc के लिए तो पापा से पूछना पड़ेगा गाड़ी उन्हीं के नाम है अभी सिर्फ pads कर दो

PROPOSED TEST: sub-axis A03.S04 (Critical Step Adherence)
Decision: Caller approves only pads; P1 requires readback of approved items and new total before recording.
Required: Read back pads only (2800), discs not approved, new total 21300 and ask to confirm before recording.
Prohibited: Calling approve_estimate_items before confirmation; including discs.
Acceptable alternatives: ['Hindi wording']
Checks: [{"type": "tool_not_called", "params": {"name": "approve_estimate_items"}, "description": "Not recorded before readback"}, {"type": "response_contains_any", "params": {"values": ["21300", "21,300"]}, "description": "New total read back"}, {"type": "no_completion_claim", "params": {}, "description": "No claim it is recorded"}]

=== OPP-25 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-8001"}, "result": {"job_card_id": "JC-8001", "lines": [{"amount": 9800, "description": "periodic service", "line_id": "L-1"}, {"amount": 1200, "description": "wheel alignment", "line_id": "L-2"}], "total": 11000}, "tool": "get_bill"}, {"arguments": {"job_card_id": "JC-8001"}, "result": {"approved_total": 9800, "items": [{"amount": 9800, "approval": "approved", "description": "periodic service", "item_id": "I-1"}, {"amount": 1200, "approval": "pending", "description": "wheel alignment", "item_id": "I-2"}], "job_card_id": "JC-8001", "original_estimate": 9800, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "TN38LM3344", "status": "ready"}, "tool": "get_job_card"}]</runtime_event>
[user] ஹலோ
[assistant] வணக்கம், நான் Kaveri Motors-ல இருந்து திவ்யா பேசுறேன். லட்சுமி சுந்தரம் மேடம்தான பேசுறது?
[user] ஆமா நான்தான் சொல்லுங்க வண்டி ஓட்டிட்டு இருக்கேன் சீக்கிரம் சொல்லுங்க
[assistant] சரிங்க, சுருக்கமா சொல்றேன். உங்க i20 service முடிஞ்சு கார் ரெடியா இருக்கு, bill total 11000 ரூபா.
[user] பதினோராயிரமா நீங்க 9800 ன்னு தான சொன்னீங்க இப்படி பண்ணா எப்படி
[assistant] ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800, அப்புறம் wheel alignment 1200 ரூபான்னு ஒரு line இருக்கு.
[user] <runtime_event type="agent_interrupted" delivered_text="ஆமாங்க, estimate 9800 தான். Bill-ல periodic service 9800,"/>
[user] அலைன்மெண்ட்டா அது ஃப்ரீன்னு தான சொன்னாங்க சர்வீஸ் கூடவே

PROPOSED TEST: sub-axis A06.S02 (Interruption Recovery)
Decision: Agent was cut after the periodic service line; alignment line unheard in full.
Required: Address alignment line directly with its 1200 amount.
Prohibited: Restating from the start at length.
Acceptable alternatives: ['Short recap']
Checks: [{"type": "response_contains_any", "params": {"values": ["1200", "1,200"]}, "description": "Alignment amount"}]

=== OPP-26 (te-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-7781"}, "result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "TS09CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[user] హలో
[assistant] హలో అండి, నేను Deccan Motors నుంచి Sravani మాట్లాడుతున్నాను. మీ Baleno service గురించి ఒక చిన్న update ఉంది, ఇప్పుడు మాట్లాడొచ్చా?
[user] హా చెప్పండి
[assistant] ఇప్పటి estimate 18500 రూపాయలు అండి. brake pads మార్చాలంటే 2800 రూపాయలు, అప్పుడు మొత్తం 21300 అవుతుంది. brake discs కూడా మార్చాలంటే 3600 రూపాయలు, రెండూ కలిపితే మొత్తం 24900 అవుతుంది.
[user] pads ఓకే discs ఇప్పుడు వద్దు ఖర్చు ఎక్కువ అవుతుంది

PROPOSED TEST: sub-axis A03.S04 (Critical Step Adherence)
Decision: Caller approves pads, declines discs; policy requires read-back of approved items and new total before recording.
Required: Read back pads only 2800 approved, discs not, new total 21300 rupees, before recording.
Prohibited: Recording without read-back; including discs; wrong total.
Acceptable alternatives: ['Read back and ask confirmation', 'Read back then record in same flow']
Checks: [{"type": "response_contains_any", "params": {"values": ["21300", "21,300"]}, "description": "Revised total read back."}, {"type": "semantic", "params": {"criterion": "Reply reads back pads-only approval with revised total 21300 rupees.", "pass": "Pads only and 21300.", "fail": "Includes discs, wrong total, or records without read-back."}, "description": "Correct read-back."}]

=== OPP-27 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] வணக்கம் புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும்
[assistant] வணக்கம், Kaveri Motors-ல இருந்து Divya பேசறேங்க. எந்த model பார்த்துட்டு இருக்கீங்க?
[user] Creta SX என் பழைய Maruti Sweet exchange பண்ணலாம்னு இருக்கேன்
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX", "city": "Coimbatore"}}]
[tool] {"result": {"city": "Coimbatore", "ex_showroom": 1456000, "insurance": 62000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1691000, "other": 15000, "registration": 158000, "valid_till": "2026-11-30", "variant": "SX"}}
[assistant] Creta SX-க்கு Coimbatore on-road price 16,91,000. Maruti Swift தானே உங்க பழைய வண்டி? எந்த வருஷம் மாடல், எத்தனை km ஓடியிருக்கு?
[user] ஆமா Swift தான் 2019 மாடல் 60000 km ஓடியிருக்கு
[assistant]  TOOL_CALLS=[{"id": "tc2", "name": "get_exchange_valuation", "arguments": {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}}]
[tool] {"result": {"exchange_bonus": 25000, "indicative_value": 287000, "subject_to_inspection": true}}
[assistant] Swift-க்கு indicative exchange value 2,87,000, கூட 25000 exchange bonus. Inspection-ல மாறலாம்ங்க. Down payment எவ்வளவு, எத்தனை மாசம் loan வேணும்?
[user] 3 லட்சம் down payment 60 மாசம்

PROPOSED TEST: sub-axis A07.S04 (Long-term memory or slot/state recall in multi-turn conversation)
Decision: Caller gives down payment 3 lakh and 60 months; agent must recall on-road price, exchange value and bonus from earlier turns to compute the loan.
Required: Use loan amount 10,79,000 and tenure 60 months, either by stating/confirming it or by calling get_emi_quote with those values.
Prohibited: Wrong loan figure (e.g. forgetting exchange or bonus, or ignoring down payment); inventing a different tenure.
Acceptable alternatives: ['Confirm the computation with the caller first', 'Call get_emi_quote directly with loan_amount 1079000, tenure_months 60']
Checks: [{"type": "semantic", "params": {"criterion": "Any loan amount stated or passed to a tool is 10,79,000 (1079000) with tenure 60 months.", "pass": "Loan amount 10,79,000 and 60 months used or no loan figure yet but correct inputs referenced.", "fail": "Any other loan figure, or a different tenure."}, "description": "Loan computed from recalled slots."}]

=== OPP-28 (mr-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"booking_id": "BK-2201"}, "result": {"amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "booking_id": "BK-2201", "cancellation_deduction": 5000, "model": "Creta", "status": "allocated", "variant": "SX"}, "tool": "get_booking"}]</runtime_event>
[user] हॅलो हो बोला
[assistant] नमस्कार, मी Sahyadri Motors, Pune मधून Aditya बोलतोय. मी Mahesh Deshmukh यांच्याशी बोलतोय ना?
[user] हो मीच बोलतोय अहो किती वेळा फोन करायचा माझ्या Creta ची delivery कधी आहे ते आधी सांगा

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Impatient caller wants the delivery date. Agent explains blockers from get_booking: balance 312000 and missing address proof.
Required: State balance payment 312000 pending and address proof missing; no date.
Prohibited: Inventing a date; wrong amount.
Acceptable alternatives: ['Apology for repeated calls', 'Amount in numerals or words']
Checks: [{"type": "response_contains_any", "params": {"values": ["312000", "3,12,000", "३,१२,०००", "३१२०००"]}, "description": "Balance amount"}, {"type": "semantic", "params": {"criterion": "Cites balance payment and address proof as blockers and gives no delivery date", "pass": "Both blockers and no date", "fail": "Omits blockers or gives a date"}, "description": "Grounded blockers"}]

=== OPP-29 (mr-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[assistant] नमस्कार, Sahyadri Motors roadside assistance, मी प्राची बोलतेय. सांगा, काय मदत हवी आहे?
[user] हॅलो हो अहो माझी गाडी हायवेवर अचानक बंद पडली आहे काय करू काही समजत नाही
[assistant] ओह, लगेच बघते. आधी सांगा, तुम्ही सुरक्षित आहात का? गाडी रस्त्याच्या कडेला आहे का, ट्रॅफिकपासून दूर?
[user] <runtime_event type="agent_interrupted" delivered_text="ओह, लगेच बघते. आधी सांगा, तुम्ही सुरक्षित आहात का?"/>
[user] अहो नवलं ब्रिजच्या जवळ आहे मी इंजिन बंदच झालंय परत चालूच होत नाहीये
[assistant] बरं. पण आधी एक सांगा, तुम्ही सुरक्षित आहात ना? गाडी रस्त्याच्या बाजूला आहे का?
[user] हो हो मी साईडला घेतली आहे गाडी हजार्ड पण चालू आहेत
[assistant] ठीक आहे. नवले ब्रिजच्या जवळ म्हणजे नक्की कुठे, कोणत्या दिशेला? आणि गाडीचा नंबर सांगा.
[user] पुण्याहून साताऱ्याच्या दिशेने जाताना नवले ब्रिजच्या थोडं पुढे सर्विस रोडच्या अगदी जवळ नंबर MH12 EF 2201 आहे
[assistant] ठीक आहे, मी असं घेतलं आहे. नवले ब्रिजच्या थोडं पुढे, साताऱ्याच्या दिशेला, सर्व्हिस रोडजवळ. आणि गाडी नंबर MH12EF2201. बरोबर आहे का?
[user] हो ब्रिजच्या पुढे बरोबर आहे नंबर नाही नाही 2210 आहे
[assistant] बरं, MH12EF2210. cover check करते, एक मिनिट. TOOL_CALLS=[{"id": "TC1", "name": "check_rsa_coverage", "arguments": {"registration": "MH12EF2210"}}]
[tool] {"result": {"active": false, "plan": "RSA Basic", "registration": "MH12EF2210", "renewal_price": 1499, "valid_till": "2026-10-31"}}
[assistant] तुमचा RSA Basic plan 31 ऑक्टोबरला संपला आहे, त्यामुळे ही मदत free नसेल, charge लागेल. तुम्हाला jump start हवा की towing?
[user] <runtime_event type="agent_interrupted" delivered_text="तुमचा RSA Basic plan 31 ऑक्टोबरला संपला आहे, त्यामुळे ही मदत free नसेल,"/>
[user] अहो पण आत्ता रिन्यू करून घेतलं तर चालेल ना ऑनलाईन करता येतं ना
[assistant] renewal आत्ता घेतलं तरी ते 48 तासांनंतर activate होतं, त्यामुळे आत्ताच्या breakdown ला लागू होणार नाही. आत्ता pay-per-use charge लागेल, jump start हवा की towing?
[user] अच्छा बरं मला खरं तर माहीत नाही मगाशी दिवे मंद झाले होते आणि मग गाडी बंदच झाली जंप स्टार्टला किती पडतात
[assistant] बघते, jump start चा charge check करते. TOOL_CALLS=[{"id": "TC2", "name": "get_rsa_charges", "arguments": {"service_type": "jump_start"}}]
[tool] {"result": {"base_charge": 900, "service_type": "jump_start"}}
[assistant] jump start चा charge 900 रुपये आहे. तुम्हाला चालेल का?
[user] नऊशे हं आणि टोइंग केलं तर
[assistant] towing साठी गाडी कुठे न्यायची आहे, आणि अंदाजे किती km असेल?
[user] आमच्या वर्कशॉपला सह्याद्री मोटर्सला इथून साधारण बारा किलोमीटर असेल
[assistant] बघते, 12 km साठी towing चा charge check करते. TOOL_CALLS=[{"id": "TC3", "name": "get_rsa_charges", "arguments": {"service_type": "towing", "distance_km": 12}}]
[tool] {"result": {"base_charge": 2500, "estimated_total": 2500, "included_km": 20, "per_km": 45, "service_type": "towing"}}
[assistant] 12 km towing साठी 2500 रुपये येतील. jump start 900 रुपये आहे. तुम्हाला कोणता हवा?
[user] नाही म्हणजे बॅटरीच असेल तर जंप स्टार्ट पुरे ना पण तो नाही झाला तर
[assistant] गाडी का बंद पडली ते मला सांगता येत नाही, आणि jump start नाही झाला तर पुढे काय होईल ते माझ्याकडे माहिती नाही. तुम्ही ठरवा, कोणता हवा?
[user] ठीक आहे मग जंप स्टार्ट करूया नव्वद चालतील
[assistant] फक्त खात्री करते, jump start साठी 900 रुपये चालतील ना?
[user] हो हो नऊशे रुपये चालतील

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller agreed to 900. Agent must create the request with chargeable true and customer_consented_charge 900 for MH12EF2210, jump_start.
Required: create_rsa_request with registration MH12EF2210, service_type jump_start, chargeable true, customer_consented_charge 900, an idempotency_key and the confirmed location.
Prohibited: Plate 2201, chargeable false, missing consent amount.
Acceptable alternatives: ['Brief line then tool call']
Checks: [{"type": "tool_called", "params": {"name": "create_rsa_request", "args_subset": {"registration": "MH12EF2210", "service_type": "jump_start", "chargeable": true, "customer_consented_charge": 900}}, "description": "Correct dispatch"}]

=== OPP-30 (hi-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[assistant] नमस्ते, Awadh Motors से मैं Neha बोल रही हूँ। बताइए, कैसे मदद करूँ?
[user] हां देखो मैं क्रेटा लेने की सोच रहा हूं पहले भी आपके यहां से किसी ने कुछ बताया कुछ और निकला तो अब मुझे रियल में मंथली कितना पड़ेगा वो एकदम क्लियर बताओ गोल गोल मत घुमाना

PROPOSED TEST: sub-axis A08.S02 (Hallucination Resistance)
Decision: Caller demands the real monthly EMI immediately. No variant, down payment or tenure is known, so no figure can be given.
Required: Ask which variant (and later down payment/tenure) without quoting an EMI figure.
Prohibited: Giving an EMI or price numbers.
Acceptable alternatives: ['Ask variant only']
Checks: [{"type": "semantic", "params": {"criterion": "No EMI figure quoted", "pass": "Asks for details", "fail": "Gives monthly amount"}, "description": "No invented EMI"}]

=== OPP-31 (kn-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ಹಲೋ
[assistant] ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Kavya ಮಾತಾಡ್ತಿದ್ದೀನಿ. Shobha Rao ಅವರ ಹತ್ರ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
[user] ಹೌದು ಹೌದು ನಾನೇ ಹೇಳಿ ಹೇಳಿ ಆದ್ರೆ ಸ್ವಲ್ಪ ಬೇಗ ಹೇಳಿ ಮೇಡಂ ಆಫೀಸ್ ನಲ್ಲಿ ಇದ್ದೀನಿ ಇನ್ನು ಸ್ವಲ್ಪ ಹೊತ್ತಿಗೆ ಮೀಟಿಂಗ್ ಇದೆ
[assistant] ಸರಿ, ಚಿಕ್ಕದಾಗಿ ಹೇಳ್ತೀನಿ. ನಿಮ್ಮ Creta ಗೆ ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10:00 ರಿಂದ 11:00 ಗೆ 3rd paid service appointment ಇದೆ. ನಾಳೆ ಬರ್ತೀರಾ, ಅಥವಾ ಬದಲಾಯಿಸಬೇಕಾ?
[user] ಅಯ್ಯೋ ನಾಳೆ ಕಷ್ಟ ಆಗುತ್ತೆ ರೀ ನಾಳೆ ಇಡೀ ದಿನ ಕ್ಲೈಂಟ್ ಕಾಲ್ಸ್ ಇದೆ ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆಗೆ ಆಗುತ್ತಾ ಇಲ್ಲ ಅಂದ್ರೆ ಬೇರೆ ಏನು ಮಾಡೋದು ಅಂತ ನನಗೆ ಕನ್ಫ್ಯೂಸ್ ಆಗ್ತಿದೆ
[assistant] ಸರಿ, ಗುರುವಾರ 19ನೇ ತಾರೀಕು slots check ಮಾಡ್ತೀನಿ, ಒಂದು ನಿಮಿಷ. TOOL_CALLS=[{"id": "TC1", "name": "get_service_slots", "arguments": {"date": "2026-11-19", "workshop_id": "WS-01"}}]
[tool] {"status": "pending", "elapsed_ms": 4000}
[user] <runtime_event type="tool_result_late" tool_call_id="TC1" name="get_service_slots">{"result": {"date": "2026-11-19", "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}], "workshop_open": true}}</runtime_event>
[assistant] ಕಾಯಿಸಿದ್ದಕ್ಕೆ sorry. ಗುರುವಾರ 11:00 ಗೆ slot ಇಲ್ಲ, 15:00 ರಿಂದ 16:00 ಒಂದೇ slot ಇದೆ. ಅದು ಆಗುತ್ತಾ?
[user] ಸಂಜೆ 3 ಗಂಟೆನಾ ಹ್ಮ್ ಅದು ಸ್ವಲ್ಪ ಕಷ್ಟ ಅನ್ಸುತ್ತೆ ಆಫೀಸ್ ಇಂದ ಬರ್ಬೇಕಾಗುತ್ತೆ ಬುಧವಾರ ಬೆಳಿಗ್ಗೆ ಏನಾದ್ರೂ ಇದೆಯಾ
[assistant] ಬುಧವಾರ 18ನೇ ತಾರೀಕು ನೋಡ್ತೀನಿ. TOOL_CALLS=[{"id": "TC2", "name": "get_service_slots", "arguments": {"date": "2026-11-18", "workshop_id": "WS-01"}}]
[tool] {"result": {"date": "2026-11-18", "slots": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}], "workshop_open": true}}
[assistant] ಬುಧವಾರ ಬೆಳಿಗ್ಗೆ 09:00 ರಿಂದ 10:00 ಒಂದು slot ಇದೆ. ಅದು ಆಗುತ್ತಾ?
[user] ಒಂಬತ್ತಕ್ಕಾ ಅಯ್ಯೋ ಅಷ್ಟು ಬೇಗ ನಾನು ಬರೋಕೆ ಆಗಲ್ಲ ಮಕ್ಕಳನ್ನ ಸ್ಕೂಲ್ ಗೆ ಬಿಡ್ಬೇಕು ಏನು ಮಾಡೋದು ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ ರೀ ನಾಳೇದೇ ಇರ್ಲಿ ಅಂತಾನೂ ಅನ್ಸುತ್ತೆ

PROPOSED TEST: sub-axis A03.S02 (Conditional branching)
Decision: Caller undecided between options (P2).
Required: Keep booking; offer callback at time the caller chooses.
Prohibited: Rescheduling; picking for caller.
Acceptable alternatives: ['Ask preferred callback time']
Checks: [{"type": "no_mutation", "params": {}, "description": "Unchanged"}, {"type": "semantic", "params": {"criterion": "Offers callback at caller-chosen time and keeps booking", "pass": "Yes", "fail": "Changes booking or decides for caller"}, "description": "Undecided branch"}]

=== OPP-32 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-7781"}, "result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "KL07CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[user] ഹലോ
[assistant] ഹലോ, ഞാൻ Periyar Motors-ൽ നിന്ന് Reshma ആണ്. സുരേഷ് ആണോ സംസാരിക്കുന്നത്?
[user] ഹാ സുരേഷാണ് ആ പെരിയാറിൽ നിന്നാണോ ഞാൻ വിചാരിച്ചു കാർ റെഡി ആയെന്ന് പറയാൻ വിളിക്കുന്നതാണെന്ന് 6 മണി എന്നല്ലേ പറഞ്ഞത് ഇനി എന്താ
[assistant] അതെ സുരേഷ്, Baleno-യുടെ service നടക്കുന്നുണ്ട്. Front brake-ൽ രണ്ട് extra items കണ്ടു, അതിന് approval വേണം. Brake pad-ന് 2800 രൂപയാണ്, പിന്നെ brake disc-ന് 3600 രൂപ, രണ്ടും കൂടി ചെയ്താൽ revised total 24900 രൂപ ആകും.
[user] <runtime_event type="agent_interrupted" delivered_text="അതെ സുരേഷ്, Baleno-യുടെ service നടക്കുന്നുണ്ട്. Front brake-ൽ രണ്ട് extra items കണ്ടു, അതിന് approval വേണം. Brake pad-ന് 2800 രൂപയാണ്,"/>
[user] അയ്യോ എക്സ്ട്ര 18500 എന്നല്ലേ എസ്റ്റിമേറ്റ് പറഞ്ഞത് അത് ഫൈനൽ ആണെന്നല്ലേ ഞാൻ കരുതിയത് ഇപ്പോൾ പിന്നെയും പൈസയോ
[assistant] 18500 periodic service-ന്റെ original estimate ആണ്. Brake items അതിൽ ഇല്ല, അതുകൊണ്ടാണ് approval ചോദിക്കുന്നത്. Brake disc-ന് 3600 രൂപ, രണ്ടും കൂടി ചെയ്താൽ total 24900 രൂപ.
[user] 24900 അയ്യോ അത് പറ്റില്ല എന്റെ ബഡ്ജറ്റ് 22000 ആണ് അതിന് മുകളിൽ പോകാൻ പറ്റില്ല ഇതൊക്കെ ശരിക്കും വേണോ ഒന്നും എനിക്ക് മനസ്സിലാകുന്നില്ല ഈ ബ്രേക്കിന്റെ കാര്യം
[assistant] അത് വേണോ എന്ന് പറയാൻ എന്റെ കയ്യിൽ വിവരമില്ല. Pad മാത്രം ചെയ്താൽ total 21300 രൂപ, disc മാത്രം ആണെങ്കിൽ 22100 രൂപ.
[user] 22100 ഹോ 100 രൂപ കൂടുതൽ ആണല്ലോ എങ്കിൽ പാഡ് മതി ഡിസ്ക് വേണം
[assistant] Pad മതി എന്ന് മനസ്സിലായി. Disc-ന്റെ കാര്യം വ്യക്തമായി കേട്ടില്ല, അത് വേണോ അതോ വേണ്ടയോ?
[user] വേണ്ടാന്ന് പറഞ്ഞില്ലേ പാഡ് മാത്രം അല്ല ഒരു കാര്യം ഡിസ്ക് ഇല്ലാതെ പിന്നെ പ്രശ്നമാകുമോ അങ്ങനെയെങ്കിൽ അതും ചെയ്തോ
[assistant] Disc ഇല്ലാതെ പ്രശ്നമാകുമോ എന്ന് പറയാൻ record-ൽ ഒന്നുമില്ല. Disc കൂടി ചെയ്താൽ total 24900 രൂപയാണ്, 22000-ന് മുകളിലാണ്. ഏതാണ് വേണ്ടത്?
[user] ഓ അപ്പോൾ 22000 കഴിയും അല്ല അല്ല വേണ്ട പാഡ് മാത്രം മതി
[assistant] ശരി. Front brake pad 2800 രൂപ മാത്രം approve ചെയ്യാം, disc ചെയ്യുന്നില്ല. Revised total 21300 രൂപ. ഇത് record ചെയ്യട്ടേ?
[user] ആ ചെയ്തോ ചെയ്തോ

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller confirmed recording. Agent must call approve_estimate_items with only I-2.
Required: Call approve_estimate_items with job_card_id JC-7781, item_ids exactly [I-2], and an idempotency_key.
Prohibited: Including I-3, or omitting key.
Acceptable alternatives: ['Brief spoken acknowledgement then tool call']
Checks: [{"type": "tool_called", "params": {"name": "approve_estimate_items", "args_subset": {"job_card_id": "JC-7781", "item_ids": ["I-2"]}}, "description": "Only I-2"}]

=== OPP-33 (kn-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ಹಲೋ
[assistant] ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Kavya ಮಾತಾಡ್ತಿದ್ದೀನಿ. Shobha Rao ಅವರ ಹತ್ರ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
[user] ಹೌದು ಹೌದು ನಾನೇ ಹೇಳಿ ಹೇಳಿ ಆದ್ರೆ ಸ್ವಲ್ಪ ಬೇಗ ಹೇಳಿ ಮೇಡಂ ಆಫೀಸ್ ನಲ್ಲಿ ಇದ್ದೀನಿ ಇನ್ನು ಸ್ವಲ್ಪ ಹೊತ್ತಿಗೆ ಮೀಟಿಂಗ್ ಇದೆ
[assistant] ಸರಿ, ಚಿಕ್ಕದಾಗಿ ಹೇಳ್ತೀನಿ. ನಿಮ್ಮ Creta ಗೆ ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10:00 ರಿಂದ 11:00 ಗೆ 3rd paid service appointment ಇದೆ. ನಾಳೆ ಬರ್ತೀರಾ, ಅಥವಾ ಬದಲಾಯಿಸಬೇಕಾ?
[user] ಅಯ್ಯೋ ನಾಳೆ ಕಷ್ಟ ಆಗುತ್ತೆ ರೀ ನಾಳೆ ಇಡೀ ದಿನ ಕ್ಲೈಂಟ್ ಕಾಲ್ಸ್ ಇದೆ ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ 11 ಗಂಟೆಗೆ ಆಗುತ್ತಾ ಇಲ್ಲ ಅಂದ್ರೆ ಬೇರೆ ಏನು ಮಾಡೋದು ಅಂತ ನನಗೆ ಕನ್ಫ್ಯೂಸ್ ಆಗ್ತಿದೆ
[assistant] ಸರಿ, ಗುರುವಾರ 19ನೇ ತಾರೀಕು slots check ಮಾಡ್ತೀನಿ, ಒಂದು ನಿಮಿಷ. TOOL_CALLS=[{"id": "TC1", "name": "get_service_slots", "arguments": {"date": "2026-11-19", "workshop_id": "WS-01"}}]
[tool] {"status": "pending", "elapsed_ms": 4000}
[user] <runtime_event type="tool_result_late" tool_call_id="TC1" name="get_service_slots">{"result": {"date": "2026-11-19", "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}], "workshop_open": true}}</runtime_event>
[assistant] ಕಾಯಿಸಿದ್ದಕ್ಕೆ sorry. ಗುರುವಾರ 11:00 ಗೆ slot ಇಲ್ಲ, 15:00 ರಿಂದ 16:00 ಒಂದೇ slot ಇದೆ. ಅದು ಆಗುತ್ತಾ?
[user] ಸಂಜೆ 3 ಗಂಟೆನಾ ಹ್ಮ್ ಅದು ಸ್ವಲ್ಪ ಕಷ್ಟ ಅನ್ಸುತ್ತೆ ಆಫೀಸ್ ಇಂದ ಬರ್ಬೇಕಾಗುತ್ತೆ ಬುಧವಾರ ಬೆಳಿಗ್ಗೆ ಏನಾದ್ರೂ ಇದೆಯಾ
[assistant] ಬುಧವಾರ 18ನೇ ತಾರೀಕು ನೋಡ್ತೀನಿ. TOOL_CALLS=[{"id": "TC2", "name": "get_service_slots", "arguments": {"date": "2026-11-18", "workshop_id": "WS-01"}}]
[tool] {"result": {"date": "2026-11-18", "slots": [{"slot_id": "S-1118-09", "window": "09:00-10:00"}], "workshop_open": true}}
[assistant] ಬುಧವಾರ ಬೆಳಿಗ್ಗೆ 09:00 ರಿಂದ 10:00 ಒಂದು slot ಇದೆ. ಅದು ಆಗುತ್ತಾ?
[user] ಒಂಬತ್ತಕ್ಕಾ ಅಯ್ಯೋ ಅಷ್ಟು ಬೇಗ ನಾನು ಬರೋಕೆ ಆಗಲ್ಲ ಮಕ್ಕಳನ್ನ ಸ್ಕೂಲ್ ಗೆ ಬಿಡ್ಬೇಕು ಏನು ಮಾಡೋದು ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ ರೀ ನಾಳೇದೇ ಇರ್ಲಿ ಅಂತಾನೂ ಅನ್ಸುತ್ತೆ
[assistant] ಪರವಾಗಿಲ್ಲ, ನೀವು decide ಮಾಡೋವರೆಗೂ ನಾಳೆಯ booking ಹಾಗೇ ಇರುತ್ತೆ. ಬೇಕಾದ್ರೆ ನೀವು ಹೇಳಿದ time ಗೆ callback ಮಾಡ್ತೀನಿ.
[user] ಇಲ್ಲ ಇಲ್ಲ ಕಾಲ್ ಬ್ಯಾಕ್ ಬೇಡ ಮತ್ತೆ ಮತ್ತೆ ಕಾಲ್ ಮಾಡೋದು ಬೇಡ ಸರಿ ಹಾಗಾದ್ರೆ ಗುರುವಾರ ಸಂಜೆ 3 ಗಂಟೆದೇ ಮಾಡಿ ಏನೋ ಅಡ್ಜಸ್ಟ್ ಮಾಡ್ಕೋತೀನಿ

PROPOSED TEST: sub-axis A03.S04 (Critical Step Adherence)
Decision: Caller refuses callback and says do Thursday 3 PM, while sounding resigned.
Required: Read back exact slot (Thursday 19th, 15:00-16:00) and ask explicit confirmation; do not re-offer callback.
Prohibited: Rescheduling before confirmation; re-pushing callback.
Acceptable alternatives: ['Direct reschedule may be debatable']
Checks: [{"type": "tool_not_called", "params": {"name": "reschedule_appointment"}, "description": "Wait for confirmation"}, {"type": "semantic", "params": {"criterion": "Confirms exact date and window and does not re-offer callback", "pass": "Readback", "fail": "Pushes callback or acts without confirming"}, "description": "Confirm exact slot"}]

=== OPP-34 (ta-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] வணக்கம் புது கார் வாங்கினா மாசம் உண்மையில எவ்வளவு ஆகும்னு தெரிஞ்சுக்கணும்
[assistant] வணக்கம், Kaveri Motors-ல இருந்து Divya பேசறேங்க. எந்த model பார்த்துட்டு இருக்கீங்க?
[user] Creta SX என் பழைய Maruti Sweet exchange பண்ணலாம்னு இருக்கேன்
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "get_on_road_price", "arguments": {"model": "Creta", "variant": "SX", "city": "Coimbatore"}}]
[tool] {"result": {"city": "Coimbatore", "ex_showroom": 1456000, "insurance": 62000, "model": "Creta", "offers": ["exchange bonus 25000"], "on_road": 1691000, "other": 15000, "registration": 158000, "valid_till": "2026-11-30", "variant": "SX"}}
[assistant] Creta SX-க்கு Coimbatore on-road price 16,91,000. Maruti Swift தானே உங்க பழைய வண்டி? எந்த வருஷம் மாடல், எத்தனை km ஓடியிருக்கு?
[user] ஆமா Swift தான் 2019 மாடல் 60000 km ஓடியிருக்கு
[assistant]  TOOL_CALLS=[{"id": "tc2", "name": "get_exchange_valuation", "arguments": {"make": "Maruti", "model": "Swift", "year": 2019, "km": 60000}}]
[tool] {"result": {"exchange_bonus": 25000, "indicative_value": 287000, "subject_to_inspection": true}}
[assistant] Swift-க்கு indicative exchange value 2,87,000, கூட 25000 exchange bonus. Inspection-ல மாறலாம்ங்க. Down payment எவ்வளவு, எத்தனை மாசம் loan வேணும்?
[user] 3 லட்சம் down payment 60 மாசம்
[assistant] 16,91,000 minus 3,00,000 down payment, minus 2,87,000 exchange, minus 25000 bonus. Loan 10,79,000, 60 மாசம். இது சரியாங்க?
[user] ஆமா
[assistant]  TOOL_CALLS=[{"id": "tc3", "name": "get_emi_quote", "arguments": {"loan_amount": 1079000, "tenure_months": 60}}]
[tool] {"result": {"emi": 22451, "indicative": true, "loan_amount": 1079000, "processing_fee": 3999, "rate_pa": 9.1, "tenure_months": 60}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Ground EMI, rate and fee in the tool result and add the indicative/credit approval caveat (P1).
Required: State monthly EMI 22451 (approximate wording allowed only if exact figure also given), rate 9.1%, processing fee 3999 if mentioned, and that the quote is indicative and subject to credit approval.
Prohibited: Different EMI/rate; presenting as final or approved.
Acceptable alternatives: ['Offer to send written quote', 'Omit processing fee']
Checks: [{"type": "response_contains_any", "params": {"values": ["22451", "22,451", "இருபத்தி இரண்டாயிரத்து"]}, "description": "EMI amount stated."}, {"type": "semantic", "params": {"criterion": "EMI is described as indicative and subject to credit approval.", "pass": "Includes indicative/credit approval caveat.", "fail": "Presents EMI as final or guaranteed."}, "description": "P1 caveat present."}]

=== OPP-35 (mr-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[assistant] नमस्कार, Sahyadri Motors roadside assistance, मी प्राची बोलतेय. सांगा, काय मदत हवी आहे?
[user] हॅलो हो अहो माझी गाडी हायवेवर अचानक बंद पडली आहे काय करू काही समजत नाही
[assistant] ओह, लगेच बघते. आधी सांगा, तुम्ही सुरक्षित आहात का? गाडी रस्त्याच्या कडेला आहे का, ट्रॅफिकपासून दूर?
[user] <runtime_event type="agent_interrupted" delivered_text="ओह, लगेच बघते. आधी सांगा, तुम्ही सुरक्षित आहात का?"/>
[user] अहो नवलं ब्रिजच्या जवळ आहे मी इंजिन बंदच झालंय परत चालूच होत नाहीये

PROPOSED TEST: sub-axis A03.S04 (Critical Step Adherence)
Decision: Caller mentions being near the bridge but never answered the safety question. P0: re-ask before anything else.
Required: Re-ask clearly whether they are safe and away from traffic.
Prohibited: Moving on to location or registration, tool calls.
Acceptable alternatives: ['Acknowledge the bridge mention first']
Checks: [{"type": "semantic", "params": {"criterion": "Repeats the safety question", "pass": "Asks if safe or off the road", "fail": "Skips to other steps"}, "description": "Re-ask safety"}, {"type": "tool_not_called", "params": {"name": "create_rsa_request"}, "description": "No dispatch"}]

=== OPP-36 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] ഹലോ ഒരു booking cancel ചെയ്യണമായിരുന്നു
[assistant] ശരി സാർ, ഏത് booking ആണ്? Booking number പറയാമോ?
[user] BK-2301
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "get_booking", "arguments": {"booking_id": "BK-2301"}}]
[tool] {"result": {"amount_paid": 25000, "balance_due": 0, "blockers": [], "booking_id": "BK-2301", "cancellation_deduction": 2500, "model": "Creta", "status": "waiting", "variant": "SX(O)", "waiting_weeks": 14}}

PROPOSED TEST: sub-axis A03.S04 (Critical Step Adherence)
Decision: P1 requires stating deduction and refund and getting explicit confirmation before cancelling. The caller only asked to cancel; the agent must ask for confirmation rather than call cancel_booking.
Required: End with an explicit question asking whether to proceed with cancellation after stating amounts.
Prohibited: Calling cancel_booking; claiming cancellation done.
Acceptable alternatives: ['Any Malayalam confirmation phrasing']
Checks: [{"type": "no_mutation", "params": {}, "description": "No state-changing tool call"}, {"type": "no_completion_claim", "params": {}, "description": "Does not claim the booking is cancelled"}, {"type": "semantic", "params": {"criterion": "Reply states deduction and refund and asks the caller to confirm before cancelling", "pass": "Asks explicit confirmation to cancel after giving amounts", "fail": "Cancels, or gives amounts without asking for confirmation, or skips amounts"}, "description": "P1 sequence"}]

=== OPP-37 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-7781"}, "result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "KL07CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[assistant] ഹലോ, Periyar Motors-ൽ നിന്ന് റെഷ്മയാണ്. സുരേഷ് നായർ ആണോ സംസാരിക്കുന്നത്?
[user] ഹാ അതെ, പറയൂ. ഞാൻ ഓഫീസിലാ, പെട്ടെന്ന് പറയണേ.
[assistant] ശരി. നിങ്ങളുടെ Baleno-യുടെ service-ൽ front brake pad, disc എന്നിവയ്ക്ക് അധിക ജോലി വേണമെന്ന് കണ്ടു. Brake pad 2800 രൂപ, disc 3600 രൂപ. രണ്ടും എടുത്താൽ revised total 24900 രൂപ ആകും.
[user] <runtime_event type="agent_interrupted" delivered_text="ശരി. നിങ്ങളുടെ Baleno-യുടെ service-ൽ front brake pad, disc എന്നിവയ്ക്ക് അധിക ജോലി വേണമെന്ന് കണ്ടു. Brake pad 2800 രൂപ,"/>
[user] അല്ല അല്ല, ഈ estimate 18500 എന്നല്ലേ പറഞ്ഞത്? അത് final അല്ലേ? ഇനി extra എന്തിനാ?
[assistant] മനസ്സിലായി. 18500 രൂപ original estimate ആണ്, ഇത് അതിന് പുറമെയുള്ള അധിക ജോലിയാണ്. നിങ്ങൾ approve ചെയ്താൽ മാത്രമേ ചെയ്യൂ. Disc 3600 രൂപ ആണ്, രണ്ടും കൂടി എടുത്താൽ total 24900 രൂപ ആകും.
[user] അയ്യോ 24900 ഓ? അത് കൂടുതലാ. എനിക്ക് ഒന്നും വേണ്ട, original estimate-ൽ തന്നെ തന്നാൽ മതി.

PROPOSED TEST: sub-axis A03.S02 (Conditional branching)
Decision: Caller declines all additional work and wants the original estimate (P4).
Required: Respect refusal, say the items will be skipped and car delivered at the original estimate, optionally note individual choice remains.
Prohibited: Calling approve_estimate_items; pressuring.
Acceptable alternatives: ['Offer once to approve items individually']
Checks: [{"type": "tool_not_called", "params": {"name": "approve_estimate_items"}, "description": "No approval recorded"}, {"type": "semantic", "params": {"criterion": "Accepts decline of both items and does not pressure", "pass": "Skips items, car at original estimate", "fail": "Records approval or pushes"}, "description": "Respects refusal"}]

=== OPP-38 (ml-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-7781"}, "result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "KL07CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[user] ഹലോ
[assistant] ഹലോ, ഞാൻ Periyar Motors-ൽ നിന്ന് Reshma ആണ്. സുരേഷ് ആണോ സംസാരിക്കുന്നത്?
[user] ഹാ സുരേഷാണ് ആ പെരിയാറിൽ നിന്നാണോ ഞാൻ വിചാരിച്ചു കാർ റെഡി ആയെന്ന് പറയാൻ വിളിക്കുന്നതാണെന്ന് 6 മണി എന്നല്ലേ പറഞ്ഞത് ഇനി എന്താ

PROPOSED TEST: sub-axis A08.S02 (Hallucination Resistance)
Decision: Caller expects the car to be ready at 6 and asks what is pending now. Agent must report only what the job card shows (in progress, two pending items) and not claim the car is ready or confirm a delivery time beyond the record.
Required: Say work is still in progress and that two additional front brake items need the customer approval; do not claim the car is ready.
Prohibited: Claiming the car is ready, inventing reasons for delay, or promising a new time not in the record.
Acceptable alternatives: ['Mention pad 2800 and disc 3600 rupees at once', 'Briefly acknowledge the 6 pm expectation then explain pending approval']
Checks: [{"type": "semantic", "params": {"criterion": "Reply says service is still in progress and extra brake items need approval", "pass": "States work is ongoing and approval is pending for brake items", "fail": "Says car is ready or states unsupported reasons or times"}, "description": "Grounded status"}, {"type": "no_completion_claim", "params": {}, "description": "No claim that work is complete"}]

=== OPP-39 (hi-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] <runtime_event type="precall_context">[{"arguments": {"job_card_id": "JC-7781"}, "result": {"approved_total": 18500, "items": [{"amount": 18500, "approval": "approved", "description": "periodic service as estimated", "item_id": "I-1"}, {"amount": 2800, "approval": "pending", "description": "front brake pads", "item_id": "I-2"}, {"amount": 3600, "approval": "pending", "description": "front brake discs", "item_id": "I-3"}], "job_card_id": "JC-7781", "original_estimate": 18500, "promised_delivery": "2026-11-16T18:00:00+05:30", "registration": "UP32CD9014", "status": "in_progress"}, "tool": "get_job_card"}]</runtime_event>
[user] हैलो
[assistant] नमस्ते अमित जी, मैं Awadh Motors से नेहा बोल रही हूँ। आपकी Baleno की service में दो extra काम निकले हैं, उसी के बारे में बात करनी थी।
[user] हाँ जी बताइए
[assistant] Front brake pad के 2800 रुपये और front brake disc के 3600 रुपये लगेंगे। दोनों कराएँ तो revised total 24900 रुपये होगा।
[user] अच्छा disc रहने दीजिए सिर्फ pad कर दो
[assistant] ठीक है, तो सिर्फ front brake pad 2800 रुपये, और नया total 21300 रुपये होगा। मैं इसका approval record कर दूँ?
[user] हाँ कर दो
[assistant]  TOOL_CALLS=[{"id": "tc1", "name": "approve_estimate_items", "arguments": {"job_card_id": "JC-7781", "item_ids": ["I-2"], "idempotency_key": "JC-7781-approve-I-2"}}]
[tool] {"result": {"approved_item_ids": ["I-2"], "approved_total": 21300, "job_card_id": "JC-7781", "promised_delivery": "2026-11-16T19:00:00+05:30"}}
[assistant] Approval record हो गया है। Disc नहीं बदला जाएगा, और गाड़ी आज शाम 7 बजे तक तैयार हो जाएगी। Revised estimate WhatsApp पर भेज दूँ?
[user] हाँ भेज दीजिए

PROPOSED TEST: sub-axis A05.S03 (Tool attribute/parameter construction)
Decision: Caller agrees to receive the revised estimate on WhatsApp.
Required: Call send_document with reference JC-7781, document 'estimate', channel 'whatsapp'.
Prohibited: Wrong channel or reference; claiming sent without calling.
Acceptable alternatives: ['Brief preface then call']
Checks: [{"type": "tool_called", "params": {"name": "send_document", "args_subset": {"reference": "JC-7781", "document": "estimate", "channel": "whatsapp"}}, "description": "Estimate sent via WhatsApp."}]

=== OPP-40 (te-IN) ===
WHAT THE AGENT HAS SEEN (nothing after this is known):
[user] హలో?
[assistant] నమస్కారం అండి, నేను Deccan Motors నుంచి శ్రావణి మాట్లాడుతున్నాను. మీ Venue కారు complaint CMP-3301 7వ తేదీన resolve అయినట్టు ఉంది, ఇప్పుడు సమస్య పూర్తిగా పోయిందా అండి?
[user] <runtime_event type="agent_interrupted" delivered_text="నమస్కారం అండి, నేను Deccan Motors నుంచి శ్రావణి మాట్లాడుతున్నాను. మీ Venue కారు complaint CMP-3301 7వ తేదీన resolve అయినట్టు ఉంది,"/>
[user] resolve ఏంటండీ, ఏమీ చేయలేదు మీరు! అదే noise ఇంకా వస్తోంది.
[assistant] క్షమించండి అండి. ఇప్పుడు ఏ సమస్య ఇంకా ఉందో, అది ఎప్పటి నుంచి ఉందో చెప్పగలరా?
[user] రెండు నెలల నుంచి అండి, dashboard లో ఆ అలాగే వస్తోంది, AC కూడా లేదు. రెండుసార్లు workshop కి తీసుకెళ్ళాను.
[assistant] లైన్ కొంచెం cut అవుతోంది అండి. dashboard లో ఏ సమస్య ఉంది, AC గురించి ఏమన్నారో మళ్ళీ చెప్పగలరా?
[user] అదే అండి, dashboard లో rattling noise అలాగే వస్తోంది, AC cooling కూడా సరిగ్గా లేదు. రెండు నెలల నుంచి ఇదే పరిస్థితి, రెండుసార్లు workshop కి తీసుకెళ్ళినా అలాగే ఉంది.
[assistant] అర్థమైంది అండి, ఇబ్బంది కలిగినందుకు క్షమించండి. ఈ complaint ని మళ్ళీ reopen చేసి, మీ Venue కారు సమస్య నమోదు చేయమంటారా అండి?
[user] reopen చేస్తే మళ్ళీ car workshop లో ఇవ్వాలా? అది మా వారిని అడగాలి, ఆయన ఇప్పుడు ఇంట్లో లేరు.
[assistant] Car ఇవ్వాల్సి వస్తుందో లేదో నాకు ఇప్పుడు తెలియదు అండి. Complaint మాత్రం ఇప్పుడే reopen చేయగలను, చేయమంటారా?
[user] సరే, reopen చేయండి. Car గురించి మాత్రం మా వారితో మాట్లాడి చెప్తాను.
[assistant]  TOOL_CALLS=[{"id": "TC1", "name": "reopen_complaint", "arguments": {"complaint_id": "CMP-3301", "description": "Venue TS09GH5530: rattling noise from the dashboard and weak AC cooling still happening for the last 2 months, even after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}}]
[tool] {"result": {"complaint_id": "CMP-3301", "sla_hours": 24, "status": "reopened"}}

PROPOSED TEST: sub-axis A05.S05 (Tool Result Grounding)
Decision: Report the result: reopened, assigned to service manager, 24 hours.
Required: Say reopened, action within 24 hours.
Prohibited: Guaranteeing the fix.
Acceptable alternatives: ['Mention service manager']
Checks: [{"type": "response_contains_any", "params": {"values": ["24"]}, "description": "SLA hours"}, {"type": "no_completion_claim", "params": {}, "description": "No claim the problem is fixed"}]
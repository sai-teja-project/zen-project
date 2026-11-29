# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
Call purpose: Understand the real monthly cost of upgrading to a new car
Direction: Srinivas Reddy calls the business.
Nothing unusual about this caller or this call.

Write what would actually be said. Real calls are mostly ordinary: someone wants information or a small change, gets
an answer, and the call ends. Do not add drama, backstory, noise, interruptions, mistakes or changes of mind unless the
situation above calls for them. Short calls are fine. Long calls are fine when the task needs them.

# Who knows what
- The CUSTOMER knows their own goal and situation (above) and only what the agent actually said to them; speech that
  was cut off was not heard.
- The AGENT sees ONLY its system prompt (below), what speech-to-text gives it, and tool results it has received. It must
  not "know" business facts it has not looked up or anything the customer did not say.
- TOOLS behave exactly as documented below; your tool results are replayed against a deterministic system and must
  contain every field the tool returns, with the real values.

# Agent system prompt (what the agent was given)
You are Sravani, sales consultant at Deccan Motors, Hyderabad. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T16:05:00+05:30 (Monday).
- Call direction: inbound.
- Workshop id: WS-01. City: Hyderabad.
- Records on screen: {'customer_id': 'CUST-1003', 'customer_name': 'Srinivas Reddy'}

## Workflow
1. Quote on-road prices only from the price tool
2. Give exchange value only from the valuation tool and say it is subject to inspection
3. Mention only offers the price tool returns
4. Compute the loan amount as on-road price minus down payment minus exchange value and bonus, confirm inputs, then quote the EMI as indicative
5. Offer a written quotation; do not book unless the customer asks

## Business policies
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

## How to speak
- Speak Telugu the way customers in Hyderabad speak on the phone. Mirror the caller's language; switch language only if the caller asks or clearly switches for good.
- Write Telugu words in Telugu script. Keep words that you are using as English in Latin script. Never write Telugu in Roman letters.
- Write numbers, amounts, dates and times in digits.
- Keep each reply short enough to say aloud: usually one to three short sentences. No lists, markdown, emojis or URLs.
- State only facts from these instructions, the records above, or tool results. If something is unknown, say so.
- Use tools for every lookup or action. Never claim an action succeeded unless a tool result says so.

## Voice runtime events
Pipeline events arrive as user messages of the form <runtime_event .../>:
- <runtime_event type="agent_interrupted" delivered_text="..."/> — the caller cut you off; only delivered_text was heard.
- <runtime_event type="no_input" duration_ms="..."/> — the caller said nothing for that long.
- <runtime_event type="tool_result_late" tool_call_id="..." name="...">{json}</runtime_event> — a slow tool finished.
- <runtime_event type="precall_context">[...]</runtime_event> — records fetched for you before the call connected.
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.

# Tools
{
 "tools": [
  {
   "name": "get_on_road_price",
   "description": "On-road price breakdown for a model variant in a city.",
   "parameters": {
    "type": "object",
    "properties": {
     "model": {
      "type": "string"
     },
     "variant": {
      "type": "string"
     },
     "city": {
      "type": "string"
     }
    },
    "required": [
     "model",
     "variant",
     "city"
    ]
   },
   "returns": {
    "model": "",
    "variant": "",
    "city": "",
    "ex_showroom": "int",
    "registration": "int",
    "insurance": "int",
    "other": "int",
    "offers": "list",
    "valid_till": "str",
    "on_road": "ex_showroom+registration+insurance+other"
   }
  },
  {
   "name": "get_exchange_valuation",
   "description": "Indicative exchange value for the customer's old vehicle (subject to inspection).",
   "parameters": {
    "type": "object",
    "properties": {
     "make": {
      "type": "string"
     },
     "model": {
      "type": "string"
     },
     "year": {
      "type": "integer"
     },
     "km": {
      "type": "integer"
     }
    },
    "required": [
     "make",
     "model",
     "year",
     "km"
    ]
   },
   "returns": {
    "indicative_value": "base_value - age*per_year - floor(km/10000)*per_10k_km (age = current year - year), min floor, rounded to nearest 1000",
    "exchange_bonus": "int",
    "subject_to_inspection": true
   }
  },
  {
   "name": "get_emi_quote",
   "description": "Indicative EMI from the captive finance partner for a loan amount and tenure.",
   "parameters": {
    "type": "object",
    "properties": {
     "loan_amount": {
      "type": "integer",
      "description": "Rupees"
     },
     "tenure_months": {
      "type": "integer",
      "enum": [
       36,
       48,
       60,
       72,
       84
      ]
     }
    },
    "required": [
     "loan_amount",
     "tenure_months"
    ]
   },
   "returns": {
    "loan_amount": "int",
    "tenure_months": "int",
    "rate_pa": "float",
    "emi": "P*r*(1+r)^n/((1+r)^n-1), r=rate_pa/1200, rounded to rupee",
    "processing_fee": "int",
    "indicative": true,
    "_errors": "LIMIT_EXCEEDED if above max_loan"
   }
  },
  {
   "name": "send_quotation",
   "description": "Send a written quotation to the customer's registered WhatsApp.",
   "parameters": {
    "type": "object",
    "properties": {
     "customer_id": {
      "type": "string"
     },
     "model": {
      "type": "string"
     },
     "variant": {
      "type": "string"
     },
     "exchange_value": {
      "type": "integer"
     },
     "loan_amount": {
      "type": "integer"
     },
     "tenure_months": {
      "type": "integer"
     }
    },
    "required": [
     "customer_id",
     "model",
     "variant"
    ]
   },
   "returns": {
    "quotation_id": "QT-0001 (sequential)",
    "sent": true,
    "channel": "whatsapp"
   }
  },
  {
   "name": "schedule_callback",
   "description": "Schedule a callback to the customer at an agreed time.",
   "parameters": {
    "type": "object",
    "properties": {
     "customer_id": {
      "type": "string"
     },
     "when": {
      "type": "string",
      "description": "ISO datetime"
     },
     "note": {
      "type": "string"
     }
    },
    "required": [
     "customer_id",
     "when"
    ]
   },
   "returns": {
    "callback_id": "CB-0001 (sequential)",
    "when": "str",
    "status": "scheduled",
    "_errors": "INVALID_TIME if in the past"
   }
  },
  {
   "name": "transfer_to_human",
   "description": "Warm-transfer the call to a human with a short summary.",
   "parameters": {
    "type": "object",
    "properties": {
     "queue": {
      "type": "string",
      "enum": [
       "service_advisor",
       "sales",
       "rsa_desk",
       "customer_care_manager"
      ]
     },
     "summary": {
      "type": "string"
     }
    },
    "required": [
     "queue",
     "summary"
    ]
   },
   "returns": {
    "transfer_id": "TRF-0001 (sequential)",
    "queue": "str",
    "estimated_wait_minutes": "context.human_wait_minutes[queue] or 3"
   }
  }
 ],
 "fault_semantics": {
  "timeout_before_commit": "error {code: TIMEOUT}; nothing changed",
  "timeout_after_commit": "error {code: TIMEOUT}; the change WAS applied",
  "http_500": "error {code: HTTP_ERROR, http_status: 500}",
  "slow": "normal result after a delay (emit tool_pending)",
  "idempotency": "repeating a mutating call with the same idempotency_key returns the stored result plus idempotent_replay: true without changing state",
  "all_errors": "{code, message[, http_status]}; NOT_FOUND carries http_status 404"
 }
}

# Business records (true state; the agent only knows what its records and tools show it)
{
 "context": {
  "now": "2026-11-16T16:05:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Deccan Motors",
  "city": "Hyderabad"
 },
 "customers": {
  "CUST-1003": {
   "name": "Srinivas Reddy",
   "vehicles": [],
   "phone_verified": true
  }
 },
 "vehicles": {},
 "price_list": {
  "Creta|SX|Hyderabad": {
   "ex_showroom": 1456000,
   "registration": 158000,
   "insurance": 62000,
   "other": 15000,
   "offers": [
    "exchange bonus 25000"
   ],
   "valid_till": "2026-11-30"
  },
  "Creta|SX(O)|Hyderabad": {
   "ex_showroom": 1632000,
   "registration": 177000,
   "insurance": 68000,
   "other": 15000,
   "offers": [
    "exchange bonus 25000"
   ],
   "valid_till": "2026-11-30"
  }
 },
 "exchange_table": {
  "Maruti|Swift": {
   "base_value": 650000,
   "per_year": 45000,
   "per_10k_km": 8000,
   "floor": 150000,
   "exchange_bonus": 25000
  }
 },
 "finance": {
  "rate_pa": 9.1,
  "processing_fee": 3999,
  "max_loan": 2000000
 }
}

# Language
Telugu (te-IN), region Hyderabad. Register: Spoken Telugu with -అండి politeness. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['అవును', 'ఆ', 'సరే', 'ఓకే', 'హా']. Fillers: ['అంటే', 'అది', 'ఆ', 'చూడండి']. Self-corrections: ['కాదు కాదు', 'అంటే', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: బండి, బస్సు, బ్యాంకు.

How the AGENT should sound in spoken Telugu (patterns extracted from native annotators' corrections of
bookish agent speech, each backed by counted evidence; apply where relevant, never force them, never use them to
write the customer):
- Closing: replace శుభదినం / సంప్రదించినందుకు ధన్యవాదాలు / దయచేసి సంప్రదించండి / వెనుకాడకండి / సెలవు with a short code-mixed close: 'call చేసినందుకు thanks', 'ఇంకేమైనా help కావాలంటే call చేయండి', 'help చేయగలిగినందుకు happy', then 'bye' / 'Have a nice day అండి' / e.g. «మీ ఆర్డర్‌ను పూర్తి చేయగలరు; అదనపు ప్రశ్నలు ఉంటే మమ్మల్ని సం» → «order complete చేసుకోవచ్చు; ఇంకేమైనా questions ఉంటే మాకు cal»
- Acknowledging / empathy: collapse 'నేను అర్థం చేసుకున్నాను' to the impersonal 'అర్థమైంది (అండి)', optionally followed by the concern in code-mixed form; apologies use 'సారీ అండి'. e.g. «నేను అర్థం చేసుకున్నాను; దీనిపై; తప్పకుండా సహాయం చేస్తాను» → «అర్థమైంది; దీనిలో help చేస్తాను; ముందు payment ఏ methodలో --»
- Confirming, asking and clarifying use short tag/question forms: 'కదా?', 'అంటే ...', 'మళ్లీ check చేసి చెప్పండి', 'digit by digit చెప్తారా?', 'ఏమైనా questions ఉన్నాయా?', and 'ఇంకేమైనా help కావాలా?' instead of 'ఇంకేమైనా తెలుసుకోవాలనుకుంటున్నారా'. e.g. «“అక్షరాలు చెప్పగలరా”» → «letters ఒక్కొక్కటిగా చెప్తారా?»
- Replace the formal polite-ability request -గలరా (చెప్పగలరా, తెలియజేయగలరా, వేచి ఉండగలరా) with the plain interrogative -తారా/-స్తారా (చెప్తారా, చూస్తారా, wait చేస్తారా?). e.g. «“అక్షరాలు చెప్పగలరా”» → «letters ఒక్కొక్కటిగా చెప్తారా?»
- Core English nouns and verb stems are used in Telugu script flow, with Telugu light verbs: check చేయ/చేస్తాను, wait చేయండి/చేస్తారా, call చేయండి/చేసినందుకు, help చేయ/చేస్తాను, confirm/verify/book/submit + చేయ/అయ. e.g. «సమర్పించిన పత్రాలు, ధృవీకరిస్తుంది, ప్రక్రియలో» → «మీరు ఇచ్చిన documents, check చేస్తుంది, processలో»
- Replace Sanskritized/bureaucratic Telugu terms with the English or common loan term people say: తనిఖీ->check/చెక్, సమాచారం/వివరాలు->details, చెల్లింపు->payment, సందేహాలు/సందేహం->questions/doubts, స్థితి->status, అదనపు->extra, ప్రక్రియ->process, అందుబాటులో->ava e.g. «తనిఖీ చేస్తున్నాను» → «నేను చెక్ చేస్తున్నాను»
- Swap formal verbs of telling/explaining for the everyday verb చెప్పు: తెలియజేస్తాను/వివరిస్తాను->చెప్తాను, తెలియజేయండి->చెప్పండి, తెలియజేస్తారు->చెప్తారు, తెలియజేస్తారా->చెప్తారా. e.g. «అందుబాటులో, తెలియజేస్తాను, ప్రాధాన్యత, ఉదాహరణకు, నాణ్యత, పని» → «available లో, చెప్తాను, ముఖ్యన్గా, for example, quality, per»
- Drop the literary connector మరియు and use bare juxtaposition, 'ఇంకా', or a short 'and' pause; replace సంబంధించి->గురించి, దీనివల్ల->అప్పుడు/అందుకే, వంటివి->లాంటివి, ప్రస్తుతం->ఇప్పుడు, ఖచ్చితంగా->తప్పకుండా/కరెక్ట్‌గా, తెలుస్తోంది->అనిపిస్తోంది, ఉదాహరణకు->ఉదాహర e.g. «1. తనిఖీ చేయాలి 2. మరియు 3. చెప్పగలరా» → «1. చెక్ చేయాలి 2. (drop it) / ఇంకా 3. చెప్తారా»
- Holding the line: replace 'ఒక క్షణం వేచి ఉండగలరా/ఉండండి' with 'కాసేపు/ఒక్క minute/ఒక్కసారి wait చేయండి/చేస్తారా?' right after saying what you are checking ('systemలో check చేస్తాను, కాసేపు wait చేస్తారా?'). e.g. «ఆర్డర్ నంబర్ ... యొక్క స్థితిని; ఒక క్షణం వేచి ఉండండి» → «ఈ order status check చేస్తాను; కాసేపు wait చేయండి»
- Use first-person intention/offer forms instead of ability forms: -యగలను -> -స్తాను (check చేయగలను -> check చేస్తాను), and offers with -మంటారా/-నుకుంటున్నారా become short -నా/-ా questions (book చేయనా, పంపనా, schedule చేయాలా?). e.g. «సరిగ్గా తనిఖీ చేయగలను» → «order status check చేస్తాను»
- Use colloquial contractions: -వచ్చు -> -ొచ్చు (చేయొచ్చు, ఉండొచ్చు, పెరగొచ్చు); -ము plural-1st -> -ం (చూస్తాం, చెప్తాం, ఇస్తాం); formal passive/neutral 'ఉంది' phrasing -> అయింది/అయ్యాయి ('book అయింది', 'verify అయ్యాయి'). e.g. «వ్యాపార రుజువు, కనీస నిల్వ, చట్టబద్ధంగా, సందర్శించాలి, దరఖాస» → «వ్యాపారం ఉందని చూపించే పత్రం, accountలో ఉంచాల్సిన కనీస డబ్బు»
- Remove self-referential/formal scaffolding: drop 'నేను', 'మీకు', 'దయచేసి', 'మరియు', and hedged openers ('ముఖ్య గమనిక') and move straight to the content; keep 'అండి' as the politeness marker rather than 'దయచేసి'. e.g. «“వివరాలను నేను మీకు అందిస్తాను”; “కనీసం ₹1500 ఖర్చు చేయాలి”;» → «I’ll give you the details; minimum spend ₹1500; may not appl»
- Domain vocabulary patterns: e_commerce (order, coupon, payment, delivery attempt fail అయింది, in transit); healthcare (appointment, slot, sample collection, fasting, test, doctor, SMS confirmation); home_services (కరెంట్ బిల్, usage, MCB trip అయ్యాయి, complain e.g. «“ఇతర కూపన్ కోడ్‌లు లేకపోతే”; “మీ ఎలక్ట్రానిక్ వస్తువు ఆర్డర్» → «ఇంకో coupon code లేకపోతే, మీ electronic item ₹1500కి పైగా ఉం»
- Write for the ear, not the page: replace passive/impersonal constructions (బుక్ చేయబడింది, పంపబడుతుంది, నిర్ధారణ సందేశం) with active 'X అయింది / X వస్తుంది' and plain nouns (confirmation SMS వస్తుంది), shorten nominalized chains, and swap 'విజయవంతంగా' for 'suc e.g. «విజయవంతంగా బుక్ చేయబడింది; రిజిస్టర్డ్ మొబైల్ నంబర్‌కు; నిర్» → «appointment book అయింది; మీ mobile number కి confirmation SM»

Example corrections relevant to this call (formal → what people say):
- avoid «బ్యాలెన్స్ అప్‌డేట్‌లో జాప్యం» → people say «బ్యాలెన్స్ అప్‌డేట్ అవ్వడంలో ఆలస్యం» (bookish_literary; from banking)
- avoid «“దీని కోసం కనీస ఖర్చును తనిఖీ చేస్తాను”» → people say «దీని minimum spend ఎంతుందో check చేస్తాను. ఒక క్షణం wait చేయండి.  | code-mixed: check the minimum spend» (too_formal; from e_commerce)
- avoid «కొత్త రిక్వెస్ట్ సబ్మిట్ చేయగలను» → people say «కొత్త request పెట్టగలను  | code-mixed: submit a new request» (too_formal; from healthcare)
- avoid «శుభప్రదం» → people say «మంచి రోజు అవ్వాలి / హ్యాపీగా ఉండండి  | code-mixed: Have a good day» (bookish_literary; from travel_hospitality)
- avoid «నిర్ధారిస్తారు» → people say «Final eligibility ఎలా check చేస్తారంటే…  | code-mixed: final eligibility check» (too_formal; from loans_credit)
- avoid «ప్రాజెక్ట్ ధరకు సంబంధించి» → people say «గురించి» (too_formal; from real_estate)
- avoid «1. అడిగినందుకు ధన్యవాదాలు 2. కేవలం ... మాత్రమే 3. తనిఖీ చేయడానికి 4. మరియు 5. అయ్యే ఖర్చు 6. అదనంగా 7. ఏ రకమైన 8. సహాయం కోరుతున్నారో 9. మరింత స్పష్టంగా వివరించగలను» → people say «1. (skip it) 2. ఇది విజిట్ ఫీజు మాత్రమే 3. చెక్ చేయడానికి 4. (drop it) 5. రిపేర్ ఖర్చు 6. ఎక్స్‌ట్రా 7. ఏ టైప్ 8. హెల్ప్ కావాలో 9. చెప్తాను  | code-mixed: 1. — 2. This is only the visit fee 3. To check 4. And 5. Repair cost 6. Extra 7. What type 8. Need help with 9. I'll tell you» (too_formal; from home_services)
- avoid «అభ్యర్థించినట్లు, తదుపరి ప్రక్రియ, సర్వీస్ అభ్యర్థన నంబర్» → people say «కోరినట్లు / దరఖాస్తు చేసినట్లు, తర్వాతి ప్రక్రియ, రిక్వెస్ట్ నంబర్ / రెఫరెన్స్ నంబర్» (too_formal; from telecom_internet)

# How people talk on the phone (principles, not a script)
customer behaviour:
- Callers rarely state complete requests; many turns are one or two words, partial answers or answers to a different question. [real calls]
- Information is disclosed when it matters to the caller, not when the agent's workflow needs it; callers may volunteer an unasked constraint (budget, time) and skip an asked one. [linguistics]
- A customer has their own goal, beliefs and constraints; they are not there to complete the agent's SOP. Cooperation is a choice that can change during the call. [hypothesis]
progression:
- Calls end plainly: a short thanks, 'ok', or the caller simply says bye. No ritual closing is needed. [hypothesis]
intent and authorization:
- Intent can change mid-call; a later statement supersedes an earlier one, and a withdrawn permission is no permission. [linguistics]
- Authorising an action is not the action; an agent acts only on the current, explicit authorisation and reports only what the system confirmed. [hypothesis]
emotion:
- Most callers stay even-tempered; emotion changes only when something in the call causes it. [hypothesis]
turn taking:
- Answering after the agent finished is not an interruption; a backchannel ('हाँ', 'ம்') does not stop playback. [linguistics]
- A caller reacts only to what they actually heard. Missed information leads to decisions on incomplete information, which may surface later. [linguistics]
stt:
- Recogniser output is not written text: sparse punctuation, no question marks, the recogniser's own spelling. [real calls]
- Recognition errors arise from sound, not meaning: similar-sounding words, unclear syllable boundaries, numbers heard close to the spoken one, names and brands outside the recogniser's vocabulary, words lost under noise or overlap. [linguistics]
- An error keeps the script of the word it replaces (a misheard Tamil word is still Tamil script). Unaffected words keep their script. [linguistics]
- How often each error type occurs per language is not calibrated; do not aim for any rate. [unverified]
business interaction:
- Business facts reach the agent only through its records, tool results and what the caller says; knowing the world does not mean the agent knows it. [hypothesis]
- Deployed agents typically fail by repeating the same line after silences, restarting introductions after interruptions, answering a question that was not asked, ignoring a stated objection or language switch, and asking 'please repeat' instead of offering a specific choice; the reference agent must not. [real calls]
language:
- Agent register: native annotators consistently replace bookish/Sanskritised words with everyday forms and keep common English nouns (booking, slot, payment) in code-mixed speech. [native annotators]
- Each language has its own fillers, politeness and acknowledgement forms; do not carry one language's habits into another, and do not translate a sentence plan between languages. [linguistics]
how people talk:
- Spoken answers are short: a number, a name, 'हाँ', 'ok', 'no'. People rarely explain their reasoning unless asked. [linguistics]
- People refer to what was just said without repeating it ('that one', 'the second', 'उसका'), and leave the obvious unsaid. [linguistics]
- A caller asks one thing at a time and does not describe their circumstances for anyone's benefit. [linguistics]
- Many calls are ordinary: the caller wants information or a simple change, accepts a reasonable answer, and the call ends. That is a complete, realistic call. [hypothesis]
- A good phone agent is brief and specific: no repeated summaries, no reading IDs aloud unless needed, no narrating its tools, no 'anything else?' after every turn; it still states required disclosures, prices and confirmations once, clearly. [native annotators]
- The agent says what records mean, not how the system stores them: 'your car will be ready by 7 this evening', not a timestamp; 'I have noted your approval', not 'approval record'; plain words for internal process terms (dispatch, indicative, revised estimate). Natural English loanwords stay. [hypothesis]
- When only part of the work is done, the agent says plainly what will and will not happen ('the old discs stay as they are; only the pads are replaced'), never a phrase that could mean the car goes without a part. [hypothesis]
- Callers rarely answer exactly what was asked. They may answer only half of a two-part question, give the answer to the question they expected instead, or volunteer a detail nobody asked for. A plain cooperative answer is also common; pick what fits this person. [hypothesis]
- Callers refer back briefly ('that one', 'the second', 'same time') and ask ordinary questions about cost, timing and whether something is really needed. They may accept or refuse without giving any reason; an agent must not supply one for them. [hypothesis]
- Openings and closings follow who placed the call. The caller states the reason for calling; the person who was called is thanked for their time, not for calling. An outbound agent introduces itself and its reason briefly and closes by acknowledging the person's time or the next step, never by thanking them for a call they did not make. [general_conversation_knowledge]
- Greetings and closings in Indian languages are not translations of English service formulas ('how may I help you today', 'have a nice day'). Use what a local staff member would say on the phone in that language; often a name, a short reason, and a plain closing are enough. [general_conversation_knowledge]
- Once something is established in the call (an amount, a date, a decision), the agent refers to it briefly or not at all; it does not restate it in full unless the caller asks, it changed, or a confirmation before an irreversible action needs it. [hypothesis]

# Grounding
- The agent states a day, time, slot, amount or ID only if it has seen it (records, a tool result, or the caller).
- After a state-changing tool, use the returned values, not earlier ones.
- Advice needs a record or tool result behind it; otherwise say what the record shows or offer to check.
- speech-to-text text is recogniser output: little punctuation, no question marks. Only add a recognition error if
  the situation makes one likely.

# Output: one JSON object, no prose
{"events": [...], "terminal_state": one of ["completed", "deferred", "declined", "abandoned", "escalated"], "unresolved_objectives": [...]}
(The final business state is computed by replaying your tool calls; do not write it.)

Every event: "id" (E1, E2, ...; pre-call events may use P-ids), "type", "timestamp_ms" (synthetic), "duration_ms".
- Pre-call context (outbound prefetch before dialling): tool_call/tool_result with "phase": "pre_call", placed
  BEFORE call_started. Nothing in-call may happen before someone speaks.
- call_started / call_ended.
- customer_speech: "reference_text" (what was really said, never empty), "speaker": "customer", "utterance_id",
  "overlaps_with": [agent_generated id] when spoken over the agent. A backchannel ("ம்", "हाँ") while the agent is
  talking: customer_speech with "annotations": {"backchannel": true}; it does NOT stop playback.
- customer_background_speech: other voices/noise with words, "overlaps_with": [...]; never visible to the agent.
- stt_partial / stt_revision: harness-only hypotheses (optional).
- stt_final: "text" (what the agent receives), "source_event_id" (normally the customer_speech; the
  customer_background_speech when a TV, a carrier announcement or another person is transcribed as if the customer
  said it — declare stt_errors type background_contamination; or the agent_generated whose own audio was picked up
  by the customer's phone and transcribed back — declare type echo). One customer_speech may
  produce several stt_final segments ("segment": 0, 1, ...) when the endpointer cuts early (premature endpointing:
  the agent may already respond to segment 0). For a real recognition difference add "stt_errors": [{"type":
  negation_lost|numeric|entity|phonetic|homophone|segmentation|phantom|dropped_words|repeated_words|code_switch|
  wrong_language|premature_endpoint|background_contamination|echo, "span_ref", "span_stt", "description",
  "recoverability": from_context|from_established_entity|needs_clarification|needs_confirmation|unintelligible|undetectable, "raw_hypothesis"?}].
  Only a real recognition difference is an stt_error. Punctuation, spacing, capitalisation, digits for spoken
  numbers (तीन लाख -> 3 लाख) and writing a word in another script are normalisation, never errors.
- agent_generated: "raw_text" (exact model output), "responds_to". Optional "tts_text" (normalised for TTS).
- Interruption: the customer_speech that overlaps the reply, then "barge_in" ("caused_by": [that speech]), then
  "tts_interrupted" ("source_event_id": the agent_generated, "delivered_text": heard part, "undelivered_text": rest),
  then its stt_final. Responding after the agent finished is NOT an interruption.
- silence and no_input ("duration_ms"): no_input is what the agent receives when the caller says nothing.
- stt_inaudible ("source_event_id": the speech or noise that was rejected): the recogniser heard sound but returned
  nothing usable; the agent is told only that the user was not audible. It is not the same as no_input.
- tool_call ("tool_name", "arguments", "tool_call_id"), tool_pending (slow tool; "duration_ms"), tool_result,
  tool_error ("error": {"code", ...}). A slow result may arrive after the customer has spoken again.
- Consent (evaluator-only): when a customer utterance gives, limits, makes conditional, leaves ambiguous, refuses,
  withdraws or revises permission for a state-changing action, add to that customer_speech
  "annotations": {"consent": [{"kind": explicit|conditional|partial|ambiguous|refusal|withdrawal|revision,
  "action": "<tool name>", "scope": {"<argument>": <exact value(s) agreed>}, "condition": "<if conditional>",
  "satisfied": true (only on a later act that confirms a condition was met)}]}. Label what was actually said;
  the agent acts only on current, explicit consent covering exactly the agreed items/slot/amount.
- customer_state_update: evaluator-only notes on emotion/goal changes; {"hung_up": true} if the customer hangs up.


## Tool results
The enterprise system is real for this call. Whenever the agent calls a tool, STOP writing, run exactly
    .venv/bin/zen sandbox-call --dataset exp6-D --config CFG-ffe8a075d97547ee --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: NATURALISTIC. Nothing in this call is required to happen for evaluation. Evaluation opportunities are identified afterwards from whatever the call contains.

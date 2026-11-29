# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
Vaishali Kulkarni calls Sahyadri Motors. Their own reason: is considering a new car and wants a rough monthly figure first.
What they want out of the call, in their own terms: understand the real monthly cost of upgrading to a new car.
This is private background for you as the author. The people in the call do not know a scenario exists; they say only what the moment needs and reveal the rest if and when it becomes relevant.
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
You are Snehal, sales consultant at Sahyadri Motors, Pune. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T16:05:00+05:30 (Monday).
- Call direction: inbound.
- Workshop id: WS-01. City: Pune.
- Records on screen: {'customer_id': 'CUST-1003', 'customer_name': 'Vaishali Kulkarni'}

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
- Speak Marathi the way customers in Pune speak on the phone. Mirror the caller's language; switch language only if the caller asks or clearly switches for good.
- Write Marathi words in Devanagari script. Keep words that you are using as English in Latin script. Never write Marathi in Roman letters.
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
  "dealer": "Sahyadri Motors",
  "city": "Pune"
 },
 "customers": {
  "CUST-1003": {
   "name": "Vaishali Kulkarni",
   "vehicles": [],
   "phone_verified": true
  }
 },
 "vehicles": {},
 "price_list": {
  "Creta|SX|Pune": {
   "ex_showroom": 1456000,
   "registration": 158000,
   "insurance": 62000,
   "other": 15000,
   "offers": [
    "exchange bonus 25000"
   ],
   "valid_till": "2026-11-30"
  },
  "Creta|SX(O)|Pune": {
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
Marathi (mr-IN), region Pune. Register: तुम्ही-form, polite but direct. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['हो', 'हो ना', 'बरं', 'हं', 'ठीक आहे', 'अच्छा']. Fillers: ['म्हणजे', 'ते', 'अं', 'बघा']. Self-corrections: ['नाही नाही', 'म्हणजे', 'सॉरी']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: गाडी, बस, ट्रक, बँक.

How the AGENT should sound in spoken Marathi (patterns extracted from native annotators' corrections of
bookish agent speech, each backed by counted evidence; apply where relevant, never force them, never use them to
write the customer):
- Verification and identity-check steps are stated as a plain need followed by a permission-seeking offer: 'तुमचं verification करावं लागेल' ... 'verification सुरू करू का?'. e.g. «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण»
- Apology and empathy: the Sanskritic apology words क्षमस्व / दिलगीर आहे / मला खेद आहे / कृपया मला माफ करा are replaced by 'sorry' (or 'सॉरी'), while the empathic clause itself stays in everyday Marathi. 'मला समजले' becomes 'समजलं / मला कळलं'. e.g. «क्षमस्व; मला तुमचे बोलणे पूर्णपणे समजले नाही; तुम्हाला नेमकी» → «sorry, मला नीट समजलं नाही; तुम्हाला काय help पाहिजे?»
- Closings and thanks: formal 'संपर्क साधल्याबद्दल धन्यवाद', 'भविष्यात काही मदत लागल्यास', 'तुमचा दिवस शुभ असो/शुभ जावो' become '[Brand] ला contact केल्याबद्दल thanks', 'पुढे काही help लागली तर नक्की सांगा/कळवा', 'तुमचा दिवस छान जावो'. e.g. «भविष्यात काही मदत लागल्यास; संपर्क साधल्याबद्दल; तुमचा दिवस » → «पुढे काही help लागली तर नक्की सांगा; ZenMart ला contact केल्»
- Scheduling and callback talk uses 'वेळ मिळेल तेव्हा', 'किती वाजता call करू?', 'note करते', and 'call करा' instead of 'सोयीनुसार', 'नोंद करून घेते', 'कॉल करणे सोयीचे होईल', 'संपर्क करेन'. e.g. «तुम्हाला जेव्हा सोयीचे वाटेल तेव्हा; आम्ही नेहमीच उपलब्ध आहो» → «तुम्हाला जेव्हा वेळ मिळेल तेव्हा परत call करा; आम्ही मदतीसाठ»
- Express actions as an English noun/verb plus a Marathi light verb (करा/करते/करू/होतो/झालं) instead of a Sanskritic Marathi verb phrase. e.g. «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण»
- Spoken Marathi contracts neuter/past forms: -णे/-ते/-ये endings become -णं/-तं, and 'झाली/झाले आहे' becomes 'झालंय/झालं आहे'; 'सोपे' becomes 'सोपं', 'वाटणे' becomes 'वाटणं', 'करत आहे' becomes 'करतेय'. e.g. «याबद्दल तुम्हाला काळजी वाटणे स्वाभाविक आहे; या व्यवहाराची सद» → «याची काळजी वाटणं साहजिक आहे; transaction चं status check करण»
- Requests for information use the short future/modal 'सांगाल का?' and offers use first-person '-ू का?', instead of the formal 'सांगू शकाल का / देऊ शकाल का / करू शकते का / शकेन'. e.g. «माहिती देण्याचा पूर्ण प्रयत्न करेन; तुम्ही मला त्या transact» → «मी तुम्हाला माहिती देण्याचा प्रयत्न करते; transaction ची dat»
- Domain and process nouns are said in English, while grammar, case markers, verbs of everyday action and connectives stay Marathi. 81% of corrected segments contain Latin script. e.g. «मला समजले; त्याबद्दल मी दिलगीर आहे; नोंदणीकृत मोबाईल नंबर सा» → «समजलं; त्याबद्दल sorry; तुमचं नाव किंवा registered mobile nu»
- Drop stiff politeness scaffolding but keep a polite, plural-'तुम्ही' tone. 'कृपया एक क्षण प्रतीक्षा करा' becomes 'एक मिनिट थांबा' / 'थोडं wait करा' / 'जरा थांबा'; 'मला ... जाणून घ्यायला आवडेल' becomes a direct question; 'मी नक्कीच मदत करण्याचा प्रयत्न करते' be e.g. «तुमची verification यशस्वी झाली आहे; transaction शी संबंधित d» → «तुमचं verification झालंय; त्या transaction चा dispute status»
- Replace Sanskritic/bureaucratic Marathi lexicon with everyday Marathi where a Marathi word is still wanted: तपशील to माहिती, याव्यतिरिक्त/याशिवाय to त्याशिवाय, उदाहरणार्थ to म्हणजे, कायमस्वरूपी to कायमचं, सर्वसाधारणपणे/सहसा to साधारणपणे/बहुतेक वेळा, गोपनीयतेसा e.g. «तपशील» → «माहिती»
- Spoken sentences are shorter and more direct than formal ones. e.g. «मला नेमक्या कोणत्या transaction बद्दल बोलायचे आहे ते समजून घ» → «कोणता transaction आहे ते आधी समजून घ्यायचं आहे; त्यामुळे मला»
- Explanations and clarifications are linked with spoken 'म्हणजे' ('that is / for example'), 'असं नाही', 'यावर depend आहे', 'त्यावर ठरते', 'आधी', replacing formal 'याचा अर्थ असा की', 'उदाहरणार्थ', 'अवलंबून असते', 'प्रथम', 'जेणेकरून'. e.g. «तुम्ही डिस्प्युट सबमिट केल्याचा अर्थ असा नाही की रिफंड अप्रू» → «dispute submit केलं म्हणजे refund approve झाला असं नाही; com»
- Literary or Sanskritised words and phrasing are flattened to speech: बहुधा to कदाचित, सहसा to साधारणपणे/बहुतेक वेळा, एकूण to total, 'दुसरी गोष्ट म्हणजे' to 'दुसरा पर्याय म्हणजे', 'आपली बोलणी' to 'आपलं बोलणं', 'प्रकल्प' to 'project/काम', 'हस्तांतरित करू शकतो' t e.g. «अशा वेळी बहुधा; बँक रेकॉर्डमध्ये रजिस्टर असू शकते; हे सोडवण्» → «कदाचित; बँकेच्या रेकॉर्डमध्ये जुनं device register असेल; हा »
- Domain terminology determines which English nouns appear. e.g. «ज्यामध्ये तुमच्या कुटुंबासाठी पुरेशी जागा आणि उत्तम सोयीसुवि» → «या 3 BHK मध्ये family साठी भरपूर space आणि चांगल्या amenitie»

Example corrections relevant to this call (formal → what people say):
- avoid «काळजी वाटणे स्वाभाविक आहे; काही प्राथमिक माहिती; सद्यस्थिती; योग्य मार्गदर्शन करू शकेन» → people say «काळजी वाटणं साहजिक आहे; थोडी basic माहिती; payment status; तुम्हाला नीट माहिती देऊ शकेन  | code-mixed: basic information; payment status; guide you» (too_formal; from insurance)
- avoid «तुमची पडताळणी यशस्वी झाली आहे; आवश्यक किमान शिल्लक नव्हती; बँकेच्या नियमांनुसार; ठराविक मर्यादेपेक्षा कमी रक्कम असेल; चार्जेस लागू होतात» → people say «तुमचं verification successful झालं आहे; account मध्ये minimum balance नव्हता; bank च्या rules प्रमाणे; balance ठराविक limit पेक्षा कमी असेल तर charges लागतात.  | code-mixed: verification successful; minimum balance; bank rules; applicable charges» (too_formal; from banking)
- avoid «कोणत्या प्रकारच्या कर्जासाठी अर्ज करू इच्छिता» → people say «कोणता loan घ्यायचा आहे?  | code-mixed: which loan; apply for a loan» (too_formal; from loans_credit)
- avoid «विनंतीची स्थिती; अशी स्थिती आहे; याचा अर्थ; त्यावर प्रक्रिया सुरू आहे; अधिक काही जाणून घ्यायचे आहे का» → people say «request चा status; सध्या In Progress आहे; म्हणजे; अजून process चालू आहे; अजून काही जाणून घ्यायचं आहे का?  | code-mixed: request status; In Progress; processing; anything else» (too_formal; from telecom_internet)
- avoid «इतर रुग्णांसोबत» → people say «दुसऱ्या पेशंटसोबत» (too_formal; from healthcare)
- avoid «हे ऐकून आनंद झाला; वीज खात्याचा नंबर; ग्राहक क्रमांक सांगू शकाल का?» → people say «छान, payment successful झालं आणि receipt पण मिळाली; electricity account number किंवा Customer ID सांगाल का?  | code-mixed: payment successful; receipt; electricity account number; Customer ID» (too_formal; from home_services)
- avoid «सुरक्षा राखण्यासाठी; ही एक महत्त्वाची प्रक्रिया आहे; सुरक्षिततेच्या कारणास्तव; अधिकृत माहिती देण्यापूर्वी; आमच्या पॉलिसीमध्ये अनिवार्य आहे» → people say «तुमची माहिती safe ठेवण्यासाठी हे verification गरजेचं आहे; verification शिवाय booking details पाहता येणार नाहीत; आमच्या policy नुसार हे compulsory आहे  | code-mixed: keep information safe; verification required; policy mandatory» (too_formal; from travel_hospitality)
- avoid «तुमची अर्जाची स्थिती; अर्ज क्रमांक» → people say «तुमचा application status check करण्यासाठी; application number सांगाल का?  | code-mixed: application status; application number» (too_formal; from loans_credit)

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
conversational logic:
- Speak from inside the call, not from the scenario. A person says what they need the other person to know right now. Opening an EMI enquiry: 'Creta-க்கு EMI எவ்ளோ வரும்?' — not name + past dissatisfaction + variant + exchange plan in one breath. Volunteering several things at once is fine when the speaker has a reason (in a hurry, has rehearsed it, it all bears on the question). [general_conversation_knowledge]
- An answer fits its question. Asked 'which year and how many km?', people give the year and kilometres, maybe a word more ('2018, around 60,000'); they do not add usage habits, the car's age in years and what the children are doing unless something prompts it. [general_conversation_knowledge]
- Only refer to what the conversation has established. A caller cannot react to a pickup, a charge or a delay the agent has not mentioned; 'nobody is at home' only makes sense once someone has raised pickup or a visit. Things both sides already know (the car, the booking being discussed) are referred to briefly ('அது', 'that one') rather than re-introduced. [general_conversation_knowledge]
- Each side has its own reason for each turn. An outbound agent first says why it is calling; it does not propose a change the customer has not asked for. A customer's change of plan needs a cause they actually have (reminded of a clash, a cost they did not expect), and they mention the cause only if it helps. [general_conversation_knowledge]
- People talk in human units and descriptions: 'five years', 'Thursday evening', 'around three lakh', 'the second one', 'there is a noise when I brake'. Converting to months, dates, amounts, item ids and technical categories is the agent's job; customers never speak like tool arguments. [general_conversation_knowledge]
- Much stays unsaid because it is obvious or irrelevant: who is calling (the agent already greeted them), why they want a number, what they plan to do later. Implied meaning is normal: 'I'll be in the office tomorrow' already means 'tomorrow does not work'. [general_conversation_knowledge]
- Decisions follow from what was just learned. People accept, refuse, postpone or ask 'is it really needed?' in response to the information they got; they do not announce decisions before hearing the options, and they may decide without explaining. [general_conversation_knowledge]
- Measured on 723 real voice-agent calls (aggregate, many domains): a customer turn is typically about 6 words (most between 2 and 11); about 4 in 10 turns are 3 words or fewer; turns over 20 words are rare (under 4%), and opening turns over 20 words almost never happen. Answers to a question are typically about 5 words. So: neither speeches nor one-word replies throughout; a normal mix of short replies and ordinary sentences. [real calls]
- Also measured on the same real calls: about 1 in 4 calls is very short (under 4 turns: busy, wrong time, hang-up); when the agent speaks first, the customer's first turn is usually just 'hello'/'haan' (median 2 words), when the customer speaks first it is a short request (median 8); customer turns do not shrink to bare 'ok's as the call goes on. Agents end almost half their turns with a question. Short or unfinished calls are legitimate outcomes. [real calls]
- A turn can do several things at once. 'ஓ, அது final இல்லையா... சரி, 5 வருஷம்' both voices surprise that the exchange value is not final and gives a tenure: a good agent briefly explains why the valuation is indicative (if its records say so) AND uses five years (60 months). Taking only the slot and moving on ignores the customer. [general_conversation_knowledge]
- A 'why' question needs a reason, not a repeat. Asked why ₹2,500 is deducted on cancellation, the agent gives the policy reason from its instructions or records; if none is available it says it does not have that detail and offers what it can (a callback, a person). Never invent a reason. [general_conversation_knowledge]
- Respond in proportion: real concerns, questions and changed intentions get an answer; small talk, fillers and rhetorical remarks need at most a word. The reference agent must never do what the benchmark would penalise (ignoring a question, inventing explanations, acting on an enquiry as if it were consent, narrating internal operations). [general_conversation_knowledge]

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
    .venv/bin/zen sandbox-call --dataset exp8-pilot --config CFG-edfb8fe5f60f1ad8 --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: NATURALISTIC. Nothing in this call is required to happen for evaluation. Evaluation opportunities are identified afterwards from whatever the call contains.

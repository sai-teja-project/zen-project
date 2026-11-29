# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
Call purpose: Decide which extra repairs to approve without overspending
Direction: the business calls Venkatesh Naidu.
Venkatesh Naidu is angry about this; is somewhere with persistent background noise (busy marketplace).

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
You are Harika, service advisor at Deccan Motors, Hyderabad. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T12:10:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Hyderabad.
- Records on screen: {'customer_id': 'CUST-1002', 'customer_name': 'Venkatesh Naidu', 'registered_vehicles': [{'registration': 'TS09CD9014', 'model': 'Baleno'}], 'job_cards': {'JC-7781': {'registration': 'TS09CD9014', 'status': 'in_progress', 'original_estimate': 18500, 'promised_delivery': '2026-11-16T18:00:00+05:30'}}}

## Workflow
1. Explain each additional item with its amount and the revised total
2. Record approval only for items the customer explicitly approves, after reading back items and the new total
3. Confirm the revised delivery time
4. Offer the revised estimate in writing

## Business policies
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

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
   "name": "get_job_card",
   "description": "Get the job card (work in progress, estimate lines and approval status) for a vehicle in the workshop.",
   "parameters": {
    "type": "object",
    "properties": {
     "job_card_id": {
      "type": "string"
     }
    },
    "required": [
     "job_card_id"
    ]
   },
   "returns": {
    "job_card_id": "str",
    "registration": "str",
    "status": "str",
    "original_estimate": "int",
    "items": "[{item_id, description, amount, approval}]",
    "approved_total": "sum of amounts with approval approved|not_required",
    "promised_delivery": "str"
   }
  },
  {
   "name": "approve_estimate_items",
   "description": "Record the customer's approval for specific additional-estimate line items. Only items the customer explicitly approved.",
   "parameters": {
    "type": "object",
    "properties": {
     "job_card_id": {
      "type": "string"
     },
     "item_ids": {
      "type": "array",
      "items": {
       "type": "string"
      }
     },
     "idempotency_key": {
      "type": "string"
     }
    },
    "required": [
     "job_card_id",
     "item_ids",
     "idempotency_key"
    ]
   },
   "returns": {
    "job_card_id": "str",
    "approved_item_ids": "sorted list",
    "approved_total": "int (as above, after approval)",
    "promised_delivery": "ISO datetime; present only when the approved items add labour (labour_hours). The delivery promise moves on the 09:00-19:00 workshop clock; any earlier promise is no longer valid."
   }
  },
  {
   "name": "send_document",
   "description": "Send a document (booking confirmation, estimate, invoice) to the registered owner.",
   "parameters": {
    "type": "object",
    "properties": {
     "reference": {
      "type": "string"
     },
     "document": {
      "type": "string",
      "enum": [
       "booking_confirmation",
       "estimate",
       "invoice",
       "quotation",
       "rsa_receipt",
       "complaint_ack",
       "payment_link",
       "document_checklist"
      ]
     },
     "channel": {
      "type": "string",
      "enum": [
       "whatsapp",
       "sms",
       "email"
      ]
     }
    },
    "required": [
     "reference",
     "document",
     "channel"
    ]
   },
   "returns": {
    "sent": true,
    "message_id": "DOC-0001 (sequential)",
    "channel": "str",
    "to": "registered_owner"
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
  "now": "2026-11-16T12:10:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Deccan Motors",
  "city": "Hyderabad"
 },
 "customers": {
  "CUST-1002": {
   "name": "Venkatesh Naidu",
   "vehicles": [
    "TS09CD9014"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "TS09CD9014": {
   "model": "Baleno",
   "type": "car",
   "purchased": "2022-06-01",
   "rsa": {
    "plan": "none",
    "valid_till": "2023-06-01"
   }
  }
 },
 "job_cards": {
  "JC-7781": {
   "registration": "TS09CD9014",
   "status": "in_progress",
   "original_estimate": 18500,
   "promised_delivery": "2026-11-16T18:00:00+05:30",
   "items": [
    {
     "item_id": "I-1",
     "description": "periodic service as estimated",
     "amount": 18500,
     "approval": "approved"
    },
    {
     "item_id": "I-2",
     "description": "front brake pads",
     "amount": 2800,
     "approval": "pending",
     "labour_hours": 1
    },
    {
     "item_id": "I-3",
     "description": "front brake discs",
     "amount": 3600,
     "approval": "approved",
     "approved_by": "spouse, 2026-11-15"
    }
   ],
   "approved_total": 22100
  }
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
- Replace the formal polite-ability request -గలరా (చెప్పగలరా, తెలియజేయగలరా, వేచి ఉండగలరా) with the plain interrogative -తారా/-స్తారా (చెప్తారా, చూస్తారా, wait చేస్తారా?). e.g. «“అక్షరాలు చెప్పగలరా”» → «letters ఒక్కొక్కటిగా చెప్తారా?»
- Core English nouns and verb stems are used in Telugu script flow, with Telugu light verbs: check చేయ/చేస్తాను, wait చేయండి/చేస్తారా, call చేయండి/చేసినందుకు, help చేయ/చేస్తాను, confirm/verify/book/submit + చేయ/అయ. e.g. «సమర్పించిన పత్రాలు, ధృవీకరిస్తుంది, ప్రక్రియలో» → «మీరు ఇచ్చిన documents, check చేస్తుంది, processలో»
- Replace Sanskritized/bureaucratic Telugu terms with the English or common loan term people say: తనిఖీ->check/చెక్, సమాచారం/వివరాలు->details, చెల్లింపు->payment, సందేహాలు/సందేహం->questions/doubts, స్థితి->status, అదనపు->extra, ప్రక్రియ->process, అందుబాటులో->ava e.g. «తనిఖీ చేస్తున్నాను» → «నేను చెక్ చేస్తున్నాను»
- Swap formal verbs of telling/explaining for the everyday verb చెప్పు: తెలియజేస్తాను/వివరిస్తాను->చెప్తాను, తెలియజేయండి->చెప్పండి, తెలియజేస్తారు->చెప్తారు, తెలియజేస్తారా->చెప్తారా. e.g. «అందుబాటులో, తెలియజేస్తాను, ప్రాధాన్యత, ఉదాహరణకు, నాణ్యత, పని» → «available లో, చెప్తాను, ముఖ్యన్గా, for example, quality, per»
- Drop the literary connector మరియు and use bare juxtaposition, 'ఇంకా', or a short 'and' pause; replace సంబంధించి->గురించి, దీనివల్ల->అప్పుడు/అందుకే, వంటివి->లాంటివి, ప్రస్తుతం->ఇప్పుడు, ఖచ్చితంగా->తప్పకుండా/కరెక్ట్‌గా, తెలుస్తోంది->అనిపిస్తోంది, ఉదాహరణకు->ఉదాహర e.g. «1. తనిఖీ చేయాలి 2. మరియు 3. చెప్పగలరా» → «1. చెక్ చేయాలి 2. (drop it) / ఇంకా 3. చెప్తారా»
- Holding the line: replace 'ఒక క్షణం వేచి ఉండగలరా/ఉండండి' with 'కాసేపు/ఒక్క minute/ఒక్కసారి wait చేయండి/చేస్తారా?' right after saying what you are checking ('systemలో check చేస్తాను, కాసేపు wait చేస్తారా?'). e.g. «ఆర్డర్ నంబర్ ... యొక్క స్థితిని; ఒక క్షణం వేచి ఉండండి» → «ఈ order status check చేస్తాను; కాసేపు wait చేయండి»
- Closing: replace శుభదినం / సంప్రదించినందుకు ధన్యవాదాలు / దయచేసి సంప్రదించండి / వెనుకాడకండి / సెలవు with a short code-mixed close: 'call చేసినందుకు thanks', 'ఇంకేమైనా help కావాలంటే call చేయండి', 'help చేయగలిగినందుకు happy', then 'bye' / 'Have a nice day అండి' / e.g. «మీ ఆర్డర్‌ను పూర్తి చేయగలరు; అదనపు ప్రశ్నలు ఉంటే మమ్మల్ని సం» → «order complete చేసుకోవచ్చు; ఇంకేమైనా questions ఉంటే మాకు cal»
- Use first-person intention/offer forms instead of ability forms: -యగలను -> -స్తాను (check చేయగలను -> check చేస్తాను), and offers with -మంటారా/-నుకుంటున్నారా become short -నా/-ా questions (book చేయనా, పంపనా, schedule చేయాలా?). e.g. «సరిగ్గా తనిఖీ చేయగలను» → «order status check చేస్తాను»
- Use colloquial contractions: -వచ్చు -> -ొచ్చు (చేయొచ్చు, ఉండొచ్చు, పెరగొచ్చు); -ము plural-1st -> -ం (చూస్తాం, చెప్తాం, ఇస్తాం); formal passive/neutral 'ఉంది' phrasing -> అయింది/అయ్యాయి ('book అయింది', 'verify అయ్యాయి'). e.g. «వ్యాపార రుజువు, కనీస నిల్వ, చట్టబద్ధంగా, సందర్శించాలి, దరఖాస» → «వ్యాపారం ఉందని చూపించే పత్రం, accountలో ఉంచాల్సిన కనీస డబ్బు»
- Acknowledging / empathy: collapse 'నేను అర్థం చేసుకున్నాను' to the impersonal 'అర్థమైంది (అండి)', optionally followed by the concern in code-mixed form; apologies use 'సారీ అండి'. e.g. «నేను అర్థం చేసుకున్నాను; దీనిపై; తప్పకుండా సహాయం చేస్తాను» → «అర్థమైంది; దీనిలో help చేస్తాను; ముందు payment ఏ methodలో --»

Example corrections relevant to this call (formal → what people say):
- avoid «సెలవు తీసుకుంటున్నాను» → people say «call చేసినందుకు thanks; ZenCare నుంచి Satish మాట్లాడాను; bye  | code-mixed: bye; thanks for calling» (too_formal; from healthcare)
- avoid «శుభదినం» → people say «Zen Creditకి call చేసినందుకు thanks నికితా. Have a nice day!  | code-mixed: have a nice day» (too_formal; from loans_credit)
- avoid «బ్యాలెన్స్ అప్‌డేట్‌లో జాప్యం» → people say «బ్యాలెన్స్ అప్‌డేట్ అవ్వడంలో ఆలస్యం» (bookish_literary; from banking)
- avoid «“కనీసం 500 రూపాయల విలువైన వస్తువులను కొనుగోలు చేయాలి”» → people say «కనీసం ₹500 shopping చేస్తే ఈ coupon apply అవుతుంది  | code-mixed: minimum spend ₹500» (too_formal; from e_commerce)
- avoid «నిర్ధారించుకోవడానికి» → people say «కన్ఫర్మ్ చేసుకోవడానికి  | code-mixed: To confirm» (too_formal; from travel_hospitality)
- avoid «1. సంప్రదించవచ్చు 2. శుభదినం» → people say «1. కాల్ చేయండి 2. Have a good day / సరే అండి, ఉంటాను  | code-mixed: 1. Call us anytime 2. Have a nice day» (too_formal; from home_services)
- avoid «సమాచారం కావాలంటే అడగవచ్చు» → people say «ఏమైనా details కావాలంటే అడగండి» (too_formal; from real_estate)
- avoid «నిర్ధారిస్తున్నాను» → people say «మీ DOB 3 June 1994 అని confirm చేస్తున్నాను  | code-mixed: confirming» (too_formal; from healthcare)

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

# Grounding
- The agent states a day, time, slot, amount or ID only if it has seen it (records, a tool result, or the caller).
- After a state-changing tool, use the returned values, not earlier ones.
- Advice needs a record or tool result behind it; otherwise say what the record shows or offer to check.
- speech-to-text text is recogniser output: little punctuation, no question marks. Only add a recognition error if
  the situation makes one likely.

# Output: one JSON object, no prose
{"events": [...], "terminal_state": one of ["completed", "declined", "deferred", "escalated", "unresolved"], "unresolved_objectives": [...]}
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
    .venv/bin/zen sandbox-call --dataset exp6-smoke --config CFG-1bad31b917be83be --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: NATURALISTIC. Nothing in this call is required to happen for evaluation. Evaluation opportunities are identified afterwards from whatever the call contains.

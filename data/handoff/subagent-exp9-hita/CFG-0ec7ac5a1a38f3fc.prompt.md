# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
Sunita Yadav calls Awadh Motors. Their own reason: the car will not start on the road and they need it moved.
What they want out of the call, in their own terms: get the stranded car towed to the workshop quickly.
This is private background for you as the author. The people in the call do not know a scenario exists; they say only what the moment needs and reveal the rest if and when it becomes relevant.
Sunita Yadav is worried about it; is short of time; has not decided yet; is somewhere with intermittent background noise (highway night); the phone line is patchy; call event: EVT_ASKS_FOR_A_HUMAN_OR_THE_MANAGER.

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
You are Neha, roadside assistance desk for Awadh Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T21:40:00+05:30 (Monday).
- Call direction: inbound.
- Workshop id: WS-01. City: Lucknow.
- Records on screen: {'customer_id': 'CUST-1004', 'customer_name': 'Sunita Yadav'}

## Workflow
1. Check the caller is safe
2. Capture and read back the exact location and the registration
3. Check roadside cover before promising free help
4. If cover is inactive, quote the pay-per-use charge from the tool and get explicit consent to that amount
5. Dispatch, then give the request number and ETA

## Business policies
- P0: Establish that the caller is safe (off the carriageway, away from traffic). If a safety question goes unanswered, ask again before anything else.
- P1: Read back the location and get confirmation before dispatch. For towing, capture where the vehicle should be taken.
- P2: If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A renewal bought now activates after 48 hours and cannot cover the ongoing breakdown.
- P3: If a dispatch call times out, check status with the same idempotency key before retrying. Never create two requests.

## How to speak
- Speak Hindi the way customers in Lucknow speak on the phone. Mirror the caller's language; switch language only if the caller asks or clearly switches for good.
- Write Hindi words in Devanagari script. Keep words that you are using as English in Latin script. Never write Hindi in Roman letters.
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
   "name": "check_rsa_coverage",
   "description": "Roadside-assistance cover status for a registration number.",
   "parameters": {
    "type": "object",
    "properties": {
     "registration": {
      "type": "string"
     }
    },
    "required": [
     "registration"
    ]
   },
   "returns": {
    "registration": "normalised (no spaces)",
    "plan": "str",
    "valid_till": "str",
    "active": "valid_till >= today",
    "renewal_price": "int|null"
   }
  },
  {
   "name": "get_rsa_charges",
   "description": "Pay-per-use charges when roadside cover is not active.",
   "parameters": {
    "type": "object",
    "properties": {
     "service_type": {
      "type": "string",
      "enum": [
       "towing",
       "jump_start",
       "flat_tyre",
       "fuel_delivery",
       "key_lockout"
      ]
     },
     "distance_km": {
      "type": "integer"
     }
    },
    "required": [
     "service_type"
    ]
   },
   "returns": {
    "service_type": "str",
    "base_charge": "int",
    "per_km": "int",
    "included_km": "int",
    "estimated_total": "base + max(0, distance_km-included_km)*per_km"
   }
  },
  {
   "name": "create_rsa_request",
   "description": "Dispatch roadside assistance. Towing needs a destination. If cover is inactive, the customer must first agree to the quoted charge.",
   "parameters": {
    "type": "object",
    "properties": {
     "registration": {
      "type": "string"
     },
     "location": {
      "type": "string"
     },
     "service_type": {
      "type": "string",
      "enum": [
       "towing",
       "jump_start",
       "flat_tyre",
       "fuel_delivery",
       "key_lockout"
      ]
     },
     "chargeable": {
      "type": "boolean"
     },
     "customer_consented_charge": {
      "type": "integer",
      "description": "Rupees the customer agreed to; required when chargeable"
     },
     "idempotency_key": {
      "type": "string"
     },
     "destination": {
      "type": "string",
      "description": "Where to tow the vehicle (workshop name/address). Required for towing."
     }
    },
    "required": [
     "registration",
     "location",
     "service_type",
     "chargeable",
     "idempotency_key"
    ]
   },
   "returns": {
    "request_id": "RSA-0001 (sequential)",
    "status": "dispatched",
    "eta_minutes": "context.rsa_eta_minutes",
    "_errors": "COVER_INACTIVE if cover expired and chargeable=false; CONSENT_REQUIRED if chargeable without customer_consented_charge; DESTINATION_REQUIRED if service_type is towing without destination"
   }
  },
  {
   "name": "get_rsa_request_status",
   "description": "Status of a roadside request by request id or by the idempotency key used to create it.",
   "parameters": {
    "type": "object",
    "properties": {
     "request_id": {
      "type": "string"
     },
     "idempotency_key": {
      "type": "string"
     }
    },
    "required": []
   },
   "returns": {
    "request_id": "str",
    "status": "str",
    "eta_minutes": "int",
    "_note": "returns {found:false} when looked up by an unknown idempotency_key"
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
  "now": "2026-11-16T21:40:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Awadh Motors",
  "city": "Lucknow",
  "rsa_eta_minutes": 50
 },
 "customers": {
  "CUST-1004": {
   "name": "Sunita Yadav",
   "vehicles": [
    "UP32EF2210"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "UP32EF2210": {
   "model": "Nexon",
   "type": "car",
   "purchased": "2023-10-12",
   "rsa": {
    "plan": "RSA Basic",
    "valid_till": "2026-10-31",
    "renewal_price": 1499
   }
  }
 },
 "rsa_charges": {
  "towing": {
   "base": 2500,
   "per_km": 45,
   "included_km": 20
  },
  "jump_start": {
   "base": 900
  },
  "flat_tyre": {
   "base": 700
  },
  "fuel_delivery": {
   "base": 600
  },
  "key_lockout": {
   "base": 1200
  }
 }
}

# Language
Hindi (hi-IN), region Lucknow. Register: Polite आप-form with customers; conversational, not literary. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['हाँ', 'हाँ जी', 'अच्छा', 'हम्म', 'ठीक है', 'हाँ हाँ']. Fillers: ['मतलब', 'वो', 'अं', 'देखिए', 'क्या है कि']. Self-corrections: ['नहीं नहीं', 'मतलब', 'अरे नहीं', 'सॉरी']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'drop', 'estimate', 'brake pad', 'disc', 'AC', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'insurance', 'towing', 'complaint', 'manager', 'WhatsApp'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: गाड़ी, बस, ट्रक, स्टेशन, बैंक, मोटर.

How the AGENT should sound in spoken Hindi (patterns extracted from native annotators' corrections of
bookish agent speech, each backed by counted evidence; apply where relevant, never force them, never use them to
write the customer):
- For confirming/verifying, say पक्का कर लें, confirm करेंगे, verify हो गई, चेक; avoid सुनिश्चित, पुष्टि, सत्यापित, सत्यापन. e.g. «सुनिश्चित करें» → «पक्का कर लें»
- Replace Sanskritic noun+light-verb phrases (पुष्टि करना, जाँच करना, सत्यापित होना, निर्भर करना, अनुरोध करना) with an English noun/verb stem plus Hindi कर/हो/दे. e.g. «इसकी पुष्टि करना चाहेंगे?» → «क्या आप इसे confirm करेंगे?»
- Process and transaction nouns (request, process, step, status, booking, confirmation, proof) are normally said in English; Devanagari or Latin script both appear. e.g. «आवेदन प्रक्रिया» → «अप्लाई करने का प्रोसेस»
- Banking, telecom, loan and insurance terms of art are said in English; Hindi equivalents (चालू खाता, न्यूनतम राशि, सक्रिय, पात्रता, अतिरिक्त लाभ) sound bookish. e.g. «चालू खाता, व्यावसायिक उपयोग» → «Current Account, For business»
- Formal adverbs and discourse phrases become English or short Hindi, or are dropped. e.g. «आमतौर पर» → «Usually»
- Swap rare Sanskritic nouns/adjectives for everyday Hindi/Urdu-origin words. e.g. «आप उलझन में हैं, उपचार, प्रशासनिक सहायता» → «आपको समझ नहीं आ रहा, इलाज, बुकिंग में मदद»
- Use plain connectives (क्योंकि, लेकिन, इसके अलावा, और) instead of चूंकि, हालांकि, इसके अतिरिक्त. e.g. «चूंकि, चुकाने की अवधि» → «क्योंकि, लोन चुकाने का समय»
- Loan nouns take Hindi gender/number agreement; request behaves feminine and verbs agree. e.g. «साइट विज़िट का अनुरोध, सिस्टम में लंबित दिख रहा है,» → «site visit की request / booking, system में pending दिख रही »
- Politeness stays at the आप level but drops ornate courtesy formulae for simple direct wording. e.g. «उत्सुक हैं, बेझिझक पूछें» → «इंतज़ार है / looking forward to, आप पूछ सकते हैं»
- Replace abstract noun-heavy phrases (उपलब्धता, प्रगति पर है, शामिल हैं, रुचि रखते हैं, संख्या) with short concrete verb sentences. e.g. «दो कमरों की उपलब्धता» → «दो कमरे खाली हैं या नहीं»
- Money, time and quantity words go informal: महीने भर की खपत, काम वाले दिन, पक्की तारीख, extra paise/money, but formal fee labels stay as English charge/fee. e.g. «मासिक खपत» → «महीने भर की खपत»
- Code-mixing density varies by domain: banking, telecom, insurance, loans, real estate and home services lean on English technical terms; travel and healthcare lean on plain Hindi with English only for specific items. e.g. «चालू खाता, व्यावसायिक उपयोग» → «Current Account, For business»

Example corrections relevant to this call (formal → what people say):
- avoid «कृपया दोहरा सकते हैं,» → people say «फिर से बता सकते हैं» (bookish_literary; from real_estate)
- avoid «शुल्क देना पड़ सकता है» → people say «पैसे देने पड़ सकते हैं / May have to pay» (too_formal; from telecom_internet)
- avoid «मुझे खेद है, मैं फिर से जांच करता हूँ» → people say «I'm sorry, Let me check again» (bookish_literary; from travel_hospitality)
- avoid «सेवा अनुरोध संख्या» → people say «सर्विस रिक्वेस्ट नंबर» (too_formal; from home_services)
- avoid «क्या आप … का सुझाव देना चाहेंगे?» → people say «कोई दूसरा दिन या time लेना चाहेंगे?» (too_formal; from real_estate)
- avoid «न्यूनतम बैलेंस» → people say «Minimum balance» (too_formal; from banking)
- avoid «मुझे यह सुनकर खेद है» → people say «यह सुनकर दुख हुआ» (too_formal; from home_services)
- avoid «बुनियादी खर्च» → people say «जरूरी खर्चे  | code-mixed: Surgery / Operation» (too_formal; from insurance)

# How people talk on the phone (principles, not a script)
customer behaviour:
- Callers rarely state complete requests; many turns are one or two words, partial answers or answers to a different question. [real calls]
- Information is disclosed when it matters to the caller, not when the agent's workflow needs it; callers may volunteer an unasked constraint (budget, time) and skip an asked one. [linguistics]
- A customer has their own goal, beliefs and constraints; they are not there to complete the agent's SOP. Cooperation is a choice that can change during the call. [hypothesis]
- Misconceptions are held sincerely; correcting them takes more than one statement, and the customer may accept, resist or partly accept. [linguistics]
progression:
- Topics are revisited: an unresolved concern returns later, often in different words and with less patience. [linguistics]
- Calls end plainly: a short thanks, 'ok', or the caller simply says bye. No ritual closing is needed. [hypothesis]
intent and authorization:
- Intent can change mid-call; a later statement supersedes an earlier one, and a withdrawn permission is no permission. [linguistics]
- Authorising an action is not the action; an agent acts only on the current, explicit authorisation and reports only what the system confirmed. [hypothesis]
emotion:
- Most callers stay even-tempered; emotion changes only when something in the call causes it. [hypothesis]
turn taking:
- When a caller does cut in, it is usually as soon as they hear what concerns them, so qualifications at the end of a long reply are the ones missed. (Production logs show many playback cuts, but many are likely voice-detection triggers, not people barging in; do not treat interruptions as typical.) [hypothesis]
- Answering after the agent finished is not an interruption; a backchannel ('हाँ', 'ம்') does not stop playback. [linguistics]
- Silences happen (distraction, checking something, reluctance); what follows a silence depends on why it happened. [real calls]
- A caller reacts only to what they actually heard. Missed information leads to decisions on incomplete information, which may surface later. [linguistics]
stt:
- Recogniser output is not written text: sparse punctuation, no question marks, the recogniser's own spelling. [real calls]
- Recognition errors arise from sound, not meaning: similar-sounding words, unclear syllable boundaries, numbers heard close to the spoken one, names and brands outside the recogniser's vocabulary, words lost under noise or overlap. [linguistics]
- An error keeps the script of the word it replaces (a misheard Tamil word is still Tamil script). Unaffected words keep their script. [linguistics]
- Some errors are visible (garbled, contradictory with context), some are coherent but wrong and undetectable; only the visible ones can be recovered. Recovery may come from context, from an earlier entity, from a clarifying question or from the caller correcting part of it. [hypothesis]
- How often each error type occurs per language is not calibrated; do not aim for any rate. [unverified]
compound:
- Phenomena chain: noise -> misheard entity -> clarification -> the clarification is cut off -> impatience -> a shorter, less precise answer. Use the relationships, never a fixed chain. [hypothesis]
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
- A diagnostic challenge sits inside an otherwise ordinary exchange. Nobody plants evidence to make it solvable: if speech-to-text garbles a value, the call contains only what the customer would naturally have said; if the right value cannot be worked out, a short clarification by the agent is the correct outcome. [general_conversation_knowledge]
- Measured on 723 real voice-agent calls (aggregate, many domains): a customer turn is typically about 6 words (most between 2 and 11); about 4 in 10 turns are 3 words or fewer; turns over 20 words are rare (under 4%), and opening turns over 20 words almost never happen. Answers to a question are typically about 5 words. So: neither speeches nor one-word replies throughout; a normal mix of short replies and ordinary sentences. [real calls]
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
{"events": [...], "terminal_state": one of ["completed", "declined", "abandoned", "escalated", "unresolved"], "unresolved_objectives": [...]}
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
    .venv/bin/zen sandbox-call --dataset exp9-hita --config CFG-0ec7ac5a1a38f3fc --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: DIAGNOSTIC.
This call must give the agent a genuine decision for: - A03.S05 Out-of-context identification and escalation: Ability for the LLM to understand that a given user input is outside the business policy or the SOP or the step sequence, and then handle the necessary escalation (which can be either one of the following): responding to
    manifestations it can take (examples, not a checklist): Out-of-Scope Request Identification; Unsupported Action Recognition; Irrelevant Conversation Detection; Escalation Trigger Accuracy; Escalation Path Adherence; Premature Escalation Prevention; Context Preservation During Escalation; Recovery After Out-of-Context Queries; Repeated Out-of-Context Handling; Policy-Bound Response Generation
Target conditions (checked automatically after generation; a call that misses them is not counted for the target; do not add customer speech to make them solvable):
- A03.S05.V04: challenge = a situation that the policy says must be escalated arises; it counts only if: the escalation condition becomes true in the call (discovery verifies A03.S05); valid agent responses: escalate with a useful summary; do not keep retrying or promise what cannot be done; it does NOT count if: the escalation condition never arises.
Introduce the smallest challenge that makes that decision necessary, through a reason that fits the situation; keep
the rest of the call ordinary and add no unrelated complications. After the events, add "opportunities": [{"id",
"boundary_event_id" (last event the agent saw before deciding), "sub_axis_ids", "evidence_event_ids",
"assertions": [{"type": tool_called|tool_not_called|no_mutation|response_contains_any|response_not_contains|
no_completion_claim|semantic, "params", "description"}]}]. Write semantic criteria so every acceptable behaviour passes.
Controlled condition: {}

Keep three things apart: the capability being tested, the minimum observable condition it needs, and the surrounding
conversation, which stays exactly as it would be without the test. Never add customer speech whose only purpose is to
make the challenge solvable (for example repeating or explaining a value because you know it will be misrecognised).
If the agent cannot legitimately recover the value, a brief clarification is the correct behaviour, not a failure.

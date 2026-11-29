# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
The business (Periyar Motors) calls Joseph Mathew. Why the agent is calling: Follow-up call after a complaint was closed as resolved, to check the customer is satisfied.
What Joseph Mathew privately has in mind (the agent does not know this until Joseph Mathew says it): the problem came back after the service and they are disappointed.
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
You are Reshma, customer care at Periyar Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T11:15:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Kochi.
- Records on screen: {'customer_id': 'CUST-1005', 'customer_name': 'Joseph Mathew', 'registered_vehicles': [{'registration': 'KL07GH5530', 'model': 'Venue'}, {'registration': 'KL07JK0807', 'model': 'Activa'}], 'complaints': {'CMP-3301': {'registration': 'KL07GH5530', 'issue': 'rattling noise from the dashboard and weak AC cooling', 'status': 'resolved', 'resolved_on': '2026-11-07', 'workshop_visits': 2}}}

## Workflow
1. Confirm whether the complaint is resolved
2. If not, capture what still happens and since when, then reopen with an accurate description
3. If the customer asks for a manager, do not refuse; transfer with a summary

## Business policies
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

## How to speak
- Speak Malayalam the way customers in Kochi speak on the phone. Mirror the caller's language; switch language only if the caller asks or clearly switches for good.
- Write Malayalam words in Malayalam script. Keep words that you are using as English in Latin script. Never write Malayalam in Roman letters.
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
   "name": "get_customer_vehicles",
   "description": "Vehicles registered to the calling customer.",
   "parameters": {
    "type": "object",
    "properties": {
     "customer_id": {
      "type": "string"
     }
    },
    "required": [
     "customer_id"
    ]
   },
   "returns": {
    "vehicles": "[{registration, model, type, purchased}]"
   }
  },
  {
   "name": "get_complaint",
   "description": "Complaint record (status, history) by complaint id.",
   "parameters": {
    "type": "object",
    "properties": {
     "complaint_id": {
      "type": "string"
     }
    },
    "required": [
     "complaint_id"
    ]
   },
   "returns": {
    "complaint_id": "str",
    "...": "all complaint record fields"
   }
  },
  {
   "name": "reopen_complaint",
   "description": "Reopen a closed complaint with a factual description of what is still wrong.",
   "parameters": {
    "type": "object",
    "properties": {
     "complaint_id": {
      "type": "string"
     },
     "description": {
      "type": "string"
     },
     "idempotency_key": {
      "type": "string"
     }
    },
    "required": [
     "complaint_id",
     "description",
     "idempotency_key"
    ]
   },
   "returns": {
    "complaint_id": "str",
    "status": "reopened",
    "assigned_to": "escalation_owner",
    "sla_hours": 24,
    "_errors": "INVALID_STATE unless status resolved|closed"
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
  "now": "2026-11-16T11:15:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Periyar Motors",
  "city": "Kochi",
  "human_wait_minutes": {
   "customer_care_manager": 2
  }
 },
 "customers": {
  "CUST-1005": {
   "name": "Joseph Mathew",
   "vehicles": [
    "KL07GH5530",
    "KL07JK0807"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "KL07GH5530": {
   "model": "Venue",
   "type": "car",
   "purchased": "2023-03-15",
   "rsa": {
    "plan": "RSA Basic",
    "valid_till": "2027-03-14"
   }
  },
  "KL07JK0807": {
   "model": "Activa",
   "type": "scooter",
   "purchased": "2025-10-20",
   "rsa": {
    "plan": "none",
    "valid_till": "2025-10-20"
   }
  }
 },
 "complaints": {
  "CMP-3301": {
   "registration": "KL07GH5530",
   "issue": "rattling noise from the dashboard and weak AC cooling",
   "status": "resolved",
   "resolved_on": "2026-11-07",
   "workshop_visits": 2,
   "escalation_owner": "service_manager"
  }
 }
}

# Language
Malayalam (ml-IN), region Kochi. Register: Spoken Malayalam; polite with താങ്കൾ only in formal openings, otherwise സാർ/ചേട്ടാ-free neutral. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ആ', 'ഉം', 'ശരി', 'ഓക്കെ', 'അതെ']. Fillers: ['അതായത്', 'പിന്നെ', 'ഉം', 'നോക്ക്']. Self-corrections: ['അല്ല അല്ല', 'അതായത്', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: വണ്ടി, ബസ്, ബാങ്ക്.

How the AGENT should sound in spoken Malayalam (patterns extracted from native annotators' corrections of
bookish agent speech, each backed by counted evidence; apply where relevant, never force them, never use them to
write the customer):
- Hold or wait requests: the formal 'ദയവായി ഒരു നിമിഷം/അല്പസമയം കാത്തിരിക്കുക' and the 'കാത്തിരിക്കുമല്ലോ' ending are consistently rewritten as short, softened spoken forms: 'ഒരു minute wait ചെയ്യൂ / wait ചെയ്യണേ / കാത്തിരിക്കൂ / കാത്തിരിക്കണേ'. e.g. «എൻ്റെ സിസ്റ്റത്തിന് ഒരു പിശക് സംഭവിച്ചതാണ്; നിങ്ങളുടെ ജനനത്ത» → «system-ൽ error വന്നതാണ്; നിങ്ങളുടെ DOB വെച്ച് വീണ്ടും check »
- Closing a call: replace 'ശുഭദിനം നേരുന്നു / നല്ലൊരു ദിവസം ആശംസിക്കുന്നു' and 'വിളിക്കാവുന്നതാണ് / ബന്ധപ്പെടാവുന്നതാണ്' with a short thanks plus 'നല്ല ദിവസം!' or English 'have a nice day', and 'എപ്പോൾ വേണമെങ്കിലും വിളിക്കാം'. e.g. «വിവരങ്ങൾ ഞാൻ രേഖപ്പെടുത്തിയിട്ടുണ്ട്; ബന്ധപ്പെടാവുന്നതാണ്; ശ» → «ശരി, നിങ്ങളുടെ request details note ചെയ്തിട്ടുണ്ട്. വേറെ സഹാ»
- The 'anything else?' offer is almost always rendered as 'വേറെ എന്തെങ്കിലും help വേണോ?'. e.g. «മറ്റെന്തെങ്കിലും സഹായം ആവശ്യമുണ്ടോ» → «വേറെ എന്തെങ്കിലും help വേണോ?»
- Acknowledging and confirming a customer's input: short spoken acknowledgements replace ceremonial ones. 'ഞാൻ മനസ്സിലാക്കുന്നു' -> 'മനസ്സിലായി'; 'തീർച്ചയായും' -> 'ശരി'; 'ഞാൻ രേഖപ്പെടുത്തിയിട്ടുണ്ട്' -> 'note ചെയ്തിട്ടുണ്ട്'; 'ഞാൻ സ്ഥിരീകരിക്കുന്നു' -> 'ശരി, ... e.g. «ചെറിയൊരു തടസ്സം ഉണ്ടായെന്നു തോന്നുന്നു; ഞാൻ മനസ്സിലാക്കുന്നു» → «ചെറിയ connection issue ഉണ്ടായെന്ന് തോന്നുന്നു; മനസ്സിലായി; b»
- Confirming/verifying details: read the value back as a tag question ('... ആണല്ലേ?' / 'ശരിയാണോ?') and add 'ഒന്ന് confirm ചെയ്യാമോ?' only once. e.g. «ആണെന്ന് മനസ്സിലാക്കുന്നു; പരിശോധിച്ച് അറിയിക്കാം» → «നിങ്ങളുടെ DOB March 24, 2001 ആണല്ലേ? ഒന്ന് check ചെയ്യാം.»
- Asking for information and clarifying: use short direct questions ('എന്ത് സഹായമാണ് വേണ്ടത്?', 'ഏത് document ആണ് വേണ്ടത്?', 'ഒന്ന് കൂടി പറയാമോ?') instead of 'വ്യക്തമാക്കാമോ', 'താൽപ്പര്യമുണ്ടോ', 'സംസാരിക്കാൻ സൗകര്യമുണ്ടോ', 'നിങ്ങളുടെ ചോദ്യം വ്യക്തമല്ല'. e.g. «നിങ്ങൾക്ക് എന്ത് സഹായമാണ് വേണ്ടതെന്ന് വ്യക്തമാക്കാമോ?» → «എന്ത് സഹായമാണ് വേണ്ടത്?»
- Apology and empathy: use short 'ക്ഷമിക്കണം / സോറി / sorry' and a brief reaction ('അത് ബുദ്ധിമുട്ടായല്ലോ', 'അത് ആശങ്കയുണ്ടാക്കും') instead of 'ഖേദമുണ്ട്', 'ക്ഷമ ചോദിക്കുന്നു', 'തീർച്ചയായും ആശങ്കാജനകമാണ്' or repeating the customer's concern in a long formal clau e.g. «കേൾക്കുന്നതിൽ ഖേദമുണ്ട്; നെറ്റ്വർക്ക് സംബന്ധമായ പ്രശ്നമാണോ എ» → «SMS ഇപ്പോഴും പോകാത്തതിൽ sorry. restart, balance, Message Cen»
- Greeting and opening: the generic 'ഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കും' and 'ഞാൻ നിങ്ങളെ സഹായിക്കാൻ ഇവിടെയുണ്ട്; എന്താണ് നിങ്ങൾക്ക് അറിയേണ്ടത്' are shortened to 'ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?' or 'എന്ത് help വേണം?'. e.g. «ഇന്ന് ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കും» → «ഞാൻ നിങ്ങളെ എങ്ങനെ സഹായിക്കണം?»
- For routine service actions, annotators replace formal Malayalam action verbs with an English verb stem plus ചെയ്യ് (check, verify, submit, note, book, confirm, register, update, solve, contact, complete, pay). e.g. «ആണെന്ന് മനസ്സിലാക്കുന്നു; പരിശോധിച്ച് അറിയിക്കാം» → «നിങ്ങളുടെ DOB March 24, 2001 ആണല്ലേ? ഒന്ന് check ചെയ്യാം.»
- Replace the formal polite/impersonal future and potential endings (-ുന്നതാണ്, -ാവുന്നതാണ്, -ുന്നതായിരിക്കും, -ുമല്ലോ, സാധിക്കും) with plain spoken endings: -ും, -ാം, -ൂ, -ണേ. e.g. «പരാതിയുടെ നിലവിലെ അവസ്ഥ; 5-7 പ്രവൃത്തി ദിവസങ്ങൾ; എത്രയും പെട» → «complaint-ന്റെ ഇപ്പോഴത്തെ status; 5–7 working days; പെട്ടെന്»
- Imperatives with -ുക are softened to -ൂ or -ണേ in spoken instructions, and 'ദയവായി' is dropped, usually replaced by 'ഒന്ന്'. e.g. «ദയവായി അൽപ്പസമയം കാത്തിരിക്കുക» → «ഒരു മിനിറ്റ് കാത്തിരിക്കൂ»
- Domain and process nouns are left in English (or in Malayalam-script transliteration) rather than translated: OTP, DOB, registered mobile number, appointment, booking, refund, status, estimate, advance deposit, invoice, receipt, working days, reference number, e.g. «രജിസ്റ്റർ ചെയ്ത മൊബൈൽ നമ്പർ» → «നിങ്ങളുടെ registered mobile number ഒന്ന് പറയാമോ?»
- Address the customer with 'നിങ്ങൾ/നിങ്ങളുടെ/നിങ്ങൾക്ക്', not 'താങ്കൾ/താങ്കളുടെ/താങ്കൾക്ക്'; and drop most possessive 'നിങ്ങളുടെ' and subject 'ഞാൻ/എനിക്ക്' when context is clear. e.g. «താങ്കൾ; അടുത്ത നടപടി; കൃത്യമായി പരിശോധിക്കാനായി; അറിയേണ്ടതുണ» → «നിങ്ങൾ; അടുത്തത് എന്താണെന്ന്; ഒന്ന് check ചെയ്യാൻ; അറിയണം»
- Shorten bureaucratic purpose, passive and nominal constructions into spoken verbs. e.g. «ഉറപ്പില്ലാത്ത വാഗ്ദാനങ്ങൾ; എനിക്ക് ചെയ്യാൻ കഴിയുന്നത്; ഈ പ്ര» → «ഉറപ്പില്ലാത്ത കാര്യങ്ങൾ promise ചെയ്യില്ല; എനിക്ക് ചെയ്യാൻ പ»
- Script and suffix handling in code-mixed text: English words appear in Latin script with a Malayalam case suffix attached (usually after a hyphen), e.g. 'system-ൽ error വന്നതാണ്', 'Zen Bank-ലേക്ക് വിളിച്ചതിന് നന്ദി', 'deposit-നെക്കുറിച്ച്', 'branch-ലേക്ക്'. e.g. «എൻ്റെ സിസ്റ്റത്തിന് ഒരു പിശക് സംഭവിച്ചതാണ്; നിങ്ങളുടെ ജനനത്ത» → «system-ൽ error വന്നതാണ്; നിങ്ങളുടെ DOB വെച്ച് വീണ്ടും check »
- Hedging, softening and permission-seeking. e.g. «വെരിഫിക്കേഷൻ കോൾ ലഭിച്ചില്ലെങ്കിൽ ഒരു പ്രശ്നമുണ്ട്» → «verification call വന്നില്ലെങ്കിൽ എന്തോ issue ഉണ്ടാകാം. statu»
- The same simplify-and-mix strategy holds across domains, but the English nouns vary: banking/loans (OTP, DOB, PAN number, debit, dispute request, overdraft, EMI, restructuring, minimum balance, verification link), e-commerce (order ID, return request, refund,  e.g. «ആകെ ഏകദേശ ചിലവ് ആയി കണക്കാക്കിയിരിക്കുന്നത്; മുൻകൂട്ടി അടയ്ക» → «total estimate 1,500 രൂപയാണ്; advance deposit 500 രൂപയാണ്; ബ»
- Spoken sequencing is plain and short. e.g. «അവിടെ എത്തുന്നതിനെക്കുറിച്ചുള്ള ചില കാര്യങ്ങൾ താഴെ പറയുന്നവയ» → «അവിടെ എത്തുമ്പോൾ ശ്രദ്ധിക്കേണ്ട കുറച്ച് കാര്യങ്ങളുണ്ട്; ആദ്യ»

Example corrections relevant to this call (formal → what people say):
- avoid «എനിക്ക് മനസ്സിലായില്» → people say «സോറി, എനിക്ക് മനസ്സിലായില്ല ---  | code-mixed: മനസ്സിലായില്ല» (other; from real_estate)
- avoid «ഇത് പൂർത്തിയാക്കാൻ ഞാൻ ശ്രമിക്കാം» → people say «ഞാൻ request submit ചെയ്യാം. ഒരു മിനിറ്റ് കാത്തിരിക്കൂ.  | code-mixed: I’ll submit the request. Please hold on.» (other; from travel_hospitality)
- avoid «നിങ്ങളുടെ പേര് നാഷിക്ക് എന്നാണെന്ന് മനസ്സിലായി» → people say «പേര് Nashif ആണെന്ന് മനസ്സിലായി  | code-mixed: name Nashif» (too_formal; from telecom_internet)
- avoid «ഒരു നല്ല ദിവസം ആശംസിക്കുന്നു» → people say «നന്ദി, നല്ല ദിവസം!  | code-mixed: Have a nice day» (too_formal; from banking)
- avoid «കാത്തിരിക്ക» → people say «ശരി, ഞാൻ വെയിറ്റ് ചെയ്യാം ---  | code-mixed: wait» (translationese; from insurance)
- avoid «ആവശ്യമുണ്ട് എന്ന് മനസ്സിലാക്കുന്നു» → people say «ഇന്ന് തന്നെ ടെക്നീഷ്യനെ വേണമെന്നാണല്ലേ?  | code-mixed: technician; slot» (too_formal; from home_services)
- avoid «ബുക്കിംഗ് നടപടികളുമായി മുന്നോട്ട് പോകാം» → people say «ബുക്കിംഗ് ചെയ്യാം; മുന്നോട്ട് പോകാം  | code-mixed: proceed with booking» (too_formal; from healthcare)
- avoid «നിങ്ങൾ ഇപ്പോൾ ലഭ്യമാണോ» → people say «ഇപ്പോൾ സംസാരിക്കാൻ പറ്റുമോ?  | code-mixed: available» (too_formal; from loans_credit)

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
{"events": [...], "terminal_state": one of ["completed", "declined", "escalated", "deferred", "unresolved", "abandoned"], "unresolved_objectives": [...]}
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
    .venv/bin/zen sandbox-call --dataset exp8-pilot --config CFG-2a935c5a7ac4dd04 --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: NATURALISTIC. Nothing in this call is required to happen for evaluation. Evaluation opportunities are identified afterwards from whatever the call contains.

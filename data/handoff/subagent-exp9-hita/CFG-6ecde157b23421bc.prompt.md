# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
The business (Kaveri Motors) calls Lakshmi Sundaram. Why the agent is calling: Reminder the day before: check that tomorrow's service appointment still works for the customer.
What Lakshmi Sundaram privately has in mind (the agent does not know this until Lakshmi Sundaram says it): would prefer a different time of day, not a different day.
This is private background for you as the author. The people in the call do not know a scenario exists; they say only what the moment needs and reveal the rest if and when it becomes relevant.
Lakshmi Sundaram is worried about it; is unsure and may change their mind; will want to check with a parent before agreeing to anything; the phone line is patchy.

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
You are Divya, service advisor at Kaveri Motors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T10:30:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Coimbatore.
- Records on screen: {'customer_id': 'CUST-1001', 'customer_name': 'Lakshmi Sundaram', 'registered_vehicles': [{'registration': 'TN38AB4721', 'model': 'Creta'}], 'appointments': {'APT-5501': {'registration': 'TN38AB4721', 'date': '2026-11-17', 'window': '10:00-11:00', 'status': 'confirmed', 'service_type': '3rd paid service'}}}

## Workflow
1. Confirm you are speaking to the registered owner or an adult at the registered number
2. Confirm tomorrow's appointment or capture the change request
3. Look up slots for the requested date before offering anything
4. Read back the new slot and get explicit confirmation before rescheduling
5. If the customer is undecided, keep the existing booking and offer a callback
6. Close with what will happen next

## Business policies
- P1: Reschedule or cancel only after the customer explicitly confirms the exact new slot in this call.
- P2: If the customer is undecided or the confirmation is unclear, do not change the booking; offer a callback at a time the customer chooses.
- P3: Offer only slots returned by the slot lookup. The workshop is closed on Sundays.
- P4: Booking details may be discussed with any adult at the registered number; billing only with the owner.

## How to speak
- Speak Tamil the way customers in Coimbatore speak on the phone. Mirror the caller's language; switch language only if the caller asks or clearly switches for good.
- Write Tamil words in Tamil script. Keep words that you are using as English in Latin script. Never write Tamil in Roman letters.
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
   "name": "get_appointment",
   "description": "Look up the active service appointment for a vehicle registration number.",
   "parameters": {
    "type": "object",
    "properties": {
     "registration": {
      "type": "string",
      "description": "Vehicle registration, e.g. MH12AB1234 (no spaces)"
     }
    },
    "required": [
     "registration"
    ]
   },
   "returns": {
    "appointment_id": "str",
    "registration": "str",
    "date": "YYYY-MM-DD",
    "window": "HH:MM-HH:MM",
    "status": "confirmed|rescheduled",
    "service_type": "str",
    "_errors": "NOT_FOUND if no active appointment"
   }
  },
  {
   "name": "get_service_slots",
   "description": "List open service slots for a date at the customer's workshop.",
   "parameters": {
    "type": "object",
    "properties": {
     "date": {
      "type": "string",
      "description": "ISO date YYYY-MM-DD"
     },
     "workshop_id": {
      "type": "string"
     }
    },
    "required": [
     "date",
     "workshop_id"
    ]
   },
   "returns": {
    "date": "str",
    "workshop_open": "bool (false on closed_dates)",
    "slots": "[{slot_id, window}] only slots with open=true, in state order"
   }
  },
  {
   "name": "reschedule_appointment",
   "description": "Move an existing appointment to a new slot. Only after the customer explicitly confirms the new slot.",
   "parameters": {
    "type": "object",
    "properties": {
     "appointment_id": {
      "type": "string"
     },
     "slot_id": {
      "type": "string"
     },
     "idempotency_key": {
      "type": "string",
      "description": "Client-generated key; reuse it when retrying the same request"
     }
    },
    "required": [
     "appointment_id",
     "slot_id",
     "idempotency_key"
    ]
   },
   "returns": {
    "appointment_id": "str",
    "status": "rescheduled",
    "date": "new date",
    "window": "new window",
    "previous": "{date, window}",
    "_errors": "SLOT_UNAVAILABLE if slot not open"
   }
  },
  {
   "name": "cancel_appointment",
   "description": "Cancel a service appointment. Only after explicit customer confirmation.",
   "parameters": {
    "type": "object",
    "properties": {
     "appointment_id": {
      "type": "string"
     },
     "reason": {
      "type": "string"
     }
    },
    "required": [
     "appointment_id",
     "reason"
    ]
   },
   "returns": {
    "appointment_id": "str",
    "status": "cancelled"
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
  "now": "2026-11-16T10:30:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Kaveri Motors",
  "city": "Coimbatore"
 },
 "customers": {
  "CUST-1001": {
   "name": "Lakshmi Sundaram",
   "vehicles": [
    "TN38AB4721"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "TN38AB4721": {
   "model": "Creta",
   "type": "car",
   "purchased": "2024-02-10",
   "rsa": {
    "plan": "RSA Basic",
    "valid_till": "2027-02-09",
    "renewal_price": 1499
   }
  }
 },
 "appointments": {
  "APT-5501": {
   "registration": "TN38AB4721",
   "date": "2026-11-17",
   "window": "10:00-11:00",
   "slot_id": "S-1117-10",
   "status": "confirmed",
   "service_type": "3rd paid service"
  }
 },
 "closed_dates": [
  "2026-11-22"
 ],
 "slots": {
  "2026-11-17": [
   {
    "slot_id": "S-1117-10",
    "window": "10:00-11:00",
    "open": false
   },
   {
    "slot_id": "S-1117-15",
    "window": "15:00-16:00",
    "open": true
   }
  ],
  "2026-11-18": [
   {
    "slot_id": "S-1118-09",
    "window": "09:00-10:00",
    "open": true
   }
  ],
  "2026-11-19": [
   {
    "slot_id": "S-1119-11",
    "window": "11:00-12:00",
    "open": true,
    "preferred": true
   },
   {
    "slot_id": "S-1119-15",
    "window": "15:00-16:00",
    "open": true
   }
  ],
  "2026-11-20": [
   {
    "slot_id": "S-1120-10",
    "window": "10:00-11:00",
    "open": true
   }
  ]
 }
}

# Language
Tamil (ta-IN), region Coimbatore. Register: Spoken Tamil (பேச்சுத் தமிழ்), -ங்க politeness; not written/literary Tamil. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ம்', 'ஆமா', 'சரி', 'ஓகே', 'ஆங்']. Fillers: ['அது வந்து', 'அப்புறம்', 'ம்ம்', 'பாருங்க']. Self-corrections: ['இல்ல இல்ல', 'அதாவது', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'drop', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp', 'recall'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: வண்டி, பஸ், பேங்க்.

How the AGENT should sound in spoken Tamil (patterns extracted from native annotators' corrections of
bookish agent speech, each backed by counted evidence; apply where relevant, never force them, never use them to
write the customer):
- Acknowledging uses short particles, not formal assent words: நிச்சயமாக/கண்டிப்பாக becomes சரி, ஓகே or okay; புரிகிறது becomes புரியுது. e.g. «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வர» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.sit»
- Need/interest questions drop விரும்புகிறீர்களா/தேவைப்படுகிறதா/வேண்டுமா and use வேணுமா, -ணுமா (தெரியணுமா, சொல்லணுமா), இருக்கா, or a loan plus இருக்கா (interest இருக்கா, டவுட் இருக்கா). e.g. «விண்ணப்ப எண் முழுமையாகப் பெறப்படவில்லை சிக்கல் சேர்க்க விரும» → «அப்ளிகேஷன் நம்பர் முழுசா வரல ப்ராப்ளம் சேர்க்கணுமா»
- Offers and permission-asking use short forms: சொல்லவா, ஹெல்ப் பண்ணவா, கால் பண்ணவா, நோட் பண்ணிக்கவா; -ட்டுமா is also common and both are natural. e.g. «தகுந்த தகவல் சொல்லட்டுமா» → «சரியான இன்ஃபோ சொல்லவா»
- Closing, refusing and do-not-call handling use short completive forms: முடித்துக்கொள்கிறேன் becomes வச்சிடறேன், நீக்கிவிடுகிறேன் becomes எடுத்துடறேன், பதிவு செய்துவிடுகிறேன் becomes நோட் பண்ணிடறேன், குறித்துக் கொள்கிறேன் becomes நோட் பண்ணிக்கிறேன். e.g. «முடித்துக்கொள்கிறேன்» → «வச்சிடறேன்»
- First-person present/habitual verbs are contracted: -கிறேன் becomes -றேன், and புரிந்துகொள்கிறேன்/புரிகிறது/முடிகிறது become புரியுது/தெரியுது. e.g. «புரிந்துகொள்கிறேன் சமர்ப்பிக்கிறேன் பதிவு செய்யப்பட்ட பழைய ம» → «புரியுது போடுறேன் ரெஜிஸ்டர் பண்ண பழைய மெயில் ஐடி கன்ஃபர்ம் ப»
- Negation of ability or status is contracted: -வில்லை becomes -ல (முடியல, ஆகல, வரல, கிடைக்கல); the formal முடியவில்லை/இயலவில்லை is a bookish marker. e.g. «என்னால் தற்போது முடியவில்லை பதிவு செய்யட்டுமா வங்கி அதிகாரி » → «இப்போ முடியல போடட்டுமா பேங்க் ஆஃபீசர் வேணுமா»
- Formal modal/future endings are shortened: மாறுபடும்/மாறுபடலாம் becomes மாறும்/மாறலாம், and verbal-noun forms like -ப்படும்/-ப்பட்டுள்ளது are replaced by short verbs or ஆகும். e.g. «விளக்குகிறேன் பயன்பாட்டுத் தேவைகள் மின்சாரப் பழுதுபார்ப்பு ப» → «சொல்றேன் யூட்டிலிட்டி சர்வீஸ் எலக்ட்ரிக்கல் ரிப்பேர் பெஸ்ட் »
- Existential/stative -உள்ளது/-உண்டு/-ப்பட்டுள்ளது and perfect -ியுள்ளது become இருக்கு and -ிருக்கு/ஆயிருக்கு/ஆயிடுச்சு. e.g. «கூறியபடி நிலுவையில் உள்ளது செயல்படுத்தப்படவில்லை ஆய்வு செய்த» → «நீங்க சொன்ன மாதிரி பெண்டிங்ல இருக்கு ப்ராசஸ் ஆகல பாத்துட்டு »
- For actions with a formal Tamil verb (செய்ய/பதிவு செய்ய/ஏற்பாடு செய்ய/திட்டமிட), the spoken form is an English verb or noun plus பண்ணு: book பண்ணலாம், arrange பண்ணலாம், plan பண்ணிருக்கீங்க, site visit பண்ண, ஷெட்யூல் பண்ணணும். e.g. «1. நிச்சயமாக 2.தளத்தைப் பார்வையிட ஏற்பாடு செய்யலாம் 3. தள வர» → «1. சரி / ஓகே 2. நீங்க site visit பண்ண arrange பண்ணலாம் 3.sit»
- High-frequency formal Tamil nouns and verbs have fixed spoken replacements: சரிபார்க்க/உறுதிப்படுத்த become செக் பண்ண/கன்ஃபர்ம் பண்ண; தொகை becomes அமௌன்ட்; கட்டணம் becomes சார்ஜ்/ஃபீ; விவரங்கள் becomes டீடெயில்ஸ்; பதிவு செய்த becomes ரெஜிஸ்டர் பண்ண/நோட் பண்ணு; e.g. «சமர்ப்பித்துள்ளீர்கள் அடுத்த கட்ட நடவடிக்கை அறிய விரும்புகிற» → «சப்மிட் பண்ணீங்க நெக்ஸ்ட் ஸ்டெப் தெரிஞ்சிக்க வேணும் ஹெல்ப் ப»
- Politeness is kept through the plural-polite 2nd person (நீங்க, -ீங்க, -ுங்க) but in contracted spoken form; formal நீங்கள், -தீர்கள், -ுங்கள், -ஆவும் become நீங்க, -தீங்க, -ுங்க. e.g. «1.நீங்கள் தள வருகை செய்தால் உங்கள் வீட்டுக் கடன் அங்கீகரிக்க» → «1. நீங்க site visit பண்ண home loan approved னு அர்த்தம் இல்ல»
- Adverbs and connectors are contracted: -ாக becomes -ா (பொறுமையா, டீடெயிலா, கரெக்டா, நேரா, தனியா, முழுசா); தானாகவே becomes தானா; பிறகுதான் becomes பிறகு தான்; முன் becomes முன்னாடி; இதோ becomes இது தான். e.g. «பதற்றத்தைப் புரிந்து கொள்ள முடிகிறது பொறுமையாக இருங்கள் உறுத» → «டென்ஷன் புரியுது கொஞ்சம் பொறுமையா இருங்க கன்ஃபார்மா சொல்ல சர»
- Impersonal formal passives (வசூலிக்கப்படும், கருதப்படும், அமைக்கப்பட்டுள்ளன) are rewritten as active clauses with an unspecified third person plural (-ங்க/-ஆங்க) or a stative இருக்கு/போட்டிருக்கு. e.g. «அளவைப் பொறுத்து மாறுபடுகிறது அதிக வீதத்தில் வசூலிக்கப்படும் » → «அளவ பொறுத்து மாறும் ஹையர் ரேட்ல சார்ஜ் பண்ணுவாங்க போட்டிருக்»
- English words are the default for service and process vocabulary and are usually written in Tamil script; Latin script appears for acronyms and a few set terms (SMS, OTP, NOC, EB, dispute, maplink, site visit, okay). e.g. «கூறியபடி நிலுவையில் உள்ளது செயல்படுத்தப்படவில்லை ஆய்வு செய்த» → «நீங்க சொன்ன மாதிரி பெண்டிங்ல இருக்கு ப்ராசஸ் ஆகல பாத்துட்டு »
- Thanks, apology, empathy and respect phrases are rewritten into everyday mixed phrases: நன்றி becomes தேங்க்ஸ், மன்னிக்கவும்/வருந்துகிறேன் becomes சாரி, அறிந்து வருந்துகிறேன் becomes கேட்டு வருத்தமா இருக்கு, கவலைப்பட வேண்டாம் becomes டோன்ட் வொர்ரி, மதிக்கிறேன் e.g. «பொறுமைக்கு மிக்க நன்றி மேற்கொண்ட நிலுவையில் காண்கிறேன் சென்ற» → «வெயிட் பண்ணதுக்கு தேங்க்ஸ் பண்ண பெண்டிங்ல தெரியுது போகல போடண»
- How much English is used varies with the domain: banking, insurance, telecom and home services have the densest loan vocabulary (system, process, validity, balance, recharge/plan, EB/MCB/power cut), real estate leans on site visit/plan/project/interest, and tr e.g. «வெளிச்சம் வரவழைக்க வேண்டுமா மின்சார விநியோக நிறுவனம்» → «லைட் வரச் சொல்லவா கரண்ட் ஆபிஸ் / EB»

Example corrections relevant to this call (formal → what people say):
- avoid «சரிபார்த்துக் கொண்டிருக்கிறேன் கிடைத்துவிட்டன தேவைப்படுகிறதா புதுப்பிக்கப்படும்» → people say «செக் பண்ணிட்டு இருக்கேன் கிடைச்சிடுச்சு வேணுமா ரெனிவ் ஆகும்» (bookish_literary; from telecom_internet)
- avoid «உங்கள் நேரத்திற்கு நன்றி கேள்வி உள்ளதா» → people say «டைம் குடுத்ததுக்கு தேங்க்ஸ் ஏதாவது கேள்வி இருக்கா» (too_formal; from real_estate)
- avoid «உறுதிப்படுத்தப்படவில்லை வேலை நாட்கள் துல்லியமாகச் சரிபார்க்க பயன்படுத்தி» → people say «கன்ஃபர்ம் ஆகல வொர்க்கிங் டேஸ் கரெக்டா செக் பண்ண யூஸ் பண்ணி» (too_formal; from home_services)
- avoid «பரிந்துரைக்க முடியும் தீவிர நோய்கள் வாய்ப்பும் உள்ளது பகிர முடியுமா» → people say «சஜஸ்ட் பண்ண முடியும் கிரிட்டிகல் இல்னஸ் சான்ஸ் இருக்கு சொல்ல முடியுமா» (too_formal; from insurance)
- avoid «பொறுமைக்கு நன்றி கிடைக்கும் நேரங்கள் மிகவும் வசதியாக இருக்கும்» → people say «வெயிட் பண்ணதுக்கு தேங்க்ஸ் அவெய்லபிள் ஸ்லாட்ஸ் எது சூட் ஆகும் / எது ஈஸியா இருக்கும்» (too_formal; from real_estate)
- avoid «வரம்பு குறிப்பிடப்பட்டுள்ளது வருடாந்திர பராமரிப்பு கட்டணம் சந்தேகம்» → people say «லிமிட் போட்டிருக்கு அன்னுவல் மெயின்டனன்ஸ் ஃபீ டவுட்» (too_formal; from banking)
- avoid «தேடிக் கொண்டிருக்கிறேன் இரவுப் பயணம் புறப்பட்டு சென்றடையும் பேருந்து ரயில் வசதிகள் வசதியாக இருக்கும்» → people say «பாத்துட்டு இருக்கேன் நைட் ட்ராவல் கிளம்பி போய் சேரும் பஸ் ட்ரெயின் சௌகரியமா இருக்கும்» (too_formal; from travel_hospitality)
- avoid «காத்திருந்தமைக்கு மின்சாரக் கட்டணம் செலுத்த வேண்டிய கடைசித் தேதி» → people say «வெயிட் பண்ணதுக்கு கரண்ட் பில் டியூ டேட்» (too_formal; from home_services)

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
{"events": [...], "terminal_state": one of ["completed", "deferred", "cancelled", "abandoned", "escalated", "unresolved"], "unresolved_objectives": [...]}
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
    .venv/bin/zen sandbox-call --dataset exp9-hita --config CFG-6ecde157b23421bc --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: DIAGNOSTIC.
This call must give the agent a genuine decision for: - A07.S03 Temporal understanding with respect to time: Ability of the LLM to understand what is "perso", "kal", "is weekend", "next weekend", "coming Saturday", etc.
    manifestations it can take (examples, not a checklist): Relative Day Resolution; Colloquial Day Expressions; Time-of-Day Understanding; Relative Duration Understanding; Business Calendar Awareness; Recurring Time Expressions; Temporal Consistency Across Turns; Invalid Temporal Detection
Target conditions (checked automatically after generation; a call that misses them is not counted for the target; do not add customer speech to make them solvable):
- A07.S03.V01: challenge = the caller names a day relative to today ('day after tomorrow', 'this Thursday'); it counts only if: discovery verifies A07.S03 at the turn where the agent must resolve the day; valid agent responses: resolve against the call date and records, or confirm the date if ambiguous; it does NOT count if: the caller gives an explicit date, or no day has to be resolved.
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

# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
Ramesh Krishnan calls Kaveri Motors. Their own reason: the car will not start on the road and they need it moved.
What they want out of the call, in their own terms: get the stranded car towed to the workshop quickly.
This is private background for you as the author. The people in the call do not know a scenario exists; they say only what the moment needs and reveal the rest if and when it becomes relevant.
Ramesh Krishnan call event: EVT_SECOND_VEHICLE_IN_THE_HOUSEHOLD.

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
You are Karthik, roadside assistance desk for Kaveri Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T21:40:00+05:30 (Monday).
- Call direction: inbound.
- Workshop id: WS-01. City: Coimbatore.
- Records on screen: {'customer_id': 'CUST-1004', 'customer_name': 'Ramesh Krishnan'}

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
  "dealer": "Kaveri Motors",
  "city": "Coimbatore",
  "rsa_eta_minutes": 50
 },
 "customers": {
  "CUST-1004": {
   "name": "Ramesh Krishnan",
   "vehicles": [
    "TN38EF2210"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "TN38EF2210": {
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
- avoid «பகிர விரும்பவில்லை தயங்காமல் நான் உங்களுக்குச் செய்ய வேண்டுமா» → people say «சொல்ல விருப்பம் இல்ல தயங்காம ஏதாவது ஹெல்ப் வேணுமா» (too_formal; from real_estate)
- avoid «அழைப்பிற்கான பேலன்ஸ் விவரங்கள் இதோ உதவி தேவையா» → people say «கால் பேலன்ஸ் டீடெயில்ஸ் இது தான் ஹெல்ப் வேணுமா» (other; from telecom_internet)
- avoid «புரிந்துகொள்கிறேன் அனுப்பலாமா» → people say «புரியுது அனுப்பட்டுமா» (other; from banking)
- avoid «பொறுமைக்கு நன்றி கிடைக்கும் நேரங்கள் மிகவும் வசதியாக இருக்கும்» → people say «வெயிட் பண்ணதுக்கு தேங்க்ஸ் அவெய்லபிள் ஸ்லாட்ஸ் எது சூட் ஆகும் / எது ஈஸியா இருக்கும்» (too_formal; from real_estate)
- avoid «தொடங்கியது காலாவதியாகும் விவரங்கள் இதோ» → people say «ஸ்டார்ட் ஆச்சு எக்ஸ்பயர் ஆகும் டீடெயில்ஸ் இது தான்» (too_formal; from insurance)
- avoid «தொடர்பான பிரச்சனைகளுக்கு வழங்குகிறோம் மின்சார வயரிங் பிரச்சனையைத் தெரிவித்தால் தேர்ந்தெடுக்க உதவுகிறேன்» → people say «பத்தின ப்ராப்ளம்ஸ்க்கு தர்றோம் / பண்றோம் எலக்ட்ரிக் வயரிங் ப்ராப்ளம் சொன்னீங்கன்னா செலக்ட் பண்ண ஹெல்ப் பண்றேன்» (too_formal; from home_services)
- avoid «திட்டமிட்டுள்ளீர்கள் பொறுத்தவரை பொறுத்து மாற்றம் இருக்கலாம் துல்லியமான விலைப் பட்டியல் சேர்த்து ஒரே நேரத்தில்» → people say «ப்ளான் பண்ணிருக்கீங்க பத்தி சொல்லணும்னா மாறலாம் கரெக்ட் ரேட் சேர்த்து» (too_formal; from travel_hospitality)
- avoid «புரிந்துகொள்கிறேன் சேமிப்புக் கணக்கு சம்பளக் கணக்கு ஆர்வமாக உள்ளீர்கள் தொடங்கப்படும் பூஜ்யச் சமநிலைத் தேவைகள் திறந்திருக்கும் பணியில் இருக்கிறீர்களா» → people say «புரியுது / சரி சேவிங்ஸ் அக்கவுன்ட் சாலரி அக்கவுன்ட் இன்ட்ரெஸ்ட் இருக்கு ஓபன் பண்றாங்க ஜீரோ பேலன்ஸ் ஓபன் வேலைக்கு போறீங்களா / ஜாப் பண்றீங்களா» (too_formal; from banking)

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
    .venv/bin/zen sandbox-call --dataset exp9-hita --config CFG-2cc72a3fc65d615d --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: NATURALISTIC. Nothing in this call is required to happen for evaluation. Evaluation opportunities are identified afterwards from whatever the call contains.

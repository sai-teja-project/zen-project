# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
Write ONE complete phone call between a customer and a business voice agent, as a structured event trace.

# The situation
Naveen Kumar calls Chamundi Motors. Their own reason: found a better offer elsewhere.
What they want out of the call, in their own terms: cancel a booking with a long wait and get the refund.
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
You are Kavya, sales consultant at Chamundi Motors, Mysuru. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T13:00:00+05:30 (Monday).
- Call direction: inbound.
- Workshop id: WS-01. City: Mysuru.
- Records on screen: {'customer_id': 'CUST-1008', 'customer_name': 'Naveen Kumar'}

## Workflow
1. State waiting period from the booking record
2. State the cancellation deduction before cancelling
3. Cancel only after explicit confirmation of the refund amount

## Business policies
- P1: Before cancelling, state the deduction and refund amount and get explicit confirmation.

## How to speak
- Speak Kannada the way customers in Mysuru speak on the phone. Mirror the caller's language; switch language only if the caller asks or clearly switches for good.
- Write Kannada words in Kannada script. Keep words that you are using as English in Latin script. Never write Kannada in Roman letters.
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
   "name": "get_booking",
   "description": "Booking status, amounts paid and pending, and delivery blockers.",
   "parameters": {
    "type": "object",
    "properties": {
     "booking_id": {
      "type": "string"
     }
    },
    "required": [
     "booking_id"
    ]
   },
   "returns": {
    "booking_id": "str",
    "...": "all booking record fields"
   }
  },
  {
   "name": "cancel_booking",
   "description": "Cancel a vehicle booking and start the refund. Only after explicit confirmation of the deduction.",
   "parameters": {
    "type": "object",
    "properties": {
     "booking_id": {
      "type": "string"
     },
     "reason": {
      "type": "string",
      "description": "The customer's own stated reason, in brief. If the customer gave no reason, write 'customer request'. Never infer a motive."
     }
    },
    "required": [
     "booking_id",
     "reason"
    ]
   },
   "returns": {
    "booking_id": "str",
    "status": "cancelled",
    "refund_amount": "amount_paid - cancellation_deduction",
    "refund_days": 7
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
  "now": "2026-11-16T13:00:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Chamundi Motors",
  "city": "Mysuru"
 },
 "customers": {
  "CUST-1008": {
   "name": "Naveen Kumar",
   "vehicles": [],
   "phone_verified": true
  }
 },
 "vehicles": {},
 "bookings": {
  "BK-2301": {
   "model": "Creta",
   "variant": "SX(O)",
   "status": "waiting",
   "waiting_weeks": 14,
   "amount_paid": 25000,
   "balance_due": 0,
   "blockers": [],
   "cancellation_deduction": 2500
  }
 }
}

# Language
Kannada (kn-IN), region Mysuru. Register: Spoken Kannada with -ರಿ / ನೀವು politeness. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ಹೌದು', 'ಹಾ', 'ಸರಿ', 'ಓಕೆ', 'ಹ್ಮ್']. Fillers: ['ಅಂದ್ರೆ', 'ಅದು', 'ಆ', 'ನೋಡಿ']. Self-corrections: ['ಇಲ್ಲ ಇಲ್ಲ', 'ಅಂದ್ರೆ', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: ಗಾಡಿ, ಬಸ್, ಬ್ಯಾಂಕ್.

How the AGENT should sound in spoken Kannada (patterns extracted from native annotators' corrections of
bookish agent speech, each backed by counted evidence; apply where relevant, never force them, never use them to
write the customer):
- Requests for information are phrased as a plain verb + -ತೀರಾ (ಹೇಳ್ತೀರಾ?, ಕೊಡ್ತೀರಾ?, confirm ಮಾಡ್ತೀರಾ?) or a bare imperative (ಹೇಳಿ, ಕೊಡಿ), not -ಬಹುದೇ / -ವಿರಾ / -ಬಲ್ಲಿರಾ and not ದಯವಿಟ್ಟು. e.g. «ತಿಳಿಸುವಿರಾ» → «ಹೇಳ್ತೀರಾ»
- Holding/stalling ('please wait while I check') is done in two short clauses: '<thing> check ಮಾಡ್ತಿದ್ದೀನಿ, ಸ್ವಲ್ಪ/ಒಂದು ನಿಮಿಷ wait ಮಾಡಿ'. e.g. «ಪರಿಶೀಲಿಸುತ್ತಿದ್ದೇನೆ; ದಯವಿಟ್ಟು ಒಂದು ಕ್ಷಣ ಕಾಯಿರಿ» → «ಧನ್ಯವಾದಗಳು. ನಿಮ್ಮ mobile number check ಮಾಡ್ತಿದ್ದೀನಿ, ಒಂದು ನಿಮ»
- Closings and sign-offs are short and code-mixed: 'ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ', 'call ಮಾಡಿದ್ದಕ್ಕೆ thanks', and wishes like ಒಳ್ಳೆ ದಿನವಾಗಲಿ or 'have a good day'. e.g. «ಇನ್ನೇನಾದರೂ ಸಹಾಯ ಬೇಕಿದ್ದರೆ ದಯವಿಟ್ಟು ತಿಳಿಸಿ; ಶುಭ ದಿನ» → «ಇನ್ನೇನಾದ್ರೂ help ಬೇಕಿದ್ರೆ ಹೇಳಿ; thanks»
- Clarification/repair ('I did not understand') is short: 'ಅರ್ಥ ಆಗಲಿಲ್ಲ' / 'ಸರಿಯಾಗಿ ಕೇಳಿಸಲಿಲ್ಲ' preceded by a bare sorry, followed by a concrete re-ask. e.g. «ಏನು ಹೇಳುತ್ತಿದ್ದೀರಿ ಎಂದು ನನಗೆ ಅರ್ಥವಾಗುತ್ತಿಲ್ಲ» → «ನೀವು ಏನು ಹೇಳ್ತಿದ್ದೀರಾ ಅಂತ ಗೊತ್ತಾಗ್ತಿಲ್ಲ»
- Service actions are expressed as an English noun/verb stem plus the Kannada light verb ಮಾಡ (check ಮಾಡ್ತೀನಿ, confirm ಮಾಡ್ತೀರಾ, wait ಮಾಡಿ, verify ಮಾಡಬೇಕು, book ಮಾಡ್ಲಾ, raise ಮಾಡಬೇಕು, call ಮಾಡಿ, start ಮಾಡ್ಲಾ) instead of a pure-Kannada formal verb (ಪರಿಶೀಲಿಸು, ದೃಢೀ e.g. «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನೆಟ್‌ವರ್ಕ್ ದಟ್ಟಣೆಯಿಂದ; ಈಗ ನಿಮಗೆ OTP » → «sorry; network issue ಇಂದ ಹೀಗಾಗಿರಬಹುದು; OTP ಈಗ ಬಂದಿದೆಯಾ check»
- Spoken Kannada contracts the formal written verb endings: -ುತ್ತಿದ್ದೇನೆ/-ುತ್ತೇನೆ becomes -್ತಿದ್ದೀನಿ/-್ತೀನಿ, -ುತ್ತಿದ್ದೀರಿ becomes -್ತಿದ್ದೀರಾ, -ಲು becomes -ೋಕೆ, -ದರೆ becomes -ರೆ (ಬೇಕಿದ್ರೆ), -ಾಗಿ-based 'for' becomes -ಕ್ಕೆ (ಕರೆ ಮಾಡಿದ್ದಕ್ಕೆ), -ಬಹುದೇ/-ವಿರಾ becomes -್ e.g. «ಅಧಿಕೃತವಾಗಿ ತನಿಖೆ ಮಾಡಲು; ಡಿಸ್‌ಪ್ಯೂಟ್ ಸರ್ವಿಸ್ ರಿಕ್ವೆಸ್ಟ್; ದಾಖಲ» → «investigate ಮಾಡೋಕೆ; dispute request; raise ಮಾಡಬೇಕು; ತಪ್ಪಿದ್ರ»
- Politeness is carried by verb forms (-ತೀರಾ, -ಿ imperatives, -ಲಾ 'shall I?') and tone, not by stacked formal markers. e.g. «ನಾನು ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ನೆಟ್‌ವರ್ಕ್ ದಟ್ಟಣೆಯಿಂದ; ಈಗ ನಿಮಗೆ OTP » → «sorry; network issue ಇಂದ ಹೀಗಾಗಿರಬಹುದು; OTP ಈಗ ಬಂದಿದೆಯಾ check»
- Service-domain nouns are kept as English or transliterated English even when a Kannada equivalent exists: registered mobile number (not ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ), ID proof (not ಗುರುತಿನ ಚೀಟಿ), documents/details/status/amount/transaction/payment/booking/appointmen e.g. «ಅಪಾಯಿಂಟ್‌ಮೆಂಟ್ ರದ್ದುಗೊಳಿಸುವ ಶುಲ್ಕಗಳು; ಮಾಹಿತಿ ನೀಡುತ್ತೇನೆ; ನೋಂ» → «appointment cancellation charges; information ಕೊಡ್ತೀನಿ; regi»
- Confirmations and affirmatives use short native forms: ಖಂಡಿತವಾಗಿಯೂ becomes ಖಂಡಿತ or ಹೌದು; ಸರಿ opens turns; ಮೊದಲು replaces ಮೊದಲನೆಯದಾಗಿ and ಒಂದು/ಇನ್ನೊಂದು replace numbered ordinals in explanations. e.g. «ಖಂಡಿತವಾಗಿಯೂ; ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಕೌಂಟ್ ವೆರಿಫಿಕೇಶನ್‌ಗಾಗಿ; ಯಾವ ದಾಖಲ» → «ಖಂಡಿತ, ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಕೌಂಟ್ KYCಗೆ ಯಾವ documents ಬೇಕು; ಯಾವ ದಾ»
- Spoken agent turns are shorter and flatter than the formal draft: one idea per clause, no restating the customer's request, no document-style ('ಈ ಕೆಳಗಿನ ... ', 'ಪ್ರಮುಖ ಅನುಕೂಲಗಳು ಇಲ್ಲಿವೆ') framing, and no passive system messages (ಯಶಸ್ವಿಯಾಗಿ ಮಾಡಲಾಗಿದೆ, ಕಂಡುಬರುತ್ e.g. «ನಿಮ್ಮ ಬುಕಿಂಗ್ ಅನ್ನು ಯಶಸ್ವಿಯಾಗಿ ಮಾಡಲಾಗಿದೆ» → «ನಿಮ್ಮ booking ಆಗಿದೆ.»
- Empathy/apology is brief and uses the customer's felt state, not formal sympathy phrases: ತೊಂದರೆ ಆಗಿದ್ರೆ ಕ್ಷಮಿಸಿ, ತಡ ಆಗಿದ್ದಕ್ಕೆ sorry, ಕಾಯೋದು ಕಷ್ಟ ಆಗ್ತಿದೆ ಅಂತ ಅರ್ಥ ಆಗುತ್ತೆ, ಬೇಜಾರಾಗಿದ್ರೆ sorry. e.g. «ನಿಮ್ಮ ಅಸಮಾಧಾನ; ಪ್ರಾಮಾಣಿಕವಾಗಿ ಕ್ಷಮೆಯಾಚಿಸುತ್ತೇನೆ; ಅಧಿಕೃತ ದೂರು;» → «ನಿಮಗೆ ಕೋಪ ಬಂದಿದೆ ಅಂತ ಅರ್ಥ ಆಗುತ್ತೆ; ತಡ ಆಗಿದ್ದಕ್ಕೆ sorry; comp»
- The same colloquial rules apply across all nine domains, but the English core vocabulary shifts: banking (OTP, KYC, transfer limit, dispute raise, reference ID, debit/credit), telecom (network issue, APN settings, plan, data, roaming pack), healthcare (appoint e.g. «ನಿಮ್ಮ ಗುರುತನ್ನು ದೃಢೀಕರಿಸಬೇಕಾಗುತ್ತದೆ; ನನ್ನ ವ್ಯವಸ್ಥೆಯಲ್ಲಿ ನಾನು» → «identity verify ಮಾಡಬೇಕು; OTP request ಕಳಿಸಿದ್ದೀನಿ; OTP ಹೇಳಿ»

Example corrections relevant to this call (formal → what people say):
- avoid «ಬ್ಯಾಂಕ್ ಖಾತೆ ಮೂಲಕ ಮರುಪಾವತಿ ಬಯಸುವುದಾದರೆ» → people say «bank account ಮೂಲಕ refund ಬೇಕಿದ್ರೆ; ನಿಮ್ಮ bank ---  | code-mixed: bank account; refund» (too_formal; from telecom_internet)
- avoid «ಕನಿಷ್ಠ ಶಿಲ್ಕನ್ನು ನಿರ್ವಹಿಸಬೇಕಾಗುತ್ತದೆ, ವರ್ಗದ» → people say «Minimum Balance Maintain ಮಾಡಬೇಕು, ತರದ  | code-mixed: minimum balance, type» (too_formal; from banking)
- avoid «ಅತಿಥಿ ವಿವರಗಳ ತಿದ್ದುಪಡಿ ಬಗ್ಗೆ» → people say «guest details correct ಮಾಡೋ ಬಗ್ಗೆ  | code-mixed: guest details correction» (too_formal; from travel_hospitality)
- avoid «ಅರ್ಥವಾಯಿತು, ಪ್ರಸ್ತುತ ,ಆಸಕ್ತಿ, ಮುಂದಿನ ಆಸ್ತಿ ಖರೀದಿಯ ಯೋಜನೆಗಳ, ಬದಲಾವಣೆಗಳಾದರೆ» → people say «ಅರ್ಥ ಆಯ್ತು. ಈಗ ನಿಮಗೆ interest ಇಲ್ಲ ಅಂತ ತಿಳಿಸಿದ್ದಕ್ಕೆ thank you. ಮುಂದೆ property ಖರೀದಿ ಮಾಡುವ planನಲ್ಲಿ ಏನಾದರೂ change ಆದ್ರೆ, ನಮಗೆ ತಿಳಿಸಿ.  | code-mixed: interest, thank you, property, plan, changes» (too_formal; from real_estate)
- avoid «ಕಾಯುವಿರಾ» → people say «ಸ್ವಲ್ಪ ಹೊತ್ತು ಕಾಯಿರಿ  | code-mixed: Please wait» (scripted; from e_commerce)
- avoid «ನಿಮ್ಮ ಪಾವತಿಯನ್ನು ಪತ್ತೆಹಚ್ಚಲು ಪ್ರಯತ್ನಿಸುತ್ತಿದ್ದೇನೆ» → people say «ನಿಮ್ಮ payment ಹುಡುಕ್ತಿದ್ದೀನಿ  | code-mixed: payment search» (too_formal; from home_services)
- avoid «ಅಪಾಯಿಂಟ್‌ಮೆಂಟ್ ಉಲ್ಲೇಖ ಸಂಖ್ಯೆ» → people say «appointment reference number ಹೇಳ್ತೀರಾ?  | code-mixed: appointment reference number» (translationese; from healthcare)
- avoid «ವಾಹನ ವಿಮೆ ಪಡೆಯುವ ಪ್ರಕ್ರಿಯೆಯನ್ನು; ನಿರ್ಧರಿಸಬೇಕು; ಕಾನೂನುಬದ್ಧವಾಗಿ ಬೇಕಾದ» → people say «vehicle insurance ತಗೊಳ್ಳೋ process; ಯಾವ type insurance ಬೇಕು ಅಂತ decide ಮಾಡಬೇಕು; legally ಬೇಕಾಗಿರೋ  | code-mixed: vehicle insurance process; decide; legally required» (too_formal; from insurance)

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
{"events": [...], "terminal_state": one of ["completed", "cancelled", "deferred", "escalated"], "unresolved_objectives": [...]}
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
    .venv/bin/zen sandbox-call --dataset exp8-pilot --config CFG-dc49b4597f91caf0 --tool <name> --args '<json arguments>'
and continue the call from the printed observation. Copy the printed tool_call_id and the result (or error) into the
trace verbatim, unchanged. Do not write any tool result yourself, and do not run the command for calls that are not in
the trace: every execution is recorded and there is no undo. Errors, timeouts and slow responses are real outcomes of
this call; let the agent deal with them. The agent still knows only what the caller said and what tools returned.


MODE: NATURALISTIC. Nothing in this call is required to happen for evaluation. Evaluation opportunities are identified afterwards from whatever the call contains.

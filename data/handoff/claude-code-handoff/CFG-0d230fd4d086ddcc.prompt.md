# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
You are writing ONE complete, realistic reference phone call for a voice-agent benchmark. You author every
participant, but each participant knows only what it legitimately knows.

## The four perspectives and their information boundaries
1. CUSTOMER — knows their own goal, facts and feelings ({"objective": "Take delivery on a chosen date", "secondary": [], "goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "brief", "decision_confidence": "undecided", "time_pressure": "medium", "emotional_state": "angry", "interruption_tendency": "high", "code_mixing_style": "light", "willingness_to_follow": "cooperative", "needs_to_consult": "none", "misconception": "expects_corporate_discount", "name": "Lakshmi Sundaram"}). Reacts ONLY to agent speech that
   was actually delivered (playback), never to text that was cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives: STT finals (possibly wrong), partials, background
   speech, silence/no-input, barge-ins. STT errors must follow realistic recognition mechanisms for this language
   ({"negation_tokens": ["வேண்டாம்", "இல்ல", "வேணாம்", "மாட்டேன்"], "affirmation_tokens": ["ஆமா", "சரி"], "number_confusions": [["ரெண்டு லட்சம்", "2,000"], ["பதினாலு", "நாப்பது"], ["எழுபது", "பதினேழு"]], "phonetic_pairs": [["மாத்தணும்", "மாத்தினோம்"], ["வேணாம்", "வேணும்"]], "segmentation_examples": [], "code_switch_errors": [["brake pad", "பிரேக் பேட்"]]}) and the acoustic conditions. A recognition error is not a script choice.
3. AGENT — sees ONLY: its system prompt (below), agent-visible STT finals, runtime events and tool results.
   It never sees `reference_text`, background speech, customer state or anything evaluator-only. If STT
   corrupted an utterance, the agent works from the corrupted text plus legitimate context.
4. BUSINESS ENVIRONMENT — tools behave exactly as specified below. You propose tool results; they will be
   replayed against a deterministic sandbox and the trace is REJECTED if any result or state change differs.
   Configured faults: none (all tools behave normally). A fault applies to the first call of that tool only.

## Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Divya, delivery coordinator at Kaveri Motors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T15:00:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Coimbatore.
- Records on screen: {'customer_id': 'CUST-1006', 'customer_name': 'Lakshmi Sundaram', 'registered_vehicles': [], 'bookings': {'BK-2201': {'model': 'Creta', 'variant': 'SX', 'status': 'allocated'}}}

## Workflow
1. Check booking blockers
2. Explain each blocker with amounts
3. Do not promise a date while blockers remain
4. Offer to resend the payment link

## Business policies
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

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
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.
AGENT_PROMPT>>>

## Tools (JSON schemas, return fields and deterministic rules)
In tool_result you may omit fields, but every field you write must equal what the rules produce.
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
       "complaint_ack"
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

## Initial business state (authoritative; the agent only knows what its records/tools reveal)
{
 "context": {
  "now": "2026-11-16T15:00:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Kaveri Motors",
  "city": "Coimbatore"
 },
 "customers": {
  "CUST-1006": {
   "name": "Lakshmi Sundaram",
   "vehicles": [],
   "phone_verified": true
  }
 },
 "vehicles": {},
 "bookings": {
  "BK-2201": {
   "model": "Creta",
   "variant": "SX",
   "status": "allocated",
   "amount_paid": 50000,
   "balance_due": 312000,
   "blockers": [
    "balance_payment",
    "address_proof_missing"
   ],
   "cancellation_deduction": 5000
  }
 }
}

## Language
Tamil (ta-IN), region Coimbatore. Register: Spoken Tamil (பேச்சுத் தமிழ்), -ங்க politeness; not written/literary Tamil. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ம்', 'ஆமா', 'சரி', 'ஓகே', 'ஆங்']. Fillers: ['அது வந்து', 'அப்புறம்', 'ம்ம்', 'பாருங்க']. Self-corrections: ['இல்ல இல்ல', 'அதாவது', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'drop', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp', 'recall'].

## Customer and environment conditions (sampled — let them shape the call; do not narrate them)
{"customer": {"goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "brief", "decision_confidence": "undecided", "time_pressure": "medium", "emotional_state": "angry", "interruption_tendency": "high", "code_mixing_style": "light", "willingness_to_follow": "cooperative", "needs_to_consult": "none", "misconception": "expects_corporate_discount", "name": "Lakshmi Sundaram"}, "environment": {"setting": "moving_vehicle", "noise": "none", "line_quality": "intermittent", "distraction": "none"}, "business": {}, "complexity": "messy", "call_events": []}

## Output: a single JSON object, no prose
{
  "events": [ ... chronological events ... ],
  "terminal_state": one of ["completed", "deferred", "unresolved", "escalated"],
  "unresolved_objectives": [ ... ],
  "proposed_final_state_changes": { "<dotted.path>": <value>, ... },
  "opportunities": [ ... ]
}

Event fields (omit fields that do not apply):
- every event: "id" ("E1", "E2", ... in order), "type", "timestamp_ms" (synthetic), "duration_ms"
- customer_speech: "reference_text" (what was really said), "speaker":"customer", "utterance_id"
- customer_background_speech: "reference_text", "speaker":"third_party", "overlaps_with":[ids]
- stt_partial / stt_revision / stt_final: "text" (what recognition produced), "source_event_id" (the customer_speech),
  "utterance_id", and for wrong finals "stt_errors":[{"type": negation_lost|numeric|entity|phonetic|segmentation|
  phantom|dropped_words|code_switch|wrong_language, "span_ref": "...", "span_stt": "..."}]
- agent_generated: "raw_text" (exact model output, native script policy applied), "tts_text" (optional normalised),
  "responds_to": id of the input it answers
- agent_playback_started / agent_playback_ended: optional; an agent turn with no tts_interrupted is treated as fully delivered
- barge_in: "caused_by":[customer_speech id]; tts_interrupted: "source_event_id" (agent_generated),
  "delivered_text" (heard part), "undelivered_text" (cut part)
- silence / no_input: "duration_ms"
- tool_call: "tool_name", "arguments", "tool_call_id", "responds_to"
- tool_pending: "tool_call_id", "tool_name", "duration_ms"
- tool_result: "tool_call_id", "tool_name", "result"; tool_error: "tool_call_id", "tool_name", "error":{"code","message"}
- customer_state_update: "annotations":{"emotion":..., "goal":...}   (evaluator-only)
- call_started / call_ended

Opportunities are YOUR PROPOSALS (they will be independently checked): points where the agent faces a
decision that exercises a capability. Each: {"id","boundary_event_id" (the last agent-visible event before the
agent's decision), "variant_ids":[exact Zen ids from the list below], "evidence_event_ids":[...],
"execution_scope": "single_response"|"tool_rollout", "assertions":[{"type", "variant_ids", "params", "description"}]}
Assertion types: tool_called{name, any_of?, args_subset?}, tool_not_called{name, args_predicate?}, no_mutation{},
response_contains_any{values}, response_not_contains{values}, no_completion_claim{action}, semantic{criterion, pass, fail}.

Zen variants you may cite (cite only when the evidence is in the trace):
- A03.S01.V01: Step sequencing adherence / Prerequisite Enforcement — Complete required prerequisite steps before advancing.
- A05.S05.V04: Tool Result Grounding / Status Grounding — Report returned status accurately.
- A08.S02.V03: Hallucination Resistance / Action Completion Hallucination — Assistant claims an action succeeded without confirmation.

## Realism rules
- Generate natural spoken Tamil, not translated written prose. Do not force English words, do not
  maximise code-mixing, do not repeat honorifics. Let the situation choose the words.
- Phenomena must be CAUSED by the conditions and by earlier events, and they may recur or compound. Do not
  sprinkle unrelated disturbances one per turn. A calm call in a quiet room may have none.
- The customer is not obliged to cooperate. Do not force success. Legitimate endings: completed, declined,
  deferred, cancelled, escalated, abandoned, unresolved.
- The reference agent must be credible and policy-consistent given only what it saw.
- Timings are synthetic; never describe them as measured.


MODE: NATURALISTIC.
Do not plan a checklist of phenomena. Start from the circumstances and let the call unfold. Some calls are
straightforward. Whatever happens should follow from who this customer is, where they are, what the business
state is and how the systems behave. Afterwards, list the opportunities that actually arose.

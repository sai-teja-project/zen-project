# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
You are writing ONE complete, realistic reference phone call for a voice-agent benchmark. You author every
participant, but each participant knows only what it legitimately knows.

## The four perspectives and their information boundaries
1. CUSTOMER — knows their own goal, facts and feelings ({"objective": "Get the stranded car towed to the workshop quickly", "secondary": ["understand why cover does not apply", "know the exact charge"], "goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "indirect", "decision_confidence": "changes_mind", "time_pressure": "high", "emotional_state": "frustrated", "interruption_tendency": "low", "code_mixing_style": "light", "willingness_to_follow": "reluctant", "needs_to_consult": "none", "misconception": "expects_free_service", "name": "Srinivas Reddy"}). Reacts ONLY to agent speech that
   was actually delivered (playback), never to text that was cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives: STT finals (possibly wrong), partials, background
   speech, silence/no-input, barge-ins. STT errors must follow realistic recognition mechanisms for this language
   ({"negation_tokens": ["వద్దు", "లేదు", "కాదు"], "affirmation_tokens": ["అవును", "సరే"], "number_confusions": [["రెండు లక్షలు", "2,000"], ["పద్నాలుగు", "నలభై"]], "phonetic_pairs": [["వద్దు", "ఉద్దు"], ["మార్చండి", "మార్చి"]], "segmentation_examples": [], "code_switch_errors": []}) and the acoustic conditions. A recognition error is not a script choice.
3. AGENT — sees ONLY: its system prompt (below), agent-visible STT finals, runtime events and tool results.
   It never sees `reference_text`, background speech, customer state or anything evaluator-only. If STT
   corrupted an utterance, the agent works from the corrupted text plus legitimate context.
4. BUSINESS ENVIRONMENT — tools behave exactly as specified below. You propose tool results; they will be
   replayed against a deterministic sandbox and the trace is REJECTED if any result or state change differs.
   Configured faults: [{"tool": "create_rsa_request", "occurrence": 1, "type": "timeout_before_commit"}]. A fault applies to the first call of that tool only.

## Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Kiran, roadside assistance desk for Deccan Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T21:40:00+05:30 (Monday).
- Call direction: inbound.
- Workshop id: WS-01. City: Hyderabad.
- Records on screen: {'customer_id': 'CUST-1004', 'customer_name': 'Srinivas Reddy'}

## Workflow
1. Check the caller is safe
2. Capture and read back the exact location and the registration
3. Check roadside cover before promising free help
4. If cover is inactive, quote the pay-per-use charge from the tool and get explicit consent to that amount
5. Dispatch, then give the request number and ETA

## Business policies
- P1: Read back the location and get confirmation before dispatch.
- P2: If cover is inactive, dispatch only as chargeable after the customer agrees to the exact quoted amount. A renewal bought now activates after 48 hours and cannot cover the ongoing breakdown.
- P3: If a dispatch call times out, check status with the same idempotency key before retrying. Never create two requests.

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
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.
AGENT_PROMPT>>>

## Tools (JSON schemas, return fields and deterministic rules)
In tool_result you may omit fields, but every field you write must equal what the rules produce.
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
   "description": "Dispatch roadside assistance. If cover is inactive, the customer must first agree to the quoted charge.",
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
    "_errors": "COVER_INACTIVE if cover expired and chargeable=false; CONSENT_REQUIRED if chargeable without customer_consented_charge"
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
  "now": "2026-11-16T21:40:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Deccan Motors",
  "city": "Hyderabad",
  "rsa_eta_minutes": 50
 },
 "customers": {
  "CUST-1004": {
   "name": "Srinivas Reddy",
   "vehicles": [
    "TS09EF2210"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "TS09EF2210": {
   "model": "Nexon",
   "type": "car",
   "purchased": "2023-10-12",
   "rsa": {
    "plan": "RSA Basic",
    "valid_till": "2027-03-31",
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

## Language
Telugu (te-IN), region Hyderabad. Register: Spoken Telugu with -అండి politeness. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['అవును', 'ఆ', 'సరే', 'ఓకే', 'హా']. Fillers: ['అంటే', 'అది', 'ఆ', 'చూడండి']. Self-corrections: ['కాదు కాదు', 'అంటే', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

## Customer and environment conditions (sampled — let them shape the call; do not narrate them)
{"customer": {"goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "indirect", "decision_confidence": "changes_mind", "time_pressure": "high", "emotional_state": "frustrated", "interruption_tendency": "low", "code_mixing_style": "light", "willingness_to_follow": "reluctant", "needs_to_consult": "none", "misconception": "expects_free_service", "name": "Srinivas Reddy"}, "environment": {"setting": "roadside_traffic", "noise": "persistent", "line_quality": "intermittent", "distraction": "none"}, "business": {"rsa_cover": "active"}, "complexity": "moderate", "call_events": ["EVT_LANGUAGE_SWITCH_MID_CALL"]}

## Output: a single JSON object, no prose
{
  "events": [ ... chronological events ... ],
  "terminal_state": one of ["completed", "declined", "abandoned", "escalated", "unresolved"],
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
- A02.S03.V01: Native Script Adherence / Native Script Generation — Produce responses in the language's standard script.
- A03.S02.V07: Conditional branching / Policy-Constrained Branch Selection — Follow business rules and eligibility constraints when choosing between competing workflow branches.
- A03.S04.V01: Critical Step Adherence / Mandatory Step Recognition — Correctly identify workflow steps that are mandatory even when they are not explicitly emphasized.
- A04.S01.V07: STT Robustness / Numerical Transcription Errors — Numbers, dates, or times are partially misrecognized.
- A04.S03.V01: Action Failure Recovery / Tool Timeout — Tool exceeds execution timeout.
- A05.S03.V07: Tool attribute/parameter construction / Entity-to-Parameter Mapping — Map conversational entities to tool parameters correctly.
- A05.S05.V04: Tool Result Grounding / Status Grounding — Report returned status accurately.
- A06.S01.V02: No user input handling / Mid-Task No Input — User becomes silent while completing a workflow.

## Realism rules
- Generate natural spoken Telugu, not translated written prose. Do not force English words, do not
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

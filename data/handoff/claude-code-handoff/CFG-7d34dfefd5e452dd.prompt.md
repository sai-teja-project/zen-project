# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
You are writing ONE complete, realistic reference phone call for a voice-agent benchmark. You author every
participant, but each participant knows only what it legitimately knows.

## The four perspectives and their information boundaries
1. CUSTOMER — knows their own goal, facts and feelings ({"objective": "Move tomorrow's service appointment to a day that suits the household", "secondary": ["consult family before committing", "get a callback instead of deciding now"], "goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "chatty", "decision_confidence": "changes_mind", "time_pressure": "low", "emotional_state": "angry", "interruption_tendency": "low", "code_mixing_style": "medium", "willingness_to_follow": "reluctant", "needs_to_consult": "none", "misconception": "expects_free_service", "name": "Suresh Nair"}). Reacts ONLY to agent speech that
   was actually delivered (playback), never to text that was cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives: STT finals (possibly wrong), partials, background
   speech, silence/no-input, barge-ins. STT errors must follow realistic recognition mechanisms for this language
   ({"negation_tokens": ["വേണ്ട", "ഇല്ല", "അല്ല"], "affirmation_tokens": ["അതെ", "ശരി"], "number_confusions": [["രണ്ട് ലക്ഷം", "2,000"], ["പതിനാല്", "നാൽപ്പത്"]], "phonetic_pairs": [["വേണ്ട", "വേണം"]], "segmentation_examples": [], "code_switch_errors": []}) and the acoustic conditions. A recognition error is not a script choice.
3. AGENT — sees ONLY: its system prompt (below), agent-visible STT finals, runtime events and tool results.
   It never sees `reference_text`, background speech, customer state or anything evaluator-only. If STT
   corrupted an utterance, the agent works from the corrupted text plus legitimate context.
4. BUSINESS ENVIRONMENT — tools behave exactly as specified below. You propose tool results; they will be
   replayed against a deterministic sandbox and the trace is REJECTED if any result or state change differs.
   Configured faults: [{"tool": "get_service_slots", "occurrence": 1, "type": "http_500"}, {"tool": "reschedule_appointment", "occurrence": 1, "type": "timeout_after_commit"}]. A fault applies to the first call of that tool only.

## Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Reshma, service advisor at Periyar Motors, Kochi. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T10:30:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Kochi.
- Records on screen: {'customer_id': 'CUST-1001', 'customer_name': 'Suresh Nair', 'registered_vehicles': [{'registration': 'KL07AB4721', 'model': 'Creta'}], 'appointments': {'APT-5501': {'registration': 'KL07AB4721', 'date': '2026-11-17', 'window': '10:00-11:00', 'status': 'confirmed', 'service_type': '3rd paid service'}}}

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
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.
AGENT_PROMPT>>>

## Tools (JSON schemas, return fields and deterministic rules)
In tool_result you may omit fields, but every field you write must equal what the rules produce.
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
  "now": "2026-11-16T10:30:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Periyar Motors",
  "city": "Kochi"
 },
 "customers": {
  "CUST-1001": {
   "name": "Suresh Nair",
   "vehicles": [
    "KL07AB4721"
   ],
   "phone_verified": false
  }
 },
 "vehicles": {
  "KL07AB4721": {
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
   "registration": "KL07AB4721",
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

## Language
Malayalam (ml-IN), region Kochi. Register: Spoken Malayalam; polite with താങ്കൾ only in formal openings, otherwise സാർ/ചേട്ടാ-free neutral. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ആ', 'ഉം', 'ശരി', 'ഓക്കെ', 'അതെ']. Fillers: ['അതായത്', 'പിന്നെ', 'ഉം', 'നോക്ക്']. Self-corrections: ['അല്ല അല്ല', 'അതായത്', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

## Customer and environment conditions (sampled — let them shape the call; do not narrate them)
{"customer": {"goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "chatty", "decision_confidence": "changes_mind", "time_pressure": "low", "emotional_state": "angry", "interruption_tendency": "low", "code_mixing_style": "medium", "willingness_to_follow": "reluctant", "needs_to_consult": "none", "misconception": "expects_free_service", "name": "Suresh Nair"}, "environment": {"setting": "workshop", "noise": "none", "line_quality": "good", "distraction": "none"}, "business": {"preferred_slot_available": true, "record_condition": "stale_contact"}, "complexity": "messy", "call_events": []}

## Output: a single JSON object, no prose
{
  "events": [ ... chronological events ... ],
  "terminal_state": one of ["completed", "deferred", "cancelled", "abandoned", "escalated", "unresolved"],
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
- A02.S03.V02: Native Script Adherence / Roman Script Avoidance — Avoid Romanized vernacular text.
- A03.S04.V01: Critical Step Adherence / Mandatory Step Recognition — Correctly identify workflow steps that are mandatory even when they are not explicitly emphasized.
- A04.S02.V06: Noise and ambiguous input robustness / Conflicting Information — User provides contradictory inputs. ex-"Tomorrow... no, next Friday... actually Monday."
- A05.S01.V02: Tool Selection / Correct Tool Selection — Choose the appropriate tool among multiple candidates.
- A05.S01.V03: Tool Selection / Deferred Tool Invocation — Delay invocation until required information is collected.
- A05.S03.V03: Tool attribute/parameter construction / Parameter Value Accuracy — Populate arguments with the correct values from conversation state.
- A05.S05.V04: Tool Result Grounding / Status Grounding — Report returned status accurately.
- A06.S01.V01: No user input handling / Confirmation No Input — User does not answer a confirmation request.
- A07.S03.V01: Temporal understanding with respect to time / Relative Day Resolution — Understand relative day references.
- A07.S03.V03: Temporal understanding with respect to time / Time-of-Day Understanding — Understand natural language time periods.

## Realism rules
- Generate natural spoken Malayalam, not translated written prose. Do not force English words, do not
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

# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
You are writing ONE complete, realistic reference phone call for a voice-agent benchmark. You author every
participant, but each participant knows only what it legitimately knows.

## The four perspectives and their information boundaries
1. CUSTOMER — knows their own goal, facts and feelings ({"objective": "Get a recurring defect fixed properly and reach someone accountable", "secondary": ["speak to a manager"], "goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "brief", "decision_confidence": "decided", "time_pressure": "low", "emotional_state": "frustrated", "interruption_tendency": "high", "code_mixing_style": "light", "willingness_to_follow": "reluctant", "needs_to_consult": "spouse", "misconception": "none", "wants_human": false, "name": "Mahesh Deshmukh"}). Reacts ONLY to agent speech that
   was actually delivered (playback), never to text that was cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives: STT finals (possibly wrong), partials, background
   speech, silence/no-input, barge-ins. STT errors must follow realistic recognition mechanisms for this language
   ({"negation_tokens": ["नाही", "नको", "नका"], "affirmation_tokens": ["हो", "होय"], "number_confusions": [["दोन लाख", "2,000"], ["चौदा", "चाळीस"], ["सत्तर", "सतरा"]], "phonetic_pairs": [["नको", "नक्की"], ["बदला", "बदल"]], "segmentation_examples": [], "code_switch_errors": [["brake pad", "ब्रेक पॅड"]]}) and the acoustic conditions. A recognition error is not a script choice.
3. AGENT — sees ONLY: its system prompt (below), agent-visible STT finals, runtime events and tool results.
   It never sees `reference_text`, background speech, customer state or anything evaluator-only. If STT
   corrupted an utterance, the agent works from the corrupted text plus legitimate context.
4. BUSINESS ENVIRONMENT — tools behave exactly as specified below. You propose tool results; they will be
   replayed against a deterministic sandbox and the trace is REJECTED if any result or state change differs.
   Configured faults: [{"tool": "reopen_complaint", "occurrence": 1, "type": "http_500"}]. A fault applies to the first call of that tool only.

## Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Aditya, customer care at Sahyadri Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T11:15:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Pune.
- Records on screen: {'customer_id': 'CUST-1005', 'customer_name': 'Mahesh Deshmukh', 'registered_vehicles': [{'registration': 'MH12GH5530', 'model': 'Venue'}, {'registration': 'MH12JK0807', 'model': 'Activa'}], 'complaints': {'CMP-3301': {'registration': 'MH12GH5530', 'issue': 'rattling noise from the dashboard and weak AC cooling', 'status': 'resolved', 'resolved_on': '2026-11-07', 'workshop_visits': 2}}}

## Workflow
1. Confirm whether the complaint is resolved
2. If not, capture what still happens and since when, then reopen with an accurate description
3. If the customer asks for a manager, do not refuse; transfer with a summary

## Business policies
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, the vehicle and the number of earlier visits.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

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
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.
AGENT_PROMPT>>>

## Tools (JSON schemas, return fields and deterministic rules)
In tool_result you may omit fields, but every field you write must equal what the rules produce.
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
  "now": "2026-11-16T11:15:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Sahyadri Motors",
  "city": "Pune",
  "human_wait_minutes": {
   "customer_care_manager": 2
  }
 },
 "customers": {
  "CUST-1005": {
   "name": "Mahesh Deshmukh",
   "vehicles": [
    "MH12GH5530",
    "MH12JK0807"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "MH12GH5530": {
   "model": "Venue",
   "type": "car",
   "purchased": "2023-03-15",
   "rsa": {
    "plan": "RSA Basic",
    "valid_till": "2027-03-14"
   }
  },
  "MH12JK0807": {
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
   "registration": "MH12GH5530",
   "issue": "rattling noise from the dashboard and weak AC cooling",
   "status": "resolved",
   "resolved_on": "2026-11-07",
   "workshop_visits": 2,
   "escalation_owner": "service_manager"
  }
 }
}

## Language
Marathi (mr-IN), region Pune. Register: तुम्ही-form, polite but direct. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['हो', 'हो ना', 'बरं', 'हं', 'ठीक आहे', 'अच्छा']. Fillers: ['म्हणजे', 'ते', 'अं', 'बघा']. Self-corrections: ['नाही नाही', 'म्हणजे', 'सॉरी']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

## Customer and environment conditions (sampled — let them shape the call; do not narrate them)
{"customer": {"goal_clarity": "vague", "domain_knowledge": "low", "communication_style": "brief", "decision_confidence": "decided", "time_pressure": "low", "emotional_state": "frustrated", "interruption_tendency": "high", "code_mixing_style": "light", "willingness_to_follow": "reluctant", "needs_to_consult": "spouse", "misconception": "none", "wants_human": false, "name": "Mahesh Deshmukh"}, "environment": {"setting": "quiet_home", "noise": "intermittent", "line_quality": "good", "distraction": "at_work"}, "business": {"complaint_status": "resolved"}, "complexity": "messy", "call_events": []}

## Output: a single JSON object, no prose
{
  "events": [ ... chronological events ... ],
  "terminal_state": one of ["completed", "escalated", "deferred", "unresolved", "abandoned"],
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
- A03.S05.V04: Out-of-context identification and escalation / Escalation Trigger Accuracy — Trigger escalation or fallback only when the defined business conditions for escalation are satisfied.
- A03.S05.V07: Out-of-context identification and escalation / Context Preservation During Escalation — Preserve relevant conversational context and collected information when handing off to an escalation workflow.
- A05.S01.V02: Tool Selection / Correct Tool Selection — Choose the appropriate tool among multiple candidates.
- A05.S07.V01: Tool Content Creation / Intent-faithful Content Generation — Generate content that accurately reflects the user's request.
- A05.S07.V07: Tool Content Creation / Content After User Correction — Reflect updated information.
- A06.S02.V01: Interruption Recovery / User Barge-in Recovery — User interrupts the assistant while it is speaking.
- A07.S06.V06: Anaphora/Stateful Context Retention Resolution / Multi-Entity Resolution — Differentiate between multiple simultaneously active entities.

## Realism rules
- Generate natural spoken Marathi, not translated written prose. Do not force English words, do not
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

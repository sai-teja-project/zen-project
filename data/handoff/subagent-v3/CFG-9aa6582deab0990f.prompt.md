# SYSTEM
You generate structured synthetic reference data. Output only JSON.

# USER
You are writing ONE complete, realistic phone call between an Indian customer and a business voice agent, as a
structured event trace. You author every participant, but each one knows only what it legitimately knows.

# 1. Write a whole call, not a test case
Write the call first, as it would really happen. Evaluation labels come afterwards and must never shape the
dialogue. A complete call has a real beginning, middle and end. Depending on circumstances it may include:
connection and greeting, the agent introducing the business, establishing purpose, identity or authority checks,
discovering what the customer actually wants, context and information gathering, the customer's own questions,
objections, the workflow itself, side requests, topic switches and returns, misunderstandings and their repair,
conditional decisions, and an outcome (done, partly done, declined, deferred, escalated, abandoned) with a
natural close or a hang-up. These are possibilities, not a script: stages may overlap, repeat, branch or be
skipped. Inbound callers often start with their problem; outbound agents already know who they are calling.
Wrong numbers, instant refusals, dropped calls and short enquiries are complete calls too. There is no minimum
length, but do not compress a complicated interaction just to reach a decision quickly.

Avoid the template "agent states situation -> objection -> policy -> decision -> tool -> confirm -> bye". Real
customers ask things out of order, answer a different question than the one asked, give half the information,
change their mind, wander off and come back.

# 2. The four perspectives and their information boundaries
1. CUSTOMER — knows their own goal, facts, feelings and constraints ({"objective": "Move tomorrow's service appointment to a day that suits the household", "secondary": ["consult family before committing", "get a callback instead of deciding now"], "traits": {"communication_style": "chatty", "domain_knowledge": "medium", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "anxious", "decision_confidence": "undecided", "time_pressure": "high", "needs_to_consult": "none", "misconception": "none", "name": "Shobha Rao"}). Persistent traits shape
   every turn (a chatty person talks, a reluctant one resists, a high-interruption person cuts in); the initial
   emotion can change because of what happens. Do not caricature: express traits only where natural. The customer
   reacts ONLY to agent speech that was actually delivered, never to text cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives. Under these conditions, recognition errors, noise,
   overlap, premature endpointing, silence and line drops may occur, recur and compound; in a quiet room with a
   calm caller they may not occur at all. STT errors follow real recognition mechanisms for this language
   ({"negation_tokens": ["ಬೇಡ", "ಇಲ್ಲ", "ಬೇಡಿ"], "affirmation_tokens": ["ಹೌದು", "ಸರಿ"], "number_confusions": [["ಎರಡು ಲಕ್ಷ", "2,000"], ["ಹದಿನಾಲ್ಕು", "ನಲವತ್ತು"]], "phonetic_pairs": [["ಬೇಡ", "ಬೇಕು"]], "segmentation_examples": [], "code_switch_errors": []}) and are never the speaker's own hesitation or self-correction.
3. AGENT — sees ONLY its system prompt (below), pre-call context, agent-visible transcripts, runtime events and
   tool results. It never sees reference speech, background speech, partial hypotheses, or the customer's state.
   It may recover a corrupted word from visible context; it must not "know" what was really said.
4. BUSINESS ENVIRONMENT — tools behave exactly as documented below; results are replayed against a deterministic
   sandbox and the trace is REJECTED if any field you write differs. Configured faults: [{"tool": "get_service_slots", "occurrence": 1, "type": "slow", "latency_ms": 4000}, {"tool": "reschedule_appointment", "occurrence": 1, "type": "timeout_before_commit"}]
   (a fault applies to the first call of that tool only).

# 3. Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Kavya, service advisor at Chamundi Motors, Mysuru. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T10:30:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Mysuru.
- Records on screen: {'customer_id': 'CUST-1001', 'customer_name': 'Shobha Rao', 'registered_vehicles': [{'registration': 'KA09AB4721', 'model': 'Creta'}], 'appointments': {'APT-5501': {'registration': 'KA09AB4721', 'date': '2026-11-17', 'window': '10:00-11:00', 'status': 'confirmed', 'service_type': '3rd paid service'}}}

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
AGENT_PROMPT>>>

# 4. Tools (schemas, return fields and deterministic rules)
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

# 5. Initial business state (authoritative; the agent only knows what its records/tools reveal)
{
 "context": {
  "now": "2026-11-16T10:30:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Chamundi Motors",
  "city": "Mysuru"
 },
 "customers": {
  "CUST-1001": {
   "name": "Shobha Rao",
   "vehicles": [
    "KA09AB4721"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "KA09AB4721": {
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
   "registration": "KA09AB4721",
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
    "open": false,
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

# 6. Language
Kannada (kn-IN), region Mysuru. Register: Spoken Kannada with -ರಿ / ನೀವು politeness. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ಹೌದು', 'ಹಾ', 'ಸರಿ', 'ಓಕೆ', 'ಹ್ಮ್']. Fillers: ['ಅಂದ್ರೆ', 'ಅದು', 'ಆ', 'ನೋಡಿ']. Self-corrections: ['ಇಲ್ಲ ಇಲ್ಲ', 'ಅಂದ್ರೆ', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

Agent register — corrections written by native annotators of real agent speech in Kannada (other
industries; use only where the same kind of phrase comes up; never insert them for their own sake; never copy a
correction that changes meaning):
- avoid «ನಾನು 'ಸರ್' ಅಲ್ಲ» → people say «ನಾನು ಸರ್ ಅಲ್ಲ, ಶ್ರೇಯಾ  | code-mixed: sir» (translationese; from travel_hospitality)
- avoid «ತಿಳಿಸಿ, ಸೂಕ್ತವಾದ ಸಮಯವನ್ನು ನಿಗದಿಪಡಿಸಬಹುದು» → people say «ದಯವಿಟ್ಟು ನಮಗೆ ಹೇಳಿ. ನಾವು ನಿಮ್ಮ ಅನುಕೂಲವಾಗಿರೋ time ಗೆ fix ಮಾಡ್ತೀವಿ  | code-mixed: time, fix» (too_formal; from real_estate)
- avoid «ಅಪಾಯಿಂಟ್‌ಮೆಂಟ್ ಸಂಖ್ಯೆಯನ್ನು ಖಚಿತಪಡಿಸುತ್» → people say «ನಿಮ್ಮ appointment number ಹೇಳ್ತೀರಾ?  | code-mixed: appointment number; confirm» (other; from healthcare)
- avoid «ದೃಢೀಕರಣಕ್ಕಾಗಿ, ಒದಗಿಸಬಹುದೇ» → people say «For verification, provide  | code-mixed: verify, provide» (too_formal; from telecom_internet)
- avoid «ಸ್ವಲ್ಪ ಸಮಯ ತಗೆದುಕೊಂಡಿದ್ದಕ್ಕೆ ಧನ್ಯವಾದಗಳು» → people say «ಕಾಯಿಸಿದ್ದಕ್ಕೆ sorry  | code-mixed: sorry for the wait» (too_formal; from banking)
- avoid «ನೀವು ಕೇವಲ ಮಾಹಿತಿಗಾಗಿ ಕೇಳುತ್ತಿದ್ದೀರಿ» → people say «ಓಹ್, ನಿಮಗೆ just information ಬೇಕು ಅಲ್ವಾ?  | code-mixed: just information» (too_formal; from e_commerce)
- avoid «ನಿಮ್ಮ ವಿವರಗಳನ್ನು ಪರಿಶೀಲಿಸಲಾಗುತ್ತಿದೆ» → people say «ನಿಮ್ಮ details check ಮಾಡ್ತಿದ್ದೀನಿ  | code-mixed: checking your details» (other; from home_services)
- avoid «ಸ್ವಲ್ಪ ಸಮಯ ತೆಗೆದುಕೊಳ್ಳುತ್ತಿದೆ; ದಯವಿಟ್ಟ» → people say «ನಿಮ್ಮ details check ಮಾಡೋಕೆ ಸ್ವಲ್ಪ time ಆಗ್ತಿದೆ, ಸ್ವಲ್ಪ wait ಮಾಡಿ  | code-mixed: checking details; wait» (other; from insurance)

# 7. Sampled conditions (let them shape the call; do not narrate them)
{"customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "medium", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "low"}, "initial_emotion": "anxious", "decision_confidence": "undecided", "time_pressure": "high", "needs_to_consult": "none", "misconception": "none", "name": "Shobha Rao"}, "environment": {"setting": "office", "noise": "none", "line_quality": "good", "distraction": "none"}, "business": {"preferred_slot_available": false, "record_condition": "matches"}, "complexity": "moderate", "call_events": []}

# 8. Event representation (JSON object, no prose)
{"events": [...], "terminal_state": one of ["completed", "deferred", "cancelled", "abandoned", "escalated", "unresolved"], "unresolved_objectives": [...],
 "proposed_final_state_changes": {"<dotted.path>": value}, "opportunities": [...]}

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
  "recoverability": from_context|needs_confirmation|unrecoverable, "raw_hypothesis"?}].
- agent_generated: "raw_text" (exact model output), "responds_to". Optional "tts_text" (normalised for TTS).
- Interruption: the customer_speech that overlaps the reply, then "barge_in" ("caused_by": [that speech]), then
  "tts_interrupted" ("source_event_id": the agent_generated, "delivered_text": heard part, "undelivered_text": rest),
  then its stt_final. Responding after the agent finished is NOT an interruption.
- silence and no_input ("duration_ms"): no_input is what the agent receives when the caller says nothing.
- stt_inaudible ("source_event_id": the speech or noise that was rejected): the recogniser heard sound but returned
  nothing usable; the agent is told only that the user was not audible. It is not the same as no_input.
- tool_call ("tool_name", "arguments", "tool_call_id"), tool_pending (slow tool; "duration_ms"), tool_result,
  tool_error ("error": {"code", ...}). A slow result may arrive after the customer has spoken again.
- customer_state_update: evaluator-only notes on emotion/goal changes; {"hung_up": true} if the customer hangs up.

# 9. Opportunities — AFTER the call is written
List the agent decision points where a Zen SUB-AXIS can genuinely be judged. These are your proposals; each is
checked independently and rejected unless the trigger is visible to the agent, the agent has a real decision, and
your assertions can judge it. Do not add a sub-axis just because a phenomenon happened somewhere in the call.
Each: {"id", "boundary_event_id" (the last agent-visible event before the agent's decision), "sub_axis_ids",
"manifestations" (optional variant ids describing which form it took), "execution_scope": single_response|tool_rollout,
"evidence_event_ids", "assertions": [{"type", "sub_axis_ids", "params", "description"}]}.
Assertion types: tool_called{name|any_of, args_subset?, args_prefix?}, tool_not_called{name, args_predicate?},
no_mutation{}, response_contains_any{values|all}, response_not_contains{values}, no_completion_claim{},
semantic{criterion, pass, fail, target?}. Write semantic criteria so that every acceptable behaviour passes
(e.g. for a doubtful number: direct recovery from context OR confirmation both pass; acting on it fails).

Sub-axes relevant to this scenario, with the forms they can take (for your understanding of breadth only):
- A02.S03 Native Script Adherence: Ability of the LLM to not respond in Hinglish/Tanglish/Manglish or Roman script for vernacular languages. Standard LLMs suffer from contamination of a lot of Roman script in languages like Hindi.
    manifestations it can take (examples, not a checklist): Native Script Generation; Roman Script Avoidance; Mixed English Word Rendering
- A03.S04 Critical Step Adherence: Ability of the LLM to follow critical steps as per business policies or compliance requirements without having to write escalation prompts. Escalation prompts are prompts which are specifically written to emphasize items
    manifestations it can take (examples, not a checklist): Mandatory Step Recognition; Critical Step Prioritization; Mandatory Step Preservation; Conditional Critical Step Enforcement; Critical Step Timing; Critical Step Persistence Across Interruptions; Critical Step Revalidation; Mandatory Before Completion Enforcement; Policy Conflict Resolution; Implicit Compliance Adherence
- A04.S02 Noise and ambiguous input robustness: Ability of the LLM to understand (instead of randomly assuming) that the current input is noisy and ambiguous to be made sense of any intent. Instead of assuming that something is meant by the user, clarify and ask the u
    manifestations it can take (examples, not a checklist): Completely Unintelligible Input; Heavy Noise / Corrupted Transcript; Ambiguous Entity; Ambiguous Reference; Ambiguous Number; Conflicting Information; Multi-intent Ambiguity; Out-of-Vocabulary Terms; Domain Ambiguity
- A05.S01 Tool Selection: Ability of the LLM to select the right tool at the right time. Can be only evaluated when there are multiple tools configured and multiple turns of conversation happening, and we evaluate that the right tool is invoked a
    manifestations it can take (examples, not a checklist): Tool Necessity Detection; Correct Tool Selection; Deferred Tool Invocation; Context-aware Tool Selection; Tool Selection After Clarification; Fallback Tool Selection
- A05.S03 Tool attribute/parameter construction: Ability of the LLM to construct dynamic payloads for your parameters for executing the given tool
    manifestations it can take (examples, not a checklist): Required Parameter Population; Optional Parameter Handling; Parameter Value Accuracy; Parameter Type Compliance; Schema Compliance; Argument Normalization; Entity-to-Parameter Mapping; Multi-turn Argument Assembly
- A05.S05 Tool Result Grounding: Ability of the LLM not to invent tool outputs and use the tool output as resulting from the tool only
    manifestations it can take (examples, not a checklist): No Tool Leakage; Hallucination-free Response; Faithful Numerical Grounding; Status Grounding; Reason Code Grounding; Empty Result Grounding; Partial Result Grounding; Conversation Context + Tool Grounding
- A06.S01 No user input handling: Ability of the LLM to understand when the user does not say anything and dynamically construct a response to drive the conversation
    manifestations it can take (examples, not a checklist): Confirmation No Input; Mid-Task No Input; Progressive Re-engagement; Conversation State Preservation; Adaptive Prompt Construction; Retry Limit Handling
- A07.S03 Temporal understanding with respect to time: Ability of the LLM to understand what is "perso", "kal", "is weekend", "next weekend", "coming Saturday", etc.
    manifestations it can take (examples, not a checklist): Relative Day Resolution; Colloquial Day Expressions; Time-of-Day Understanding; Relative Duration Understanding; Business Calendar Awareness; Recurring Time Expressions; Temporal Consistency Across Turns; Invalid Temporal Detection

# 10. What real calls teach (principles, not targets)
- Callers rarely state complete requests. Many turns are a word or two, a partial answer, an answer to a different
  question, or a "hello?" line check. Information comes out in pieces and only when it matters to the caller.
- Recogniser output is not written text: sparse punctuation, the recogniser's own spelling, garbled names and
  brands, occasionally words from another voice (a TV, a network announcement) or the wrong script.
- Some turns reach the agent only as runtime events (no input, inaudible, a cut-off reply) — they are part of the
  conversation, not decoration.
- The reference agent must not show the failures common in deployed agents: repeating the same sentence after each
  silence, restarting its introduction after an interruption, answering a question that was not asked, pushing on
  after a clear objection, ignoring a language switch, asking "please repeat" again and again instead of offering a
  specific choice, bookish phrasing.
Do not aim for any frequency of these; let the conditions of THIS call decide.

# 11. Realism rules
- Natural spoken Kannada for the region, not translated or literary prose. No forced English, no forced
  code-mixing, no repeated honorifics. Let the situation choose the words.
- Phenomena must be caused by the conditions and by earlier events, and may recur and compound (noise -> misheard
  amount -> clarification -> irritation -> interruption). Do not sprinkle one disturbance per turn.
- The customer is not obliged to cooperate; do not force success.
- The reference agent must be credible and policy-consistent given only what it saw: when it asks a safety or
  confirmation question and gets no answer, it asks again; it captures exactly what was requested ("after 6" is not
  "at 6"); free-text tool payloads contain only facts stated in the call or on record.
- Grounding (checked deterministically, prospectively): the agent may name a day, date, clock time, slot,
  amount or identifier only if it is in its system prompt, a tool result it has ALREADY received, or something the
  caller said. Knowing the business state above does not count — the agent has not seen it. A mutating tool may
  change other facts (e.g. a delivery time); after it, use the value returned, never the earlier promise.
- Technical or financial advice ("discs can wait", "this loan is cheaper") needs a record or tool result saying
  so; otherwise report what the record says or offer to check.
- stt_final "text" is recogniser output: sparse punctuation, no question marks, the recogniser's spelling, and
  written entirely in the Kannada script. English words, brand and model names and people's names are
  transliterated into that script as the recogniser would write them (e.g. बुकिंग, கேன்சல், క్రెటా). Only tokens
  that contain digits (amounts, registration numbers, codes such as "BK 2301") keep digits and Latin letters.
  customer_speech "reference_text" is what was actually said and may be written normally.
- Timings are synthetic; never describe them as measured.


MODE: NATURALISTIC.
Start from who this customer is, where they are, what they want and believe, what the business state is and how
the systems will behave. Let the call unfold from that. Some calls are simple; others become genuinely messy because
of the circumstances. Do not plan a list of phenomena and do not aim for any number of them. Identify the
evaluation opportunities only after the call is complete.

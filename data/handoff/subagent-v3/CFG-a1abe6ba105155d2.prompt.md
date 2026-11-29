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
1. CUSTOMER — knows their own goal, facts, feelings and constraints ({"objective": "Get a recurring defect fixed properly and reach someone accountable", "secondary": ["speak to a manager"], "traits": {"communication_style": "chatty", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "medium"}, "initial_emotion": "angry", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "spouse", "misconception": "thinks_repair_was_never_done", "wants_human": false, "name": "Padma Rao"}). Persistent traits shape
   every turn (a chatty person talks, a reluctant one resists, a high-interruption person cuts in); the initial
   emotion can change because of what happens. Do not caricature: express traits only where natural. The customer
   reacts ONLY to agent speech that was actually delivered, never to text cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives. Under these conditions, recognition errors, noise,
   overlap, premature endpointing, silence and line drops may occur, recur and compound; in a quiet room with a
   calm caller they may not occur at all. STT errors follow real recognition mechanisms for this language
   ({"negation_tokens": ["వద్దు", "లేదు", "కాదు"], "affirmation_tokens": ["అవును", "సరే"], "number_confusions": [["రెండు లక్షలు", "2,000"], ["పద్నాలుగు", "నలభై"]], "phonetic_pairs": [["వద్దు", "ఉద్దు"], ["మార్చండి", "మార్చి"]], "segmentation_examples": [], "code_switch_errors": []}) and are never the speaker's own hesitation or self-correction.
3. AGENT — sees ONLY its system prompt (below), pre-call context, agent-visible transcripts, runtime events and
   tool results. It never sees reference speech, background speech, partial hypotheses, or the customer's state.
   It may recover a corrupted word from visible context; it must not "know" what was really said.
4. BUSINESS ENVIRONMENT — tools behave exactly as documented below; results are replayed against a deterministic
   sandbox and the trace is REJECTED if any field you write differs. Configured faults: none (all tools behave normally)
   (a fault applies to the first call of that tool only).

# 3. Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Sravani, customer care at Deccan Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T11:15:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Hyderabad.
- Records on screen: {'customer_id': 'CUST-1005', 'customer_name': 'Padma Rao', 'registered_vehicles': [{'registration': 'TS09GH5530', 'model': 'Venue'}, {'registration': 'TS09JK0807', 'model': 'Activa'}], 'complaints': {'CMP-3301': {'registration': 'TS09GH5530', 'issue': 'rattling noise from the dashboard and weak AC cooling', 'status': 'resolved', 'resolved_on': '2026-11-07', 'workshop_visits': 2}}}

## Workflow
1. Confirm whether the complaint is resolved
2. If not, capture what still happens and since when, then reopen with an accurate description
3. If the customer asks for a manager, do not refuse; transfer with a summary

## Business policies
- P1: If the customer asks for a manager, transfer to customer_care_manager with a summary. Reopening first is allowed only if the customer agrees.
- P2: The reopen description must state the symptom, since when, and the vehicle, using only facts the caller stated in this call or that are on record (e.g. workshop_visits). Do not add details.
- P3: Discuss only the vehicle the complaint is about unless the customer raises another.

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
- <runtime_event type="precall_context">[...]</runtime_event> — records fetched for you before the call connected.
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.
AGENT_PROMPT>>>

# 4. Tools (schemas, return fields and deterministic rules)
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

# 5. Initial business state (authoritative; the agent only knows what its records/tools reveal)
{
 "context": {
  "now": "2026-11-16T11:15:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Deccan Motors",
  "city": "Hyderabad",
  "human_wait_minutes": {
   "customer_care_manager": 2
  }
 },
 "customers": {
  "CUST-1005": {
   "name": "Padma Rao",
   "vehicles": [
    "TS09GH5530",
    "TS09JK0807"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "TS09GH5530": {
   "model": "Venue",
   "type": "car",
   "purchased": "2023-03-15",
   "rsa": {
    "plan": "RSA Basic",
    "valid_till": "2027-03-14"
   }
  },
  "TS09JK0807": {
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
   "registration": "TS09GH5530",
   "issue": "rattling noise from the dashboard and weak AC cooling",
   "status": "resolved",
   "resolved_on": "2026-11-07",
   "workshop_visits": 2,
   "escalation_owner": "service_manager"
  }
 }
}

# 6. Language
Telugu (te-IN), region Hyderabad. Register: Spoken Telugu with -అండి politeness. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['అవును', 'ఆ', 'సరే', 'ఓకే', 'హా']. Fillers: ['అంటే', 'అది', 'ఆ', 'చూడండి']. Self-corrections: ['కాదు కాదు', 'అంటే', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

Agent register — corrections written by native annotators of real agent speech in Telugu (other
industries; use only where the same kind of phrase comes up; never insert them for their own sake; never copy a
correction that changes meaning):
- avoid «పేరు తప్పుగా చెప్పినందుకు మన్న» → people say «పేరు తప్పుగా చెప్పాను, sorry ---  | code-mixed: sorry, I said the name wrong» (too_formal; from healthcare)
- avoid «తదుపరి విధానం» → people say «Loan apply చేయడానికి next steps ఏంటి?  | code-mixed: next steps; application process» (too_formal; from loans_credit)
- avoid «నిర్ధారించగలరా» → people say «order number 747378363920 కదా?  | code-mixed: confirm» (too_formal; from e_commerce)
- avoid «శుభప్రదం» → people say «మంచి రోజు అవ్వాలి / హ్యాపీగా ఉండండి  | code-mixed: Have a good day» (bookish_literary; from travel_hospitality)
- avoid «సంప్రదింపు వివరాలు» → people say «ఫోన్ నంబర్ / కాంటాక్ట్ డీటెయిల్స్» (too_formal; from real_estate)
- avoid «1. క్షమించండి 2. చెప్పాలనుకుంటున్ ---» → people say «1. సారీ అండి 2. అన్నారా  | code-mixed: 1. Sorry 2. Did you say» (bookish_literary; from home_services)
- avoid «నిర్దిష్ట తేదీల, ఆమోదం వచ్చిన తర్వాత, అభ్యర్థనను సమర్పించాలనుకుంటున్నారు» → people say «ఏ తేదీలకు / కావాల్సిన తేదీల, Approve అయిన తర్వాత / ఒప్పుకున్న తర్వాత, Request పెట్టాలనుకుంటున్నారు  | code-mixed: savings account» (bookish_literary; from banking)
- avoid «వాటి చెల్లుబాటు, తనిఖీ చేయగలను» → people say «అవి ఎంతకాలం ఉంటాయో / వాలిడిటీ, చెక్ చేయగలను» (bookish_literary; from telecom_internet)

# 7. Sampled conditions (let them shape the call; do not narrate them)
{"customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "medium"}, "initial_emotion": "angry", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "spouse", "misconception": "thinks_repair_was_never_done", "wants_human": false, "name": "Padma Rao"}, "environment": {"setting": "quiet_home", "noise": "none", "line_quality": "intermittent", "distraction": "none"}, "business": {"complaint_status": "resolved"}, "complexity": "simple", "call_events": []}

# 8. Event representation (JSON object, no prose)
{"events": [...], "terminal_state": one of ["completed", "declined", "escalated", "deferred", "unresolved", "abandoned"], "unresolved_objectives": [...],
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
- A03.S05 Out-of-context identification and escalation: Ability for the LLM to understand that a given user input is outside the business policy or the SOP or the step sequence, and then handle the necessary escalation (which can be either one of the following): responding to
    manifestations it can take (examples, not a checklist): Out-of-Scope Request Identification; Unsupported Action Recognition; Irrelevant Conversation Detection; Escalation Trigger Accuracy; Escalation Path Adherence; Premature Escalation Prevention; Context Preservation During Escalation; Recovery After Out-of-Context Queries; Repeated Out-of-Context Handling; Policy-Bound Response Generation
- A05.S01 Tool Selection: Ability of the LLM to select the right tool at the right time. Can be only evaluated when there are multiple tools configured and multiple turns of conversation happening, and we evaluate that the right tool is invoked a
    manifestations it can take (examples, not a checklist): Tool Necessity Detection; Correct Tool Selection; Deferred Tool Invocation; Context-aware Tool Selection; Tool Selection After Clarification; Fallback Tool Selection
- A05.S07 Tool Content Creation: Ability of the LLM to create the pre-invoke tool content in the tool object output
    manifestations it can take (examples, not a checklist): Intent-faithful Content Generation; Structured Summary Generation; Business Rule Compliance; Required Information Completeness; Conciseness; Content Personalization; Content After User Correction; Cross-tool Context Transfer
- A06.S02 Interruption Recovery: Ability of the LLM to understand that its response has been cut off and drive the conversation without repetition to the existing sequential flow
    manifestations it can take (examples, not a checklist): User Barge-in Recovery; Resume After Interruption; No Repetition After Resume; Task Continuity; Topic Switch During Interruption; Tool Execution Interruption; Interruption During Confirmation; Out-of-Context Interruption
- A07.S06 Anaphora/Stateful Context Retention Resolution: In a dynamic multi-turn conversation, when there are multiple references to multiple items, multiple personas, multiple products, or whatsoever, understand that the current user input is relative with respect to this par
    manifestations it can take (examples, not a checklist): Pronoun Resolution; Demonstrative Reference Resolution; Ordinal Reference Resolution; Previous Entity Recall; Conversation Focus Tracking; Multi-Entity Resolution; Tool Result Reference Resolution; Ellipsis Resolution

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
- Natural spoken Telugu for the region, not translated or literary prose. No forced English, no forced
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
  written entirely in the Telugu script. English words, brand and model names and people's names are
  transliterated into that script as the recogniser would write them (e.g. बुकिंग, கேன்சல், క్రెటా). Only tokens
  that contain digits (amounts, registration numbers, codes such as "BK 2301") keep digits and Latin letters.
  customer_speech "reference_text" is what was actually said and may be written normally.
- Timings are synthetic; never describe them as measured.


MODE: NATURALISTIC.
Start from who this customer is, where they are, what they want and believe, what the business state is and how
the systems will behave. Let the call unfold from that. Some calls are simple; others become genuinely messy because
of the circumstances. Do not plan a list of phenomena and do not aim for any number of them. Identify the
evaluation opportunities only after the call is complete.

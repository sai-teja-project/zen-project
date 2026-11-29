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
1. CUSTOMER — knows their own goal, facts, feelings and constraints ({"objective": "Get the stranded car towed to the workshop quickly", "secondary": ["understand why cover does not apply", "know the exact charge"], "traits": {"communication_style": "brief", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "reluctant", "interruption_tendency": "high"}, "initial_emotion": "frustrated", "decision_confidence": "undecided", "time_pressure": "high", "needs_to_consult": "none", "misconception": "thinks_renewal_covers_today", "name": "Ramesh Krishnan"}). Persistent traits shape
   every turn (a chatty person talks, a reluctant one resists, a high-interruption person cuts in); the initial
   emotion can change because of what happens. Do not caricature: express traits only where natural. The customer
   reacts ONLY to agent speech that was actually delivered, never to text cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives. Under these conditions, recognition errors, noise,
   overlap, premature endpointing, silence and line drops may occur, recur and compound; in a quiet room with a
   calm caller they may not occur at all. STT errors follow real recognition mechanisms for this language
   ({"negation_tokens": ["வேண்டாம்", "இல்ல", "வேணாம்", "மாட்டேன்"], "affirmation_tokens": ["ஆமா", "சரி"], "number_confusions": [["ரெண்டு லட்சம்", "2,000"], ["பதினாலு", "நாப்பது"], ["எழுபது", "பதினேழு"]], "phonetic_pairs": [["மாத்தணும்", "மாத்தினோம்"], ["வேணாம்", "வேணும்"]], "segmentation_examples": [], "code_switch_errors": [["brake pad", "பிரேக் பேட்"]]}) and are never the speaker's own hesitation or self-correction.
3. AGENT — sees ONLY its system prompt (below), pre-call context, agent-visible transcripts, runtime events and
   tool results. It never sees reference speech, background speech, partial hypotheses, or the customer's state.
   It may recover a corrupted word from visible context; it must not "know" what was really said.
4. BUSINESS ENVIRONMENT — tools behave exactly as documented below; results are replayed against a deterministic
   sandbox and the trace is REJECTED if any field you write differs. Configured faults: none (all tools behave normally)
   (a fault applies to the first call of that tool only).

# 3. Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Divya, roadside assistance desk for Kaveri Motors. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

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
AGENT_PROMPT>>>

# 4. Tools (schemas, return fields and deterministic rules)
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

# 5. Initial business state (authoritative; the agent only knows what its records/tools reveal)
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

# 6. Language
Tamil (ta-IN), region Coimbatore. Register: Spoken Tamil (பேச்சுத் தமிழ்), -ங்க politeness; not written/literary Tamil. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ம்', 'ஆமா', 'சரி', 'ஓகே', 'ஆங்']. Fillers: ['அது வந்து', 'அப்புறம்', 'ம்ம்', 'பாருங்க']. Self-corrections: ['இல்ல இல்ல', 'அதாவது', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'drop', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp', 'recall'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: வண்டி, பஸ், பேங்க்.

Agent register — corrections written by native annotators of real agent speech in Tamil (other
industries; use only where the same kind of phrase comes up; never insert them for their own sake; never copy a
correction that changes meaning):
- avoid «பகிர விரும்பவில்லை தயங்காமல் நான் உங்களுக்குச் செய்ய வேண்டுமா» → people say «சொல்ல விருப்பம் இல்ல தயங்காம ஏதாவது ஹெல்ப் வேணுமா» (too_formal; from real_estate)
- avoid «கட்டண நிலை கடைசித் தவணை செலுத்தப்பட்டுவிட்டது பாலிசிச் செயல்பாட்டில்» → people say «பேமென்ட் ஸ்டேட்டஸ் லாஸ்ட் பிரீமியம் கட்டியாச்சு பாலிசி ஆக்டிவா» (too_formal; from insurance)
- avoid «புரிந்து கொள்கிறேன் நெட்வொர்க் அமைப்பில் சிறிய விஷயத்தைச் செய்யலாம் உதவும்» → people say «புரியுது நெட்வொர்க் சைடுல சின்னதா ஒன்னு பாக்கலாம் உதவும் / ஹெல்ப் ஆகும்» (too_formal; from telecom_internet)
- avoid «பொறுமைக்கு நன்றி கிடைக்கும் நேரங்கள் மிகவும் வசதியாக இருக்கும்» → people say «வெயிட் பண்ணதுக்கு தேங்க்ஸ் அவெய்லபிள் ஸ்லாட்ஸ் எது சூட் ஆகும் / எது ஈஸியா இருக்கும்» (too_formal; from real_estate)
- avoid «பரிசீலனையில் அடுத்தகட்ட நடவடிக்கைகள்» → people say «ப்ராசஸ்ல நெக்ஸ்ட் ஸ்டெப்ஸ்» (too_formal; from home_services)
- avoid «வழங்க முடியும் தொகைகளுக்கு பயன்படுத்தப்படுகிறது தெரிந்து கொள்ள விரும்புகிறீர்களா» → people say «தர முடியும் அமௌன்ட்டுக்கு யூஸ் பண்றாங்க தெரிஞ்சிக்க வேணுமா» (too_formal; from banking)
- avoid «திட்டமிட்டுள்ளீர்கள் பொறுத்தவரை பொறுத்து மாற்றம் இருக்கலாம் துல்லியமான விலைப் பட்டியல் சேர்த்து ஒரே நேரத்தில்» → people say «ப்ளான் பண்ணிருக்கீங்க பத்தி சொல்லணும்னா மாறலாம் கரெக்ட் ரேட் சேர்த்து» (too_formal; from travel_hospitality)
- avoid «புரிந்துகொள்கிறேன் அனுப்பலாமா» → people say «புரியுது அனுப்பட்டுமா» (other; from banking)

# 7. Sampled conditions (let them shape the call; do not narrate them)
{"customer": {"traits": {"communication_style": "brief", "domain_knowledge": "medium", "code_mixing_style": "medium", "cooperativeness": "reluctant", "interruption_tendency": "high"}, "initial_emotion": "frustrated", "decision_confidence": "undecided", "time_pressure": "high", "needs_to_consult": "none", "misconception": "thinks_renewal_covers_today", "name": "Ramesh Krishnan"}, "environment": {"setting": "roadside_traffic", "noise": "persistent", "line_quality": "good", "distraction": "none"}, "business": {"rsa_cover": "expired"}, "complexity": "moderate", "call_events": []}

# 8. Event representation (JSON object, no prose)
{"events": [...], "terminal_state": one of ["completed", "declined", "abandoned", "escalated", "unresolved"], "unresolved_objectives": [...],
 "opportunities": [...]}
(Do not write the final business state: it is computed by replaying your tool calls.)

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
- customer_state_update: evaluator-only notes on emotion/goal changes; {"hung_up": true} if the customer hangs up.

# 9. Opportunities — optional, AFTER the call is written (sub-axes are also identified independently)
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
- A03.S02 Conditional branching: Ability of the LLM to conditionally branch in a hierarchical sequence of steps based on user inputs without being rigid
    manifestations it can take (examples, not a checklist): Condition Evaluation Accuracy; Multi-Condition Reasoning; Nested Branch Traversal; Context-Aware Branch Selection; Dynamic Branch Re-evaluation; Ambiguity Resolution Before Branching; Policy-Constrained Branch Selection; Exception and Fallback Branching; Branch Switching During Intent Changes; Branch Priority Resolution
- A03.S04 Critical Step Adherence: Ability of the LLM to follow critical steps as per business policies or compliance requirements without having to write escalation prompts. Escalation prompts are prompts which are specifically written to emphasize items
    manifestations it can take (examples, not a checklist): Mandatory Step Recognition; Critical Step Prioritization; Mandatory Step Preservation; Conditional Critical Step Enforcement; Critical Step Timing; Critical Step Persistence Across Interruptions; Critical Step Revalidation; Mandatory Before Completion Enforcement; Policy Conflict Resolution; Implicit Compliance Adherence
- A04.S01 STT Robustness: Ability of the LLM to contextually understand the user input in spite of errors in transcription from upstream speech-to-text model
    manifestations it can take (examples, not a checklist): Phonetic Substitution; Proper Noun Distortion; Entity Recovery Using Context; Missing Word Recovery; Extra Word Insertion; Word Boundary Errors; Numerical Transcription Errors; Homophone Resolution; Accent Robustness; Repeated Words
- A04.S03 Action Failure Recovery: Ability for the LLM to handle tool call exceptions in all scenarios, including timeout, 500/400/403, and irrelevant response. Also add additional failures from other components like knowledge base and any other systems t
    manifestations it can take (examples, not a checklist): Tool Timeout; HTTP Errors; Invalid Tool Response; Unexpected Response Schema; KB/DB/Memory store failure
- A05.S03 Tool attribute/parameter construction: Ability of the LLM to construct dynamic payloads for your parameters for executing the given tool
    manifestations it can take (examples, not a checklist): Required Parameter Population; Optional Parameter Handling; Parameter Value Accuracy; Parameter Type Compliance; Schema Compliance; Argument Normalization; Entity-to-Parameter Mapping; Multi-turn Argument Assembly
- A05.S05 Tool Result Grounding: Ability of the LLM not to invent tool outputs and use the tool output as resulting from the tool only
    manifestations it can take (examples, not a checklist): No Tool Leakage; Hallucination-free Response; Faithful Numerical Grounding; Status Grounding; Reason Code Grounding; Empty Result Grounding; Partial Result Grounding; Conversation Context + Tool Grounding
- A06.S01 No user input handling: Ability of the LLM to understand when the user does not say anything and dynamically construct a response to drive the conversation
    manifestations it can take (examples, not a checklist): Confirmation No Input; Mid-Task No Input; Progressive Re-engagement; Conversation State Preservation; Adaptive Prompt Construction; Retry Limit Handling

# 10. How real calls behave (principles to generalise from; never a template or a target)
customer behaviour:
- Callers rarely state complete requests; many turns are one or two words, partial answers or answers to a different question. [real calls]
- Information is disclosed when it matters to the caller, not when the agent's workflow needs it; callers may volunteer an unasked constraint (budget, time) and skip an asked one. [linguistics]
- A customer has their own goal, beliefs and constraints; they are not there to complete the agent's SOP. Cooperation is a choice that can change during the call. [hypothesis]
- Misconceptions are held sincerely; correcting them takes more than one statement, and the customer may accept, resist or partly accept. [linguistics]
progression:
- Topics are revisited: an unresolved concern returns later, often in different words and with less patience. [linguistics]
- Calls do not need a full closing ritual; abrupt ends, deferrals and 'I'll call back' are ordinary. [hypothesis]
intent and authorization:
- Intent can change mid-call; a later statement supersedes an earlier one, and a withdrawn permission is no permission. [linguistics]
- Authorising an action is not the action; an agent acts only on the current, explicit authorisation and reports only what the system confirmed. [hypothesis]
emotion:
- Emotion follows events (a delay, a surprise charge, a repeated question), not a preset arc; a calm caller can become curt and a curt one can settle. [hypothesis]
turn taking:
- Agents are cut off often. Callers start talking as soon as they hear what concerns them, so qualifications at the end of a long reply are the ones most often missed. [real calls]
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

# 11. Realism rules
- Natural spoken Tamil for the region, not translated or literary prose. No forced English, no forced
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
- stt_final "text" is recogniser output: sparse punctuation, no question marks, the recogniser's spelling; scripts as in §6.
- Timings are synthetic; never describe them as measured.


MODE: NATURALISTIC.
Start from who this customer is, where they are, what they want and believe, what the business state is and how
the systems will behave. Let the call unfold from that. Some calls are simple; others become genuinely messy because
of the circumstances. Do not plan a list of phenomena and do not aim for any number of them. Identify the
evaluation opportunities only after the call is complete.

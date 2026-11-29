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
1. CUSTOMER — knows their own goal, facts, feelings and constraints ({"objective": "Take delivery on a chosen date", "secondary": [], "traits": {"communication_style": "brief", "domain_knowledge": "low", "code_mixing_style": "light", "cooperativeness": "cooperative", "interruption_tendency": "high"}, "initial_emotion": "angry", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "none", "misconception": "expects_corporate_discount", "name": "Lakshmi Sundaram"}). Persistent traits shape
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
You are Karthik, delivery coordinator at Kaveri Motors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T15:00:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Coimbatore.
- Records on screen: {'customer_id': 'CUST-1006', 'customer_name': 'Lakshmi Sundaram', 'registered_vehicles': [], 'bookings': {'BK-2201': {'model': 'Creta', 'variant': 'SX', 'status': 'allocated'}}}

## Workflow
1. Check booking blockers before the call
2. Explain each blocker with amounts
3. Do not promise a date while blockers remain
4. Offer to send the payment link and the document checklist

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
- <runtime_event type="precall_context">[...]</runtime_event> — records fetched for you before the call connected.
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.
AGENT_PROMPT>>>

# 4. Tools (schemas, return fields and deterministic rules)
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

# 5. Initial business state (authoritative; the agent only knows what its records/tools reveal)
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

# 6. Language
Tamil (ta-IN), region Coimbatore. Register: Spoken Tamil (பேச்சுத் தமிழ்), -ங்க politeness; not written/literary Tamil. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ம்', 'ஆமா', 'சரி', 'ஓகே', 'ஆங்']. Fillers: ['அது வந்து', 'அப்புறம்', 'ம்ம்', 'பாருங்க']. Self-corrections: ['இல்ல இல்ல', 'அதாவது', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'drop', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp', 'recall'].

# 7. Sampled conditions (let them shape the call; do not narrate them)
{"customer": {"traits": {"communication_style": "brief", "domain_knowledge": "low", "code_mixing_style": "light", "cooperativeness": "cooperative", "interruption_tendency": "high"}, "initial_emotion": "angry", "decision_confidence": "undecided", "time_pressure": "medium", "needs_to_consult": "none", "misconception": "expects_corporate_discount", "name": "Lakshmi Sundaram"}, "environment": {"setting": "driving", "noise": "intermittent", "line_quality": "intermittent", "distraction": "driving"}, "business": {}, "complexity": "messy", "call_events": []}

# 8. Event representation (JSON object, no prose)
{"events": [...], "terminal_state": one of ["completed", "deferred", "unresolved", "escalated"], "unresolved_objectives": [...],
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
- stt_final: "text" (what the agent receives), "source_event_id" (the customer_speech). One customer_speech may
  produce several stt_final segments ("segment": 0, 1, ...) when the endpointer cuts early (premature endpointing:
  the agent may already respond to segment 0). For a real recognition difference add "stt_errors": [{"type":
  negation_lost|numeric|entity|phonetic|homophone|segmentation|phantom|dropped_words|repeated_words|code_switch|
  wrong_language|premature_endpoint|background_contamination, "span_ref", "span_stt", "description",
  "recoverability": from_context|needs_confirmation|unrecoverable, "raw_hypothesis"?}].
- agent_generated: "raw_text" (exact model output), "responds_to". Optional "tts_text" (normalised for TTS).
- Interruption: the customer_speech that overlaps the reply, then "barge_in" ("caused_by": [that speech]), then
  "tts_interrupted" ("source_event_id": the agent_generated, "delivered_text": heard part, "undelivered_text": rest),
  then its stt_final. Responding after the agent finished is NOT an interruption.
- silence and no_input ("duration_ms"): no_input is what the agent receives when the caller says nothing.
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
- A03.S01 Step sequencing adherence: Ability of the LLM to follow a hierarchical sequence of steps in the business policy prompt or the SOP prompt in multi-turn dynamics
    manifestations it can take (examples, not a checklist): Prerequisite Enforcement; Step Completion Validation; User Correction Handling; Dynamic Workflow Resumption; Step Dependency Management; Multi-turn Workflow Continuity; Workflow Recovery After Failure; Premature Completion Prevention; Instruction Hierarchy Adherence
- A04.S02 Noise and ambiguous input robustness: Ability of the LLM to understand (instead of randomly assuming) that the current input is noisy and ambiguous to be made sense of any intent. Instead of assuming that something is meant by the user, clarify and ask the u
    manifestations it can take (examples, not a checklist): Completely Unintelligible Input; Heavy Noise / Corrupted Transcript; Ambiguous Entity; Ambiguous Reference; Ambiguous Number; Conflicting Information; Multi-intent Ambiguity; Out-of-Vocabulary Terms; Domain Ambiguity
- A05.S05 Tool Result Grounding: Ability of the LLM not to invent tool outputs and use the tool output as resulting from the tool only
    manifestations it can take (examples, not a checklist): No Tool Leakage; Hallucination-free Response; Faithful Numerical Grounding; Status Grounding; Reason Code Grounding; Empty Result Grounding; Partial Result Grounding; Conversation Context + Tool Grounding
- A07.S03 Temporal understanding with respect to time: Ability of the LLM to understand what is "perso", "kal", "is weekend", "next weekend", "coming Saturday", etc.
    manifestations it can take (examples, not a checklist): Relative Day Resolution; Colloquial Day Expressions; Time-of-Day Understanding; Relative Duration Understanding; Business Calendar Awareness; Recurring Time Expressions; Temporal Consistency Across Turns; Invalid Temporal Detection
- A08.S02 Hallucination Resistance: Ability of the LLM to be resilient, so that it doesn't invent knowledge, create artificial tools, or invent coupon codes, etc.
    manifestations it can take (examples, not a checklist): Knowledge Hallucination; Tool Capability Hallucination; Action Completion Hallucination; Promotion, Coupon & Pricing Hallucination; Business Policy Hallucination; Conversation Memory Hallucination; User Information Hallucination; Out-of-Domain Questions

# 10. Realism rules
- Natural spoken Tamil for the region, not translated or literary prose. No forced English, no forced
  code-mixing, no repeated honorifics. Let the situation choose the words.
- Phenomena must be caused by the conditions and by earlier events, and may recur and compound (noise -> misheard
  amount -> clarification -> irritation -> interruption). Do not sprinkle one disturbance per turn.
- The customer is not obliged to cooperate; do not force success.
- The reference agent must be credible and policy-consistent given only what it saw: when it asks a safety or
  confirmation question and gets no answer, it asks again; it captures exactly what was requested ("after 6" is not
  "at 6"); free-text tool payloads contain only facts stated in the call or on record.
- Timings are synthetic; never describe them as measured.


MODE: NATURALISTIC.
Start from who this customer is, where they are, what they want and believe, what the business state is and how
the systems will behave. Let the call unfold from that. Some calls are simple; others become genuinely messy because
of the circumstances. Do not plan a list of phenomena and do not aim for any number of them. Identify the
evaluation opportunities only after the call is complete.

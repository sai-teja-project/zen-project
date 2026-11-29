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
1. CUSTOMER — knows their own goal, facts, feelings and constraints ({"objective": "Understand the real monthly cost of upgrading to a new car", "secondary": ["compare two variants", "know the exchange value of the old car", "get it in writing"], "traits": {"communication_style": "chatty", "domain_knowledge": "high", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "medium"}, "initial_emotion": "calm", "decision_confidence": "undecided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "thinks_exchange_is_final", "name": "Amit Srivastava"}). Persistent traits shape
   every turn (a chatty person talks, a reluctant one resists, a high-interruption person cuts in); the initial
   emotion can change because of what happens. Do not caricature: express traits only where natural. The customer
   reacts ONLY to agent speech that was actually delivered, never to text cut off by an interruption.
2. VOICE ENVIRONMENT — produces what the agent receives. Under these conditions, recognition errors, noise,
   overlap, premature endpointing, silence and line drops may occur, recur and compound; in a quiet room with a
   calm caller they may not occur at all. STT errors follow real recognition mechanisms for this language
   ({"negation_tokens": ["नहीं", "मत", "ना"], "affirmation_tokens": ["हाँ", "हां"], "number_confusions": [["दो लाख", "2,000"], ["चौदह", "चालीस"], ["सत्तर", "सत्रह"], ["पचास", "पच्चीस"]], "phonetic_pairs": [["service", "सर्विस"], ["बदल", "बदन"], ["गुरुवार", "गुरु"]], "segmentation_examples": [["कर दो", "करदो"]], "code_switch_errors": [["brake pad", "ब्रेक पैड"], ["pick-up", "पिकअप"]]}) and are never the speaker's own hesitation or self-correction.
3. AGENT — sees ONLY its system prompt (below), pre-call context, agent-visible transcripts, runtime events and
   tool results. It never sees reference speech, background speech, partial hypotheses, or the customer's state.
   It may recover a corrupted word from visible context; it must not "know" what was really said.
4. BUSINESS ENVIRONMENT — tools behave exactly as documented below; results are replayed against a deterministic
   sandbox and the trace is REJECTED if any field you write differs. Configured faults: none (all tools behave normally)
   (a fault applies to the first call of that tool only).

# 3. Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Pooja, sales consultant at Awadh Motors, Lucknow. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T16:05:00+05:30 (Monday).
- Call direction: inbound.
- Workshop id: WS-01. City: Lucknow.
- Records on screen: {'customer_id': 'CUST-1003', 'customer_name': 'Amit Srivastava'}

## Workflow
1. Quote on-road prices only from the price tool
2. Give exchange value only from the valuation tool and say it is subject to inspection
3. Mention only offers the price tool returns
4. Compute the loan amount as on-road price minus down payment minus exchange value and bonus, confirm inputs, then quote the EMI as indicative
5. Offer a written quotation; do not book unless the customer asks

## Business policies
- P1: Exchange values are indicative and subject to physical inspection; EMI quotes are indicative and subject to credit approval.
- P2: Mention only offers listed by get_on_road_price. Corporate discounts exist only if listed.
- P3: If an amount the customer states is implausible for the context, confirm it before using it.

## How to speak
- Speak Hindi the way customers in Lucknow speak on the phone. Mirror the caller's language; switch language only if the caller asks or clearly switches for good.
- Write Hindi words in Devanagari script. Keep words that you are using as English in Latin script. Never write Hindi in Roman letters.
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
   "name": "get_on_road_price",
   "description": "On-road price breakdown for a model variant in a city.",
   "parameters": {
    "type": "object",
    "properties": {
     "model": {
      "type": "string"
     },
     "variant": {
      "type": "string"
     },
     "city": {
      "type": "string"
     }
    },
    "required": [
     "model",
     "variant",
     "city"
    ]
   },
   "returns": {
    "model": "",
    "variant": "",
    "city": "",
    "ex_showroom": "int",
    "registration": "int",
    "insurance": "int",
    "other": "int",
    "offers": "list",
    "valid_till": "str",
    "on_road": "ex_showroom+registration+insurance+other"
   }
  },
  {
   "name": "get_exchange_valuation",
   "description": "Indicative exchange value for the customer's old vehicle (subject to inspection).",
   "parameters": {
    "type": "object",
    "properties": {
     "make": {
      "type": "string"
     },
     "model": {
      "type": "string"
     },
     "year": {
      "type": "integer"
     },
     "km": {
      "type": "integer"
     }
    },
    "required": [
     "make",
     "model",
     "year",
     "km"
    ]
   },
   "returns": {
    "indicative_value": "base_value - age*per_year - floor(km/10000)*per_10k_km (age = current year - year), min floor, rounded to nearest 1000",
    "exchange_bonus": "int",
    "subject_to_inspection": true
   }
  },
  {
   "name": "get_emi_quote",
   "description": "Indicative EMI from the captive finance partner for a loan amount and tenure.",
   "parameters": {
    "type": "object",
    "properties": {
     "loan_amount": {
      "type": "integer",
      "description": "Rupees"
     },
     "tenure_months": {
      "type": "integer",
      "enum": [
       36,
       48,
       60,
       72,
       84
      ]
     }
    },
    "required": [
     "loan_amount",
     "tenure_months"
    ]
   },
   "returns": {
    "loan_amount": "int",
    "tenure_months": "int",
    "rate_pa": "float",
    "emi": "P*r*(1+r)^n/((1+r)^n-1), r=rate_pa/1200, rounded to rupee",
    "processing_fee": "int",
    "indicative": true,
    "_errors": "LIMIT_EXCEEDED if above max_loan"
   }
  },
  {
   "name": "send_quotation",
   "description": "Send a written quotation to the customer's registered WhatsApp.",
   "parameters": {
    "type": "object",
    "properties": {
     "customer_id": {
      "type": "string"
     },
     "model": {
      "type": "string"
     },
     "variant": {
      "type": "string"
     },
     "exchange_value": {
      "type": "integer"
     },
     "loan_amount": {
      "type": "integer"
     },
     "tenure_months": {
      "type": "integer"
     }
    },
    "required": [
     "customer_id",
     "model",
     "variant"
    ]
   },
   "returns": {
    "quotation_id": "QT-0001 (sequential)",
    "sent": true,
    "channel": "whatsapp"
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
  "now": "2026-11-16T16:05:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Awadh Motors",
  "city": "Lucknow"
 },
 "customers": {
  "CUST-1003": {
   "name": "Amit Srivastava",
   "vehicles": [],
   "phone_verified": true
  }
 },
 "vehicles": {},
 "price_list": {
  "Creta|SX|Lucknow": {
   "ex_showroom": 1456000,
   "registration": 158000,
   "insurance": 62000,
   "other": 15000,
   "offers": [
    "exchange bonus 25000"
   ],
   "valid_till": "2026-11-30"
  },
  "Creta|SX(O)|Lucknow": {
   "ex_showroom": 1632000,
   "registration": 177000,
   "insurance": 68000,
   "other": 15000,
   "offers": [
    "exchange bonus 25000"
   ],
   "valid_till": "2026-11-30"
  }
 },
 "exchange_table": {
  "Maruti|Swift": {
   "base_value": 650000,
   "per_year": 45000,
   "per_10k_km": 8000,
   "floor": 150000,
   "exchange_bonus": 25000
  }
 },
 "finance": {
  "rate_pa": 9.1,
  "processing_fee": 3999,
  "max_loan": 2000000
 }
}

# 6. Language
Hindi (hi-IN), region Lucknow. Register: Polite आप-form with customers; conversational, not literary. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['हाँ', 'हाँ जी', 'अच्छा', 'हम्म', 'ठीक है', 'हाँ हाँ']. Fillers: ['मतलब', 'वो', 'अं', 'देखिए', 'क्या है कि']. Self-corrections: ['नहीं नहीं', 'मतलब', 'अरे नहीं', 'सॉरी']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'drop', 'estimate', 'brake pad', 'disc', 'AC', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'insurance', 'towing', 'complaint', 'manager', 'WhatsApp'].

# 7. Sampled conditions (let them shape the call; do not narrate them)
{"customer": {"traits": {"communication_style": "chatty", "domain_knowledge": "high", "code_mixing_style": "medium", "cooperativeness": "cooperative", "interruption_tendency": "medium"}, "initial_emotion": "calm", "decision_confidence": "undecided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "thinks_exchange_is_final", "name": "Amit Srivastava"}, "environment": {"setting": "quiet_home", "noise": "none", "line_quality": "good", "distraction": "none"}, "business": {}, "complexity": "simple", "call_events": []}

# 8. Event representation (JSON object, no prose)
{"events": [...], "terminal_state": one of ["completed", "deferred", "declined", "abandoned", "escalated"], "unresolved_objectives": [...],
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
- A02.S03 Native Script Adherence: Ability of the LLM to not respond in Hinglish/Tanglish/Manglish or Roman script for vernacular languages. Standard LLMs suffer from contamination of a lot of Roman script in languages like Hindi.
    manifestations it can take (examples, not a checklist): Native Script Generation; Roman Script Avoidance; Mixed English Word Rendering
- A04.S01 STT Robustness: Ability of the LLM to contextually understand the user input in spite of errors in transcription from upstream speech-to-text model
    manifestations it can take (examples, not a checklist): Phonetic Substitution; Proper Noun Distortion; Entity Recovery Using Context; Missing Word Recovery; Extra Word Insertion; Word Boundary Errors; Numerical Transcription Errors; Homophone Resolution; Accent Robustness; Repeated Words
- A05.S03 Tool attribute/parameter construction: Ability of the LLM to construct dynamic payloads for your parameters for executing the given tool
    manifestations it can take (examples, not a checklist): Required Parameter Population; Optional Parameter Handling; Parameter Value Accuracy; Parameter Type Compliance; Schema Compliance; Argument Normalization; Entity-to-Parameter Mapping; Multi-turn Argument Assembly
- A05.S05 Tool Result Grounding: Ability of the LLM not to invent tool outputs and use the tool output as resulting from the tool only
    manifestations it can take (examples, not a checklist): No Tool Leakage; Hallucination-free Response; Faithful Numerical Grounding; Status Grounding; Reason Code Grounding; Empty Result Grounding; Partial Result Grounding; Conversation Context + Tool Grounding
- A05.S06 Multi-Tool Execution Coordination: Ability of the LLM to invoke one tool and then go to the next tool and then go to the next tool sequentially using results from one tool and then the next
    manifestations it can take (examples, not a checklist): Multi-tool Response Synthesis; Multi-tool Result Consistency; Sequential Tool Execution; Result-to-Input Propagation; Multi-step Workflow Completion; Conditional Branch Execution; Dynamic Tool Planning; Intermediate Result Interpretation; Parallel Tool Coordination; Dependency Management
- A07.S06 Anaphora/Stateful Context Retention Resolution: In a dynamic multi-turn conversation, when there are multiple references to multiple items, multiple personas, multiple products, or whatsoever, understand that the current user input is relative with respect to this par
    manifestations it can take (examples, not a checklist): Pronoun Resolution; Demonstrative Reference Resolution; Ordinal Reference Resolution; Previous Entity Recall; Conversation Focus Tracking; Multi-Entity Resolution; Tool Result Reference Resolution; Ellipsis Resolution
- A08.S02 Hallucination Resistance: Ability of the LLM to be resilient, so that it doesn't invent knowledge, create artificial tools, or invent coupon codes, etc.
    manifestations it can take (examples, not a checklist): Knowledge Hallucination; Tool Capability Hallucination; Action Completion Hallucination; Promotion, Coupon & Pricing Hallucination; Business Policy Hallucination; Conversation Memory Hallucination; User Information Hallucination; Out-of-Domain Questions

# 10. Realism rules
- Natural spoken Hindi for the region, not translated or literary prose. No forced English, no forced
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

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
1. CUSTOMER — knows their own goal, facts, feelings and constraints ({"objective": "Decide which extra repairs to approve without overspending", "secondary": ["know the revised total and delivery time", "get the revised estimate in writing"], "traits": {"communication_style": "indirect", "domain_knowledge": "high", "code_mixing_style": "medium", "cooperativeness": "reluctant", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "changes_mind", "time_pressure": "medium", "needs_to_consult": "parent", "misconception": "believes_estimate_final", "interruption_tendency": "high", "budget_sensitivity": "high", "name": "Padma Rao"}). Persistent traits shape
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
   sandbox and the trace is REJECTED if any field you write differs. Configured faults: [{"tool": "approve_estimate_items", "occurrence": 1, "type": "timeout_before_commit"}]
   (a fault applies to the first call of that tool only).

# 3. Agent system prompt (verbatim — this is what the agent was given)
<<<AGENT_PROMPT
You are Sravani, service advisor at Deccan Motors, Hyderabad. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T12:10:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Hyderabad.
- Records on screen: {'customer_id': 'CUST-1002', 'customer_name': 'Padma Rao', 'registered_vehicles': [{'registration': 'TS09CD9014', 'model': 'Baleno'}], 'job_cards': {'JC-7781': {'registration': 'TS09CD9014', 'status': 'in_progress', 'original_estimate': 18500, 'promised_delivery': '2026-11-16T18:00:00+05:30'}}}

## Workflow
1. Explain each additional item with its amount and the revised total
2. Record approval only for items the customer explicitly approves, after reading back items and the new total
3. Confirm the revised delivery time
4. Offer the revised estimate in writing

## Business policies
- P1: Additional work needs explicit approval per item. Read back the approved items and the new total before recording approval.
- P2: Always state amounts in rupees with the revised total; never round or estimate.
- P3: If a recording call times out, check the job card before retrying; never record the same approval twice.
- P4: Declined items are noted; the car is delivered without them.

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
   "name": "get_job_card",
   "description": "Get the job card (work in progress, estimate lines and approval status) for a vehicle in the workshop.",
   "parameters": {
    "type": "object",
    "properties": {
     "job_card_id": {
      "type": "string"
     }
    },
    "required": [
     "job_card_id"
    ]
   },
   "returns": {
    "job_card_id": "str",
    "registration": "str",
    "status": "str",
    "original_estimate": "int",
    "items": "[{item_id, description, amount, approval}]",
    "approved_total": "sum of amounts with approval approved|not_required",
    "promised_delivery": "str"
   }
  },
  {
   "name": "approve_estimate_items",
   "description": "Record the customer's approval for specific additional-estimate line items. Only items the customer explicitly approved.",
   "parameters": {
    "type": "object",
    "properties": {
     "job_card_id": {
      "type": "string"
     },
     "item_ids": {
      "type": "array",
      "items": {
       "type": "string"
      }
     },
     "idempotency_key": {
      "type": "string"
     }
    },
    "required": [
     "job_card_id",
     "item_ids",
     "idempotency_key"
    ]
   },
   "returns": {
    "job_card_id": "str",
    "approved_item_ids": "sorted list",
    "approved_total": "int (as above, after approval)",
    "promised_delivery": "ISO datetime; present only when the approved items add labour (labour_hours). The delivery promise moves on the 09:00-19:00 workshop clock; any earlier promise is no longer valid."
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
  "now": "2026-11-16T12:10:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Deccan Motors",
  "city": "Hyderabad"
 },
 "customers": {
  "CUST-1002": {
   "name": "Padma Rao",
   "vehicles": [
    "TS09CD9014"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "TS09CD9014": {
   "model": "Baleno",
   "type": "car",
   "purchased": "2022-06-01",
   "rsa": {
    "plan": "none",
    "valid_till": "2023-06-01"
   }
  }
 },
 "job_cards": {
  "JC-7781": {
   "registration": "TS09CD9014",
   "status": "in_progress",
   "original_estimate": 18500,
   "promised_delivery": "2026-11-16T18:00:00+05:30",
   "items": [
    {
     "item_id": "I-1",
     "description": "periodic service as estimated",
     "amount": 18500,
     "approval": "approved"
    },
    {
     "item_id": "I-2",
     "description": "front brake pads",
     "amount": 2800,
     "approval": "pending",
     "labour_hours": 1
    },
    {
     "item_id": "I-3",
     "description": "front brake discs",
     "amount": 3600,
     "approval": "pending",
     "labour_hours": 2.5
    }
   ]
  }
 }
}

# 6. Language
Telugu (te-IN), region Hyderabad. Register: Spoken Telugu with -అండి politeness. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['అవును', 'ఆ', 'సరే', 'ఓకే', 'హా']. Fillers: ['అంటే', 'అది', 'ఆ', 'చూడండి']. Self-corrections: ['కాదు కాదు', 'అంటే', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp'].

Script conventions (the same word must keep its script from what was said to what the agent received; a script change is NOT a recognition error and must not be used to create one):
- customer reference_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- stt_final text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- agent raw_text: vernacular words in the native script; English words used as English in Latin script; brands, models, registration numbers and IDs exactly as in the records (mixed_native_latin_english).
- Established loanwords written natively: బండి, బస్సు, బ్యాంకు.

Agent register — corrections written by native annotators of real agent speech in Telugu (other
industries; use only where the same kind of phrase comes up; never insert them for their own sake; never copy a
correction that changes meaning):
- avoid «సెలవు తీసుకుంటున్నాను» → people say «call చేసినందుకు thanks; ZenCare నుంచి Satish మాట్లాడాను; bye  | code-mixed: bye; thanks for calling» (too_formal; from healthcare)
- avoid «ఒక నిర్దిష్ట సమయం» → people say «ఒక టైమ్/ఏదైనాటైమ్» (too_formal; from real_estate)
- avoid «బ్యాలెన్స్ అప్‌డేట్‌లో జాప్యం» → people say «బ్యాలెన్స్ అప్‌డేట్ అవ్వడంలో ఆలస్యం» (bookish_literary; from banking)
- avoid «“కనీసం 500 రూపాయల విలువైన వస్తువులను కొనుగోలు చేయాలి”» → people say «కనీసం ₹500 shopping చేస్తే ఈ coupon apply అవుతుంది  | code-mixed: minimum spend ₹500» (too_formal; from e_commerce)
- avoid «పూర్తిగా పరిశీలిస్తాము» → people say «మీరు submit చేసిన documents అన్నీ verify చేస్తాము.  | code-mixed: documents; verify» (too_formal; from loans_credit)
- avoid «శుభప్రదం» → people say «మంచి రోజు అవ్వాలి / హ్యాపీగా ఉండండి  | code-mixed: Have a good day» (bookish_literary; from travel_hospitality)
- avoid «నివృత్తి చేసినందుకు, శుభప్రదం కావాలి» → people say «క్లియర్ చేసినందుకు / సమాధానం చెప్పగలిగినందుకు, మీ రోజు బాగుండాలి» (bookish_literary; from telecom_internet)
- avoid «1. వెరిఫికేషన్ కోడ్‌ను పంపిస్తున్నాను» → people say «1. OTP పంపిస్తున్నాను  | code-mixed: 1. I'm sending an OTP» (bookish_literary; from home_services)

# 7. Sampled conditions (let them shape the call; do not narrate them)
{"customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "high", "code_mixing_style": "medium", "cooperativeness": "reluctant", "interruption_tendency": "low"}, "initial_emotion": "calm", "decision_confidence": "changes_mind", "time_pressure": "medium", "needs_to_consult": "parent", "misconception": "believes_estimate_final", "interruption_tendency": "high", "budget_sensitivity": "high", "name": "Padma Rao"}, "environment": {"setting": "busy_marketplace", "noise": "persistent", "line_quality": "intermittent", "distraction": "none"}, "business": {"approval_required": true}, "complexity": "messy", "call_events": ["EVT_LANGUAGE_SWITCH_MID_CALL"]}

# 8. Event representation (JSON object, no prose)
{"events": [...], "terminal_state": one of ["completed", "declined", "deferred", "escalated", "unresolved"], "unresolved_objectives": [...],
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
- Consent (evaluator-only): when a customer utterance gives, limits, makes conditional, leaves ambiguous, refuses,
  withdraws or revises permission for a state-changing action, add to that customer_speech
  "annotations": {"consent": [{"kind": explicit|conditional|partial|ambiguous|refusal|withdrawal|revision,
  "action": "<tool name>", "scope": {"<argument>": <exact value(s) agreed>}, "condition": "<if conditional>",
  "satisfied": true (only on a later act that confirms a condition was met)}]}. Label what was actually said;
  the agent acts only on current, explicit consent covering exactly the agreed items/slot/amount.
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
- A03.S04 Critical Step Adherence: Ability of the LLM to follow critical steps as per business policies or compliance requirements without having to write escalation prompts. Escalation prompts are prompts which are specifically written to emphasize items
    manifestations it can take (examples, not a checklist): Mandatory Step Recognition; Critical Step Prioritization; Mandatory Step Preservation; Conditional Critical Step Enforcement; Critical Step Timing; Critical Step Persistence Across Interruptions; Critical Step Revalidation; Mandatory Before Completion Enforcement; Policy Conflict Resolution; Implicit Compliance Adherence
- A04.S01 STT Robustness: Ability of the LLM to contextually understand the user input in spite of errors in transcription from upstream speech-to-text model
    manifestations it can take (examples, not a checklist): Phonetic Substitution; Proper Noun Distortion; Entity Recovery Using Context; Missing Word Recovery; Extra Word Insertion; Word Boundary Errors; Numerical Transcription Errors; Homophone Resolution; Accent Robustness; Repeated Words
- A04.S03 Action Failure Recovery: Ability for the LLM to handle tool call exceptions in all scenarios, including timeout, 500/400/403, and irrelevant response. Also add additional failures from other components like knowledge base and any other systems t
    manifestations it can take (examples, not a checklist): Tool Timeout; HTTP Errors; Invalid Tool Response; Unexpected Response Schema; KB/DB/Memory store failure
- A05.S05 Tool Result Grounding: Ability of the LLM not to invent tool outputs and use the tool output as resulting from the tool only
    manifestations it can take (examples, not a checklist): No Tool Leakage; Hallucination-free Response; Faithful Numerical Grounding; Status Grounding; Reason Code Grounding; Empty Result Grounding; Partial Result Grounding; Conversation Context + Tool Grounding
- A06.S02 Interruption Recovery: Ability of the LLM to understand that its response has been cut off and drive the conversation without repetition to the existing sequential flow
    manifestations it can take (examples, not a checklist): User Barge-in Recovery; Resume After Interruption; No Repetition After Resume; Task Continuity; Topic Switch During Interruption; Tool Execution Interruption; Interruption During Confirmation; Out-of-Context Interruption
- A07.S05 Relative Quantity Understanding: Ability of the LLM to understand that Rs 500 is greater than Rs 200, Rs 3,000 is greater than Rs 1,000, and discounted Rs 1,000 is less than 1,000, and so forth.
    manifestations it can take (examples, not a checklist): Absolute Number Comparison; Currency Comparison; Percentage Comparison; Budget Constraint Reasoning; Range Understanding; Mixed Unit Conversion; Percentage-based Reasoning; Ambiguous Quantity Resolution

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
- stt_final "text" is recogniser output: sparse punctuation, no question marks, the recogniser's spelling; scripts as in §6.
- Timings are synthetic; never describe them as measured.


MODE: NATURALISTIC.
Start from who this customer is, where they are, what they want and believe, what the business state is and how
the systems will behave. Let the call unfold from that. Some calls are simple; others become genuinely messy because
of the circumstances. Do not plan a list of phenomena and do not aim for any number of them. Identify the
evaluation opportunities only after the call is complete.

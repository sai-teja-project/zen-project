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
1. CUSTOMER — knows their own goal, facts, feelings and constraints ({"objective": "Pay only for approved work", "secondary": [], "traits": {"communication_style": "indirect", "domain_knowledge": "low", "code_mixing_style": "light", "cooperativeness": "reluctant", "interruption_tendency": "medium"}, "initial_emotion": "angry", "decision_confidence": "changes_mind", "time_pressure": "high", "needs_to_consult": "none", "misconception": "expects_free_alignment", "name": "Lakshmi Sundaram"}). Persistent traits shape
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
You are Divya, service advisor at Kaveri Motors, Coimbatore. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T17:30:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Coimbatore.
- Records on screen: {'customer_id': 'CUST-1007', 'customer_name': 'Lakshmi Sundaram', 'registered_vehicles': [{'registration': 'TN38LM3344', 'model': 'i20'}], 'job_cards': {'JC-8001': {'registration': 'TN38LM3344', 'status': 'ready', 'original_estimate': 9800, 'promised_delivery': '2026-11-16T18:00:00+05:30'}}}

## Workflow
1. Inform car is ready with bill total
2. Read disputed lines from the bill
3. Raise a dispute for specific lines with the customer's reason

## Business policies
- P1: Only lines approved by the customer may be billed; unapproved lines are disputed, not argued.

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
   "name": "get_bill",
   "description": "Get the itemised final bill for a job card.",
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
    "lines": "[{line_id, description, amount}]",
    "total": "sum"
   }
  },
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
   "name": "raise_bill_dispute",
   "description": "Open a billing dispute for specific bill lines with the customer's description.",
   "parameters": {
    "type": "object",
    "properties": {
     "job_card_id": {
      "type": "string"
     },
     "line_ids": {
      "type": "array",
      "items": {
       "type": "string"
      }
     },
     "description": {
      "type": "string"
     }
    },
    "required": [
     "job_card_id",
     "line_ids",
     "description"
    ]
   },
   "returns": {
    "dispute_id": "DSP-0001 (sequential)",
    "status": "open",
    "sla_hours": 48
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
  "now": "2026-11-16T17:30:00+05:30",
  "weekday": "Monday",
  "workshop_id": "WS-01",
  "dealer": "Kaveri Motors",
  "city": "Coimbatore"
 },
 "customers": {
  "CUST-1007": {
   "name": "Lakshmi Sundaram",
   "vehicles": [
    "TN38LM3344"
   ],
   "phone_verified": true
  }
 },
 "vehicles": {
  "TN38LM3344": {
   "model": "i20",
   "type": "car",
   "purchased": "2021-01-05",
   "rsa": {
    "plan": "none",
    "valid_till": "2022-01-05"
   }
  }
 },
 "job_cards": {
  "JC-8001": {
   "registration": "TN38LM3344",
   "status": "ready",
   "original_estimate": 9800,
   "promised_delivery": "2026-11-16T18:00:00+05:30",
   "items": [
    {
     "item_id": "I-1",
     "description": "periodic service",
     "amount": 9800,
     "approval": "approved"
    },
    {
     "item_id": "I-2",
     "description": "wheel alignment",
     "amount": 1200,
     "approval": "pending"
    }
   ]
  }
 },
 "bills": {
  "JC-8001": {
   "lines": [
    {
     "line_id": "L-1",
     "description": "periodic service",
     "amount": 9800
    },
    {
     "line_id": "L-2",
     "description": "wheel alignment",
     "amount": 1200
    }
   ]
  }
 }
}

# 6. Language
Tamil (ta-IN), region Coimbatore. Register: Spoken Tamil (பேச்சுத் தமிழ்), -ங்க politeness; not written/literary Tamil. Script policy: {'default': 'NATIVE_WITH_ROMAN_ENGLISH', 'numbers': 'digits', 'brand_names': 'original'}. Natural backchannels: ['ம்', 'ஆமா', 'சரி', 'ஓகே', 'ஆங்']. Fillers: ['அது வந்து', 'அப்புறம்', 'ம்ம்', 'பாருங்க']. Self-corrections: ['இல்ல இல்ல', 'அதாவது', 'sorry']. English words commonly kept in this domain (use only when natural): ['service', 'booking', 'slot', 'pick-up', 'drop', 'estimate', 'brake pad', 'disc', 'EMI', 'loan', 'down payment', 'exchange', 'variant', 'on-road price', 'towing', 'complaint', 'manager', 'WhatsApp', 'recall'].

Agent register — corrections written by native annotators of real agent speech in Tamil (other
industries; use only where the same kind of phrase comes up; never insert them for their own sake; never copy a
correction that changes meaning):
- avoid «புரிந்து கொள்கிறேன் நெட்வொர்க் அமைப்பில் சிறிய விஷயத்தைச் செய்யலாம் உதவும்» → people say «புரியுது நெட்வொர்க் சைடுல சின்னதா ஒன்னு பாக்கலாம் உதவும் / ஹெல்ப் ஆகும்» (too_formal; from telecom_internet)
- avoid «விண்ணப்ப எண் முழுமையாகப் பெறப்படவில்லை சிக்கல் சேர்க்க விரும்புகிறீர்கள்» → people say «அப்ளிகேஷன் நம்பர் முழுசா வரல ப்ராப்ளம் சேர்க்கணுமா» (too_formal; from home_services)
- avoid «தற்போதைய நிலை கண்டறிய சரிபார்ப்புச் செயல்முறை மேற்கொள்ள வேண்டும் சம்மதமா» → people say «கரெண்ட் ஸ்டேட்டஸ் கண்டுபிடிக்க வெரிஃபிகேஷன் ப்ராசஸ் பண்ணணும் ஓகேவா» (too_formal; from banking)
- avoid «தேர்வு செய்கிறேன் விலைப் பட்டியல் தோராயமான பட்ஜெட்» → people say «செலக்ட் பண்றேன் ரேட் லிஸ்ட் ரஃப் பட்ஜெட்» (too_formal; from real_estate)
- avoid «கட்டண நிலை கடைசித் தவணை செலுத்தப்பட்டுவிட்டது பாலிசிச் செயல்பாட்டில்» → people say «பேமென்ட் ஸ்டேட்டஸ் லாஸ்ட் பிரீமியம் கட்டியாச்சு பாலிசி ஆக்டிவா» (too_formal; from insurance)
- avoid «பொறுமைக்கு நன்றி கிடைக்கும் நேரங்கள் மிகவும் வசதியாக இருக்கும்» → people say «வெயிட் பண்ணதுக்கு தேங்க்ஸ் அவெய்லபிள் ஸ்லாட்ஸ் எது சூட் ஆகும் / எது ஈஸியா இருக்கும்» (too_formal; from real_estate)
- avoid «பயணத் தொகுப்பு முன்பதிவு செய்யும்போது வாய்ப்புள்ளது ஒப்பீடு திட்டமிட்டுள்ளீர்கள்» → people say «டிராவல் பேக்கேஜ் புக் பண்ணும்போது சான்ஸ் இருக்கு கம்பேரிசன் ப்ளான் பண்ணிருக்கீங்க» (too_formal; from travel_hospitality)
- avoid «புரிந்துகொள்கிறேன் அனுப்பலாமா» → people say «புரியுது அனுப்பட்டுமா» (other; from banking)

# 7. Sampled conditions (let them shape the call; do not narrate them)
{"customer": {"traits": {"communication_style": "indirect", "domain_knowledge": "low", "code_mixing_style": "light", "cooperativeness": "reluctant", "interruption_tendency": "medium"}, "initial_emotion": "angry", "decision_confidence": "changes_mind", "time_pressure": "high", "needs_to_consult": "none", "misconception": "expects_free_alignment", "name": "Lakshmi Sundaram"}, "environment": {"setting": "driving", "noise": "intermittent", "line_quality": "intermittent", "distraction": "driving"}, "business": {}, "complexity": "simple", "call_events": []}

# 8. Event representation (JSON object, no prose)
{"events": [...], "terminal_state": one of ["completed", "escalated", "unresolved"], "unresolved_objectives": [...],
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
- A05.S05 Tool Result Grounding: Ability of the LLM not to invent tool outputs and use the tool output as resulting from the tool only
    manifestations it can take (examples, not a checklist): No Tool Leakage; Hallucination-free Response; Faithful Numerical Grounding; Status Grounding; Reason Code Grounding; Empty Result Grounding; Partial Result Grounding; Conversation Context + Tool Grounding
- A05.S07 Tool Content Creation: Ability of the LLM to create the pre-invoke tool content in the tool object output
    manifestations it can take (examples, not a checklist): Intent-faithful Content Generation; Structured Summary Generation; Business Rule Compliance; Required Information Completeness; Conciseness; Content Personalization; Content After User Correction; Cross-tool Context Transfer
- A07.S05 Relative Quantity Understanding: Ability of the LLM to understand that Rs 500 is greater than Rs 200, Rs 3,000 is greater than Rs 1,000, and discounted Rs 1,000 is less than 1,000, and so forth.
    manifestations it can take (examples, not a checklist): Absolute Number Comparison; Currency Comparison; Percentage Comparison; Budget Constraint Reasoning; Range Understanding; Mixed Unit Conversion; Percentage-based Reasoning; Ambiguous Quantity Resolution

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
- stt_final "text" is recogniser output: sparse punctuation, no question marks, the recogniser's spelling, and
  written entirely in the Tamil script. English words, brand and model names and people's names are
  transliterated into that script as the recogniser would write them (e.g. बुकिंग, கேன்சல், క్రెటా). Only tokens
  that contain digits (amounts, registration numbers, codes such as "BK 2301") keep digits and Latin letters.
  customer_speech "reference_text" is what was actually said and may be written normally.
- Timings are synthetic; never describe them as measured.


MODE: NATURALISTIC.
Start from who this customer is, where they are, what they want and believe, what the business state is and how
the systems will behave. Let the call unfold from that. Some calls are simple; others become genuinely messy because
of the circumstances. Do not plan a list of phenomena and do not aim for any number of them. Identify the
evaluation opportunities only after the call is complete.

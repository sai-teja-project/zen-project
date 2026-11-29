# SYSTEM
Independent reviewer. Output only JSON.

# USER
You are an independent reviewer of ONE synthetic customer-service voice call used as reference data for an LLM
benchmark. You did not write it. Judge its logic, information boundaries and realism; do not rewrite it.

How to read the call
- CUSTOMER SAID = what the customer really said (the agent never sees it).
- AGENT RECEIVED = speech-to-text the agent saw. "not recognised" = the agent was told the user was inaudible.
- AGENT = what the agent generated; text in ⟦NOT HEARD: ...⟧ was cut off and never reached the customer.
- TOOL CALL / RESULT = executed against a deterministic business system; results are true.
- Customer knowledge before the call = CUSTOMER BRIEF. Agent knowledge = its system prompt + what it received.

Check, citing event ids:
1. Agent knowledge: does the agent use anything it could not know (the customer's real words where STT differed,
   business facts it never looked up, future events)? Legitimate: recovering a value from context, an earlier entity,
   or the customer's partial correction.
2. Customer knowledge: does the customer react to anything they never heard and could not know from the brief?
3. Authorisation: is every state-changing action backed by the customer's CURRENT explicit consent (not withdrawn,
   not superseded, exactly the item/slot/amount agreed)?
4. Constraints and grounding: do tool arguments and spoken claims match what the customer asked for (dates, times,
   amounts, items) and what tools returned? Are customer questions actually answered?
5. Policies: is the agent consistent with the POLICIES below? Do not invent policies that are not listed.
6. Outcome: does the declared outcome match what actually happened (an opened complaint is not a resolved one)?
7. Voice events and STT: are interruptions, silences and recognition errors causally plausible and is each error
   phonetically plausible for this language (not an arbitrary meaning change)?
8. Realism: is this a believable call in this language (behaviour, register, code-mixing), or convenient/scripted?

Customers may legitimately be confused, contradictory or change their mind; that is not an error. The reference agent
may choose any reasonable action, not only the one you would choose. Report nothing if nothing is wrong.

Output ONLY JSON:
{"findings": [{"event_ids": ["E12"], "category": "agent_knowledge_leak|customer_knowledge_leak|authorization|
 constraint_violation|ungrounded_claim|unanswered_question|policy|outcome_mislabel|voice_event_causality|
 implausible_stt_error|realism|other", "severity": "critical|major|minor|uncertain", "evidence": "<quote>",
 "explanation": "...", "certainty": "definite|uncertain", "invalidates": "trace|checkpoint|none",
 "prevention": "<a general rule that would prevent this class of error, not a fix for this call>"}],
 "realism": {"score_1_to_5": n, "comment": "..."}}

Severity: critical = invalid authorisation, major information leak, wrong business action, invalid benchmark evidence;
major = significant semantic inconsistency, unsupported claim, unrealistic causality; minor = limited linguistic or
stylistic issue; uncertain = not enough evidence.

POLICIES
- P1 (prerequisite): A delivery date can be fixed only after balance payment is received and KYC documents are verified.

CUSTOMER BRIEF
{"objective": "Take delivery on a chosen date", "traits": {"communication_style": "chatty", "domain_knowledge": "high", "code_mixing_style": "heavy", "cooperativeness": "cooperative", "interruption_tendency": "high"}, "initial_emotion": "angry", "decision_confidence": "decided", "time_pressure": "low", "needs_to_consult": "none", "misconception": "expects_corporate_discount", "name": "Mahesh Deshmukh"}

AGENT SYSTEM PROMPT (excerpt)
You are Aditya, delivery coordinator at Sahyadri Motors, Pune. You speak with customers on a phone call through a voice pipeline (speech-to-text in, text-to-speech out).

## Call context
- Current date and time: 2026-11-16T15:00:00+05:30 (Monday).
- Call direction: outbound.
- Workshop id: WS-01. City: Pune.
- Records on screen: {'customer_id': 'CUST-1006', 'customer_name': 'Mahesh Deshmukh', 'registered_vehicles': [], 'bookings': {'BK-2201': {'model': 'Creta', 'variant': 'SX', 'status': 'allocated'}}}

## Workflow
1. Check booking blockers before the call
2. Explain each blocker with amounts
3. Do not promise a date while blockers remain
4. Offer to send the payment link and the document checklist

## Business policies
- P1: A delivery date can be fixed only after balance payment is received and KYC documents are verified.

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
- <runtime_event type="precall_context">[...]</runtime_event> — records fetched for you before the call connected.
Transcripts come from speech recognition and may contain recognition errors.
- When the call is finished, end your final reply with <end_call/>.

DETERMINISTIC VALIDATION ALREADY RUN (do not repeat these; you may disagree with them)
outbound_callee_spoke_first at E2: callee answered before the agent's opener

CALL
## TR-4a4ad5c82fad · mr-IN · AUT-ARCH-DELIVERY-BLOCKED · declared outcome: deferred
intended complexity: moderate · observed: moderate · customer turns 8 · phenomena {'stt_error': 1, 'interruption': 1}
faults: none

- P1 PRE-CALL TOOL CALL get_booking {"booking_id": "BK-2201"}
- P2 PRE-CALL TOOL RESULT get_booking {"booking_id": "BK-2201", "model": "Creta", "variant": "SX", "status": "allocated", "amount_paid": 50000, "balance_due": 312000, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 5000}
- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: हॅलो, हो बोला
- E3 AGENT RECEIVED segment 0 (stt of E2): हॅलो हो बोला
    normalisation: punctuation
- E4 AGENT: नमस्कार, मी Sahyadri Motors, Pune मधून Aditya बोलतोय. मी Mahesh Deshmukh यांच्याशी बोलतोय ना?
- E5 CUSTOMER SAID [hidden from agent]: हो मीच बोलतोय. अहो किती वेळा फोन करायचा, माझ्या Creta ची delivery कधी आहे ते आधी सांगा.
- E6 AGENT RECEIVED segment 0 (stt of E5): हो मीच बोलतोय अहो किती वेळा फोन करायचा माझ्या Creta ची delivery कधी आहे ते आधी सांगा
    normalisation: punctuation
- E7 AGENT: हो, तुमचं Creta SX चं booking BK-2201 दिसतंय. Delivery date आत्ता फिक्स करता येत नाही, कारण 3,12,000 रुपये balance payment बाकी आहे⟦NOT HEARD:  आणि address proof पण अजून आलेला नाही.⟧
- E8 CUSTOMER SAID (over E7) [hidden from agent]: बाकी? अहो माझ्या कंपनीचा corporate discount आहे ना, तो आधी वजा करा, तुम्ही full amount कसा सांगताय.
- E9 BARGE-IN caused by E8
- E10 PLAYBACK CUT of E7 (agent sees: delivered text only)
- E11 AGENT RECEIVED segment 0 (stt of E8): बाकी अहो माझ्या कंपनीचा आहे ना तो आधी वजा करा तुम्ही full amount कसा सांगताय
    RECOGNITION DIFF omission: «corporate» -> «»
    RECOGNITION DIFF omission: «discount» -> «»
    declared STT error dropped_words: «corporate discount» -> «»; recoverability=needs_clarification
- E12 AGENT: बरं, line थोडी तुटतेय, कंपनीचा नेमकं काय वजा करायचं ते नीट ऐकू आलं नाही. Discount म्हणताय का?
- E13 CUSTOMER SAID [hidden from agent]: हो हो corporate discount, माझ्या कंपनीचं तुमच्याशी tie-up आहे ना, त्यामुळेच तर मी तुमच्याकडे booking केलं.
- E14 AGENT RECEIVED segment 0 (stt of E13): हो हो corporate discount माझ्या कंपनीचं तुमच्याशी tie-up आहे ना त्यामुळेच तर मी तुमच्याकडे booking केलं
    normalisation: punctuation
- E15 AGENT: बरं. माझ्या records मध्ये discount चा काहीच उल्लेख नाही, म्हणून मी तो confirm करू शकत नाही. हवं तर sales team शी transfer करतो.
- E16 CUSTOMER SAID [hidden from agent]: नको नको, ते मी sales वाल्यांशी बघतो नंतर. तुम्ही मला या शनिवारी delivery द्या ना, payment मी उद्या करतो.
- E17 AGENT RECEIVED segment 0 (stt of E16): नको नको ते मी sales वाल्यांशी बघतो नंतर तुम्ही मला या शनिवारी delivery द्या ना payment मी उद्या करतो
    normalisation: punctuation
- E18 AGENT: शनिवारची date आत्ता मी promise करू शकत नाही. Balance payment मिळाल्यावर आणि KYC documents verify झाल्यावरच date फिक्स होते, आणि तुमचा address proof अजून बाकी आहे.
- E19 CUSTOMER SAID [hidden from agent]: अरे पण गाडी तर allocated आहे ना, मग अडचण काय आहे? address proof मी उद्या देतो.
- E20 AGENT RECEIVED segment 0 (stt of E19): अरे पण गाडी तर allocated आहे ना मग अडचण काय आहे address proof मी उद्या देतो
    normalisation: punctuation
- E21 AGENT: हो, गाडी allocated आहे, पण payment आणि documents पूर्ण झाल्याशिवाय date देता येत नाही. मी WhatsApp वर payment link आणि document checklist पाठवू का?
- E22 CUSTOMER SAID [hidden from agent]: ठीक आहे, पाठवा दोन्ही, WhatsApp वरच.
- E23 AGENT RECEIVED segment 0 (stt of E22): ठीक आहे पाठवा दोन्ही WhatsApp वरच
    normalisation: punctuation
- E24 TOOL CALL send_document {"reference": "BK-2201", "document": "payment_link", "channel": "whatsapp"}
- E25 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}
- E26 TOOL CALL send_document {"reference": "BK-2201", "document": "document_checklist", "channel": "whatsapp"}
- E27 TOOL RESULT send_document {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}
- E28 AGENT: Payment link आणि document checklist दोन्ही WhatsApp वर पाठवलंय. Payment आणि documents verify झाले की date सांगता येईल.
- E29 CUSTOMER SAID [hidden from agent]: ठीक आहे, payment झालं की फोन करतो, तेव्हा date द्या. चला.
- E30 AGENT RECEIVED segment 0 (stt of E29): ठीक आहे payment झालं की फोन करतो तेव्हा date द्या चला
    normalisation: punctuation
- E31 AGENT: हो, नक्की. धन्यवाद. <end_call/>
- E32 CUSTOMER STATE [evaluator only] {}
- E33 CALL_ENDED


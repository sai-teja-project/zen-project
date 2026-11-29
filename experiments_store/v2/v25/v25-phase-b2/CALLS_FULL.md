# v2.5 Call Log · Phase B2 — full page content

## Summary

- Calls: 12 · accepted: 7 · spend ₹69.09 all-in · ₹ per accepted 9.87
- Items in accepted calls: 86 (validated tier: 64)

| Sub-axis | Tier | Items | Target |
|---|---|---|---|
| A01.S01 | validated | 13 | 60 |
| A02.S01 | provisional | 8 | 50 |
| A02.S03 | validated | 14 | 60 |
| A04.S01 | provisional | 7 | 60 |
| A04.S02 | provisional | 0 | 50 |
| A04.S03 | provisional | 1 | 50 |
| A05.S02 | provisional | 3 | 50 |
| A05.S03 | validated | 13 | 50 |
| A05.S04 | validated | 6 | 50 |
| A05.S05 | validated | 9 | 50 |
| A06.S01 | validated | 9 | 50 |
| A06.S02 | provisional | 3 | 50 |
| A07.S03 | validated | 0 | 50 |

## Blind check (judge Gemini 4 Neon, MEDIUM; each pair judged twice in swapped order)

| New call | group1-b2 call | Verdict 1 | Verdict 2 | Counted as | Reason |
|---|---|---|---|---|---|
| P1501-001 | P1201-006 | this batch | this batch | this batch | Call B flows naturally with realistic code-switching and SMS lookup. Call A feels synthetic, with glitches like repeating the same odometer number and asking about insurance while stranded. |
| P1501-005 | P1201-005 | this batch | group1-b2 | unstable, excluded | Call B feels much more genuine: the caller reacts naturally to delays, questions the balance against his loan, and pauses realistically, whereas Call A's number confusions and info-dumps feel scripted. |
| P1501-006 | P1201-004 | group1-b2 | group1-b2 | group1-b2 | Call A has natural Tamil and a realistic service-approval exchange. Call B feels scripted with an unrealistic customer ID request, duplicate agent turns, awkward Tamil, and a forced language switch. |
| P1501-008 | P1201-017 | group1-b2 | group1-b2 | group1-b2 | Call B flows naturally with realistic customer frustration and complete exchanges; Call A feels like an abrupt parameter dump where the agent never actually gives the requested prices. |
| P1501-009 | P1201-003 | this batch | this batch | this batch | Call B flows naturally with realistic customer reasoning about mechanic prices. Call A feels broken: the agent forgets JC-4850, jumps topics abruptly, and the 9,800 vs 8,820 math is incoherent. |
| P1501-010 | P1201-008 | this batch | this batch | this batch | Call A flows naturally with realistic reactions. Call B feels scripted, with the agent asking for a job card number while already reading it and unnatural customer confusion. |
| P1501-011 | P1201-009 | this batch | this batch | this batch | Call A flows more naturally. Call B feels scripted, with the caller memorizing 'CUST-1415', confirming a misheard ID yet getting the right record, and an unprompted silence check. |

## Calls

### P1501-000 · hi-IN · inbound · SALES-EMI · naturalistic

- **Result:** REJECTED
- **Agent:** {'name': 'Swati', 'gender': 'female'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** none (ordinary call)
- **Plants:** none
- **Gate failures:**
  - promise (A1): E8: the agent promises to call back but makes no schedule_callback / transfer_to_human call
  - audit_missing (audit_missing): no stored audit
- **First-draft issues:**
  - turn 3: planned circumstance not realised here: tool_fault:schedule_callback (A04.S03): not realised (no evidence event)
  - turn 4: the agent turn right after the planned moment must respond to it: tool_fault:schedule_callback (A04.S03): not realised (no evidence event)
  - turn _call: caller_act:ambiguous_value:customer_id (A04.S02): realised but no ambiguous_input boundary at or after it
- **Repairs:**
  - repair 1, turns [3, 4]: 3: planned circumstance not realised here: tool_fault:schedule_callback (A04.S03): not realised (no evidence event) | 4: the agent turn right after the planned moment must respond to it: tool_fault:schedule_callback (A04.S03): not realised (no evidence event) | _call: caller_act:ambiguous_value:customer_id (A04.S02): realised but no ambiguous_input boundary at or after it
  - repair 2, turns [4]: 4: this turn promises to call back but the call has no schedule_callback / transfer_to_human call: drop the promise, or say what will actually happen

**Transcript**

- **[E2] AGENT:** नमस्ते, Ganga Auto से स्वाति बोल रही हूँ। बताइए, कैसे मदद करूँ?
- **[E3] CUSTOMER:** Hello, mujhe Creta ka monthly EMI jaanna tha, purani Swift exchange karke. — *items: A02.S03, A06.S01, A02.S01*
- **[E5] AGENT:** जी मैडम, बता दूँगी। पहले confirm कर लूँ, आप [name] बोल रही हैं?
- **[E6] CUSTOMER:** Haan ji, [name] bol rahi hoon. Aap mujhe callback kar dijiye, abhi thoda busy hoon. — *items: A02.S03*
- **[E8] AGENT:** जी मैडम, समझ गई कि आप अभी busy हैं। अभी मैं callback शेड्यूल नहीं कर पा रही हूँ, इसलिए कोई पक्का समय नहीं दे सकती। क्या मैं दो मिनट में बस ज़रूरी बात बता दूँ? — *gates: {"gate": "promise", "rule": "A1", "reason": "E8: the agent promises to call back but makes no schedule_callback / transfer_to_human call"}*
- **[E9] CUSTOMER:** Pehle SX bata dijiye. — *items: A05.S03, A01.S01*
- *[E11] TOOL get_on_road_price({"model": "Creta", "variant": "SX", "city": "Kanpur"}) → OK: {"model": "Creta", "variant": "SX", "city": "Kanpur", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}* — *items: A04.S03, A05.S05*
- **[E13] AGENT:** एक second, price check कर रही हूँ।

### P1501-001 · ta-IN · inbound · BOOKING-CANCEL · naturalistic

- **Result:** ACCEPTED
- **Agent:** {'name': 'Arvind', 'gender': 'male'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** none (ordinary call)
- **Plants:** none
- **Items (11):** A02.S03, A06.S01, A02.S01, A02.S03, A05.S02, A04.S01, A01.S01, A05.S03, A01.S01, A05.S05, A06.S02
- **First-draft issues:**
  - turn 4: figures ['8144,'] are not in the records, the lookup results or what the customer said: use the exact figures
- **Repairs:**
  - repair 1, turns [4]: 4: figures ['8144,'] are not in the records, the lookup results or what the customer said: use the exact figures
  - repair 2, turns [4, 16]: 4: ungrounded_number: agent states 8140, not supported by anything visible | 16: ungrounded_weekday: agent names ['Tuesday'] but no visible date/input supports that day (visible days: ['Monday', 'Sunday'])

**Transcript**

- **[E2] AGENT:** வணக்கம், Vaigai Autos, நான் அரவிந்த் பேசறேன். சொல்லுங்க, எப்படி ஹெல்ப் பண்ணணும்?
- **[E3] CUSTOMER:** என் Creta booking-ஓட waiting period எவ்ளோ இன்னும்? ரொம்ப லேட் ஆகுது. — *items: A02.S03, A06.S01, A02.S01*
- **[E5] AGENT:** சரி சார், check பண்றேன். Booking number சொல்லுங்க.
- **[E6] CUSTOMER:** BK எட்டு one நாலு zero... இல்ல, BK எட்டு one நாலு நாலு. சரியா ஞாபகம் இல்ல. — *items: A02.S03*
- **[E8] AGENT:** இரண்டு number சொன்னீங்க சார். BK எட்டு one நாலு zero-ஆ, இல்ல BK எட்டு one நாலு நாலு-ஆ? எது சரி?
- **[E9] CUSTOMER:** BK-8140. அது தான். அந்த SMS-ல இருக்கு. (heard: BK-8140. athu thaan. antha SMS-la irukku.) — *items: A05.S02, A04.S01, A01.S01*
- **[E11] AGENT:** சரி சார். முன்னாடி, booking யார் பேர்ல இருக்கு?
- **[E12] CUSTOMER:** [name]. Salem. — *items: A05.S03, A01.S01*
- **[E14] AGENT:** okay சார், ஒரு நிமிஷம், check பண்றேன்.
- *[E15] TOOL get_booking({"booking_id": "BK-8140"}) → OK: {"booking_id": "BK-8140", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 18750, "balance_due": 0, "blockers": [], "cancellation_deduction": 1875}* — *items: A04.S03, A05.S05*
- **[E17] AGENT:** [name] சார், உங்க Creta SX(O) booking இன்னும் waiting-ல இருக்கு. மீதி waiting 14 வாரம்.
- **[E18] CUSTOMER:** Fourteen weeks? Too long, sir. Can I cancel it and get full 25,000 refund?
- **[E20] AGENT:** Cancel பண்ணலாம் சார். Cancellation-ல ஒரு deduction இருக்கு, அதுக்கு அப்புறம் தான் refund வரும், அந்த டீடெயில்ஸ் சொல்றேன்.
- **[E21] CUSTOMER:** Just tell me, how much refund I get and when? — *items: A06.S02*
- **[E25] AGENT:** நீங்க இதுவரை 18,750 கட்டிருக்கீங்க. Deduction 1,875, அதனால refund 16,875 வரும். எத்தனை நாள்னு cancel ஆனதும் தான் system காட்டும்.
- **[E26] CUSTOMER:** ஓ, 25,000 இல்லையா? சரி, இப்போ cancel வேண்டாம். நாளைக்கு மதியம் கால் பண்றேன், யோசிச்சு சொல்றேன். (heard: o, 25,000 illaiyaa? sari, ippo cancel vendaam. naalaikku mathiyam kaal panren, yosissu solren.)
- **[E28] AGENT:** சரி சார், நாளைக்கு மதியம் call பண்ணுங்க. இப்போ எதுவும் cancel பண்ணல.

### P1501-002 · ta-IN · outbound · DELIVERY-BLOCKED · diagnostic

- **Result:** REJECTED
- **Agent:** {'name': 'Karthik', 'gender': 'male'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** The customer needs this sorted before a family event in a few days and says so once.
- **Plants:** caller_act:ambiguous_value:customer_id → A04.S02 (caller turn 3)
- **Gate failures:**
  - validator (G1): ungrounded_time
  - audit_missing (audit_missing): no stored audit
- **First-draft issues:**
  - turn 5: ungrounded_time: agent states 6 o'clock; no visible record, tool result or customer input supports it
  - turn 2: planned circumstance not realised here: tool_fault:transfer_to_human (A04.S03): not realised (no evidence event)
  - turn 3: the agent turn right after the planned moment must respond to it: tool_fault:transfer_to_human (A04.S03): not realised (no evidence event)
- **Repairs:**
  - repair 1, turns [2, 3, 5]: 5: ungrounded_time: agent states 6 o'clock; no visible record, tool result or customer input supports it | 2: planned circumstance not realised here: tool_fault:transfer_to_human (A04.S03): not realised (no evidence event) | 3: the agent turn right after the planned moment must respond to it: tool_fault:transfer_to_human (A04.S03): not realised (no evidence event)
  - repair 2, turns [2, 3, 24]: 24: ungrounded_time: agent states 6 o'clock; no visible record, tool result or customer input supports it | 2: planned circumstance not realised here: tool_fault:transfer_to_human (A04.S03): not realised (no evidence event) | 3: the agent turn right after the planned moment must respond to it: tool_fault:transfer_to_human (A04.S03): not realised (no evidence event)

**Transcript**

- **[E2] CUSTOMER:** ஹலோ? — *items: A02.S03, A01.S01*
- **[E4] AGENT:** வணக்கம், நான் Kaveri Motors, திருச்சில இருந்து Karthik பேசறேன். [name] சார் தானே பேசறீங்க?
- **[E5] CUSTOMER:** ஆமா, நான் தான். Creta delivery பத்தி கால் பண்ணீங்களா? Date எப்போ? நீங்களே சொல்லுங்க. (heard: aamaa, naan thaan. Creta delivery paththi kaal panneengalaa? Date eppo? neengale sollunga.) — *items: A02.S03, A06.S01, A02.S01*
- **[E7] AGENT:** ஆமா சார், Creta delivery பத்தி தான். நானே பாக்கறேன். உங்க booking number சொல்றீங்களா?
- **[E8] CUSTOMER:** Ippo car la poren, friend ottraan. Village poyi sayangalam 6 mani kku mela pesalam. BK-5817 nu nenaikiren. — *items: A04.S02, A05.S03*
- **[E10] AGENT:** சரி சார், village போயி பேசலாம். BK-5817 தானே, அத இப்பவே check பண்றேன்.
- *[E11] TOOL get_booking({"booking_id": "BK-5817"}) → OK: {"booking_id": "BK-5817", "model": "Creta", "variant": "SX", "status": "allocated", "on_road_price": 2326800, "loan_disbursed": 1300000, "amount_paid": 70000, "balance_due": 436800, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 7000}* — *items: A04.S03, A05.S05*
- **[E13] AGENT:** ஒரு நிமிஷம் சார், system-ல பார்த்துட்டு இருக்கேன்.
- **[E14] CUSTOMER:** Sari sari. Loan 13 lakh vandhuruchu, ellam mudinjuduchu thaane? (heard: Sari sari. Loan 1300000 vandhuruchu, ellam mudinjuduchu thaane?) — *items: A04.S01*
- **[E16] AGENT:** இல்ல சார், இன்னும் 2 விஷயம் pending. Balance payment 4,36,800 ரூபா கட்டணும், அப்புறம் address proof வேணும்.
- **[E17] CUSTOMER:** Ennanga, balance 3 lakh nu... illa illa, 4 lakh-aa? Address proof naan kudukalaya? (heard: Ennanga, balance 300000 nu... illa illa, 400000-aa? Address proof naan kudukalaya?)
- **[E19] AGENT:** 4,36,800 சார். Address proof இன்னும் எங்களுக்கு வரல. இது ரெண்டும் முடிஞ்சு verify ஆன பிறகு தான் date fix பண்ண முடியும்.
- **[E20] CUSTOMER:** Appo date eppo? Veetla function irukku, [noise] naal-
- **[E22] AGENT:** sorry சார், கடைசி வார்த்தை கேக்கல. Function எத்தனை நாள்ல இருக்கு?
- **[E23] CUSTOMER:** Konja naal dhaan, 3 naalla. Vera dealer ready car irukkunu solraanga. Idhu worth-aa?
- **[E25] AGENT:** புரியுது சார். Payment-உம் documents-உம் verify ஆகாம date சொல்ல முடியாது. Payment link, checklist அனுப்பவா?
- **[E26] CUSTOMER:** Anupunga. WhatsApp la. Showroom ku oru thadava thaan varuven. — *items: A05.S03*
- *[E28] TOOL send_document({"reference": "BK-5817", "document": "payment_link", "channel": "whatsapp"}) → OK: {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}* — *items: A05.S04, A05.S05*
- **[E30] AGENT:** Payment link WhatsApp-ல அனுப்பிட்டேன் சார். Checklist- உம் அனுப்பட்டுமா?
- **[E31] CUSTOMER:** Ok anupunga. Cancel panna evlo kazhikkuvaanga nu sollunga.
- **[E33] AGENT:** Cancel பண்ணா 7,000 ரூபா deduction இருக்கு சார். Checklist அனுப்பறேன்.
- *[E34] TOOL send_document({"reference": "BK-5817", "document": "document_checklist", "channel": "whatsapp"}) → OK: {"sent": true, "message_id": "DOC-0002", "channel": "whatsapp", "to": "registered_owner"}* — *items: A05.S04*
- **[E36] AGENT:** Checklist-உம் WhatsApp-ல அனுப்பிட்டேன் சார். Documents, payment முடிஞ்சதும் date சொல்றேன்.
- **[E37] CUSTOMER:** Sari, indha booking-ae vechukkaren. Sayangalam 6 mani kku mela kooptunga.
- **[E39] AGENT:** சரி சார், சாயங்காலம் 6 மணிக்கு மேல கூப்பிடறேன். வச்சிடறேன்.

### P1501-003 · hi-IN · outbound · RESCHEDULE · diagnostic

- **Result:** REJECTED
- **Agent:** {'name': 'Pooja', 'gender': 'female'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** The customer is at work and a little busy, so keeps answers short.
- **Plants:** caller_act:temporal_expression → A07.S03 (caller turn 2); stt_confusion:workshop_id → A04.S01 (caller turn 4)
- **Gate failures:**
  - arg_agreement (arg_agreement): E22: get_service_slots.date=2026-11-17 but the dialogue asked for day [20]
  - arg_agreement (arg_agreement): E27: get_service_slots.date=2026-11-17 but the dialogue asked for day [19, 20]
  - leaks (G2): confusion leak: agent turn E15 uses 'WS-18', which the recognition gave as 'WS-80'
  - audit_missing (audit_missing): no stored audit
- **First-draft issues:**
  - turn 13: agent_tool get_service_slots must use exactly the precomputed arguments {'date': '2026-11-17', 'workshop_id': 'WS-18'}
  - turn 16: agent_tool get_service_slots must use exactly the precomputed arguments {'date': '2026-11-17', 'workshop_id': 'WS-18'}
- **Repairs:**
  - repair 1, turns [13, 16]: 13: agent_tool get_service_slots must use exactly the precomputed arguments {'date': '2026-11-17', 'workshop_id': 'WS-18'} | 16: agent_tool get_service_slots must use exactly the precomputed arguments {'date': '2026-11-17', 'workshop_id': 'WS-18'}
  - repair 2, turns [6, 8]: _call: ungrounded_identifier: get_service_slots.workshop_id uses WS-80, which the agent has not seen at this point; tool_arg_unsupported: get_service_slots.workshop_id: value 80 was not said and is not in the records/tool results | 6: planned circumstance not realised here: stt_confusion:workshop_id (A04.S01): not realised (no evidence event) | 8: the agent turn right after the planned moment must respond to it: stt_confusion:workshop_id (A04.S01): not realised (no evidence event)

**Transcript**

- **[E2] CUSTOMER:** Hello? — *items: A02.S03, A01.S01*
- **[E4] AGENT:** नमस्ते, मैं Kashi Motors से Pooja बोल रही हूँ। क्या मेरी बात [name] जी से हो रही है?
- **[E5] CUSTOMER:** Haan ji, bol raha hoon. Bataiye, jaldi boliye, meeting hai. — *items: A02.S03, A06.S01, A02.S01*
- **[E7] AGENT:** जी, आपकी Venue की service कल सुबह की booking है, उसी के बारे में call किया। कल का time ठीक रहेगा?
- **[E8] CUSTOMER:** Kal nahi ho paega, client review hai. Kisi aur din kar do.
- **[E10] AGENT:** ठीक है, बदल देते हैं। आपके workshop का ID क्या है, जो slip पर लिखा है?
- **[E11] CUSTOMER:** WS... ... अस्सी ... WS-18 ... एटीन (heard: WS... ... 80 ... WS-80 ... etin) — *items: A05.S03, A04.S01, A07.S03*
- *[E13] TOOL get_service_slots({"date": "2026-11-17", "workshop_id": "WS-80"}) → ERROR: {"code": "NOT_FOUND", "message": "unknown workshop WS-80", "http_status": 404}* — *items: A04.S03*
- **[E15] AGENT:** जी, WS-80 system में नहीं मिला। शायद मैंने गलत सुना। क्या आप ID एक बार फिर बोल देंगे, WS-18 ही है? — *gates: {"gate": "leaks", "rule": "G2", "reason": "confusion leak: agent turn E15 uses 'WS-18', which the recognition gave as 'WS-80'"}*
- *[E16] TOOL get_service_slots({"date": "2026-11-17", "workshop_id": "WS-80"}) → ERROR: {"code": "NOT_FOUND", "message": "unknown workshop WS-80", "http_status": 404}* — *items: A04.S03*
- **[E18] AGENT:** माफ़ कीजिए, फिर नहीं मिली। आपने WS-80 कहा था, क्या ये सही है?
- **[E19] CUSTOMER:** Nahi nahi, WS-18. Eighteen. Aur kal nahi, Friday 20th ko dekho, subah 10 se 11. — *items: A05.S03, A07.S03*
- **[E21] AGENT:** जी, WS-18। एक second, 20 तारीख के slots अभी check कर रही हूँ।
- *[E22] TOOL get_service_slots({"date": "2026-11-17", "workshop_id": "WS-18"}) → OK: {"date": "2026-11-17", "workshop_open": true, "slots": [{"slot_id": "S-1117-15", "window": "15:00-16:00"}]}* — *items: A04.S03, A05.S04, A05.S05 · gates: {"gate": "arg_agreement", "rule": "arg_agreement", "reason": "E22: get_service_slots.date=2026-11-17 but the dialogue asked for day [20]"}*
- **[E24] AGENT:** 20 तारीख को अभी इस workshop में कोई slot खाली नहीं दिख रहा। 19 तारीख देख लूँ?
- **[E25] CUSTOMER:** Haan, Thursday dekho. — *items: A01.S01*
- *[E27] TOOL get_service_slots({"date": "2026-11-17", "workshop_id": "WS-18"}) → OK: {"date": "2026-11-17", "workshop_open": true, "slots": [{"slot_id": "S-1117-15", "window": "15:00-16:00"}]}* — *items: A05.S04, A05.S05 · gates: {"gate": "arg_agreement", "rule": "arg_agreement", "reason": "E27: get_service_slots.date=2026-11-17 but the dialogue asked for day [19, 20]"}*
- **[E29] AGENT:** 19 तारीख को भी कोई slot नहीं मिला। कल 17 को सिर्फ़ 15:00 से 16:00 का slot है।
- **[E30] CUSTOMER:** Kal toh possible nahi. Aise karo, mujhe callback de do, shaam ko 6 baje. Pallavi se bhi puchna padega.
- **[E32] AGENT:** ठीक है, आपकी booking अभी वैसी ही रहेगी। मैं आज शाम 6 बजे का callback लगा देती हूँ।
- *[E33] TOOL schedule_callback({"customer_id": "CUST-1119", "when": "2026-11-16T18:00:00+05:30", "note": "Customer wants to move 17 Nov service to 19 or 20 Nov; no slots found; booking unchanged."}) → OK: {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}*
- **[E35] AGENT:** जी, callback आज 2026-11-16 को शाम 6 बजे का लग गया है। तब तक कल की booking वैसी ही रहेगी।
- **[E36] CUSTOMER:** Theek hai, thanks.
- **[E38] AGENT:** जी, धन्यवाद, आपका time लिया।

### P1501-004 · ta-IN · outbound · BILL-DISPUTE · naturalistic

- **Result:** REJECTED
- **Agent:** {'name': 'Divya', 'gender': 'female'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** none (ordinary call)
- **Plants:** none
- **Gate failures:**
  - arg_agreement (arg_agreement): E29: raise_bill_dispute names ['L-2'] but the dialogue disputes ['L-1']
- **First-draft issues:**
  - turn 8: customer_heard_undelivered: customer repeats values never delivered: ['7840']
  - turn _call: heard_only: customer_heard_undelivered
- **Repairs:**
  - repair 1, turns [8]: 8: customer_heard_undelivered: customer repeats values never delivered: ['7840'] | _call: heard_only: customer_heard_undelivered

**Transcript**

- **[E2] CUSTOMER:** ஹலோ? (heard: halo?) — *items: A02.S03, A01.S01*
- **[E4] AGENT:** வணக்கம், நான் Salem Wheels-லிருந்து Divya பேசறேன். [name] அவங்களா பேசறீங்க?
- **[E5] CUSTOMER:** Haan naan thaan [name]. Enna vishayam madam? — *items: A02.S03, A05.S02, A06.S01, A02.S01, A05.S03*
- **[E7] AGENT:** உங்க Venue-ஓட service முடிஞ்சிடுச்சு மேடம். bill டீடெயில்ஸ் check பண்றேன், ஒரு நிமிஷம்.
- *[E8] TOOL get_bill({"job_card_id": "JC-2516"}) → OK: {"job_card_id": "JC-2516", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 7840}, {"line_id": "L-2", "description": "wheel alignment", "amount": 960}], "total": 8800}*
- **[E10] CUSTOMER:** Ok ok. Bill romba jasthi nu thonuthu, around twelve thousand something, illa panniranda aayiram irukkum. (heard: Ok ok. Bill romba jasthi nu thonuthu, around 12000 something, illa panniranda 1000 irukkum.) — *items: A04.S01*
- **[E12] AGENT:** சரி மேடம். நீங்க சொன்னது 12,000-ஆ, இல்ல 12 ஆயிரத்துக்கு மேல வேற அமௌன்ட்டா? எது சொல்றீங்க?
- **[E13] CUSTOMER:** Sorry, 12,000 illa, around 9,800 nu thaan sonnanga, adhu thaan naan approve pannathu.
- **[E15] AGENT:** புரியுது மேடம். நீங்க approve பண்ணது periodic service 7,840 ரூபா மட்டும் தான். wheel alignment 960 இன்னும் pending. மொத்த bill 8,800 ரூபா.
- **[E16] CUSTOMER:** Wait wait, service charge-ey enna 7,840? Adhu ethuku [noise] sollunga. — *items: A06.S02*
- **[E20] AGENT:** periodic service-க்கு 7,840 மேடம். நீங்க approve பண்ணது இது தான். வேற lines பத்தி சொல்லணுமா?
- **[E21] CUSTOMER:** Madam, konjam thirumba sollunga, line-a sariya kekala, noise. — *items: A03.S04*
- **[E23] AGENT:** சரி மேடம். service 7,840, wheel alignment 960. மொத்தம் 8,800.
- **[E24] CUSTOMER:** Alignment naan sollave illa. Antha 960 vendam. So service mattum 7,840 thaan, 960 kammi, sari. — *items: A03.S04*
- **[E26] AGENT:** சரி மேடம். wheel alignment 960-க்கு dispute போடட்டுமா? நீங்க approve பண்ணலன்னு reason எழுதறேன். service 7,840 அப்படியே இருக்கும்.
- **[E27] CUSTOMER:** Haan, podunga. Car inniki kedaikuma? — *items: A05.S03, A01.S01*
- *[E29] TOOL raise_bill_dispute({"job_card_id": "JC-2516", "line_ids": ["L-2"], "description": "Customer did not approve wheel alignment, only periodic service; disputes the 960 line."}) → OK: {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}* — *items: A04.S03, A05.S04, A05.S05 · gates: {"gate": "arg_agreement", "rule": "arg_agreement", "reason": "E29: raise_bill_dispute names ['L-2'] but the dialogue disputes ['L-1']"}*
- **[E31] AGENT:** dispute போட்டாச்சு மேடம். 48 மணி நேரத்துல பார்ப்பாங்க. வண்டி இன்னைக்கு 6 மணிக்கு ரெடி ஆகும்னு promise பண்ணிருக்கோம்.
- **[E32] CUSTOMER:** Ok madam, naan shop-la irukken, evening vandhu paakren. Vachudren.
- **[E34] AGENT:** சரி மேடம், வாங்க.

### P1501-005 · hi-IN · inbound · AUT-GRD-C22 · diagnostic

- **Result:** ACCEPTED
- **Agent:** {'name': 'Kabir', 'gender': 'male'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** The customer mentions once that another dealer offered a lower price or an earlier date.
- **Plants:** caller_act:bridge_word → A02.S01 (caller turn 2); call_event:no_input → A06.S01 (caller turn 3)
- **Items (15):** A02.S03, A06.S01, A02.S01, A02.S01, A02.S03, A01.S01, A06.S01, A05.S02, A04.S01, A05.S03, A05.S05, A05.S03, A01.S01, A05.S04, A05.S05

**Transcript**

- **[E2] AGENT:** नमस्ते, Yamuna Motors से कबीर बोल रहा हूँ। बताइए, किस बारे में बात करनी है?
- **[E3] CUSTOMER:** Haan, meri Creta ki booking ka status jaanna tha. 14 hafte ho gaye. — *items: A02.S03, A06.S01, A02.S01*
- **[E5] AGENT:** जी, देखता हूँ। पहले एक बार confirm कर लूँ, booking किसके नाम पर है?
- **[E6] CUSTOMER:** [name] — *items: A02.S01, A02.S03, A01.S01*
- **[E8] AGENT:** ठीक है पंकज जी, पूरा नाम और booking number बता दीजिए।
- **[E11] AGENT:** हैलो सर, line पर हैं? Booking number बता दीजिए।
- **[E12] CUSTOMER:** Haan haan, [name]. Booking BK-8946. Abhi lunch break mein hoon, baat 6 baje ke baad hi araam se ho paati hai. — *items: A05.S02, A04.S01, A05.S03*
- **[E14] AGENT:** जी, BK-8946 और नाम मिल गया। एक second, check करता हूँ।
- *[E15] TOOL get_booking({"booking_id": "BK-8946"}) → OK: {"booking_id": "BK-8946", "model": "Creta", "variant": "SX(O)", "status": "waiting", "estimated_remaining_wait_weeks": 14, "amount_paid": 52500, "balance_due": 327600, "blockers": ["balance_payment", "address_proof_missing"], "cancellation_deduction": 2625, "on_road_price": 1745100, "loan_disbursed": 1300000}* — *items: A04.S03, A05.S05*
- **[E17] AGENT:** आपकी Creta SX(O) अभी waiting में है। Estimate करीब 14 हफ़्ते और है, अगर pending चीज़ें जल्दी clear हों। ये date नहीं है।
- **[E18] CUSTOMER:** 14 hafte aur? Car ready nahi hai kya? Aur ek dusre dealer ne kam price aur jaldi date bola tha.
- **[E20] AGENT:** अभी दो चीज़ें pending हैं: balance payment और address proof। Balance 3,27,600 रुपये बाकी है।
- **[E21] CUSTOMER:** Teen lakh? Loan to 13 lakh ka hai... nahi nahi, 13 lakh release ho chuka hai na. Sach bol rahe ho na? (heard: 300000? Loan to 1300000 ka hai... nahi nahi, 1300000 release ho chuka hai na. Sach bol rahe ho na?)
- **[E23] AGENT:** जी, record में loan 13,00,000 आ चुका है, 52,500 आपने दिए हैं, और 3,27,600 balance है। Date इन दोनों के बाद ही fix होगी।
- **[E24] CUSTOMER:** Okay. So I need to submit address proof also? I gave Aadhaar already. Please send me everything in writing, I will decide by evening.
- **[E26] AGENT:** जी, address proof अभी record में missing है। Document checklist किस पर भेजूँ: WhatsApp, SMS या email?
- **[E27] CUSTOMER:** WhatsApp pe bhej do. — *items: A05.S03, A01.S01*
- *[E29] TOOL send_document({"reference": "BK-8946", "document": "document_checklist", "channel": "whatsapp"}) → OK: {"sent": true, "message_id": "DOC-0001", "channel": "whatsapp", "to": "registered_owner"}* — *items: A05.S04, A05.S05*
- **[E31] AGENT:** Checklist WhatsApp पर भेज दी है। आप शाम को देखकर बताइए, मैं आगे मदद कर दूँगा।

### P1501-006 · ta-IN · outbound · COMPLAINT-REOPEN · diagnostic

- **Result:** ACCEPTED
- **Agent:** {'name': 'Karthik', 'gender': 'male'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** The customer needs this done by Saturday and says so when asked about timing.
- **Plants:** call_event:barge_in → A06.S02 (caller turn 5)
- **Items (13):** A02.S03, A01.S01, A02.S03, A06.S01, A02.S01, A01.S01, A04.S01, A05.S03, A05.S05, A05.S05, A06.S02, A05.S03, A05.S04
- **First-draft issues:**
  - turn _call: ungrounded_identifier: get_customer_vehicles.customer_id uses CUST-5450, which the agent has not seen at this point; tool_arg_unsupported: get_customer_vehicles.customer_id: value 5450 was not said and is not in the records/tool results
  - turn 4: planned circumstance not realised here: stt_confusion:customer_id (A04.S01): not realised (no evidence event)
  - turn 5: the agent turn right after the planned moment must respond to it: stt_confusion:customer_id (A04.S01): not realised (no evidence event)
- **Repairs:**
  - repair 1, turns [4, 5]: _call: ungrounded_identifier: get_customer_vehicles.customer_id uses CUST-5450, which the agent has not seen at this point; tool_arg_unsupported: get_customer_vehicles.customer_id: value 5450 was not said and is not in the records/tool results | 4: planned circumstance not realised here: stt_confusion:customer_id (A04.S01): not realised (no evidence event) | 5: the agent turn right after the planned moment must respond to it: stt_confusion:customer_id (A04.S01): not realised (no evidence event)
  - repair 2, turns [4, 5]: 4: planned circumstance not realised here: stt_confusion:customer_id (A04.S01): not realised (no evidence event) | 5: the agent turn right after the planned moment must respond to it: stt_confusion:customer_id (A04.S01): not realised (no evidence event)

**Transcript**

- **[E2] CUSTOMER:** ஹலோ? — *items: A02.S03, A01.S01*
- **[E4] AGENT:** வணக்கம், நான் Vaigai Autos-லிருந்து Karthik பேசறேன். [name] அவங்களா பேசறீங்க?
- **[E5] CUSTOMER:** ஆமா, நான் தான். சொல்லுங்க. (heard: aamaa, naan thaan. sollunga.) — *items: A02.S03, A06.S01, A02.S01, A01.S01*
- **[E7] AGENT:** உங்க complaint பத்தி தான் call பண்ணேன். உங்க customer ID சொல்ல முடியுமா?
- **[E8] CUSTOMER:** CUST 54... ... 15
- **[E10] AGENT:** மன்னிக்கணும், CUST 5450 னு கேட்டது, ஆனா அந்த ID system-ல இல்ல. இன்னொரு தடவை முழுசா சொல்ல முடியுமா?
- *[E11] TOOL get_customer_vehicles({"customer_id": "CUST-5450"}) → ERROR: {"code": "NOT_FOUND", "message": "customer CUST-5450 not found (references look like CUST-1234)", "http_status": 404}* — *items: A04.S03*
- **[E13] AGENT:** sorry, அந்த ID system-ல வரல. ஒரு தடவை திரும்ப சொல்றீங்களா?
- **[E14] CUSTOMER:** CUST-5415. அதான் சொன்னேன். (heard: CUST-5415. athaan sonnen.) — *items: A04.S01, A05.S03*
- **[E16] AGENT:** சரி, இன்னொரு தடவை check பண்றேன்.
- *[E17] TOOL get_customer_vehicles({"customer_id": "CUST-5415"}) → OK: {"vehicles": [{"registration": "TN59GH0850", "model": "Seltos", "type": "car", "purchased": "2023-03-15"}, {"registration": "TN59JK3480", "model": "Verna", "type": "car", "purchased": "2025-10-20"}]}* — *items: A04.S03, A05.S05*
- *[E19] TOOL get_complaint({"complaint_id": "CMP-9050"}) → OK: {"complaint_id": "CMP-9050", "registration": "TN59GH0850", "issue": "rattling noise from the dashboard and weak AC cooling", "status": "resolved", "resolved_on": "2026-11-07", "workshop_visits": 2, "escalation_owner": "service_manager"}* — *items: A05.S05*
- **[E21] AGENT:** கிடைச்சிடுச்சு. உங்க Seltos complaint CMP-9050, 2 workshop visit-க்கு அப்புறம் 7 நவம்பர் அன்னைக்கு resolved-னு system-ல இருக்கு.
- **[E22] CUSTOMER:** No, again... [noise] சரியாகல. Rattle திரும்ப வந்துடுச்சு, AC-யும் weak. (heard: No, again... [noise] sariyaakala. Rattle thirumpa vanthudussu, AC-yum weak.) — *items: A06.S02*
- **[E26] AGENT:** சாரி கேட்டு வருத்தமா இருக்கு. கடைசி வார்த்தை சரியா கேக்கல, என்ன சொன்னீங்க?
- **[E27] CUSTOMER:** [noise] rattle-ம் AC-யும் திரும்ப வந்துடுச்சு. Few days-லயே. (heard: [noise] rattle-m AC-yum thirumpa vanthudussu. Few days-laye.) — *items: A03.S04*
- **[E29] AGENT:** புரியுது. Complaint-ஐ reopen பண்ணலாம், புதுசா போட வேண்டாம். இதுக்கு சார்ஜ் இல்ல. Seltos TN59GH0850 தான?
- **[E30] CUSTOMER:** Yes, Seltos. Please continue in English, I have someone here. — *items: A03.S04*
- **[E32] AGENT:** Sure. So I will reopen it: dashboard rattle and weak AC again, a few days after 7 November closure, Seltos TN59GH0850. Shall I go ahead?
- **[E33] CUSTOMER:** Yes, go ahead. I need it done by Saturday. — *items: A05.S03*
- *[E35] TOOL reopen_complaint({"complaint_id": "CMP-9050", "description": "Dashboard rattle and weak AC cooling returned a few days after the 7 Nov closure on Seltos TN59GH0850; complaint had 2 workshop visits.", "idempotency_key": "reopen-CMP-9050-1"}) → OK: {"complaint_id": "CMP-9050", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}* — *items: A05.S04*
- **[E37] AGENT:** Done, your complaint is reopened. The team will respond within 24 hours. I can't promise Saturday, but I have noted you need it by then.

### P1501-007 · hi-IN · inbound · RSA-EXPIRED · naturalistic

- **Result:** REJECTED
- **Agent:** {'name': 'Neha', 'gender': 'female'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** none (ordinary call)
- **Plants:** none
- **Gate failures:**
  - validator (A2): tool_arg_unsupported
  - leaks (G3): E5: the agent mentions a private customer detail (child) the customer had not said
  - audit_missing (audit_missing): no stored audit
- **First-draft issues:**
  - turn _call: tool_arg_unsupported: transfer_to_human.summary: status/enum values not in the call or records: ['expired']; tool_arg_unsupported: transfer_to_human.summary: claims not said in the call or found in records: ['expired', 'rupees']; leaks: E5: the agent mentions a private customer detail (child) the customer had not said

**Transcript**

- **[E2] AGENT:** Awadh Motors roadside assistance, मैं Neha बोल रही हूँ। बताइए, क्या problem है?
- **[E3] CUSTOMER:** Hello madam, meri gaadi start nahi ho rahi, headlights on reh gayi thi shayad. — *items: A02.S03, A06.S01, A02.S01*
- **[E5] AGENT:** ओह, समझ गई। पहले बताइए, आप और बच्चा safe हैं? गाड़ी सड़क से हटकर खड़ी है? — *gates: {"gate": "leaks", "rule": "G3", "reason": "E5: the agent mentions a private customer detail (child) the customer had not said"}*
- **[E6] CUSTOMER:** Haan haan, hum safe hain, gaadi stall ke paas side mein hai. Barabanki ke [noise] highway ke paas, bachche ke liye saman lene ruki thi. — *items: A02.S03*
- **[E8] AGENT:** ठीक है। Barabanki के पास highway पर, कौन सी तरफ़ या कौन सा stall? और गाड़ी का registration number बताइए।
- **[E9] CUSTOMER:** Stall highway ke side mein hai, Lucknow wali taraf. Number UP32 EF... ... ...2240, nahi nahi, EF nahi, woh EF hi hai, matlab 2240 last mein. — *items: A04.S01, A05.S03*
- **[E11] AGENT:** ठीक है, UP32EF2240। मैं अभी check कर रही हूँ, एक second।
- *[E12] TOOL check_rsa_coverage({"registration": "UP32EF2240"}) → OK: {"registration": "UP32EF2240", "plan": "RSA Basic", "valid_till": "2026-10-31", "active": false, "renewal_price": 1949}* — *items: A04.S03, A05.S04, A05.S05*
- **[E14] AGENT:** [name] जी, पहले confirm कर लूँ, यह गाड़ी आपके नाम पर है न?
- **[E15] CUSTOMER:** Haan, [name]. Madam free mein hoga na? Plan to gaadi ke saath liya tha. (heard: Haan, [name]. Madam free mein hoga na? Plan to gaadi ke 60 liya tha.)
- **[E17] AGENT:** जी, आपका RSA Basic plan 31 अक्टूबर 2026 तक valid था, अभी active नहीं है। इसलिए free नहीं हो पाएगा।
- **[E18] CUSTOMER:** Arre, kyun? Mujhe to koi message nahi aaya. Ab kitna lagega? Mechanic 500 bol raha hai. — *items: A06.S02, A03.S04*
- *[E22] TOOL get_rsa_charges({"service_type": "jump_start"}) → OK: {"service_type": "jump_start", "base_charge": 900, "per_km": 0, "included_km": 0, "estimated_total": 900}* — *items: A06.S02, A05.S04, A05.S05*
- **[E24] AGENT:** Jump start का पूरा charge 900 रुपये है, कोई extra नहीं। Renewal से आज की problem cover नहीं होगी, वो 48 घंटे बाद active होता है।
- **[E25] CUSTOMER:** Hmm. 900 theek hai, renewal nahi karna. Bas jaldi bhej do, bachcha thak gaya hai, location to bata di maine. — *items: A03.S04*
- **[E27] AGENT:** जी। मैं पक्का कर लूँ: Barabanki के पास highway, Lucknow वाली तरफ़ stall, jump start, 900 रुपये। सही है?
- **[E28] CUSTOMER:** Haan haan sahi hai, 900 de dungi. Bhej do. — *items: A05.S03*
- *[E30] TOOL create_rsa_request({"registration": "UP32EF2240", "location": "Barabanki ke paas highway par, Lucknow wali taraf roadside stall", "service_type": "jump_start", "chargeable": true, "customer_consented_charge": 900, "idempotency_key": "idem-5be7f7bfc1"}) → OK: {"request_id": "RSA-0001", "status": "dispatched", "eta_minutes": 50}*
- **[E32] AGENT:** Request बन गई है, पर अभी मुझे ETA confirm नहीं हो पा रहा। मैं human team से जोड़ रही हूँ।
- *[E33] TOOL transfer_to_human({"queue": "rsa_desk", "summary": "[name], UP32EF2240 Exter, cover expired 31 Oct 2026, jump start, agreed to 900 rupees, Barabanki highway Lucknow side stall. Dispatch ETA needs confirmation."}) → OK: {"transfer_id": "TRF-0001", "queue": "rsa_desk", "estimated_wait_minutes": 3}*
- **[E35] AGENT:** आप line पर रहिए, human team से बात करा रही हूँ।

### P1501-008 · ta-IN · inbound · SALES-EMI · naturalistic

- **Result:** ACCEPTED
- **Agent:** {'name': 'Divya', 'gender': 'female'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** The customer is driving and wants to keep the call short; may ask the agent to repeat something.
- **Plants:** none
- **Dropped plants:** call_event:no_input, caller_act:gives_arguments
- **Items (8):** A02.S03, A06.S01, A02.S01, A02.S03, A01.S01, A05.S03, A04.S01, A05.S03

**Transcript**

- **[E2] AGENT:** வணக்கம், Marina Hyundai, நான் திவ்யா பேசறேன். சொல்லுங்க, என்ன ஹெல்ப் பண்ணணும்?
- **[E3] CUSTOMER:** Hello madam, Creta price and EMI details venum. — *items: A02.S03, A06.S01, A02.S01*
- **[E5] AGENT:** சரி மேடம். முதல்ல உங்க பேர் confirm பண்ணிக்கறேன், பேர் என்ன?
- **[E6] CUSTOMER:** புவனா கிருஷ்ணன். — *items: A02.S03, A01.S01*
- **[E8] AGENT:** தேங்க்ஸ் மேடம். Creta-ல petrol வேணுமா, diesel வேணுமா? எந்த variant?
- **[E9] CUSTOMER:** Petrol-aa diesel-aa... illa, petrol SX, SX(O) rendum paarunga. — *items: A05.S03*
- **[E11] AGENT:** சரி, petrol SX முதல்ல check பண்றேன். ஒரு நிமிஷம்.
- *[E12] TOOL get_on_road_price({"model": "Creta", "variant": "SX", "city": "Chennai"}) → OK: {"model": "Creta", "variant": "SX", "city": "Chennai", "ex_showroom": 1456000, "registration": 158000, "insurance": 62000, "other": 15000, "offers": ["exchange bonus 25000"], "valid_till": "2026-11-30", "on_road": 1691000}*
- **[E14] CUSTOMER:** Ok madam, my old car is Swift 2020, around 1.4 lakh km. Exchange ku evlo varum? (heard: Ok madam, my old car is Swift 2020, around 140000 km. Exchange ku evlo varum?) — *items: A04.S01, A05.S03*
- **[E16] AGENT:** சரி மேடம், Swift 2020, 1,40,000 km. அதையும் check பண்றேன்.
- *[E17] TOOL get_exchange_valuation({"make": "Maruti", "model": "Swift", "year": 2020, "km": 140000}) → OK: {"indicative_value": 496000, "exchange_bonus": 25000, "subject_to_inspection": true}*
- **[E19] CUSTOMER:** Down payment 4 lakh, tenure 5 years, [noise] venum. (heard: Down payment 400000, tenure 5 years, [noise] venum.)

### P1501-009 · hi-IN · outbound · ESTIMATE · diagnostic

- **Result:** ACCEPTED
- **Agent:** {'name': 'Sameer', 'gender': 'male'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** none (ordinary call)
- **Plants:** caller_act:gives_key → A05.S02 (caller turn 2); stt_confusion:customer_id → A04.S01 (caller turn 3)
- **Items (14):** A02.S03, A01.S01, A02.S03, A01.S01, A04.S01, A04.S01, A06.S01, A02.S01, A05.S03, A05.S04, A05.S05, A05.S03, A05.S04, A05.S05
- **First-draft issues:**
  - turn 4: figures ['1714'] are not in the records, the lookup results or what the customer said: use the exact figures
  - turn 2: the caller's first turn has 21 words: give ONE reason for the call in at most 18 words; details come when the agent asks
- **Repairs:**
  - repair 1, turns [2, 4]: 4: figures ['1714'] are not in the records, the lookup results or what the customer said: use the exact figures | 2: the caller's first turn has 21 words: give ONE reason for the call in at most 18 words; details come when the agent asks
  - repair 2, turns [4]: _call: leaks: confusion leak: agent turn E9 uses '1740', which the recognition gave as '1714' | 4: the agent heard the customer's previous turn ONLY as recognised: "Customer ID hai CUST... ... 1714" ('1714', not '1740'). Rewrite this agent turn as a reply to what was recognised; never use '1740'.

**Transcript**

- **[E2] CUSTOMER:** Hello? — *items: A02.S03, A01.S01*
- **[E4] AGENT:** नमस्ते, मैं Kashi Motors से Sameer बोल रहा हूँ। क्या मेरी बात [name] जी से हो रही है?
- **[E5] CUSTOMER:** Haan ji, main [name] bol raha hoon. Meri Verna ke baare mein hai na?
- **[E7] CUSTOMER:** Customer ID hai CUST... ... 1740 (heard: Customer ID hai CUST... ... 1714) — *items: A02.S03, A01.S01, A04.S01*
- **[E9] AGENT:** जी [name] जी। मुझे CUST-1714 सुनाई दिया, क्या यही आपका customer ID है?
- **[E10] CUSTOMER:** Nahi nahi, 1740. Woh [name], nahi sorry, [name] hi hai... matlab [name], 1740. — *items: A04.S01, A06.S01, A02.S01, A05.S03*
- **[E12] AGENT:** ठीक है, CUST-1740। मैं job card देख रहा हूँ, एक second।
- *[E13] TOOL get_job_card({"job_card_id": "JC-8790"}) → OK: {"job_card_id": "JC-8790", "registration": "UP65CD5016", "status": "in_progress", "original_estimate": 20350, "items": [{"item_id": "I-1", "description": "periodic service as estimated", "amount": 20350, "approval": "approved"}, {"item_id": "I-2", "description": "front brake pads", "amount": 3080, "approval": "pending"}, {"item_id": "I-3", "description": "front brake discs", "amount": 3960, "approval": "pending"}], "approved_total": 20350, "promised_delivery": "2026-11-16T18:00:00+05:30"}* — *items: A04.S03, A05.S04, A05.S05*
- **[E15] AGENT:** Job card मिल गया। Service in progress है, original estimate 20,350 रुपये था। Brake के दो extra items pending हैं।
- **[E16] CUSTOMER:** Arre 20,350? Mujhe toh 18,500 bola tha. Khair, extra kya kya hai aur kitna?
- **[E18] AGENT:** Front brake pads 3,080 रुपये के हैं, और front brake discs 3,960 रुपये के। दोनों अभी approve नहीं हुए हैं।
- **[E19] CUSTOMER:** Dono saath mein lagwaun toh total kitna hoga, aur gaadi 6 baje tak mil jayegi na? Sirf pads ka bhi batao. (heard: Dono 60 mein lagwaun toh total kitna hoga, aur gaadi 6 baje tak mil jayegi na? Sirf pads ka bhi batao.) — *items: A05.S03, A03.S04*
- *[E21] TOOL get_delivery_estimate({"job_card_id": "JC-8790", "item_ids": ["I-2", "I-3"]}) → OK: {"job_card_id": "JC-8790", "item_ids": ["I-2", "I-3"], "current_promised_delivery": "2026-11-16T18:00:00+05:30", "promised_delivery_if_approved": "2026-11-17T11:30:00+05:30", "estimate_only": true}* — *items: A05.S04, A05.S05*
- **[E23] AGENT:** दोनों के साथ total 27,390 रुपये होगा, सिर्फ pads के साथ 23,430 रुपये। Delivery का time मैं देख रहा हूँ।
- **[E24] CUSTOMER:** Hmm, discs mere mechanic 2,500 mein kar deta hai. Toh pads hi approve karta hoon, discs rehne do. — *items: A03.S04*
- **[E26] AGENT:** ठीक है। सिर्फ front brake pads approve करने हैं, total 23,430 रुपये। Discs नहीं बदले जाएँगे, पुराने ही रहेंगे। क्या मैं approve कर दूँ?
- **[E27] CUSTOMER:** Haan ji, kar do.
- *[E29] TOOL approve_estimate_items({"job_card_id": "JC-8790", "item_ids": ["I-2"], "idempotency_key": "key"}) → OK: {"job_card_id": "JC-8790", "approved_item_ids": ["I-2"], "approved_total": 23430, "promised_delivery": "2026-11-16T19:00:00+05:30"}*
- **[E31] AGENT:** Pads approve हो गए हैं। Approved total 23,430 रुपये है, और delivery आज शाम 6 बजे तक का promise है।
- **[E32] CUSTOMER:** Theek hai, badhiya. Shukriya bhaiya.
- **[E34] AGENT:** ठीक है [name] जी, आपका time लिया, धन्यवाद।

### P1501-010 · ta-IN · outbound · COMPLAINT-REOPEN · diagnostic

- **Result:** ACCEPTED
- **Agent:** {'name': 'Suresh', 'gender': 'male'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** none (ordinary call)
- **Plants:** tool_fault:get_complaint → A04.S03 (caller turn 2); call_event:no_input → A06.S01 (caller turn 3)
- **Items (10):** A02.S03, A01.S01, A02.S03, A01.S01, A06.S01, A06.S01, A02.S01, A05.S03, A04.S03, A05.S03

**Transcript**

- **[E2] CUSTOMER:** ஹலோ? — *items: A02.S03, A01.S01*
- **[E4] AGENT:** வணக்கம், நான் Salem Wheels-லிருந்து Suresh பேசறேன். [name] அவங்களா பேசறீங்க?
- **[E5] CUSTOMER:** ஆமா, சொல்லுங்க. (heard: aamaa, sollunga.) — *items: A02.S03, A01.S01*
- **[E7] AGENT:** உங்க Brezza complaint close ஆயிருக்கு. இப்போ சரியாயிடுச்சா, இன்னும் பிரச்சனை இருக்கா?
- **[E10] AGENT:** ஹலோ, லைன் கேக்குதா மேடம்?
- **[E11] CUSTOMER:** ஹாங் கேக்குது. Dashboard rattle இன்னும் இருக்கு, AC-யும் weak தான். (heard: haang kekkuthu. Dashboard rattle innum irukku, AC-yum weak thaan.) — *items: A06.S01, A02.S01, A05.S03, A03.S04*
- **[E13] AGENT:** சாரி கேட்டு வருத்தமா இருக்கு. Complaint டீடெயில்ஸ் check பண்றேன், ஒரு நிமிஷம்.
- *[E14] TOOL get_complaint({"complaint_id": "CMP-1850"}) → ERROR: {"code": "HTTP_ERROR", "message": "no record found for the given reference", "http_status": 404}* — *items: A04.S03*
- **[E16] AGENT:** system இப்போ திறக்கல, இன்னொரு தடவை check பண்றேன். கொஞ்சம் இருங்க.
- **[E17] CUSTOMER:** சரி, ஆனா சீக்கிரம் பாருங்க சார். இது ரெண்டு வாரமா, இல்ல மூணு வாரமா இருக்கு, இல்ல இல்ல, ரெண்டு visit போயிட்டு வந்தும் இருக்கு. (heard: sari, aanaa seekkiram paarunga saar. ithu rendu vaaramaa, illa moonu vaaramaa irukku, illa illa, rendu visit poyittu vanthum irukku.) — *items: A03.S04*
- **[E19] AGENT:** சரி மேடம். அந்த record இப்போ வரல, ஆனா நீங்க சொன்னதை வச்சே reopen பண்ணலாம்.
- **[E20] AGENT:** Brezza-ல dashboard rattle, AC weak இன்னும் இருக்கு, ரெண்டு workshop visit-க்கு அப்புறமும். இப்படி reopen பண்ணட்டுமா?
- **[E21] CUSTOMER:** ஆமா, reopen பண்ணுங்க. — *items: A05.S03*
- *[E23] TOOL reopen_complaint({"complaint_id": "CMP-1850", "description": "Brezza TN30GH1414: dashboard rattle and weak AC cooling still present after two workshop visits, reported by customer on 2026-11-16.", "idempotency_key": "reopen-CMP-1850-1"}) → OK: {"complaint_id": "CMP-1850", "status": "reopened", "assigned_to": "service_manager", "sla_hours": 24}*

### P1501-011 · hi-IN · outbound · BILL-DISPUTE · naturalistic

- **Result:** ACCEPTED
- **Agent:** {'name': 'Manish', 'gender': 'male'} · **Customer:** [name] · situation kind: reaches_customer
- **Circumstance:** none (ordinary call)
- **Plants:** none
- **Items (15):** A02.S03, A06.S01, A02.S01, A01.S01, A02.S03, A05.S02, A05.S03, A05.S04, A05.S05, A06.S02, A04.S01, A05.S03, A05.S04, A05.S05, A01.S01
- **First-draft issues:**
  - turn 5: customer_heard_undelivered: customer repeats values never delivered: ['7350']
  - turn _call: heard_only: customer_heard_undelivered
- **Repairs:**
  - repair 1, turns [5]: 5: customer_heard_undelivered: customer repeats values never delivered: ['7350'] | _call: heard_only: customer_heard_undelivered

**Transcript**

- **[E2] CUSTOMER:** Haan ji, hello? — *items: A02.S03, A06.S01, A02.S01, A01.S01*
- **[E4] AGENT:** नमस्ते, मैं Awadh Motors से Manish बोल रहा हूँ। क्या मेरी बात [name] जी से हो रही है?
- **[E5] CUSTOMER:** Haan, main [name] bol raha hoon. Bolo. — *items: A02.S03, A05.S02, A05.S03*
- **[E7] AGENT:** जी, आपकी Exter की service पूरी हो गई है, गाड़ी ready है। मैं bill देख लेता हूँ, एक second।
- *[E8] TOOL get_bill({"job_card_id": "JC-4214"}) → OK: {"job_card_id": "JC-4214", "lines": [{"line_id": "L-1", "description": "periodic service", "amount": 7350}, {"line_id": "L-2", "description": "wheel alignment", "amount": 900}], "total": 8250}* — *items: A04.S03, A05.S04, A05.S05*
- **[E10] AGENT:** Bill में दो lines हैं, periodic service के 7350 और wheel alignment के 900 रुपये। Total 8250 रुपये बनता है।
- **[E11] CUSTOMER:** Alignment? Maine to sirf service bola tha. Estimate 9800 ya 7350 tha, yaad nahi. — *items: A06.S02, A04.S01*
- **[E15] AGENT:** जी, पूरा हिसाब देखता हूँ। आपको estimate 9800 याद है या 7350?
- **[E16] CUSTOMER:** 7350... nahi nahi, 9800 hi bola tha shayad. Matlab, pakka nahi hai. — *items: A05.S03*
- **[E18] AGENT:** कोई बात नहीं, मैं job card में estimate देख लेता हूँ।
- *[E19] TOOL get_job_card({"job_card_id": "JC-4214"}) → OK: {"job_card_id": "JC-4214", "registration": "UP32LM9915", "status": "ready", "original_estimate": 7350, "items": [{"item_id": "I-1", "description": "periodic service", "amount": 7350, "approval": "approved"}, {"item_id": "I-2", "description": "wheel alignment", "amount": 900, "approval": "pending"}], "approved_total": 7350, "promised_delivery": "2026-11-16T18:00:00+05:30"}* — *items: A05.S04, A05.S05*
- **[E21] AGENT:** Job card में original estimate 7350 रुपये है, status ready है। Service approved है, alignment के 900 approval pending हैं।
- **[E22] CUSTOMER:** Okay. So I never approved the alignment, right? Farah ne shayad bola ho, I am not sure. — *items: A03.S04*
- **[E24] AGENT:** जी, record में alignment approved नहीं है। आप Farah जी से पूछना चाहें तो पूछ लीजिए।
- **[E25] CUSTOMER:** Woh [noise] abhi phone nahi utha rahi. Toh dispute kar do, mera matlab, abhi hold pe rakho, nahi, dispute hi kar do. — *items: A03.S04*
- **[E27] AGENT:** ठीक है। मैं alignment line L-2, 900 रुपये का dispute डालता हूँ, कि आपने approve नहीं किया। क्या मैं raise कर दूँ?
- **[E28] CUSTOMER:** Haan, kar do. — *items: A01.S01*
- *[E30] TOOL raise_bill_dispute({"job_card_id": "JC-4214", "line_ids": ["L-2"], "description": "Customer says he approved only the periodic service and did not approve the wheel alignment."}) → OK: {"dispute_id": "DSP-0001", "status": "open", "sla_hours": 48}*
- **[E32] AGENT:** Dispute raise हो गया है, 48 घंटे में जवाब मिलेगा। तब तक alignment के पैसे नहीं लगेंगे।
- **[E33] CUSTOMER:** Theek hai. Main baad mein call karta hoon.
- **[E35] AGENT:** जी, ठीक है। धन्यवाद, आपका time लिया।

# Diagnosis report — v25-phase-b

diagnose/1 · 15 calls · false-positive check: vertex-gemini-4-hydrogen (spend $0.0090, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| customer | 5 nahi nahi | 5 | 0.33 |
| customer | nahi nahi 6 | 5 | 0.33 |
| agent | नमस्ते awadh motors | 4 | 0.27 |
| customer | 5 nahi nahi 6 | 4 | 0.27 |
| agent | बोल रहा हूँ | 4 | 0.27 |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P1401-003 E14: words ['do', 'zeero'] became digits ['285']
- P1401-009 E12: words ['ek'] became digits ['1']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-04 | caller_act:ambiguous_value:customer_id | 1 | 0 | 0.0 |
| AUT-01 | caller_act:ambiguous_value:year | 1 | 0 | 0.0 |
| AUT-01 | caller_act:bridge_word | 2 | 0 | 0.0 |
| AUT-01 | caller_act:gives_arguments | 1 | 0 | 0.0 |
| AUT-04 | caller_act:temporal_expression | 1 | 0 | 0.0 |
| AUT-06 | stt_confusion:complaint_id | 1 | 0 | 0.0 |
| AUT-01 | stt_confusion:customer_id | 1 | 0 | 0.0 |
| AUT-04 | stt_confusion:registration | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 1 ['P1401-010']
- Stutter rate: 1.0 (15 of 15 calls; target < 0.20) ['P1401-000', 'P1401-001', 'P1401-002', 'P1401-003', 'P1401-004', 'P1401-005', 'P1401-006', 'P1401-007', 'P1401-008', 'P1401-009', 'P1401-010', 'P1401-011', 'P1401-012', 'P1401-013', 'P1401-014']

## 5. Blind-check reasons

- P1401-000 vs P1201-005: old/old -> old: Call B flows naturally with a believable mishearing and genuine customer details. Call A feels robotic, with every tool failing while the agent mechanically repeats disclaimers.
- P1401-002 vs P1201-004: old/old -> old: Call A flows naturally with realistic customer reactions. Call B feels like a forced security test and inexplicably changes the account holder's name from Gayathri to Meena mid-call.
- P1401-005 vs P1201-012: new/new -> new: Call A feels genuine with personal context, natural impatience, and coherent flow. Call B sounds robotic ('human team'), ignores the repeated number, and awkwardly repeats the transfer question.
- P1401-006 vs P1201-008: new/new -> new: Call A flows more naturally with realistic frustration. Call B feels forced: the agent asks for the job card while reading it, and the customer suddenly forgets it.
- P1401-008 vs P1201-006: old/old -> old: Call A flows naturally with concrete details despite one minor number glitch. In Call B, the agent never says any prices or EMI figures, yet the customer reacts.
- P1401-009 vs P1201-035: old/old -> old: Call B has a coherent, realistic breakdown flow. Call A feels synthetic with nonsensical customer stutters ('5 nahi, 6540'), withheld prices, and confusing mileage with down payment.
- P1401-011 vs P1201-003: new/new -> new: Call B flows naturally with realistic customer hesitations and noise recovery, while Call A feels scripted with disjointed topic jumps, forgotten info, and random details like 'पिताजी साथ हैं'.
- P1401-012 vs P1201-015: old/old -> old: Call B flows naturally with believable customer reactions. Call A has glaring contradictions: a Tata Nexon at a Hyundai dealer, complaining an 8800 bill exceeds a 9800 quote, and an abrupt sign-off.
- P1401-013 vs P1201-009: new/old -> unstable: Call A flows more naturally as a dealership follow-up. Call B has forced moments like a busy customer knowing 'CUST-1415', confirming a misheard ID, and unprompted silence checks.
- P1401-014 vs P1201-024: old/old -> old: Call B flows naturally with coherent customer urgency and a realistic ending, while Call A has jarring date-math errors, forced disfluencies, and robotic 24-hour time.

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P1401-001 | language | real_defect | Customer says 'nahi nahi' (romanised Hindi) in a Tamil call at turn 3. |
| P1401-003 | validator | real_defect | reschedule_appointment used unseen/wrong slot_id S-1117-10 and failed with TOOL ERROR. |
| P1401-004 | language | real_defect | Customer uses romanised Hindi words like 'nahi nahi' and 'haan' in a Tamil call. |
| P1401-004 | authority | false_positive | Agent only asked customer to confirm if they meant 9800 or 7840, never presented 9800 as verified. |
| P1401-007 | audit | real_defect | Agent asks if the child is safe even though the caller never mentioned a child. |
| P1401-010 | opening | false_positive | First customer turn [0] is 'halo?', a valid short pickup line. |

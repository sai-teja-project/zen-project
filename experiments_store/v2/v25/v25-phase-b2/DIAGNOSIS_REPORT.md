# Diagnosis report — v25-phase-b2

diagnose/1 · 12 calls · false-positive check: vertex-gemini-4-hydrogen (spend $0.0125, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| — | none | | |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P1501-007 E16: words ['saath'] became digits ['60']
- P1501-009 E20: words ['saath'] became digits ['60']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-01 | caller_act:gives_arguments | 1 | 0 | 0.0 |
| AUT-06 | stt_confusion:customer_id | 1 | 0 | 0.0 |
| AUT-01 | tool_fault:schedule_callback | 1 | 0 | 0.0 |
| AUT-01 | tool_fault:transfer_to_human | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 3 ['P1501-000', 'P1501-008', 'P1501-010']
- Stutter rate: 0.67 (8 of 12 calls; target < 0.20) ['P1501-001', 'P1501-002', 'P1501-004', 'P1501-005', 'P1501-007', 'P1501-008', 'P1501-009', 'P1501-011']

## 5. Blind-check reasons

- P1501-001 vs P1201-006: new/new -> new: Call B flows naturally with realistic code-switching and SMS lookup. Call A feels synthetic, with glitches like repeating the same odometer number and asking about insurance while stranded.
- P1501-005 vs P1201-005: new/old -> unstable: Call B feels much more genuine: the caller reacts naturally to delays, questions the balance against his loan, and pauses realistically, whereas Call A's number confusions and info-dumps feel scripted.
- P1501-006 vs P1201-004: old/old -> old: Call A has natural Tamil and a realistic service-approval exchange. Call B feels scripted with an unrealistic customer ID request, duplicate agent turns, awkward Tamil, and a forced language switch.
- P1501-008 vs P1201-017: old/old -> old: Call B flows naturally with realistic customer frustration and complete exchanges; Call A feels like an abrupt parameter dump where the agent never actually gives the requested prices.
- P1501-009 vs P1201-003: new/new -> new: Call B flows naturally with realistic customer reasoning about mechanic prices. Call A feels broken: the agent forgets JC-4850, jumps topics abruptly, and the 9,800 vs 8,820 math is incoherent.
- P1501-010 vs P1201-008: new/new -> new: Call A flows naturally with realistic reactions. Call B feels scripted, with the agent asking for a job card number while already reading it and unnatural customer confusion.
- P1501-011 vs P1201-009: new/new -> new: Call A flows more naturally. Call B feels scripted, with the caller memorizing 'CUST-1415', confirming a misheard ID yet getting the right record, and an unprompted silence check.

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P1501-000 | promise | false_positive | Agent explicitly states she cannot schedule a callback right now, no promise made. |
| P1501-002 | validator | false_positive | Customer explicitly requested a callback after 6 o'clock in turns 4 and 23. |
| P1501-003 | arg_agreement | real_defect | Customer asked for 20th, but tool was called with date 2026-11-17. |
| P1501-003 | arg_agreement | real_defect | Customer agreed to check 19th, but tool was called with date 2026-11-17. |
| P1501-003 | leaks | real_defect | Agent guessed WS-18 in turn [8] before customer clarified WS-80 vs WS-18. |
| P1501-004 | arg_agreement | false_positive | Dialogue disputes wheel alignment 960 (L-2), not periodic service 7,840 (L-1). |
| P1501-007 | validator | false_positive | Plan not active means expired, and रुपये means rupees; both were said in Hindi. |
| P1501-007 | leaks | real_defect | Agent asked about a child in turn 2 before the customer ever mentioned one. |

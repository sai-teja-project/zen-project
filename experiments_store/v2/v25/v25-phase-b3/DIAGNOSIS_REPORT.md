# Diagnosis report — v25-phase-b3

diagnose/1 · 12 calls · false-positive check: vertex-gemini-4-hydrogen (spend $0.0094, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| agent | ஒரு நிமிஷம் check பண்றேன் | 4 | 0.33 |
| agent | हूँ क्या मेरी बात | 4 | 0.33 |
| agent | जी से हो रही है | 4 | 0.33 |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P1601-010 E9: words ['ek'] became digits ['1']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-01 | caller_act:gives_arguments | 1 | 0 | 0.0 |
| AUT-04 | caller_act:temporal_expression | 2 | 0 | 0.0 |
| AUT-01 | caller_act:temporal_expression | 2 | 0 | 0.0 |
| AUT-01 | stt_confusion:customer_id | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 0 []
- Stutter rate: 0.17 (2 of 12 calls; target < 0.20) ['P1601-002', 'P1601-003']

## 5. Blind-check reasons

- P1601-000 vs P1201-006: old/old -> old: Call B has natural Tamil flow, realistic customer pushback, and believable urgency, while Call A feels forced with an unprompted customer ID and nonsensical mishearing.
- P1601-001 vs P1201-005: old/old -> old: Call B features natural Indian phrasing, a realistic 1030/1013 mishearing, and authentic details like PF funds and village address proof, whereas Call A feels abrupt and robotic.
- P1601-002 vs P1201-003: new/new -> new: Call B flows naturally with a realistic customer (griha pravesh urgency, checking with accountant). Call A feels robotic—the agent forgets an already-given job card and makes abrupt pivots.
- P1601-003 vs P1201-004: old/old -> old: Call A flows naturally with realistic customer questions and hesitation. Call B breaks realism when the customer unpromptedly guesses internal workshop codes (WS-95/WS-59).
- P1601-005 vs P1201-017: new/old -> unstable: Call B feels much more real: the customer has concrete context (lunch break, loan/Aadhaar details, Saturday deadline) and natural interruptions, whereas Call A feels slightly textbook.
- P1601-007 vs P1201-019: new/new -> new: Call A flows naturally with realistic customer pushback, while Call B has a glaringly unnatural exchange where the customer answers an unasked safety question and gives '150000 km' as distance.
- P1601-011 vs P1201-008: new/new -> new: Call B flows naturally with realistic code-switching and reactions. Call A has jarring errors: the agent re-asks for a job card while reading it, and the customer contradicts herself.

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P1601-004 | heard_only | false_positive | Agent said 13,230 in turn 5; validator missed comma formatting. |
| P1601-006 | validator | real_defect | Customer said CMP-8219, not CMP-8290, so CMP-8290 is ungrounded. |
| P1601-008 | validator | false_positive | Call is in Hindi, just transcribed in Roman script rather than Devanagari. |
| P1601-009 | eta | false_positive | 6 o'clock (6 மணி) is the 12-hour equivalent of 18:00. |
| P1601-010 | validator | real_defect | Agent stated 3 to 4 PM slot at turn 11 before calling get_service_slots at turn 12. |

# Diagnosis report — v25-phase-b4

diagnose/1 · 12 calls · false-positive check: (in-run labels) (spend $0.0164, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| agent | ஒரு நிமிஷம் check பண்றேன் | 5 | 0.42 |
| agent | जी से हो रही है | 4 | 0.33 |
| agent | confirm कर लूँ | 4 | 0.33 |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P1701-002 E17: words ['ek'] became digits ['1']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-04 | caller_act:temporal_expression | 1 | 0 | 0.0 |
| AUT-06 | caller_act:temporal_expression | 1 | 0 | 0.0 |
| AUT-01 | stt_confusion:customer_id | 1 | 0 | 0.0 |
| AUT-05 | stt_confusion:customer_id | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 0 []
- Stutter rate: 0.08 (1 of 12 calls; target < 0.20) ['P1701-001']

## 5. Blind-check reasons

- P1701-004 vs P1201-004: old/old -> old: Call A sounds natural and coherent, whereas Call B has an unnoticed billing math error, a forced noise mishearing, and robotic phrasing like 'extra line'.
- P1701-005 vs P1201-005: new/new -> new: Call B flows naturally with authentic reactions to the balance and a realistic signal drop, whereas Call A's back-to-back number confusions and agent phrasing feel forced.
- P1701-006 vs P1201-008: new/new -> new: Call B flows naturally with realistic noise recovery and language switching (despite misgendering Fathima as 'sir'). Call A has robotic glitches, like re-asking the job card number while reading it.
- P1701-007 vs P1201-012: new/new -> new: Call B has a vivid, stressful situation with natural customer reactions and interruptions, whereas Call A feels thin and ends with an unnatural, repetitive transfer loop.

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P1701-000 | validator | false_positive | Customer explicitly said 'assi hazaar' (80,000) in turn 3. |
| P1701-000 | validator | false_positive | Customer explicitly stated 'assi hazaar' (80,000) in turn 3. |
| P1701-001 | leaks | real_defect | Turn 16 contains the unfilled placeholder ⟦net_refund⟧ in agent speech. |
| P1701-002 | audit | real_defect | Turn 6 get_booking succeeded [TOOL OK], but agent in turn 7 claimed the same error occurred. |
| P1701-003 | validator | real_defect | Agent stated 3-4 PM slot at turn 9 before calling get_service_slots at turn 10. |
| P1701-008 | validator | real_defect | Loan amount 1200000 was never said and 1691000 - 266000 - 200000 equals 1225000. |
| P1701-009 | leaks | real_defect | Unfilled placeholder ⟦items.I-2.amount⟧ appears in agent turn 10. |
| P1701-009 | leaks | real_defect | Unfilled placeholder ⟦items.I-3.amount⟧ appears in agent turn 10. |
| P1701-009 | leaks | real_defect | Unfilled placeholder ⟦items.sum_pending⟧ appears in agent turn 10. |
| P1701-009 | leaks | real_defect | Unfilled placeholder ⟦items.sum[I-1+I-2]⟧ appears in agent turn 12. |
| P1701-009 | leaks | real_defect | Unfilled placeholder ⟦items.sum[I-1+I-2]⟧ appears in agent turn 14. |
| P1701-010 | turn_order | real_defect | In turn 6, the agent says CUST-5760 was not found before any tool call ran. |
| P1701-011 | eta | real_defect | Agent stated delivery at 6 PM, but tool result indicated 19:00 (7 PM). |

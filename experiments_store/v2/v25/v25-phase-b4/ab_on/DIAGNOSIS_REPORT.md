# Diagnosis report — ab_on

diagnose/1 · 4 calls · false-positive check: vertex-gemini-4-hydrogen (spend $0.0030, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| agent | பேசறேன் சொல்லுங்க என்ன ஹெல்ப் பண்ணணும் | 2 | 0.5 |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P1801-000 E16: words ['ek'] became digits ['1']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-01 | call_event:barge_in | 1 | 0 | 0.0 |
| AUT-01 | caller_act:gives_arguments | 1 | 0 | 0.0 |
| AUT-01 | stt_confusion:booking_id | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 0 []
- Stutter rate: 0.0 (0 of 4 calls; target < 0.20) []

## 5. Blind-check reasons

- no blind check in this run

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P1801-000 | leaks | real_defect | Turn 8 contains literal unfilled placeholder ⟦net_refund⟧ in agent speech. |
| P1801-001 | audit | real_defect | Customer asked to speak to the manager; agent neither connected them nor explained why not. |

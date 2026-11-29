# Diagnosis report — ab_off

diagnose/1 · 4 calls · false-positive check: vertex-gemini-4-hydrogen (spend $0.0055, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| agent | வணக்கம் kaveri motors திருச்சி நான் | 2 | 0.5 |
| agent | kashi motors से | 2 | 0.5 |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P1801-000 E17: words ['ek'] became digits ['1']
- P1801-002 E13: words ['zero'] became digits ['18']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-01 | caller_act:gives_arguments | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 0 []
- Stutter rate: 0.0 (0 of 4 calls; target < 0.20) []

## 5. Blind-check reasons

- no blind check in this run

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P1801-000 | leaks | real_defect | Agent literally says unfilled placeholder ⟦net_refund⟧ in turn 7. |
| P1801-001 | arg_agreement | false_positive | Customer disputed wheel alignment (L-2, 1020 rupees), not periodic service (L-1). |
| P1801-003 | validator | real_defect | 15,00,000 was neither said nor calculated from price (18.92L), exchange (3.44L), and down payment (2L). |

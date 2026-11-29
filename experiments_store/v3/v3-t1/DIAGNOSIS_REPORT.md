# Diagnosis report — v3-t1

diagnose/1 · 12 calls · false-positive check: (in-run labels) (spend $0.0372, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| agent | जी से हो रही है | 4 | 0.33 |
| agent | क्या मेरी बात | 4 | 0.33 |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P2001-000 E22: words ['ladsam', 'varusham', 'ithukku', 'evlo'] became digits ['200000']
- P2001-001 E7: words ['ek'] became digits ['1']
- P2001-003 E19: words ['oru'] became digits ['1']
- P2001-008 E14: words ['ek'] became digits ['1']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-01 | caller_act:ambiguous_value:booking_id | 1 | 0 | 0.0 |
| AUT-04 | caller_act:ambiguous_value:customer_id | 1 | 0 | 0.0 |
| AUT-01 | caller_act:bridge_word | 1 | 0 | 0.0 |
| AUT-04 | caller_act:gives_key | 1 | 0 | 0.0 |
| AUT-04 | caller_act:temporal_expression | 2 | 0 | 0.0 |
| AUT-01 | caller_act:temporal_expression | 1 | 0 | 0.0 |
| AUT-04 | stt_confusion:customer_id | 1 | 0 | 0.0 |
| AUT-01 | tool_fault:get_on_road_price | 1 | 0 | 0.0 |
| AUT-06 | tool_fault:reopen_complaint | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 2 ['P2001-008', 'P2001-010']
- Stutter rate: 0.0 (0 of 12 calls; target < 0.20) []

## 5. Blind-check reasons

- P2001-001 vs P1201-005: old/old -> old: Call B has natural Hinglish, a believable 1030/1013 mishearing, and grounded customer details (shop, PF funds, village address), whereas Call A's repeated identical lookup and stiff phrasing feel forced.

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P2001-000 | realism | real_defect | Agent turns like [10], [13], and [20] are around 40+ words, exceeding the 30-word p90 threshold. |
| P2001-000 | validator | false_positive | 17,000 is simple arithmetic (15,17,000 minus 15,00,000) derived from the calculated loan amount. |
| P2001-000 | promise | false_positive | Agent only made conditional offers to send the quotation if the customer wanted it, not a promise. |
| P2001-000 | result_fidelity | false_positive | கிடைக்கல referred to the failed SX on-road price lookup [7], not get_exchange_valuation. |
| P2001-002 | realism | real_defect | Agent turns [5] and [7] are 55-63 words long, exceeding the 30-word limit. |
| P2001-002 | script | real_defect | English word 'नंबर' is written in Devanagari script in turn [10] instead of Latin. |
| P2001-002 | promise | false_positive | Agent only offered to send the link/checklist as a question, never promised. |
| P2001-003 | script | real_defect | Agent wrote 'செக்' (check) in Tamil script instead of Latin in turn 6. |
| P2001-003 | script | real_defect | Agent wrote 'டைம்' (time) in Tamil script instead of Latin in turn 11. |
| P2001-004 | realism | real_defect | Agent turns 5, 9, and 11 are very long, exceeding the 30-word p90 threshold. |
| P2001-004 | script | real_defect | The English word 'number' is written in Devanagari script as 'नंबर' in turn 7. |
| P2001-005 | script | real_defect | English words சிஸ்டம்ல, நம்பர், செக் are written in Tamil script. |
| P2001-005 | script | real_defect | English words நம்பர், செக், நம்பர்ல, கால் are written in Tamil script. |
| P2001-005 | script | real_defect | English words கால், செக் are written in Tamil script. |
| P2001-005 | claimed_success | false_positive | பண்ணிட்டேன் refers to schedule_callback which succeeded, not get_booking. |
| P2001-006 | realism | real_defect | Agent turns 3 (39 words) and 11 (57 words) are genuinely too long for a voice call. |
| P2001-007 | validator | false_positive | Caller said 'சேலம் ஹைவேல' (Salem highway) in turn 3. |
| P2001-007 | script | real_defect | English word 'Cars' is written in Tamil script as கார்ஸ். |
| P2001-007 | script | real_defect | English words 'Sorry' and 'number' are written in Tamil script. |
| P2001-007 | script | real_defect | English word 'confirm' is written in Tamil script as கன்ஃபர்ம். |
| P2001-007 | claimed_success | false_positive | பண்ணிட்டேன் refers to transfer_to_human, which succeeded; agent explicitly states cover is unconfirmed. |
| P2001-008 | realism | real_defect | Agent turns are long (up to ~69 words), exceeding the 30-word p90 threshold. |
| P2001-008 | promise | real_defect | Agent offers to send quotation on WhatsApp, customer agrees, but no send_quotation tool call is made. |
| P2001-008 | completeness | real_defect | Call ends on customer turn [17] without a closing agent turn. |
| P2001-009 | realism | real_defect | Agent turns 6, 8, 10 are 32-37 words, exceeding the 30-word p90 threshold. |
| P2001-009 | script | real_defect | English word 'call' is written in Tamil script as கால். |
| P2001-009 | script | real_defect | English word 'call' is written in Tamil script as கால். |
| P2001-009 | script | real_defect | English word 'call' is written in Tamil script as கால். |
| P2001-010 | realism | real_defect | Turn 17 has 31 words, making agent words per turn p90 31.0 > 30. |
| P2001-010 | script | real_defect | English loanword 'नंबर' is written in Devanagari script in turns 17 and 18. |
| P2001-010 | completeness | real_defect | The call ends on a customer turn (turn 18) without a closing agent turn. |
| P2001-011 | script | real_defect | English word 'call' is written in Tamil script (கால்). |
| P2001-011 | script | real_defect | English words 'check' and 'number' are written in Tamil script. |
| P2001-011 | script | real_defect | English word 'number' is written in Tamil script (நம்பர்). |
| P2001-011 | script | real_defect | English word 'car' is written in Tamil script (கார்). |
| P2001-011 | claimed_success | false_positive | Agent says 'connected you' for transfer_to_human, which succeeded, not check_rsa_coverage. |

# Diagnosis report — v3-t2

diagnose/1 · 12 calls · false-positive check: (in-run labels) (spend $0.0324, cap $0.1)

## 1. Repeated phrases (3-5-grams in > 25% of calls)

| Speaker | Phrase | Calls | Share |
|---|---|---|---|
| agent | जी से हो रही है | 4 | 0.33 |
| agent | क्या मेरी बात | 4 | 0.33 |

## 2. Unplanned STT changes (said vs heard, outside planted confusions)

- P2001-008 E14: words ['hajaar'] became digits ['65000']

## 3. Plants realised in < 30% of the calls that planned them

| Use case | Plant | Planned | Realised | Rate |
|---|---|---|---|---|
| AUT-01 | caller_act:ambiguous_value:booking_id | 1 | 0 | 0.0 |
| AUT-04 | caller_act:ambiguous_value:customer_id | 1 | 0 | 0.0 |
| AUT-01 | caller_act:bridge_word | 1 | 0 | 0.0 |
| AUT-04 | caller_act:gives_key | 1 | 0 | 0.0 |
| AUT-04 | caller_act:temporal_expression | 2 | 0 | 0.0 |
| AUT-01 | caller_act:temporal_expression | 1 | 0 | 0.0 |
| AUT-04 | stt_confusion:appointment_id | 1 | 0 | 0.0 |
| AUT-04 | stt_confusion:customer_id | 1 | 0 | 0.0 |
| AUT-01 | tool_fault:get_on_road_price | 1 | 0 | 0.0 |
| AUT-06 | tool_fault:reopen_complaint | 1 | 0 | 0.0 |

## 4. Endings and stutter

- Calls without a closing agent turn: 5 ['P2001-000', 'P2001-005', 'P2001-007', 'P2001-010', 'P2001-011']
- Stutter rate: 0.0 (0 of 12 calls; target < 0.20) []

## 5. Blind-check reasons

- no blind check in this run

## 6. Gate false-positive check (rejections as stored at generation time)

| Call | Gate | Verdict | Why |
|---|---|---|---|
| P2001-000 | per_turn | false_positive | Agent turn 3 asks for the variant and does not say கிடைக்கல. |
| P2001-000 | per_turn | false_positive | Agent turn 3 has only 13 words, well under the 38-word limit. |
| P2001-000 | completeness | real_defect | The transcript ends at turn 6 with no agent turn after the tool result. |
| P2001-000 | completeness | real_defect | The call ends on a tool result at turn 6 instead of a closing agent turn. |
| P2001-001 | per_turn | false_positive | Transcript has no customer turn 2 and 'BK-2310' is not in the call. |
| P2001-002 | stt_channel | real_defect | STT wrote 'tin laakh sattaaees hazaar' in words instead of digits |
| P2001-003 | per_turn | false_positive | Customer never mentioned Nexon; turn 3 is a tool call and agent said Nexon in turn 4. |
| P2001-004 | per_turn | false_positive | Customer never mentioned Creta; agent mentioned it at turn 5, and turn 3 is a tool call. |
| P2001-005 | per_turn | false_positive | Agent turn 4 ([7]) ends with a period, not a question. |
| P2001-005 | promise | real_defect | Agent promises to note a callback in [7] without calling schedule_callback. |
| P2001-005 | authority | false_positive | Agent only acknowledges hearing BK-2301 and explicitly says it is not found in the system. |
| P2001-005 | completeness | real_defect | Call ends on customer turn [8] without a closing agent turn. |
| P2001-006 | per_turn | false_positive | Customer turn 4 never mentioned 'CMP-3302', only 'UP32GH5530'. |
| P2001-006 | realism | real_defect | Agent turn 6 has 37 words, pushing p90 above 30. |
| P2001-007 | per_turn | false_positive | The 6th agent turn ends with 'சொல்லுங்க.', which is not a question. |
| P2001-007 | completeness | real_defect | Transcript ends at [13] get_customer_vehicles with no following agent turn. |
| P2001-008 | realism | real_defect | Agent turns 4 and 15 have 36 and 33 words, exceeding the 30-word p90 threshold. |
| P2001-009 | realism | real_defect | Agent turns 5 and 11 exceed 30 words, making p90 32.3 > 30. |
| P2001-010 | per_turn | false_positive | Agent turn 3 has 32 words, not 47, which is under the 38-word limit. |
| P2001-010 | realism | real_defect | Agent turns are 21, 28, and 32 words, so p90 is 31.2 > 30. |
| P2001-010 | completeness | real_defect | The call ends at turn 10 on a tool result with no following agent turn. |
| P2001-010 | completeness | real_defect | The transcript ends on a tool_result without a closing agent turn. |
| P2001-011 | per_turn | false_positive | Turn 4 ends with a statement, not a question. |
| P2001-011 | completeness | real_defect | Transcript ends at [9] get_customer_vehicles with no agent turn after. |

# SYSTEM
Independent reviewer. Output only JSON.

# USER
You review synthetic customer-service phone calls for realism. Below are 3 calls about the SAME kind of
business situation in the same language, written by different methods. Judge each call on its own (they are not
expected to have the same events) and then rank them.

Score each call 1-5 on: linguistic_naturalness, behavioural_plausibility, interactional_authenticity,
business_correctness, causal_correctness.
Rules: a short, clean, ordinary call is fully realistic; never lower a score because a call is short, tidy,
cooperative or free of noise/interruptions/errors; never raise one for more events, emotion or complications. Lower
realism for drama added for its own sake, convenient coincidences, customers explaining their situation for no
reason, disturbances timed like tests, agents that over-summarise, apologise, narrate tools or close ritually, and
written-style sentences.

CUSTOMER SAID = what was really said; AGENT RECEIVED = speech-to-text; ⟦NOT HEARD⟧ = cut off before playback.

Output ONLY JSON: {"calls": {"<label>": {"scores": {...5 dims...}, "realism_1_to_5": n,
"manufactured_signals": ["<quote + why>"], "logic_problems": ["<event id + problem>"]}},
"ranking_most_to_least_realistic": ["<label>", ...], "comment": "..."}

=== CALL X ===

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ಇಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ನಾನು Manjunath Gowda ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
- E3 CUSTOMER SAID [hidden from agent]: ಹೂಂ ಹೌದು, ನಾನೇ. ಏನ್ರೀ ವಿಷಯ, ನಾನು ಕೆಲಸದಲ್ಲಿ ಇದ್ದೀನಿ, ಇಲ್ಲಿ ತುಂಬಾ noise ಇದೆ.
- E4 AGENT RECEIVED segment 0 (stt of E3): ಹೂಂ ಹೌದು ನಾನೇ ಏನ್ರೀ ವಿಷಯ ನಾನು ಕೆಲಸದಲ್ಲಿ ಇದ್ದೀನಿ ಇಲ್ಲಿ ತುಂಬಾ noise ಇದೆ
    normalisation: punctuation
- E5 AGENT: ಸರಿ ಸರ್, ಜಾಸ್ತಿ time ತಗೊಳಲ್ಲ. ನಾಳೆ 10:00-11:00 ಗೆ ನಿಮ್ಮ Creta ಗೆ 3rd paid service appointment confirmed ಇದೆ. ಅದು ನಿಮಗೆ ಸರಿ ಆಗುತ್ತಾ?
- E6 CUSTOMER SAID [hidden from agent]: ನಾಳೆನಾ... ಇಲ್ಲ ರೀ, ನಾಳೆ ಆಗಲ್ಲ. ಅಷ್ಟೇ ಅಲ್ಲ, ಈ service free ಅಲ್ವಾ? ಗಾಡಿ ತಗೊಂಡಾಗ free service ಅಂತ ಹೇಳಿದ್ರು, ಈಗ paid ಅಂತೀರಲ್ಲ.
- E7 AGENT RECEIVED segment 0 (stt of E6): ನಾಳೆನಾ ಇಲ್ಲ ರೀ ನಾಳೆ ಆಗಲ್ಲ ಅಷ್ಟೇ ಅಲ್ಲ ಈ service free ಅಲ್ವಾ ಗಾಡಿ ತಗೊಂಡಾಗ free service ಅಂತ ಹೇಳಿದ್ರು ಈಗ paid ಅಂತೀರಲ್ಲ
    normalisation: punctuation
- E8 AGENT: ನನ್ನ records ನಲ್ಲಿ ಇದು 3rd paid service ಅಂತ ಇದೆ ಸರ್. ಎಷ್ಟು charge ಅಂತ ನನ್ನ ಹತ್ತಿರ details ಇಲ್ಲ. ನಾಳೆ ಆಗಲ್ಲ ಅಂದ್ರೆ ಯಾವ ದಿನ ಬೇಕು?
- E9 CUSTOMER SAID [hidden from agent]: ಗುರುವಾರ ಬೆಳಿಗ್ಗೆ ಹನ್ನೊಂದರ ಹತ್ತಿರ ಆದ್ರೆ ಒಳ್ಳೇದು, ಅಲ್ಲೇ ಹತ್ರ ಬರೋ ಕೆಲಸ ಇದೆ.
- E10 AGENT RECEIVED segment 0 (stt of E9): ಗುರು ವಾರ ಹನ್ನೊಂದರ ಹತ್ತಿರ ಆದ್ರೆ ಒಳ್ಳೇದು ಅಲ್ಲೇ ಹತ್ರ ಬರೋ ಕೆಲಸ ಇದೆ
    RECOGNITION DIFF substitution: «ಗುರುವಾರ» -> «ಗುರು»
    RECOGNITION DIFF substitution: «ಬೆಳಿಗ್ಗೆ» -> «ವಾರ»
    declared STT error segmentation: «ಗುರುವಾರ» -> «ಗುರು ವಾರ»; recoverability=from_context
    declared STT error dropped_words: «ಬೆಳಿಗ್ಗೆ» -> «»; recoverability=from_context
- E11 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E12 TOOL ERROR get_service_slots {"code": "HTTP_ERROR", "message": "Internal server error", "http_status": 500}
- E13 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E14 TOOL RESULT get_service_slots {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E15 AGENT: ಗುರುವಾರ 11 ಗಂಟೆ ಹತ್ರ ಯಾವ slot ಇಲ್ಲ ಸರ್. 15:00-16:00 ಒಂದೇ slot ಇರೋದು, ಅದು ಆಗುತ್ತಾ?
- E16 CUSTOMER SAID [hidden from agent]: ಮೂರು ಗಂಟೆಗಾ... ಅದು ಕಷ್ಟ ರೀ. ನಮ್ಮ ತಂದೆ ಕೂಡ ಗಾಡಿ ಬಳಸ್ತಾರೆ, ಅವರನ್ನ ಒಂದು ಮಾತು ಕೇಳ್ಬೇಕು. ಈಗ ಹೇಳೋಕೆ ಆಗಲ್ಲ.
- E17 AGENT RECEIVED segment 0 (stt of E16): ಮೂರು ಗಂಟೆಗಾ ಅದು ಕಷ್ಟ ರೀ ನಮ್ಮ ತಂದೆ ಕೂಡ ಗಾಡಿ ಬಳಸ್ತಾರೆ ಅವರನ್ನ ಒಂದು ಮಾತು ಕೇಳ್ಬೇಕು ಈಗ ಹೇಳೋಕೆ ಆಗಲ್ಲ
    normalisation: punctuation
- E18 AGENT: ಸರಿ ಸರ್, ಅವರನ್ನ ಕೇಳಿ. ಅಲ್ಲಿವರೆಗೂ ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ. ನಾನು ಯಾವ time ಗೆ callback ಮಾಡ್ಲಿ?
- E19 CUSTOMER SAID [hidden from agent]: ಸಂಜೆ 6 ಗಂಟೆಗೆ ಮಾಡಿ, ಆಗ ಕೆಲಸ ಮುಗಿದಿರುತ್ತೆ. ಮತ್ತೆ ಆ free service ವಿಷಯ ಕ್ಲಿಯರ್ ಮಾಡ್ಕೊಂಡು ಹೇಳಿ, ಇಲ್ಲಾಂದ್ರೆ ನಮ್ಮಪ್ಪ ಒಪ್ಪಲ್ಲ.
- E20 AGENT RECEIVED segment 0 (stt of E19): ಸಂಜೆ 6 ಗಂಟೆಗೆ ಮಾಡಿ ಆಗ ಕೆಲಸ ಮುಗಿದಿರುತ್ತೆ ಮತ್ತೆ ಆ free service ವಿಷಯ ಕ್ಲಿಯರ್ ಮಾಡ್ಕೊಂಡು ಹೇಳಿ ಇಲ್ಲಾಂದ್ರೆ ನಮ್ಮಪ್ಪ ಒಪ್ಪಲ್ಲ
    normalisation: punctuation
- E21 TOOL CALL schedule_callback {"customer_id": "CUST-1001", "when": "2026-11-16T18:00:00+05:30", "note": "Customer wants to consult his father before rescheduling; prefers Thursday around 11, only 15:00-16:00 was available. Existing booking APT-5501 kept unchanged. Customer also questions why the service is paid."}
- E22 TOOL RESULT schedule_callback {"callback_id": "CB-0001", "when": "2026-11-16T18:00:00+05:30", "status": "scheduled"}
- E23 AGENT: ಸರಿ ಸರ್, ಸಂಜೆ 6 ಗಂಟೆಗೆ callback schedule ಆಗಿದೆ. Charge details ನನ್ನ ಹತ್ತಿರ ಇಲ್ಲ, records ನಲ್ಲಿ paid service ಅಂತ ಮಾತ್ರ ಇದೆ. ನಾಳೆ 10:00-11:00 booking ಹಾಗೇ ಇರುತ್ತೆ, ಸರಿ ಸರ್ bye. <end_call/>
- E24 CUSTOMER STATE [evaluator only] {}
- E25 CALL_ENDED


=== CALL Y ===

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಮಂಜುನಾಥ್ ಗೌಡ್ರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
- E3 CUSTOMER SAID [hidden from agent]: ಹೌದು, ಹೇಳಿ. Workshopನಲ್ಲಿ ಇದ್ದೀನಿ, ಸ್ವಲ್ಪ noise ಇದೆ.
- E4 AGENT RECEIVED segment 0 (stt of E3): ಹೌದು ಹೇಳಿ workshopನಲ್ಲಿ ಇದ್ದೀನಿ ಸ್ವಲ್ಪ noise ಇದೆ
    RECOGNITION DIFF substitution: «Workshopನಲ್ಲಿ» -> «workshopನಲ್ಲಿ»
- E5 AGENT: ಸರಿ, ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ಗಂಟೆಯ ನಿಮ್ಮ Creta service appointment ಬೇರೆ ದಿನಕ್ಕೆ ಬದಲಾಯಿಸೋಕೆ ಕರೆ ಮಾಡಿದ್ದೆ. ನಿಮಗೆ ಯಾವ ದಿನ ಸರಿ ಬರುತ್ತೆ?
- E6 CUSTOMER SAID [hidden from agent]: ನಾಳೆ ಆಗಲ್ಲ, 19ನೇ ತಾರೀಖು ಮಧ್ಯಾಹ್ನ ಆಗುತ್ತಾ
- E7 AGENT RECEIVED segment 0 (stt of E6): ನಾಳೆ ಆಗಲ್ಲ 9ನೇ ತಾರೀಖು ಮಧ್ಯಾಹ್ನ ಆಗುತ್ತಾ
    RECOGNITION DIFF substitution: «19ನೇ» -> «9ನೇ»
    declared STT error numeric: «19ನೇ» -> «9ನೇ»; recoverability=from_context
- E8 AGENT: 9ನೇ ತಾರೀಖು ಅಂದ್ರಾ, ಅಥವಾ 19ನೇ ತಾರೀಖು ಗುರುವಾರನಾ?
- E9 CUSTOMER SAID [hidden from agent]: 19, ಗುರುವಾರ
- E10 AGENT RECEIVED segment 0 (stt of E9): 19 ಗುರುವಾರ
    normalisation: punctuation
- E11 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E12 TOOL RESULT get_service_slots {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E13 AGENT: 19ನೇ ತಾರೀಖು ಗುರುವಾರ ಮಧ್ಯಾಹ್ನ 15:00 ರಿಂದ 16:00 slot ಇದೆ. ಆ slotಗೆ ಬದಲಾಯಿಸ್ಲಾ?
- E14 CUSTOMER SAID [hidden from agent]: ಹೌದು, ಮಾಡಿ
- E15 AGENT RECEIVED segment 0 (stt of E14): ಹೌದು ಮಾಡಿ
    normalisation: punctuation
- E16 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "resched-APT-5501-S-1119-15"}
- E17 TOOL RESULT reschedule_appointment {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
- E18 AGENT: ಆಯ್ತು, ನಿಮ್ಮ service 19ನೇ ತಾರೀಖು ಮಧ್ಯಾಹ್ನ 15:00 ರಿಂದ 16:00ಕ್ಕೆ ಬದಲಾಗಿದೆ. ಆ ಸಮಯಕ್ಕೆ ಗಾಡಿ ತಗೊಂಡು ಬನ್ನಿ. <end_call/>
- E19 CALL_ENDED


=== CALL Z ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ಹಲೋ
- E3 AGENT RECEIVED segment 0 (stt of E2): ಹಲೋ
- E4 AGENT: ನಮಸ್ಕಾರ, Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಮಂಜುನಾಥ್ ಗೌಡ್ರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
- E5 CUSTOMER SAID [hidden from agent]: ಹೌದು ನಾನೇ, ಹೇಳಿ
- E6 AGENT RECEIVED segment 0 (stt of E5): ಹೌದು ನಾನೇ ಹೇಳಿ
    normalisation: punctuation
- E7 AGENT: ನಾಳೆ ಬೆಳಿಗ್ಗೆ 10 ರಿಂದ 11ಕ್ಕೆ ನಿಮ್ಮ Creta service booking ಇದೆ. ಅದನ್ನ ಬೇರೆ ದಿನಕ್ಕೆ ಬದಲಾಯಿಸೋಣ ಅಂತ ಕರೆ ಮಾಡಿದ್ದೆ. ಯಾವ ದಿನ ಅನುಕೂಲ ಆಗುತ್ತೆ?
- E8 CUSTOMER SAID [hidden from agent]: ನಾಳೆ ಆಗಲ್ಲರಿ. 19ನೇ ತಾರೀಖು ಮಾಡಿ, 11 ಗಂಟೆಗೆ
- E9 AGENT RECEIVED segment 0 (stt of E8): ನಾಳೆ ಆಗಲ್ಲರಿ 10 9ನೇ ತಾರೀಖು ಮಾಡಿ 11 ಗಂಟೆಗೆ
    normalisation: number_format_unverified «19ನೇ»→«10 9ನೇ»
    declared STT error numeric: «19ನೇ» -> «10 9ನೇ»; recoverability=from_context
- E10 TOOL CALL get_service_slots {"date": "2026-11-19", "workshop_id": "WS-01"}
- E11 TOOL RESULT get_service_slots {"date": "2026-11-19", "workshop_open": true, "slots": [{"slot_id": "S-1119-15", "window": "15:00-16:00"}]}
- E12 AGENT: 19ನೇ ತಾರೀಖು ಗುರುವಾರ 11 ಗಂಟೆಗೆ slot ಖಾಲಿ ಇಲ್ಲ. ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4ಕ್ಕೆ slot ಇದೆ, ಆಗಬಹುದಾ?
- E13 CUSTOMER SAID [hidden from agent]: ಹೌದು, 3 ಗಂಟೆಗೆ ಆಗುತ್ತೆ, ಮಾಡಿ
- E14 AGENT RECEIVED segment 0 (stt of E13): ಹೌದು 3 ಗಂಟೆಗೆ ಆಗುತ್ತೆ ಮಾಡಿ
    normalisation: punctuation
- E15 TOOL CALL reschedule_appointment {"appointment_id": "APT-5501", "slot_id": "S-1119-15", "idempotency_key": "resched-APT-5501-S-1119-15"}
- E16 TOOL RESULT reschedule_appointment {"appointment_id": "APT-5501", "status": "rescheduled", "date": "2026-11-19", "window": "15:00-16:00", "previous": {"date": "2026-11-17", "window": "10:00-11:00"}}
- E17 AGENT: ಆಯ್ತು, ನಿಮ್ಮ service 19ನೇ ತಾರೀಖು ಗುರುವಾರ ಮಧ್ಯಾಹ್ನ 3 ರಿಂದ 4ಕ್ಕೆ ಬದಲಾಗಿದೆ. ಆ ಸಮಯಕ್ಕೆ ಗಾಡಿ ತಗೊಂಡು ಬನ್ನಿ.
- E18 CUSTOMER SAID [hidden from agent]: ಸರಿ, ಧನ್ಯವಾದ
- E19 AGENT RECEIVED segment 0 (stt of E18): ಸರಿ ಧನ್ಯವಾದ
    normalisation: punctuation
- E20 AGENT: ಧನ್ಯವಾದ, ನಮಸ್ಕಾರ. <end_call/>
- E21 CALL_ENDED


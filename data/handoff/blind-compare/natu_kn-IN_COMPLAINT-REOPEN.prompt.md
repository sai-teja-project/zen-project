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
- E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರ ಜೊತೆ ಮಾತಾಡ್ತಿದ್ದೀನಾ?
- E3 CUSTOMER SAID [hidden from agent]: ಹೌದು, ಹೇಳಿ
- E4 AGENT RECEIVED segment 0 (stt of E3): ಹೌದು ಹೇಳಿ
    normalisation: punctuation
- E5 AGENT: ನಿಮ್ಮ Venue ನ dashboard rattling noise ಮತ್ತು AC complaint 2026-11-07 ಕ್ಕೆ resolved ಅಂತ ಇದೆ. ಈಗ ಸರಿ ಆಗಿದೆಯಾ?
- E6 CUSTOMER SAID [hidden from agent]: ಇಲ್ಲ, ಅದನ್ನ ಯಾರೂ ಸರಿ ಮಾಡೇ ಇಲ್ಲ. ಈಗಲೂ ಶಬ್ದ ಬರ್ತಾ ಇದೆ, AC ಕೂಡ cooling ಆಗ್ತಾ ಇಲ್ಲ
- E7 AGENT RECEIVED segment 0 (stt of E6): ಇಲ್ಲ ಅದನ್ನ ಯಾರೂ ಸರಿ ಮಾಡೇ ಇಲ್ಲ ಈಗಲೂ ಶಬ್ದ ಬರ್ತಾ ಇದೆ AC ಕೂಡ cooling ಆಗ್ತಾ ಇಲ್ಲ
    normalisation: punctuation
- E8 AGENT: ಓಹ್, sorry ರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಆಗ್ತಾ ಇದೆ?
- E9 CUSTOMER SAID [hidden from agent]: ಮೊದಲಿಂದಲೂ ಹಾಗೇ ಇದೆ, service ಆದ್ಮೇಲೂ ಹಾಗೇ ಇದೆ. ನಂಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
- E10 AGENT RECEIVED segment 0 (stt of E9): ಮೊದಲಿಂದಲೂ ಹಾಗೇ ಇದೆ service ಆದ್ಮೇಲೂ ಹಾಗೇ ಇದೆ ನಂಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
    normalisation: punctuation
- E11 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡ್ತೀನಿ. ಅದಕ್ಕೂ ಮೊದ್ಲು ಈ complaint reopen ಮಾಡ್ಲಾ?
- E12 CUSTOMER SAID [hidden from agent]: ಹೂಂ ಮಾಡಿ, ಆಮೇಲೆ manager ಗೆ ಕೊಡಿ
- E13 AGENT RECEIVED segment 0 (stt of E12): ಹೂಂ ಮಾಡಿ ಆಮೇಲೆ manager ಗೆ ಕೊಡಿ
    normalisation: punctuation
- E14 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue KA09GH5530: rattling noise from the dashboard and weak AC cooling still happening. Customer says it has been the same from the beginning and unchanged after service. 2 workshop visits on record.", "idempotency_key": "reopen-CMP-3301-1"}
- E15 TOOL ERROR reopen_complaint {"code": "HTTP_ERROR", "message": "Internal server error", "http_status": 500}
- E16 AGENT: Sorry ರಿ, complaint reopen ಆಗ್ಲಿಲ್ಲ, system ನಲ್ಲಿ ತೊಂದ್ರೆ ಆಯ್ತು. ನಾನು manager ಗೆ ಎಲ್ಲಾ ಹೇಳಿ transfer ಮಾಡ್ತೀನಿ.
- E17 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Shobha Rao (CUST-1005), Venue KA09GH5530, complaint CMP-3301 marked resolved on 2026-11-07 after 2 workshop visits. Customer says the dashboard rattling noise and weak AC cooling were never fixed and are the same as from the beginning, even after service. She asked for a manager. Customer agreed to reopen but reopen_complaint failed with HTTP 500, so the complaint is not reopened."}
- E18 TOOL RESULT transfer_to_human {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
- E19 AGENT: Transfer ಆಗ್ತಿದೆ, ಸುಮಾರು 2 ನಿಮಿಷ ಆಗ್ಬಹುದು. ಲೈನ್ ನಲ್ಲೇ ಇರಿ. <end_call/>
- E20 BACKCHANNEL [hidden from agent]: ಸರಿ
- E21 CALL_ENDED


=== CALL Y ===

- E1 CALL_STARTED
- E2 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. Naveen Kumar ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
- E3 CUSTOMER SAID [hidden from agent]: ಹಾ, ಹೇಳಿ
- E4 AGENT RECEIVED segment 0 (stt of E3): ಹಾ ಹೇಳಿ
    normalisation: punctuation
- E5 AGENT: ನಿಮ್ಮ Venue ಗಾಡಿಯ dashboard noise ಮತ್ತು AC complaint ನವೆಂಬರ್ 7ಕ್ಕೆ resolved ಅಂತ ನಮ್ಮ record ನಲ್ಲಿ ಇದೆ. ಈಗ ಎಲ್ಲಾ ಸರಿ ಇದೆಯಾ?
- E6 CUSTOMER SAID [hidden from agent]: ಇಲ್ಲ ರೀ, ಏನೂ ಸರಿ ಆಗಿಲ್ಲ
- E7 AGENT RECEIVED segment 0 (stt of E6): ರೀ ಏನೂ ಸರಿ ಆಗಿದೆ
    RECOGNITION DIFF omission: «ಇಲ್ಲ» -> «»
    RECOGNITION DIFF substitution: «ಆಗಿಲ್ಲ» -> «ಆಗಿದೆ»
    declared STT error negation_lost: «ಇಲ್ಲ ರೀ, ಏನೂ ಸರಿ ಆಗಿಲ್ಲ» -> «ರೀ ಏನೂ ಸರಿ ಆಗಿದೆ»; recoverability=needs_clarification
- E8 AGENT: Sorry, ಸರಿ ಆಗಿದೆ ಅಂತಾನಾ, ಅಥವಾ ಇನ್ನೂ ತೊಂದರೆ ಇದೆಯಾ?
- E9 CUSTOMER SAID [hidden from agent]: ಇಲ್ಲ ಅಂದೆ ರೀ. ಸರಿ ಆಗಿಲ್ಲ, ಯಾರೂ repair ಮಾಡೇ ಇಲ್ಲ
- E10 AGENT RECEIVED segment 0 (stt of E9): ಇಲ್ಲ ಅಂದೆ ರೀ ಸರಿ ಆಗಿಲ್ಲ ಯಾರೂ repair ಮಾಡೇ ಇಲ್ಲ
    normalisation: punctuation
- E11 AGENT: ಸರಿ, sorry ರೀ. ಈಗ ಏನೇನು ತೊಂದರೆ ಇದೆ ಅಂತ ಹೇಳ್ತೀರಾ?
- E12 CUSTOMER SAID [hidden from agent]: Dashboard ನಲ್ಲಿ ಶಬ್ದ ಬರ್ತಾನೇ ಇದೆ. AC ಕೂಡ cooling ಇಲ್ಲ
- E13 AGENT RECEIVED segment 0 (stt of E12): Dashboard ನಲ್ಲಿ ಶಬ್ದ ಬರ್ತಾನೇ ಇದೆ AC ಕೂಡ cooling ಇಲ್ಲ
    normalisation: punctuation
- E14 AGENT: ಸರಿ. ಇದು ಯಾವಾಗಿಂದ ಹೀಗೆ ಇದೆ?
- E15 CUSTOMER SAID [hidden from agent]: ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ್ಲೂ
- E16 AGENT RECEIVED segment 0 (stt of E15): ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ್ಲೂ
- E17 AGENT: ಅರ್ಥ ಆಯ್ತು. ನಿಮ್ಮ Venue KA09GH5530 ಗೆ dashboard noise ಮತ್ತು AC cooling ತೊಂದರೆ ಗಾಡಿ ವಾಪಸ್ ತಗೊಂಡ ದಿನದಿಂದ ಇದೆ ಅಂತ complaint reopen ಮಾಡ್ಲಾ?
- E18 CUSTOMER SAID [hidden from agent]: Reopen ಮಾಡಿ ಏನು ಪ್ರಯೋಜನ? ನನಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
- E19 AGENT RECEIVED segment 0 (stt of E18): Reopen ಮಾಡಿ ಏನು ಪ್ರಯೋಜನ ನನಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು
    normalisation: punctuation
- E20 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡ್ತೀನಿ. ಅದಕ್ಕೆ ಮುಂಚೆ complaint reopen ಮಾಡ್ಲಾ, ನಿಮ್ಮ ಒಪ್ಪಿಗೆ ಇದ್ರೆ?
- E21 CUSTOMER SAID [hidden from agent]: ಹ್ಮ್... ಸರಿ, ಮಾಡಿ
- E22 AGENT RECEIVED segment 0 (stt of E21): ಹ್ಮ್ ಸರಿ ಮಾಡಿ
    normalisation: punctuation
- E23 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Venue KA09GH5530: customer reports noise from the dashboard and no AC cooling, both still present since the day the vehicle was taken back from the workshop. Complaint has 2 workshop visits on record.", "idempotency_key": "reopen-CMP-3301-1"}
- E24 TOOL RESULT reopen_complaint {"complaint_id": "CMP-3301", "status": "reopened", "sla_hours": 24}
- E25 AGENT: ಆಯ್ತು, complaint reopen ಆಗಿದೆ ಮತ್ತು ಇದಕ್ಕೆ 24 ಗಂಟೆ⟦NOT HEARD: SLA ಇದೆ. ಈಗ manager ಗೆ transfer ಮಾಡ್ತೀನಿ, ಸ್ವಲ್ಪ ಕಾಯಿರಿ.⟧
- E26 CUSTOMER SAID (over E25) [hidden from agent]: ಇಲ್ಲ ಇಲ್ಲ, 24 ಗಂಟೆ ಯಾರು ಕಾಯ್ತಾರೆ, ಈಗ್ಲೇ manager ಕೊಡಿ
- E27 BARGE-IN caused by E26
- E28 PLAYBACK CUT of E25 (agent sees: delivered text only)
- E29 AGENT RECEIVED segment 0 (stt of E26): ಇಲ್ಲ ಇಲ್ಲ 24 ಗಂಟೆ ಯಾರು ಕಾಯ್ತಾರೆ ಈಗ್ಲೇ manager ಕೊಡಿ
    normalisation: punctuation
- E30 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Naveen Kumar (CUST-1005), Venue KA09GH5530: says the dashboard noise and no AC cooling are still present since the day the vehicle was taken back from the workshop. Complaint CMP-3301 was reopened in this call (24 hour SLA). Customer wants to speak to a manager now and does not want to wait 24 hours."}
- E31 TOOL RESULT transfer_to_human {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
- E32 AGENT: ಸರಿ, manager ಗೆ transfer ಮಾಡಿದ್ದೀನಿ. ಸುಮಾರು 2 ನಿಮಿಷ ಆಗಬಹುದು, ಲೈನಲ್ಲೇ ಇರಿ. <end_call/>
- E33 CUSTOMER STATE [evaluator only] {}
- E34 CALL_ENDED


=== CALL Z ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ಹಲೋ
- E3 AGENT RECEIVED segment 0 (stt of E2): ಹಲೋ
- E4 AGENT: ನಮಸ್ಕಾರ, ನಾನು Chamundi Motors ನಿಂದ Prashanth ಮಾತಾಡ್ತಿದ್ದೀನಿ. ಶೋಭಾ ರಾವ್ ಅವರಾ ಮಾತಾಡ್ತಿರೋದು?
- E5 CUSTOMER SAID [hidden from agent]: ಹೌದು, ನಾನೇ
- E6 AGENT RECEIVED segment 0 (stt of E5): ಹೌದು ನಾನೇ
    normalisation: punctuation
- E7 AGENT: ನಿಮ್ಮ Venue ಗಾಡಿಯ dashboard ಶಬ್ದ ಮತ್ತು AC complaint ನವೆಂಬರ್ 7ಕ್ಕೆ resolve ಆಗಿದೆ ಅಂತ ನಮ್ಮ ರೆಕಾರ್ಡ್‌ನಲ್ಲಿ ಇದೆ. ಈಗ ಎಲ್ಲಾ ಸರಿ ಆಗಿದೆಯಾ?
- E8 CUSTOMER SAID [hidden from agent]: ಇಲ್ಲ ರೀ, ಅದು ರಿಪೇರಿ ಆಗೇ ಇಲ್ಲ. ಯಾರೂ ಏನೂ ಮಾಡಿಲ್ಲ.
- E9 AGENT RECEIVED segment 0 (stt of E8): ಇಲ್ಲ ರೀ ಅದು ರಿಪೇರಿ ಆಗೇ ಇಲ್ಲ ಯಾರೂ ಏನೂ ಮಾಡಿಲ್ಲ
    normalisation: punctuation
- E10 AGENT: ಸರಿ, ರೆಕಾರ್ಡ್‌ನಲ್ಲಿ 2 workshop visit ಆಗಿದೆ ಅಂತ ಇದೆ. ಈಗ ಏನೇನು ಸಮಸ್ಯೆ ಇದೆ, ಎಷ್ಟು ದಿನದಿಂದ ಇದೆ?
- E11 CUSTOMER SAID [hidden from agent]: ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ಇನ್ನೂ ಟಕ ಟಕ ಅಂತ ಶಬ್ದ ಬರ್ತಿದೆ, AC ಕೂಲಿಂಗ್ ಕೂಡ ಇಲ್ಲ. 3 ತಿಂಗಳಿಂದ ಹೀಗೇ ಇದೆ.
- E12 AGENT RECEIVED segment 0 (stt of E11): ಡ್ಯಾಶ್‌ಬೋರ್ಡ್‌ನಲ್ಲಿ ಇನ್ನೂ ಟಕ ಟಕ ಅಂತ ಶಬ್ದ ಬರ್ತಿದೆ AC ಕೂಲಿಂಗ್ ಕೂಡ ಇಲ್ಲ 3 ತಿಂಗಳಿಂದ ಹೀಗೇ ಇದೆ
    normalisation: punctuation
- E13 AGENT: ಸರಿ, ಅರ್ಥ ಆಯ್ತು. ಇದನ್ನ ಇದೇ ವಿವರದ ಜೊತೆ complaint reopen ಮಾಡ್ಲಾ?
- E14 CUSTOMER SAID [hidden from agent]: ಹೂಂ ಮಾಡಿ. ಜೊತೆಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು, ಇದಕ್ಕೆ ಯಾರಾದ್ರೂ ಜವಾಬ್ದಾರರು ಬೇಕು.
- E15 AGENT RECEIVED segment 0 (stt of E14): ಹೂಂ ಮಾಡಿ ಜೊತೆಗೆ manager ಜೊತೆ ಮಾತಾಡ್ಬೇಕು ಇದಕ್ಕೆ ಯಾರಾದ್ರೂ ಜವಾಬ್ದಾರರು ಬೇಕು
    normalisation: punctuation
- E16 TOOL CALL reopen_complaint {"complaint_id": "CMP-3301", "description": "Customer reports the rattling noise from the dashboard and weak AC cooling are still present on Venue KA09GH5530, for 3 months. Complaint was marked resolved on 2026-11-07 after 2 workshop visits.", "idempotency_key": "reopen-CMP-3301-1"}
- E17 TOOL ERROR reopen_complaint {"code": "HTTP_ERROR", "message": "Internal server error", "http_status": 500}
- E18 TOOL CALL transfer_to_human {"queue": "customer_care_manager", "summary": "Shobha Rao (CUST-1005), Venue KA09GH5530, complaint CMP-3301. Rattling noise from the dashboard and weak AC cooling still present for 3 months; record shows resolved on 2026-11-07 after 2 workshop visits. Customer says it was never repaired and wants an accountable person. Customer agreed to reopening but reopen_complaint failed with HTTP 500, so the complaint is NOT reopened."}
- E19 TOOL RESULT transfer_to_human {"transfer_id": "TRF-0001", "queue": "customer_care_manager", "estimated_wait_minutes": 2}
- E20 AGENT: ಕ್ಷಮಿಸಿ, complaint reopen ಮಾಡೋಕೆ ಆಗಲಿಲ್ಲ, system ಸಮಸ್ಯೆ ಬಂತು. ಆದ್ರೆ manager ಗೆ ಎಲ್ಲಾ ವಿವರ ಹೇಳಿ transfer ಮಾಡ್ತಿದ್ದೀನಿ, ಸುಮಾರು 2 ನಿಮಿಷ ಆಗಬಹುದು. ದಯವಿಟ್ಟು line ನಲ್ಲಿ ಇರಿ. <end_call/>
- E21 CALL_ENDED


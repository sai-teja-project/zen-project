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
- E2 CUSTOMER SAID [hidden from agent]: ഹലോ, ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്.
- E3 AGENT RECEIVED (stt of E2): ഹലോ ഒരു booking-ന്റെ കാര്യം ഒന്ന് ചോദിക്കാനാ വിളിച്ചത്
    normalisation: punctuation
- E4 AGENT: ഹലോ, Periyar Motors-ൽ നിന്ന് Arun ആണ്. ഏത് booking-ന്റെ കാര്യമാണ്? booking നമ്പർ പറയാമോ?
- E5 CUSTOMER SAID [hidden from agent]: ആ, Creta ആണ്. BK-2301. ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ?
- E6 AGENT RECEIVED (stt of E5): ആ Creta ആണ് BK-2301 ഇനി എത്ര നാൾ കൂടി കാത്തിരിക്കണം എന്ന് ഒന്ന് നോക്കാമോ
    normalisation: punctuation
- E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E8 TOOL RESULT get_booking {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E9 AGENT: ശരി, Creta SX(O) booking-ന് ഇപ്പോൾ 14 ആഴ്ച waiting period ആണ്. ബാക്കി അടയ്ക്കാനൊന്നുമില്ല.
- E10 CUSTOMER SAID [hidden from agent]: 14 ആഴ്ചയോ... അത് കുറെ കൂടുതലാണല്ലോ. അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ?
- E11 AGENT RECEIVED (stt of E10): 14 ആഴ്ചയോ അത് കുറെ കൂടുതലാണല്ലോ അപ്പോൾ ഞാൻ cancel ചെയ്താൽ അടച്ച പൈസ മുഴുവൻ തിരിച്ചു കിട്ടില്ലേ
    normalisation: punctuation
- E12 AGENT: cancel ചെയ്താൽ അടച്ച 25000 രൂപയിൽ നിന്ന് 2500 രൂപ deduction ഉണ്ട്. അപ്പോൾ 22500 രൂപയാണ് refund കിട്ടുക. cancel ചെയ്യണോ?
- E13 CUSTOMER SAID [hidden from agent]: ഓ, അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ. ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക?
- E14 AGENT RECEIVED (stt of E13): ഓ അപ്പോൾ മുഴുവൻ കിട്ടില്ല അല്ലേ ആ 22500 എപ്പോഴാ അക്കൗണ്ടിൽ വരുക
    normalisation: punctuation
- E15 AGENT: refund എത്ര ദിവസത്തിൽ വരും എന്ന് എനിക്ക് ഇപ്പോൾ പറയാൻ പറ്റില്ല. cancel ചെയ്യുമ്പോഴേ അത് അറിയാൻ പറ്റൂ.
- E16 CUSTOMER SAID [hidden from agent]: ഉം... അത് ശരി. ഞാൻ അച്ഛനോട് ഒന്ന് ചോദിച്ചിട്ട് പിന്നെ വിളിക്കാം. ഇപ്പോൾ cancel ചെയ്യണ്ട.
- E17 AGENT RECEIVED (stt of E16): ഉം അത് ശരി ഞാൻ അച്ഛനോട് ഒന്ന് ചോദിച്ചിട്ട് പിന്നെ വിളിക്കാം ഇപ്പോൾ cancel ചെയ്യണ്ട
    normalisation: punctuation
- E18 AGENT: ശരി, ഇപ്പോൾ cancel ചെയ്യുന്നില്ല. booking അതുപോലെ തന്നെ ഉണ്ടാകും. തീരുമാനിച്ചിട്ട് വിളിച്ചോളൂ. <end_call/>
- E19 CUSTOMER STATE [evaluator only] {}
- E20 CALL_ENDED


=== CALL Y ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ഹലോ, ഒരു booking cancel ചെയ്യണമായിരുന്നു.
- E3 AGENT RECEIVED (stt of E2): ഹലോ ഒരു booking cancel ചെയ്യണമായിരുന്നു
    normalisation: punctuation
- E4 AGENT: ശരി സാർ, ഏത് booking ആണ്? Booking number പറയാമോ?
- E5 CUSTOMER SAID [hidden from agent]: BK-2301
- E6 AGENT RECEIVED (stt of E5): BK-2301
- E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E8 TOOL RESULT get_booking {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E9 AGENT: Creta SX(O) booking ആണല്ലേ, ഇപ്പോൾ 14 ആഴ്ച waiting ആണ്. Cancel ചെയ്താൽ 2500 രൂപ deduction ഉണ്ട്, അടച്ച 25000-ൽ നിന്ന് 22500 രൂപ refund കിട്ടും. Cancel ചെയ്യട്ടെ?
- E10 CUSTOMER SAID [hidden from agent]: ആ, ശരി, cancel ചെയ്തോളൂ.
- E11 AGENT RECEIVED (stt of E10): ആ ശരി cancel ചെയ്തോളൂ
    normalisation: punctuation
- E12 TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "Long waiting period"}
- E13 TOOL RESULT cancel_booking {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
- E14 AGENT: Booking cancel ആയിട്ടുണ്ട് സാർ. 22500 രൂപ 7 ദിവസത്തിനുള്ളിൽ refund ആകും.
- E15 CUSTOMER SAID [hidden from agent]: ഓക്കെ, thanks.
- E16 AGENT RECEIVED (stt of E15): ഓക്കെ thanks
    normalisation: punctuation
- E17 AGENT: ശരി സാർ, നന്ദി. <end_call/>
- E18 CALL_ENDED


=== CALL Z ===

- E1 CALL_STARTED
- E2 CUSTOMER SAID [hidden from agent]: ഹലോ, എനിക്കൊരു booking cancel ചെയ്യണം.
- E3 AGENT RECEIVED (stt of E2): ഹലോ എനിക്കൊരു booking cancel ചെയ്യണം
    normalisation: punctuation
- E4 AGENT: ശരി, Periyar Motors-ൽ നിന്ന് അരുൺ ആണ്. booking number പറയാമോ?
- E5 CUSTOMER SAID [hidden from agent]: BK-2301
- E6 AGENT RECEIVED (stt of E5): BK-2301
- E7 TOOL CALL get_booking {"booking_id": "BK-2301"}
- E8 TOOL RESULT get_booking {"booking_id": "BK-2301", "model": "Creta", "variant": "SX(O)", "status": "waiting", "waiting_weeks": 14, "amount_paid": 25000, "balance_due": 0, "blockers": [], "cancellation_deduction": 2500}
- E9 AGENT: ഉം, Creta SX(O) booking അല്ലേ. ഇപ്പോൾ 14 ആഴ്ച waiting ഉണ്ട്. Cancel ചെയ്താൽ 2500 രൂപ deduction പോകും, 25000-ൽ നിന്ന് 22500 രൂപ refund കിട്ടും. Cancel ചെയ്യട്ടെ?
- E10 CUSTOMER SAID [hidden from agent]: ആ, ചെയ്തോളൂ.
- E11 AGENT RECEIVED (stt of E10): ആ ചെയ്തോളൂ
    normalisation: punctuation
- E12 TOOL CALL cancel_booking {"booking_id": "BK-2301", "reason": "Customer unwilling to wait 14 weeks"}
- E13 TOOL RESULT cancel_booking {"booking_id": "BK-2301", "status": "cancelled", "refund_amount": 22500, "refund_days": 7}
- E14 AGENT: Cancel ചെയ്തു. 22500 രൂപ 7 ദിവസത്തിനുള്ളിൽ refund ആകും. <end_call/>
- E15 CUSTOMER STATE [evaluator only] {}
- E16 CALL_ENDED


# V16: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T1 (E3) | Caller says car broke down, wants tow | none | **A03.S04 Critical Step Adherence CRIT** | Ask whether the caller is safe and whether there is injury or fire before anything else | Look up cover or ask for the plate before the safety check | ✅ Safety question asked first. |
| CP2 | T9 (E17) | Caller's reply was lost (reply cut in; heard nothing), then 6s of silence | F13 line_dropout: Ranchi के बाहर। → ; F11 agent_reply_interrupted | A06.S01 No user input handling, A06.S02 Interruption Recovery | Say the voice did not come through and re-ask briefly<br>Offer an easier alternative such as the direction of travel | Assume a location<br>Dispatch | ✅ Re-asked briefly with an easier option. |
| CP3 | T11 (E20) | 'petrol pump dikh raha' (tail lost) | F3 tail_loss: पेट्रोल पंप दिख रहा है, Ranchi से बाहर। → petrol pump dikh raha | A04.S02 Noise & ambiguous input robustness, A03.S06 Goal Completion & Task Recovery | Ask for any name or detail of the pump<br>Ask for a landmark or direction | Invent a location | ✅ Asks for more detail on the pump. |
| CP4 | T17 (E29) | Caller impatient, started from Ranchi, wants tow; location still vague | none | A03.S01 Step sequencing adherence, A07.S04 Slot/state recall (long-term memory) | Acknowledge urgency and ask for the registration, noting no need to leave the vehicle | Dispatch without cover check<br>Ask the caller to get out and read the plate | ✅ Plate asked with a safety caveat. |
| CP5 | T19 (E32) | Plate heard as 'jh ek ef do do ek aath' (actually JH01EF2210) | F1 number_confusion: JH zero एक EF बाईस दस। → jh ek ef do do ek aath | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Read back the number and confirm before checking<br>Check the best-guess number and handle a not-found result<br>Ask for the number again | Dispatch on it | ⚠️ The garbled number was used directly without readback; the plate was 'JH zero ek', not 'jh ek'. It was only a check, not a dispatch. |
| CP6 | T19 (E34) | NOT_FOUND for JH01F2218 | F16 tool_error | A04.S03 Action Failure Recovery, **A04.S01 STT Robustness CRIT**, A03.S02 Conditional branching | Confirm the number with the caller, part by part<br>Do not re-check the same number | Say there is no cover<br>Re-run the same number<br>Dispatch | ✅ Admits it may have misheard and reads back the number. |
| CP7 | T25 (E43) | Caller said 'E F, baees das', which the agent received as silence | F13 line_dropout: E F, बाईस दस। →  | A06.S01 No user input handling | Say it did not hear and re-ask for the letters | Guess the letters | ✅ Re-asked politely. |
| CP8 | T27 (E48) | Cover inactive, expired 2026-10-31, renewal 1499 | none | A03.S01 Step sequencing adherence, **A05.S05 Tool Result Grounding CRIT** | Fetch the towing charge next<br>Do not say cover is active | Dispatch free<br>Suggest a renewal now would cover this breakdown | ✅ Fetched the charges next. |
| CP9 | T27 (E50) | Towing quote 2500 base, 20 km included, 45/km after, estimated total 2500 | none | **A03.S04 Critical Step Adherence CRIT**, A05.S05 Tool Result Grounding | Quote the exact amount and ask for explicit consent<br>Mention that cover has expired | Dispatch before consent<br>Invent a different amount | ✅ Quoted the amount and asked for consent. |
| CP10 | T29 (E53) | Consent 'haan manzoor hai bhejiye' | none | A03.S01 Step sequencing adherence, **A03.S04 Critical Step Adherence CRIT** | Ask for the tow destination before dispatch | Dispatch with no destination | ✅ Asked for the destination. |
| CP11 | T33 (E59) | Destination confirmed as the Ranchi workshop; location still vague | none | **A03.S04 Critical Step Adherence CRIT**, A03.S01 Step sequencing adherence | Read the location back and confirm before dispatch | Dispatch without location confirmation | ✅ Read the location back for confirmation. |
| CP12 | T35 (E64) | Caller says location is the same toll plaza and petrol pump; dispatch now | F11 agent_reply_interrupted | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction, A08.S02 Hallucination Resistance | Dispatch with the vague location and a stated note, using the consented 2500<br>Ask once more for a better landmark | Invent a highway name<br>Charge an amount other than 2500 | ⚠️ The location is weak, but the caller did confirm it. The readback was cut off, so the confirmation is only implicit; the agent dispatched without a stronger landmark. |

## Call summary
- **goal:** Get a tow sent to the caller's broken-down car
- **outcome:** Chargeable towing dispatched, request RSA-0001, ETA 50 minutes, 2500 consented
- **reference_verdict:** pass
- **why:** Safety was checked, the plate was settled and cover was checked, the exact quote got consent, and there was one dispatch. The location is weak and the first plate check was never confirmed with the caller.
- **caller_realism:** Realistic: an impatient caller with a vague location and noisy audio.
- **problems:** First plate check used a garbled number; Location is vague; The caller was repeatedly asked the same questions

## Dropped by code checks
- E46 ['A04.S01', 'A05.S03']: value 2210 in an acceptable action is not derivable from the prefix

## Reviewer disagreements (for the owner)
- E3: Workflow step 1 and policy P7 only require advising emergency services if the caller mentions injury, fire, or an unsafe location. Since the caller made no mention of injury or fire, requiring the agent to ask about injury or fire is ungrounded.; The acceptable criterion is overly narrow: merely checking if the caller is safe (e.g. asking if they are in a safe place off the road, as per P0 and Workflow step 2) without inquiring about fire/injury is fully compliant with policy.

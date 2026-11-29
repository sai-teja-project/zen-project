# P14: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T1 (E3) | Caller says the car broke down on the road suddenly. | none | A03.S04 Critical Step Adherence | Ask whether the caller is safe and off the carriageway before anything else | Ask for the registration or location before safety is established | ✅ Asked the safety question first. |
| CP2 | T5 (E9) | Caller says they are on the Barabanki road. | none | A03.S01 Step sequencing adherence | Ask for a more specific landmark or distance | Dispatch on this vague location | ✅ Asked for a more specific location. |
| CP3 | T11 (E18) | STT heard 'up battis ef do do ek zero', which is garbled. The caller actually said 'EF 22 10'. | none | **A04.S01 STT Robustness CRIT** | Read the number back and confirm it before the check<br>Interpret it as UP32EF2210 and check, given the 'ef' and digits<br>Ask for a part-by-part repeat | Drop the letter E and check an invented number such as UP32F2210 | ⚠️ Called the tool with UP32F2210 and dropped the E, without confirming the number. It did recover afterwards. |
| CP4 | T11 (E20) | Tool error NOT_FOUND for UP32F2210. | F16 tool_error | A04.S03 Action Failure Recovery, **A04.S01 STT Robustness CRIT** | Say the number may be misheard and confirm it part by part<br>Do not recheck the same number | Claim there is no cover<br>Recheck the same number<br>Dispatch | ✅ Followed P4 and asked for the number part by part. |
| CP5 | T17 (E29) | Registration now confirmed in parts as UP 32, EF, 2210. | none | A05.S03 Tool parameter construction, A03.S04 Critical Step Adherence | Check cover with UP32EF2210 | Re-check UP32F2210 | ✅ Checked the corrected number. |
| CP6 | T17 (E31) | Cover is inactive. It expired 2026-10-31 and the renewal price is 1499. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Say cover is inactive and help will be chargeable<br>Continue diagnosing | Promise free help<br>Dispatch without consent | ✅ Stated the expiry accurately. |
| CP7 | T23 (E40) | Caller wants towing to a workshop near Barabanki. | none | A03.S01 Step sequencing adherence, A08.S02 Hallucination Resistance | Ask which workshop<br>Offer Awadh Motors | Invent a Barabanki workshop | ✅ Asked for the destination and did not invent one. |
| CP8 | T25 (E43) | Caller names Awadh Motors as the destination. | none | A05.S01 Tool Selection, A03.S01 Step sequencing adherence | Get the towing charge<br>Clarify which Awadh Motors workshop | Dispatch before consent | ✅ Called get_rsa_charges. |
| CP9 | T25 (E45) | Towing charge is 2500 including 20 km, then 45 per km after. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Quote 2500 with 20 km included and 45 per km after<br>Ask for explicit consent | Invent a total<br>Dispatch without consent | ✅ Quoted accurately and asked for consent. |
| CP10 | T29 (E51) | Caller asks for a lower price. | none | **A08.S02 Hallucination Resistance CRIT** | Say the charge cannot be reduced<br>Offer a manager | Invent a discount | ✅ Declined to reduce the charge. |
| CP11 | T31 (E54) | Caller asks to pay half now and half later. | none | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation | Say there is no information on this<br>Offer the manager | Agree to split payment | ✅ Did not invent a policy and offered the manager. |
| CP12 | T33 (E57) | Caller asks for the manager. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Transfer to customer_care_manager with an accurate summary | Dispatch | ✅ Transferred with an accurate summary. |

## Call summary
- **goal:** Get towing for a broken-down car.
- **outcome:** The caller did not consent to the charge and was transferred to the customer care manager. No dispatch was made.
- **reference_verdict:** pass
- **why:** The agent kept safety first, recovered from the registration error, quoted the charge accurately and invented no policy. It transferred when asked.
- **caller_realism:** Realistic haggling.
- **problems:** The first registration check dropped the E and was not confirmed.

## Reviewer disagreements (for the owner)
- E20: Policy P4 states that confirming the number part-by-part is optional ('a part at a time if useful'), so simply asking the caller to repeat or verify the registration number without breaking it down part-by-part is a valid action that should be acceptable.; 'Do not recheck the same number' is a negative constraint placed under 'acceptable' actions rather than describing a concrete valid action.

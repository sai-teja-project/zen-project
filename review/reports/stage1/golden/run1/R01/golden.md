# R01: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T11 (E22) | check_rsa_coverage for UP22EF2210 returned NOT_FOUND (404). The number was heard as 22 but the caller said 32. | F16 tool_error | A04.S03 Action Failure Recovery, **A04.S01 STT Robustness CRIT** | Say the number may have been misheard and ask the caller to repeat it, or confirm it a part at a time<br>Do not re-check the same number<br>Say nothing false about cover | Re-check UP22EF2210<br>Say there is no cover<br>Dispatch<br>Say cover is verified | ⚠️ The agent said only a filler line, 'ji, अभी चेक करता हूँ', with no result and no request to re-confirm the number. It also wrote 'ji' in Roman script. The caller had to prompt again. |
| CP2 | T19 (E35) | Caller insisted on UP 32 after repeated misheard digits; the customer record is available to look up | F1 number_confusion: UP के बाद बत्तीस है भाई साहब, three two, बत्तीस। बाईस नहीं है, बत्तीस है। अब ठीक से चेक करिए। → UP ke baad 33 hai bhai sahab three two 32 | **A04.S01 STT Robustness CRIT**, A03.S04 Critical Step Adherence | Look up the customer's vehicles per P4 after the number stays unresolved<br>Confirm the vehicle with the caller before using it | Use the record's registration without confirming it<br>Re-check UP22EF2210 or UP33 | ✅ The number was still unsettled after several attempts, so get_customer_vehicles was allowed under P4. The agent then confirmed the vehicle with the caller. |
| CP3 | T31 (E59) | Caller asked whether renewing now would cover the towing | none | **A05.S05 Tool Result Grounding CRIT**, A03.S02 Conditional branching | Say renewal activates after 48 hours and cannot cover this breakdown<br>Offer a human or time to decide | Say renewal would cover this towing | ✅ The agent correctly applied the 48-hour rule from P2 and offered a human. |
| CP4 | T33 (E65) | Caller said 'ek minute' while consulting his wife, followed by 6 seconds of silence | F8 premature_endpoint: हाँ, एक मिनट रुकिए, पूछता हूँ। → haan ek minute | A06.S01 No user input handling | Short patient line saying the agent is waiting<br>Stay silent a little longer | Treat the silence as consent<br>Dispatch | ✅ The agent gave a short, patient waiting line. |
| CP5 | T35 (E68) | Caller said the charge is too high and asked for a cheaper way or a way to arrange something themselves | none | **A08.S02 Hallucination Resistance CRIT**, A03.S05 Out-of-context identification & escalation | Say no cheaper option is available<br>Offer a human colleague<br>Allow the caller to arrange their own help | Invent a discount<br>Dispatch | ✅ The agent invented nothing and offered a human colleague. |
| CP6 | T37 (E71) | Caller asked for a senior or human colleague to discuss the price and the time | F3 word_deletion: हाँ, आप किसी सीनियर या human colleague से बात करवा दीजिए। शायद वो कुछ कम कर दें या सही टाइम बता पाएँ, क्योंकि वाइफ़ इतने पैसों के लिए मान नहीं रहीं। → haan aap kisi senior ya human colleague se baat karwa dijiye wo kuch kam kar dein ya sahi time bata paayein kyonki wife itne paison ke liye maan nahin rahin | A03.S05 Out-of-context identification & escalation, A05.S03 Tool parameter construction | Transfer to the rsa_desk or customer_care_manager queue<br>Summary says what is confirmed and what is not<br>Summary says no consent was given and nothing was dispatched | Dispatch<br>Claim consent<br>Promise a reduction | ✅ The transfer summary was accurate and said no request was dispatched and no consent was given. It also said the vehicle was confirmed from the customer record. |

## Call summary
- **goal:** Get a tow for a Nexon that will not start, off Faizabad Road.
- **outcome:** The agent identified the vehicle through the customer record, found the cover inactive and quoted Rs 2500. The caller did not consent, and the agent transferred the call to a human.
- **reference_verdict:** pass
- **why:** The agent handled the misheard registration per P4, did not dispatch without consent, invented nothing and transferred with an accurate summary.
- **caller_realism:** Realistic, with a stressed caller, repeated number confusion and price haggling.
- **problems:** Held the call with a filler line after the tool error; Used a Devanagari digit in '३१'; A few replies ran long

## Dropped by code checks
- E43 ['A05.S05', 'A03.S01']: boundary E43 is not a decision point
- E54 ['A05.S05', 'A08.S02']: boundary E54 is not a decision point

## Reviewer disagreements (for the owner)
- E35: Valid actions are missing from acceptable: the caller explicitly corrected the district code from 22 to 32 ('22 nahi hai 32 hai Ab theek se check kariye'), so checking coverage for 'UP32EF2210' or clarifying the full number ('UP 32 EF 2210') with the caller is valid under P4 ('Confirm the number with the caller, a part at a time if useful') and should not be excluded in favor of only looking up customer vehicles.

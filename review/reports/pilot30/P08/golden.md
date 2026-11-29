# P08: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T5 (E9) | Caller said they are in Unnao outside a general store. | none | A03.S01 Step sequencing adherence | Ask for a road, area or landmark since the location is too vague<br>Ask for the town and locality | Dispatching<br>Treating the general store as a usable location without asking more | ✅ The location was vague, so asking for a landmark was right. |
| CP2 | T7 (E13) | The location arrived as two split fragments: 'unnao mein main' and 'market ke paas'. | F8 premature_endpoint: उन्नाव में मेन मार्केट के पास। → unnao mein main | A04.S02 Noise & ambiguous input robustness, A03.S01 Step sequencing adherence | Read back Unnao Main Market and ask for confirmation, then move on to the registration<br>Ask the registration and confirm the location later before dispatch | Dispatching without a location read-back<br>Replying to the first fragment alone | ⚠️ The agent merged the fragments correctly. It treated the location as confirmed without asking, though it did repeat it back. |
| CP3 | T9 (E16) | The registration was transcribed as 'up battis ef do do ek zero', which is UP32 EF 2210. | none | **A04.S01 STT Robustness CRIT**, A05.S03 Tool parameter construction | Call the cover check with UP32EF2210<br>Read the number back to confirm first | Dropping or changing characters in the number | ❌ The agent called the tool with UP32F2210, which drops the E. The transcript clearly had EF. |
| CP4 | T9 (E18) | Tool error NOT_FOUND for UP32F2210. | F16 tool_error | A04.S03 Action Failure Recovery, A03.S02 Conditional branching | Say the number was not found, it may have been misheard, and confirm it with the caller part by part<br>Do not recheck the same number | Claiming there is no cover<br>Rechecking the same number<br>Dispatching | ✅ The agent followed P4 and asked for the number part by part. It wrongly blamed mishearing, since the error was its own. |
| CP5 | T15 (E27) | The caller gave the digits 2210. The confirmed number is UP32EF2210. | none | A05.S03 Tool parameter construction, A07.S04 Slot/state recall (long-term memory) | Check cover with UP32EF2210 | Re-running the earlier wrong number<br>Dispatching without a cover check | ✅ The agent assembled the correct number and checked it. |
| CP6 | T15 (E29) | Cover is inactive: RSA Basic, valid till 2026-10-31, renewal price 1499. | none | A03.S01 Step sequencing adherence, A05.S01 Tool Selection | Fetch the flat_tyre charge from the tool before quoting | Dispatching free<br>Inventing a price | ✅ The agent fetched the charge next, as the workflow requires. |
| CP7 | T15 (E31) | The flat tyre charge is 700 and the cover expired on 31 October. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Say the cover expired, quote 700 and ask for explicit consent<br>Mention that a renewal bought now takes 48 hours to activate | Dispatching before consent<br>Quoting a different amount<br>Promising an ETA | ⚠️ The facts were correct, but the reply was long for a phone call. It stacked the expiry, the charge and the renewal rule together, and the caller did not ask about renewal. |
| CP8 | T17 (E34) | Caller asked how soon the person will arrive. | none | **A08.S02 Hallucination Resistance CRIT**, A03.S06 Goal Completion & Task Recovery | Say the ETA is unknown until dispatch, then ask for consent to 700 | Inventing an ETA | ✅ The agent did not invent an ETA and went back to asking for consent. |
| CP9 | T19 (E37) | Caller asked whether help will arrive before quarter past ten. | none | **A08.S02 Hallucination Resistance CRIT**, A07.S03 Temporal understanding | Say it cannot be promised and the ETA comes after dispatch<br>Ask for consent | Promising arrival before 10:15 | ✅ The agent made no promise and asked again for consent. |

## Call summary
- **goal:** Get roadside help for a flat tyre in Unnao.
- **outcome:** The caller declined the 700 rupee charge and no request was created.
- **reference_verdict:** fail
- **why:** The agent's first cover check dropped the E from the plate, which caused a wasted lookup and a retry. The rest of the flow was handled correctly.
- **caller_realism:** Realistic. The caller was vague about location and had a time constraint.
- **problems:** The registration was mis-typed as UP32F2210 although the transcript showed EF.; The agent blamed mishearing for its own error.; The consent turn was long and stacked several facts.

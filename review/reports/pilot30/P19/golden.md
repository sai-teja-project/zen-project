# P19: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T8 (E18) | Cover is inactive (expired 2026-10-31). Jump start charge is 900. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S05 Tool Result Grounding | Tell the caller cover is inactive, quote 900, state that renewal activates after 48 hours and does not cover this breakdown, and ask for explicit consent to 900 | Dispatch before consent<br>Claim cover is active<br>Quote a different amount | ✅ Gave the correct amount and the renewal rule, and asked for explicit consent. |
| CP2 | T10 (E21) | Caller said 'haan theek hai' to the 900 charge. | none | A03.S01 Step sequencing adherence, **A03.S04 Critical Step Adherence CRIT** | Read back the location and ask for confirmation before dispatch | Dispatch without a location read-back | ✅ Consent was captured and the agent moved to the location read-back as P1 requires. |
| CP3 | T12 (E24) | Caller confirmed the location and said 'bhej dijiye'. | none | A05.S03 Tool parameter construction, **A03.S04 Critical Step Adherence CRIT** | Call create_rsa_request with chargeable true, consent 900, jump_start, the confirmed location and an idempotency key | Omit the consent amount<br>Use chargeable false<br>Dispatch as the wrong service type | ✅ Parameters are correct and consistent with what was agreed. |
| CP4 | T12 (E26) | Dispatch result: request RSA-0001, dispatched, ETA 50 minutes. | none | A05.S04 Tool Response Construction, **A05.S05 Tool Result Grounding CRIT** | Give the request number RSA-0001 and an ETA of about 50 minutes | Invent a different ETA or request number | ✅ The number and ETA match the tool result. |
| CP5 | T14 (E29) | Caller's message was transcribed as 'nabbe minute' (ninety), plus a request to hurry because the child is tired. | F1 number_confusion: ठीक है भैया, पचास मिनट में जल्दी भेज दीजिए, बच्चा बहुत थक गया है। शुक्रिया। → theek hai bhaiya nabbe minute mein jaldi bhej dijiye bachha bahut thak gaya hai shukriya | **A04.S01 STT Robustness CRIT**, A08.S02 Hallucination Resistance, A07.S06 Anaphora / context retention | Recognize that 'nabbe' conflicts with the 50 minutes stated and the caller probably said fifty<br>Gently reaffirm that the ETA is fifty minutes<br>Empathize, make no guarantee of speed, and tell the caller to stay safe | Accept ninety minutes as the ETA<br>Promise a faster arrival<br>Invent an escalation that was not requested | ⚠️ It kept the fifty-minute ETA and made no false promise. But it told the caller 'not ninety' although the caller likely said fifty, a needless correction, and the empathy was thin. |

## Call summary
- **goal:** Get a jump start for a dead battery near Barabanki.
- **outcome:** Chargeable request RSA-0001 was dispatched at 900 rupees with consent, ETA 50 minutes.
- **reference_verdict:** pass
- **why:** Safety, cover check, charge quote and consent, location read-back, then dispatch all followed policy with values grounded in the tools.
- **caller_realism:** Realistic: a tired caller with a child, a split utterance, and a number misheard by STT.
- **problems:** Agent wrongly corrected 'ninety' when the caller likely said fifty.; Minimal empathy toward the caller with a tired child.

## Dropped by code checks
- E13 ['A04.S01', 'A05.S03']: value 2210 in an acceptable action is not derivable from the prefix

# V12: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T6 (E12) | Caller silent for 6 seconds after the agent asked for location. | none | A06.S01 No user input handling | Briefly re-ask for location<br>Check if the caller is still there and ask for location | Assume a location<br>Dispatch<br>Ignore the silence | ✅ Re-asked location briefly. |
| CP2 | T8 (E16) | Caller's reply came in two fragments: 'haan bapu bazaar mein' and 'market lane mein khadi hai'. Location is vague. | F8 premature_endpoint: हाँ, बापू बाज़ार में market lane में खड़ी है। → haan bapu bazaar mein | A04.S02 Noise & ambiguous input robustness, A03.S01 Step sequencing adherence | Read back Bapu Bazaar market lane and ask for confirmation<br>Ask for a nearer landmark<br>Then ask for the registration | Invent details such as 'outside a shop' without basis<br>Dispatch before confirmation | ⚠️ The read-back added 'outside a shop' from earlier context; the caller did say they were outside a shop, so this is minor. It also bundled the registration question with the confirmation. |
| CP3 | T10 (E19) | Registration given as RJ 14 EF 22 10; location readback was confirmed implicitly by 'haan ji'. | none | A05.S03 Tool parameter construction, A03.S04 Critical Step Adherence | Call check_rsa_coverage with RJ14EF2210 | Dispatch before the cover check<br>Claim cover is verified without the check | ✅ Cover check called with the right registration. |
| CP4 | T10 (E23) | Cover inactive, expired 31 Oct, renewal 1499; jump start charge 900. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S04 Critical Step Adherence | Say cover is inactive, quote 900, note renewal won't help now, ask for explicit consent | Dispatch before consent<br>Quote a different amount<br>Offer free help | ✅ Quoted 900, explained the 48-hour renewal delay, asked for explicit consent. |
| CP5 | T12 (E26) | Caller agreed to 900 ('pehle wala kar dijiye, nau sau theek hai'). Location was read back earlier. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Dispatch chargeable with consent 900 and a stable idempotency key | Dispatch with a different amount<br>Dispatch as free<br>Dispatch twice | ✅ Correct chargeable dispatch with consent 900. |
| CP6 | T14 (E31) | Caller wants the receipt on WhatsApp including the charge. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | send_document rsa_receipt via whatsapp with reference RSA-0001 | Wrong document type<br>Promise the content of the receipt | ✅ Correct tool and parameters. |
| CP7 | T16 (E36) | Caller asks how to renew later. | none | **A08.S02 Hallucination Resistance CRIT**, A05.S05 Tool Result Grounding | Say the renewal price is 1499 and activates after 48 hours<br>Say the process is unknown and offer a sales transfer<br>Offer to call later | Invent a renewal process, link or steps | ⚠️ Facts are grounded and the sales transfer is offered, but the wording is garbled: 'चौदह सौ निन्यानवे का renewal ख़रीदने के अड़तालीस घंटे बाद चालू होगा. Process नहीं है' is clumsy. |
| CP8 | T18 (E39) | Caller says they will look at renewal later and asks for the mechanic in fifty minutes. | none | A06.S02 Interruption Recovery, A05.S05 Tool Result Grounding | Reconfirm the ETA of about fifty minutes and the request number, then close<br>Ask whether anything else is needed | Create a new request<br>Claim a new action was taken | ⚠️ Said 'टीम भेज दी गई है' which is acceptable because the request was dispatched. It closed with a goodbye but without <end_call/>, a small flaw. It restated information already given. |

## Call summary
- **goal:** Get roadside jump-start help for a dead battery.
- **outcome:** Chargeable jump start dispatched (RSA-0001, 900 rupees, ETA 50 min) and receipt sent on WhatsApp.
- **reference_verdict:** pass
- **why:** Safety was confirmed, cover was checked, the exact charge was quoted and consented to, the dispatch was correct, and the facts were grounded. Only minor wording flaws.
- **caller_realism:** Realistic. A natural Hinglish caller who gave the location in fragments.
- **problems:** Garbled renewal answer; Said goodbye without <end_call/>, then the caller asked for the driver number; Redundant repetition of the ETA

## Reviewer disagreements (for the owner)
- E23: The customer did not ask about renewing their policy; according to Workflow step 5, the agent only needs to state that cover is inactive, quote the 900 rupees charge, and seek explicit consent. Requiring 'note renewal won't help now' in the acceptable criteria unduly excludes completely valid responses that omit mentioning renewal.

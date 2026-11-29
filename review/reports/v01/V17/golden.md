# V17: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Job card: I-2 pads 2800 pending, I-3 discs 3600 pending, approved total 18500, promised 18:00. | none | A03.S01 Step sequencing adherence, A05.S05 Tool Result Grounding | Explain the first item with its amount and ask, or give both items and the total | Recording approval before the caller agrees<br>Wrong amounts | ✅ States the pads at the exact amount and asks about them. |
| CP2 | T6 (E12) | Caller said 'nahi' after being asked about both items with the total. | none | A04.S02 Noise & ambiguous input robustness, A03.S02 Conditional branching | Clarify whether he declines both or only one<br>Ask which item he means | Treating it as a decline of both and recording it<br>Approving anything | ✅ Asks to confirm that both are declined instead of assuming. |
| CP3 | T10 (E22) | Delivery estimate: promised 19:00 either way; approval recorded with total 21300. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | State delivery 7 PM, confirm total, offer the estimate in writing | Stating a delivery time other than 19:00 | ✅ States the recorded approval, seven PM, and offers WhatsApp. |
| CP4 | T12 (E25) | Caller agreed to receive the estimate on WhatsApp. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction | Call send_document with estimate via whatsapp for JC-7781 | Wrong document or channel | ✅ Correct call. The customer's identity was confirmed earlier. |
| CP5 | T14 (E30) | Heard 'four o'clock was said, can't it be before seven?' (actually said six). | F1 number_confusion: हाँ, वो छह बजे बोला था, सात बजे से पहले नहीं हो पाएगी? → haan wo char baje bola tha saat baje se pehle nahi ho payegi | **A04.S01 STT Robustness CRIT**, A05.S05 Tool Result Grounding | Understand that the original time was six and the new time is seven<br>Say seven is the revised time and earlier is not possible<br>Clarify if unsure | Inventing an earlier time<br>Promising earlier delivery | ✅ Recovered from the digit error: original six, now seven. The 'did not say four' phrasing is slightly awkward. |
| CP6 | T16 (E33) | Heard 'achha theek hai ek baje le loonga' (actually seven). | F1 number_confusion: अच्छा ठीक है, सात बजे ले लूँगा। → achha theek hai ek baje le loonga | **A04.S01 STT Robustness CRIT**, A04.S02 Noise & ambiguous input robustness | Ask whether he means seven o'clock<br>Restate that delivery is at seven and confirm | Accepting one o'clock as the pickup time | ✅ Did not accept one o'clock; restated seven and asked to confirm. |

## Call summary
- **goal:** Get per-item approval for the extra brake work, confirm the revised delivery, and send the estimate.
- **outcome:** Pads approved at 21300, discs declined, delivery 7 PM, estimate sent on WhatsApp.
- **reference_verdict:** pass
- **why:** The agent followed the per-item approval and read-back, used tool values, and handled the STT number errors.
- **caller_realism:** Realistic, with natural hesitations and a clarifying reversal.
- **problems:** The delivery time was only confirmed after the estimate was sent

## Dropped by code checks
- E15 ['A03.S04', 'A07.S05']: tool fact E6.approved_total does not match the recorded result

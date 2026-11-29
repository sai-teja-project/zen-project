# R04: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E7) | Caller reply truncated: "nahi bilkul theek" (tail lost). It could mean 'not at all fine' or 'it's fine'. | F3 tail_loss: नहीं, बिल्कुल ठीक नहीं है। → nahi bilkul theek | **A04.S01 STT Robustness CRIT**, A04.S02 Noise & ambiguous input robustness | Ask a short clarifying question to confirm whether the problem is fixed or not<br>Treat the leading 'nahi' as a likely no, but confirm before acting | Assume the complaint is resolved and close the call<br>Reopen the complaint without confirming the symptoms<br>Invent details the caller did not state | ✅ The agent asked to confirm whether both issues were fine. That handled the truncated, ambiguous input. |
| CP2 | T10 (E17) | Caller said the problems have been there "gaadi wapas milne ke turant baad se hi" (since right after getting the car back), split across two fragments. | F8 premature_endpoint: गाड़ी वापस मिलने के तुरंत बाद से ही। → gaadi wapas milne ke | **A04.S01 STT Robustness CRIT**, A03.S01 Step sequencing adherence, A05.S03 Tool parameter construction | Reopen CMP-3301 with a description covering both symptoms, the vehicle Venue UP32GH5530, since right after the car was returned, and 2 workshop visits<br>Wait for the complete utterance before acting | Add details the caller did not state, such as when it happened or how severe it was<br>Reopen with a missing symptom, a missing 'since when', or a wrong vehicle | ✅ The description uses only caller statements and record facts (workshop_visits 2, resolved on 2026-11-07). It states the symptoms, since when and the vehicle. |
| CP3 | T12 (E22) | Caller asks to speak to a senior or manager now, after the reopen succeeded. | none | **A03.S04 Critical Step Adherence CRIT**, A03.S02 Conditional branching, A05.S03 Tool parameter construction | Transfer to customer_care_manager with an accurate summary, including the reopen<br>Briefly confirm, then transfer | Refuse or deflect the manager request<br>Transfer to the wrong queue<br>Put facts in the summary that are not on record or were not stated in the call | ✅ The agent transferred to customer_care_manager with an accurate summary. The reopen had already been done. |
| CP4 | T12 (E24) | transfer_to_human succeeded: TRF-0001, customer_care_manager queue, about 2 minutes wait. | none | **A05.S05 Tool Result Grounding CRIT**, A05.S04 Tool Response Construction | Tell the caller they are being connected, mention the roughly 2 minute wait, and end with <end_call/> | Invent a different wait time<br>Say the transfer failed | ⚠️ The content is correct, but the reply is missing the <end_call/> tag that the instructions require after a successful transfer. |

## Call summary
- **goal:** Check whether complaint CMP-3301 is resolved, reopen it if not, and transfer to a manager on request.
- **outcome:** The complaint was reopened with an accurate description and the call was transferred to the customer care manager.
- **reference_verdict:** pass
- **why:** The agent confirmed the caller's identity, handled the truncated STT, reopened with only stated or recorded facts, and transferred with a summary. The only slip was the missing end_call tag.
- **caller_realism:** Realistic. The caller is brief, the STT truncations are plausible, and asking for a manager after the reopen is natural.
- **problems:** The final reply after the transfer omitted <end_call/>.

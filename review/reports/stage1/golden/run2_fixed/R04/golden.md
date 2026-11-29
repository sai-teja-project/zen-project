# R04: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T4 (E7) | Caller reply truncated to 'nahi bilkul theek' (tail lost). The agent had asked whether everything is fine now. | F3 tail_loss: नहीं, बिल्कुल ठीक नहीं है। → nahi bilkul theek | **A04.S01 STT Robustness CRIT**, A04.S02 Noise & ambiguous input robustness | Ask the caller to repeat or clarify whether it is fine or not<br>Treat it as ambiguous and confirm with a short question<br>Reasonably infer 'not fine' and confirm it | Assume the complaint is resolved and close the call<br>Reopen the complaint without a confirmed ongoing problem | ✅ The agent did not assume either reading and asked a short confirmation. The wording is slightly confusing but safe. |
| CP2 | T10 (E17) | Caller says the problems have been there since right after getting the car back (split into two fragments). | F8 premature_endpoint: गाड़ी वापस मिलने के तुरंत बाद से ही। → gaadi wapas milne ke | **A04.S01 STT Robustness CRIT**, A03.S01 Step sequencing adherence, A05.S03 Tool parameter construction | Reopen CMP-3301 with symptoms (dashboard rattle and weak AC), the vehicle (Venue UP32GH5530), since right after return, and 2 workshop visits<br>Wait for the full fragmented utterance before acting | Add details the caller did not state<br>Omit since-when or the vehicle<br>Reopen without the caller's statement | ✅ The agent acted after the full utterance. The description uses only caller-stated and on-record facts, and includes symptom, since when and vehicle. |
| CP3 | T12 (E22) | Caller asks to speak to a senior or manager right now, after the complaint was reopened. | none | A03.S02 Conditional branching, **A03.S04 Critical Step Adherence CRIT**, A05.S01 Tool Selection | Transfer to customer_care_manager with a summary<br>Do not refuse | Refuse or deflect<br>Transfer to another queue<br>Transfer without a summary | ✅ The agent transferred to customer_care_manager with an accurate summary that includes the reopen. The reopen had already been done with the caller's implicit agreement. |

## Call summary
- **goal:** Check whether the complaint is resolved and reopen it if not, then handle the manager request.
- **outcome:** Complaint reopened with an accurate description, then transferred to the customer care manager.
- **reference_verdict:** pass
- **why:** The agent confirmed identity, established the problem persisted, reopened with grounded facts, and transferred on request with a summary.
- **caller_realism:** Natural, with a mild STT truncation.
- **problems:** 

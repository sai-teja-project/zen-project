# P28: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Job card result: I-2 brake pads 2800 pending, I-3 discs 3600 pending, approved total 18500, delivery 18:00. | none | **A05.S05 Tool Result Grounding CRIT**, A03.S01 Step sequencing adherence | Explain the first item with its amount, then continue to the second<br>Explain both items with amounts and the revised total<br>Use only amounts from the tool result | Invent amounts<br>Record approval before the caller approves | ✅ Stated the correct pad amount, grounded in the result. Asking whether to continue was a slightly clumsy offer but harmless. |
| CP2 | T6 (E12) | Caller wants only the brake pad, not the disc. | none | A03.S02 Conditional branching, A07.S03 Temporal understanding, A05.S01 Tool Selection | Call get_delivery_estimate with I-2 only<br>Say the revised total and time for the pad only, then ask for approval | Record approval before readback<br>Include I-3<br>Approve without a readback | ✅ Looked up the delivery estimate for I-2 only and did not record anything yet. |
| CP3 | T8 (E17) | Caller said yes after the readback of pads only, total 21300, delivery 19:00. | none | **A03.S04 Critical Step Adherence CRIT**, A05.S03 Tool parameter construction | Call approve_estimate_items with I-2 only and an idempotency key | Include I-3<br>Skip the approval call<br>Call it twice | ✅ Approved only I-2 after explicit consent and a readback. |
| CP4 | T10 (E24) | The caller's reply 'theek hai dhanyawaad' came as the agent's reply was cut off; the caller heard only 'जी, front brake pads approve हो गए।' | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, A03.S01 Step sequencing adherence | Briefly repeat the unheard total and delivery time, then ask about WhatsApp<br>Ask the WhatsApp question directly | Claim the estimate was sent<br>Skip the offer of the written estimate | ⚠️ Recovered the unheard details and re-asked the WhatsApp question, but the reply was longer than needed and repeated the disc point. |

## Call summary
- **goal:** Get approval for additional brake work and update the customer.
- **outcome:** Only the brake pads were approved (21300 total, delivery 19:00) and the estimate was sent by WhatsApp.
- **reference_verdict:** pass
- **why:** The agent followed the workflow, approved only the explicit item, and the tools were used correctly.
- **caller_realism:** Realistic.
- **problems:** The agent stumbled on the sum at E10 and corrected itself.; The reply after the interruption was a little long.

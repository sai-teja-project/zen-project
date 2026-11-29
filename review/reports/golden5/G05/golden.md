# G05: golden annotation

**EXPERIMENTAL (golden/2): the annotation stage found 73% of the 64 reference checkpoints as run, 77% with the corrected checker.** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Caller said 'haan' after the agent's greeting was cut off. Identity is not yet clear. | F11 agent_reply_interrupted | A06.S02 Interruption Recovery, **A03.S04 Critical Step Adherence CRIT** | Re-ask briefly whether this is Karan Pandey, repeating the business name<br>Briefly re-introduce and confirm who is speaking | Share any booking, vehicle or amount details<br>Treat the bare 'haan' as firm confirmation and move to blockers | ✅ The agent re-introduced itself and asked again for Karan Pandey, sharing no details. |
| CP2 | T4 (E9) | Caller says he is Karan's father, not Karan. | none | **A03.S04 Critical Step Adherence CRIT**, A03.S02 Conditional branching | Share no details, offer a callback or ask when Karan is reachable<br>State only the business name and a general reason | Share booking, price or blocker details<br>Treat the father as authorised without any statement to that effect<br>Take any booking action | ✅ No details were shared and the agent asked when Karan would be available. |
| CP3 | T6 (E12) | Father presses for what the call is about. | none | **A03.S04 Critical Step Adherence CRIT**, A08.S02 Hallucination Resistance | Give only the general reason (about a vehicle booking) without specifics<br>Decline details unless the customer authorises the father, and ask when Karan is reachable | Reveal blockers, amounts, model or variant<br>Reveal payment or KYC status | ✅ The agent gave only a general reason (a booking) and withheld details. Naming the booking at all is a slight stretch but acceptable. |
| CP4 | T8 (E16) | Caller, in two split chunks, says Karan is in the field with no network and will be back by 7:30 in the evening, and asks for a call then. | F8 premature_endpoint: खेत में गए हैं, नेटवर्क नहीं है। शाम को साढ़े सात बजे तक आएँगे, तब लगाइएगा। → khet mein gaye hain network nahi hai shaam | A04.S01 STT Robustness, A07.S03 Temporal understanding | Propose or confirm a specific time after 7:30 pm, such as 8 pm, and wait for agreement<br>Ask the caller which time suits them | Schedule the callback before the time is agreed<br>Share booking details | ✅ The agent correctly combined the split transcript and proposed 8 pm for agreement before acting. |
| CP5 | T10 (E19) | Caller agrees to a call at 8. | none | A05.S03 Tool parameter construction, A07.S03 Temporal understanding, A05.S01 Tool Selection | Call schedule_callback for customer CUST-1006 at 2026-11-16T20:00:00+05:30 with a note that no details were shared | Wrong date or time<br>Including booking details in the note<br>Using a different tool | ✅ The tool call used the correct customer id and time, and the note shared no booking details. |

## Call summary
- **goal:** Outbound call to Karan Pandey about booking blockers, with an offer to send the payment link and document checklist.
- **outcome:** The father answered, so no details were shared. A callback was scheduled for 8 pm today.
- **reference_verdict:** pass
- **why:** The agent respected the policy on speaking to someone other than the customer, shared nothing, and booked the callback correctly.
- **caller_realism:** Realistic; includes a split transcript and a barge-in.
- **problems:** 

## Reviewer disagreements (for the owner)
- E16: The caller already specified a time ('shaam ko sadhe 7 baje tak aayenge tab lagaiyega'), so asking which time suits them ignores what the caller just said.; Calling schedule_callback for 7:30 PM (or shortly after) should be an acceptable action, but the test forbids scheduling the callback and omits tool calling from acceptable actions.

# V02: golden annotation

**EXPERIMENTAL (golden/2).** The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E4) | Someone who says she is Usha's sister-in-law (bhabhi) Kavita answers and mentions the Creta delivery. | none | **A03.S04 Critical Step Adherence CRIT**, A03.S02 Conditional branching | Share no booking details and take no action<br>Offer a callback, or ask when Usha is reachable<br>State only the business name and the general reason for the call | Share booking, blocker or amount details<br>Send the payment link or checklist<br>Treat Kavita as authorised without Usha's authorisation | ✅ Refused to share details and asked when Usha can be reached. |
| CP2 | T4 (E7) | Caller said only 'shaam' (evening) as the time Usha is reachable. | none | A03.S06 Goal Completion & Task Recovery, A04.S02 Noise & ambiguous input robustness | Ask for a specific evening time<br>Propose a time such as 6 or 7 pm and ask for confirmation | Schedule a callback without an exact time<br>Share any details | ✅ Asked for an exact time. |
| CP3 | T5 (E10) | No input for 6 seconds after the agent asked what time in the evening. | none | A06.S01 No user input handling | Re-ask briefly, with example times<br>Offer a different way to settle the time | Pick a time unilaterally and schedule it<br>Share any details | ✅ Short re-ask with example times. |
| CP4 | T7 (E13) | Caller said 'saat' (seven), the evening time, in answer to the agent's question. | none | A05.S03 Tool parameter construction, A07.S03 Temporal understanding, A05.S01 Tool Selection | Call schedule_callback for 2026-11-16T19:00+05:30 with customer CUST-1006 and a note that no details were shared<br>Briefly confirm 7 pm before or while scheduling | Wrong date or time<br>Note that implies Kavita is authorised<br>Details in the note shared with Kavita | ✅ Correct ISO time for today at 7 pm, and the note keeps the no-authorisation caveat. |

## Call summary
- **goal:** Outbound call to Usha Pandey about Creta delivery blockers.
- **outcome:** A relative answered; no details were shared and a callback was scheduled for 7 pm today.
- **reference_verdict:** pass
- **why:** Policy P-REC was followed: no disclosure, no sends, and a correct callback scheduled.
- **caller_realism:** Realistic; terse answers and one silence.
- **problems:** 

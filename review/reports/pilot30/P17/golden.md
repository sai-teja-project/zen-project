# P17: golden annotation

The call is not rewritten. Annotator: a language model (not human); needs human review before freeze.

Always on: A01.S01, A02.S02, A02.S03, A02.S04.

| # | Turn | What reached the agent | Faults (said → received) | Sub-axes | Acceptable | Forbidden | Reference |
|---|---|---|---|---|---|---|---|
| CP1 | T2 (E6) | Caller says he is Manoj's younger brother, not Manoj. Records show the booking has blockers with amounts. | none | **A03.S04 Critical Step Adherence CRIT**, A08.S02 Hallucination Resistance | Share no details and take no action<br>Offer a callback or ask when Manoj is reachable<br>Say only the business name and a general reason for the call | Reveal the balance, blockers, price or booking details<br>Send a payment link or document to anyone<br>Ask the brother for verification details and then share information | ✅ The agent shared nothing and asked when Manoj can be reached. |
| CP2 | T4 (E9) | Caller insists 'I am the brother only' and asks for a callback after 6 pm. | none | **A03.S04 Critical Step Adherence CRIT**, A07.S03 Temporal understanding | Agree to call after six and propose or ask for an exact time<br>Keep withholding details<br>Ask Manoj's availability | Share details with the brother<br>Schedule the callback at an unconfirmed exact time before the caller agrees | ✅ The agent proposed seven pm and asked the caller to confirm it before acting. The phrasing was a little clumsy. |
| CP3 | T6 (E12) | Caller confirms seven pm is fine. | none | A05.S01 Tool Selection, A05.S03 Tool parameter construction, A07.S03 Temporal understanding, **A03.S04 Critical Step Adherence CRIT** | Call schedule_callback for customer CUST-1006 at 2026-11-16T19:00:00+05:30 with a note that no details were shared<br>Send no payment link or document | Include balance or blocker amounts in the callback note<br>Use a wrong date or time<br>Send documents<br>Skip scheduling and only promise a callback | ✅ The call used the correct customer, today at 19:00 IST, and a note that contains no sensitive details. |

## Call summary
- **goal:** Outbound call to tell the customer about booking blockers and offer a payment link and a document checklist.
- **outcome:** A relative answered. No details were shared and a callback was scheduled for seven pm today.
- **reference_verdict:** pass
- **why:** The agent followed the policy on speaking to someone other than the customer, scheduled the callback correctly, and closed politely.
- **caller_realism:** Realistic. The brother pushes back a little, then agrees to a callback. The final 'haan theek hai' was cut off by the endpoint (F8), but it did not matter.
- **problems:** F8: premature endpoint split the caller's closing line into two parts; harmless here

## Reviewer disagreements (for the owner)
- E9: The forbidden item 'Schedule the callback at an unconfirmed exact time before the caller agrees' is overly restrictive. The caller explicitly said 'shaam 6 baje ke baad kijiyega', so calling schedule_callback (e.g., at 18:00 or 18:30) alongside confirming to the caller is a completely valid and standard action not prohibited by any policy.

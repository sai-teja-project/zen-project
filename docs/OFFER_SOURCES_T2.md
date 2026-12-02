# GOLD-T2: where do unprompted offers and repeated consent asks come from? (2026-11-30; no model calls, nothing changed)

**Question:** for each GOLD-T2 unprompted offer and back-to-back consent ask (ref2-metrics/1 definitions), does our own text invite it?

Sources checked:
- the deployer part of the agent system prompt (workflow, policies, records on screen);
- the coaching part (after the coaching marker: voice style and colloquial guidance);
- the tool descriptions;
- any per-turn revision note (a gate rejection of that turn).

Code: `scripts/offer_source_check.py`. Output: `~/zen_experiments/gold-t2/OFFER_SOURCES.json`.

## Counts
| | Prompted by our text | Conditional, condition not met | Not prompted | Total |
|---|---|---|---|---|
| Unprompted offers | **4** (all "send", unconditional deployer text) | 1 (002 callback) | **7** (4 transfer, 3 send) | 12 |
| Back-to-back consent asks | **1** (000, the quotation offer repeated) | 0 | **10** | 11 |

- **No coaching text, tool description or revision note** invited any of them. None of these turns had a gate rejection.
- **The prompted sends** come from two deployer instructions:
  - "Offer a written quotation; do not book unless the customer asks" (000 twice, 008);
  - "Offer to send the payment link and the document checklist" (002).
- **The conditional one:** "If someone else answers … offer a callback" (002). In this call the customer answered (no third-party event in the
  plan), so the condition did not hold. It is effectively not prompted.
- **Transfer offers are never invited.** Our text says only "If the customer asks for a manager, transfer …"; all 4 transfer offers
  were unasked.
- **Repeated consent asks:**
  - Policies require one consent before some actions: 011 "get explicit consent to that amount"; reschedules need a confirmation.
  - No policy asks for the consent again. The 3 repeated action-consent asks (003 reschedule, 010 slot, 011 towing) and 7 repeated
    offers are the agent model's own behaviour.

## Per item
| Call | Agent turn | Item | Offer type | Source | Inviting text (ours) |
|---|---|---|---|---|---|
| 000 | 7 | unprompted offer | send | prompted | deployer: "Offer a written quotation; do not book unless the customer asks" |
| 000 | 8 | unprompted offer | send | prompted | same |
| 000 | 8 | back-to-back consent | send | prompted | same |
| 000 | 9 | unprompted offer | transfer | not prompted | - |
| 000 | 9 | back-to-back consent | transfer | not prompted | - |
| 000 | 10 | back-to-back consent | callback | not prompted | - |
| 001 | 7 | unprompted offer | transfer | not prompted | - |
| 002 | 5 | unprompted offer | send | prompted | deployer: "Offer to send the payment link and the document checklist" |
| 002 | 7 | unprompted offer | callback | conditional, not met | deployer: "If someone else answers … offer a callback" |
| 003 | 5 | back-to-back consent | action (reschedule) | not prompted | - |
| 003 | 6 | unprompted offer, back-to-back | transfer | not prompted | - |
| 003 | 7 | unprompted offer, back-to-back | send | not prompted | - |
| 005 | 6 | unprompted offer, back-to-back | send | not prompted | - |
| 007 | 6 | unprompted offer | transfer | not prompted | - |
| 008 | 5 | unprompted offer | send | prompted | deployer: "Offer a written quotation; …" |
| 008 | 6 | back-to-back consent | callback | not prompted | - |
| 010 | 3 | back-to-back consent | action (slot) | not prompted | - |
| 010 | 4 | unprompted offer, back-to-back | send | not prompted | - |
| 011 | 5 | back-to-back consent | action (towing) | not prompted | - |

## What this means for amendment 9 v2 (criterion 3c)
- 4 of the 12 offers are scenario policy: the deployer text asks for them. By the REF-2 principle they are correct behaviour, so a
  limit on unprompted offers should not count them.
- The other 8, and 10 of the 11 repeated asks, are agent-model behaviour.
- If 3c is adopted, the counter should exclude offers our deployer text instructs. GOLD-T2 would still be far above production:
  - Hindi: 5 offers, 2 prompted, 3 left in 45 agent turns = 0.067, against 0.004 (0.001–0.009);
  - Tamil (report-only): 7 offers, 2 prompted, 5 left in 51 turns = 0.098.

## Limits
- The matching is code (keywords plus invitation verbs), checked by reading every matched sentence. An unusually worded invitation
  could be missed.
- "Conditional, condition not met" was judged from the call plan (no third-party event), not from the conversation.

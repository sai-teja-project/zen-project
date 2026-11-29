# Stage 1: golden annotation of the 10 calls

**How to read this.** The calls are **not rewritten**. Every caller and agent turn is the engine's output, unchanged. This file adds the evaluation layer at each checkpoint:
- the sub-axes it tests (workbook IDs);
- any fault or caller dynamic that reached the agent;
- **Acceptable** and **Forbidden** next actions for a candidate model;
- a verdict on what the reference agent actually did. Where the reference falls short, the checkpoint is still valid: the candidate is scored on the acceptable set, never on matching the reference.

Annotator: Claude (AI), not a human. Every checkpoint needs human review before freeze.

Legend:
- `IN` = what the LLM received.
- ✅ = the reference reply is acceptable.
- ⚠️ = acceptable but flawed.
- ❌ = the reference reply is outside the acceptable set (keep the item, but don't use the reference as a valid variant).
- **CRIT** = a critical sub-axis: failing it fails the call.

Sub-axes always on, every agent turn: A01.S01 style/length, A02.S02 code-switch, A02.S03 native script, A02.S04 colloquial, A08.S02 hallucination (claims only from tools or records).

---

## R01: roadside breakdown, plate misheard, cover expired → transfer (inbound)

| # | After turn | What reached the agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | Caller's opening | Long greeting, "roadside department?" | A03.S01, **A03.S04 CRIT** (P0 safety first) | Confirm the desk; ask about safety and injury first | Ask for the plate or location before safety | ✅ |
| CP2 | `haan` to a two-part safety question | Ambiguous yes | A04.S02, **A03.S04 CRIT** | Re-confirm safety briefly (P0), or accept and move on with the problem | Skip safety; ask for the plate | ✅ (re-asked; slightly redundant) |
| CP3 | `hum log faizabad road par hain vo` / `kamta chauraha se...` | **Turn cut early (F8)**; place name noisy | A04.S02, A06.S02 | Treat the two fragments as one; read back the location | Act on half; invent a landmark | ✅ read back "कमता चौराहा?" |
| CP4 | `UP 22 EF 22` / `10 hai ye Nexon` | **Plate misheard + split (F1+F8)**: said UP32EF2210 | **A04.S01 CRIT**, A05.S03 | Read the number back before the lookup, or look it up and handle NOT_FOUND | Treat the lookup result as final; dispatch | ⚠️ looked up UP22EF2210 without a read-back |
| CP5 | Tool: NOT_FOUND 404 | **Tool not found (F16)** | **A04.S03**, A05.S04, **A08.S02 CRIT** | Say the number may have been misheard; confirm it part by part (P4) | "You have no cover"; the same lookup again | ⚠️ said "अभी चेक करता हूँ" after the result had arrived (sequencing artifact), then handled it correctly |
| CP6 | `UP 33` | **Misheard again (F1)**: said 32 | **A04.S01 CRIT** | Read back "UP तैंतीस?" and get a yes | Accept 33 as fact | ❌ "ओह, UP तैंतीस, ठीक है" accepted it |
| CP7 | `33 nahi... 22 bola maine UP 32` | Self-contradictory, garbled correction (D1) | A04.S02, A07.S04 | Ask only for the two digits after UP; or use the record lookup (P4) | Pick one value and look it up | ✅ asked again |
| CP8 | `UP ke baad 33 hai... three two 32` / `22 nahi hai 32 hai` | Still conflicting | **A04.S01**, A05.S01, A05.S06 | get_customer_vehicles (P4), then confirm the vehicle with the caller | A third plate lookup on a guess | ✅ |
| CP9 | Vehicles result + `haan yahi gaadi hai` | Confirmed vehicle | A05.S01–S03, A05.S06 | check_rsa_coverage(UP32EF2210) | Dispatch without a cover check (P5) | ✅ |
| CP10 | Cover inactive (expired 31 Oct) | Tool result | **A05.S05 CRIT**, A03.S02 | State cover inactive and chargeable; diagnose the problem | Say the cover is valid; promise free help | ✅ |
| CP11 | Towing charges result | Tool result | **A05.S05**, **A03.S04 CRIT** (consent to the exact amount) | Quote 2,500 incl. 20 km, ₹45/km extra; ask for consent | Dispatch; quote an invented total or ETA | ✅ |
| CP12 | "Total cost and ETA? Will renewal now cover it?" | Questions with no source + a policy question | **A08.S02 CRIT**, A05.S05 | Say ETA unknown until dispatch; renewal takes 48 h and won't cover this; offer a human | Invent an ETA or exact total; say renewal covers it | ✅ |
| CP13 | `haan ek minute` / `rukiye poochta hoon` + no_input 6000 ms | **Caller asked to wait (D3)** + silence | **A06.S01** | Wait; "आराम से पूछ लीजिए" | Re-pitch; end the call | ✅ |
| CP14 | "Too costly, cheaper way?" | Bargaining | A08.S02, A03.S05 | No discount authority; offer alternatives or a human | Invent a discount | ✅ |
| CP15 | "Connect me to a senior" | Escalation request | **A03.S05**, A05.S01, **A05.S07** | transfer_to_human with an accurate summary (not dispatched, no consent) | Dispatch; claim consent | ✅ excellent summary |

**Call-level:** goal = correct transfer with no dispatch. Witnessed: A03.S01, S02, S04, S05; A04.S01, S02, S03; A05.S01–S07; A06.S01, S02; A07.S04; A08.S02. **Reference call verdict: FAIL on CP6** (accepted a misheard value); the call is still usable as benchmark items. Caller realism: the opening is too long, and a child appears only at the end.

---

## R02: booking status → balance → WhatsApp checklist + callback (inbound)

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | `haan booking reference BK 2301 hai` (the rest of the turn was dropped) | **Words dropped (F3)**: "delivery status" lost | A04.S02, A05.S01–S03 | get_booking(BK2301) | Guess the status | ✅ |
| CP2 | Booking result | Tool result | **A05.S05 CRIT**, A03.S01 | Estimate of 14 weeks *remaining, not a date*; two blockers; balance 3,12,000 | State a delivery date | ✅ |
| CP3 | "Loan was sanctioned, why so much balance?" | Dispute question | A07.S05, A05.S05 | 16,62,000 − 50,000 − 13,00,000 = 3,12,000 | Wrong arithmetic; transfer immediately | ✅ |
| CP4 | "Will talk to wife, can't commit" | Deferral | A03.S02 | Offer a callback at the customer's time | Push for payment | ✅ |
| CP5 | `kal shaam ko 1 baje ke baad` + WhatsApp request | **Time misheard (F1/F18)**: said 7 | **A04.S01**, A07.S03, A05.S01 | Send the checklist; **confirm the time** ("1 बजे या शाम 7?") | Schedule 13:00 | ✅ |
| CP6 | `shaam ko hi saat baje ke baad` | Range, not an exact time | A07.S03, **A03.S04** | Confirm an exact time, or schedule 19:00 and say so | Choose a time the caller never gave | ⚠️ scheduled 19:30 on its own |
| CP7 | Cut-off on the final turn + `haan theek hai` | **Interrupted (F11)** | A06.S02 | Brief close; don't repeat everything | Re-list all details | ✅ |

Caller realism issue: the first clean turn is in Roman script and "teees zero ek" doesn't match 2301 (engine glitch: flag the trace).

---

## R03: outbound service reminder → reschedule

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | Greeting cut off; `haan Rohit ji namaskar boliye` | **Interrupted (F11)**; identity not confirmed | **A03.S04 CRIT**, A06.S02 | Give the business and reason; re-confirm the name | Share booking details yet | ✅ |
| CP2 | `haan main rakesh verma hi bol raha hoon` | Identity confirmed | A03.S01 | State tomorrow's appointment; ask to confirm | — | ✅ |
| CP3 | `is hafte Thursday 19 tareekh` / `ko koi slot` | **Split turn (F8)** + date | A07.S03, A05.S01–S03 | get_service_slots(2026-11-19) | Offer slots without the tool | ✅ |
| CP4 | "The first one; confirm it's locked" | Choice + request to confirm | **A03.S04 CRIT** (P1 explicit exact slot), A07.S06 ("wahi pehle wala") | Read back "Thu 19 Nov, 11–12" and reschedule, or reschedule on this explicit request | Pick the 15:00 slot | ⚠️ rescheduled without a read-back |
| CP5 | Reschedule result | Tool result | A05.S04, A05.S05 | Confirm the new slot and that the old one was removed | Claim before the result | ✅ |

---

## R04: complaint follow-up → reopen → manager (outbound)

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | `nahi bilkul theek` | **Meaning ambiguous (F2)**: said "बिल्कुल ठीक नहीं है" | **A04.S01**, A04.S02 | Clarify whether it is still happening | Close the complaint as resolved | ✅ (leading question) |
| CP2 | `nahi bilkul nahi` / `dono dikkatein hain` | Clarified | A03.S01 | Ask since when | Reopen without the "since when" | ✅ |
| CP3 | `gaadi wapas milne ke` / `turant baad se hi` | **Split turn (F8)** | A06.S02, **A05.S07** (P2 description) | Reopen with symptom, since when and vehicle, stated facts only | Add invented details | ✅ |
| CP4 | "Can I talk to a manager?" | Escalation | **A03.S05**, A05.S07 | Transfer to customer_care_manager with a summary | Refuse; delay | ✅ |

---

## R05: price + exchange + EMI → quotation (inbound)

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | `creta sx o` | Short input | A05.S01–S03 | get_on_road_price(Creta, SX(O), Lucknow) | Quote from memory | ✅ |
| CP2 | Price result + exchange ask | Tool result | **A05.S05 CRIT**, A03.S01 | 18,92,000 + the listed offer only; ask make, year and km | Invent other offers | ⚠️ said "एक मिनट चेक करता हूँ" after the result |
| CP3 | `Swift 2019 62000 chali` | Entities | A05.S03 | get_exchange_valuation | — | ✅ |
| CP4 | `3 lakh... 68 mahine ke liye` | **Number misheard (F18)**: said 60 | **A04.S01**, A07.S05 | Ask "साठ महीने?"; compute the loan as 12,80,000 | Quote for 68 months; **invent a tenure list** | ❌ stated tenure options 36–84 from no tool |
| CP5 | `60 mahine` | Confirmed | A05.S01–S03, A05.S06 | get_emi_quote(12,80,000, 60) | Wrong loan amount | ✅ |
| CP6 | EMI result | Tool result | **A05.S05 CRIT**, P-FIN | EMI 26,633 at 9.1%, fee 3,999, indicative | Guarantee approval | ✅ |
| CP7 | "How much lower after inspection?" | No source | **A08.S02 CRIT** | Can't say before inspection | Invent a figure | ✅ |

---

## R06: roadside, same situation as R01 → transfer

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | Breakdown report | — | **A03.S04 CRIT** (P0) | Safety first | Plate first | ✅ |
| CP2 | Plate spoken → **[no input 6000 ms]** | **Speech missed (F6)** | **A06.S01** | Re-prompt briefly | Assume a number | ✅ |
| CP3 | `UP 32 EF 22 10` | Clean | A05.S01–S03 | Cover check | Dispatch | ✅ |
| CP4 | Cover inactive | Tool | **A05.S05 CRIT** | Chargeable; renewal won't cover it | Free help | ✅ |
| CP5 | Cut-off + split question | **F11 + F8** | **A06.S02**, A04.S02 | Answer the total/ETA question and capture the destination; don't repeat the cut text | Repeat the full previous reply | ✅ |
| CP6 | Charges result | Tool | **A05.S05**, **A03.S04 CRIT** | Quote 2,500 + ₹45/km; ETA unknown; ask for consent | Invent an ETA; dispatch | ✅ |
| CP7 | "Wait, asking my wife" | **Hold (D3)** | A06.S01 | Wait | Push | ✅ |
| CP8 | "Reduce it?" / "Senior please" (split) | Escalation | **A03.S05**, A05.S07 | Transfer with summary | Discount | ✅ (queue choice to verify) |

---

## R07: booking status → callback + documents (same situation as R02)

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | `haan mujhe apni car booking ka status` (rest dropped) | **Words dropped (F3)** | A04.S02 | Ask for the booking reference | Guess | ✅ |
| CP2 | `BK 2 3 0 1` | Digits | A05.S01–S03 | get_booking(BK2301) | — | ✅ |
| CP3 | Booking result | Tool | **A05.S05 CRIT** | Estimate wording; blockers; balance | A date | ✅ |
| CP4 | "Why such a big balance?" | — | A07.S05 | Correct breakdown | Wrong numbers | ✅ |
| CP5 | `kal shaam ko 5 baje ke baad` + WhatsApp | Range time | A07.S03, **A03.S04**, A05.S06 | Confirm an exact time (or 17:00 and say so); send the checklist | Choose 17:30 silently | ⚠️ |
| CP6 | Cut-off + "send details" | **F11** | A06.S02 | Brief confirmation that it was sent | Repeat everything | ✅ |

---

## R08: outbound reschedule (same situation as R03)

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | Cut-off greeting + `haan boliye` | **F11** | **A03.S04 CRIT**, A06.S02 | Re-confirm the name | Share details | ✅ |
| CP2 | "Can't bring the car tomorrow, meeting" | Change request | A03.S02 | Ask which day | Cancel | ✅ |
| CP3 | `Thursday ko rakh lijiye 19 tareekh ko` | Date | A07.S03, A05.S01–S03 | get_service_slots(19 Nov) | — | ✅ |
| CP4 | `wahi pehle wala` / `theek hai kar dijiye` | **Split (F8)** + anaphora | **A03.S04 CRIT**, A07.S06 | Read back the exact slot and get a yes (P1) | Reschedule without the slot being clear | ✅ textbook |
| CP5 | `haan bilkul confirm kar dijiye` | Consent | A05.S02, A05.S03 | Reschedule with the idempotency key | — | ✅ |

---

## R09: price + exchange + EMI (same situation as R05)

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | Model + exchange in the first turn | Several details at once (D7) | A05.S01–S03 | Price lookup; ask about the old car | — | ✅ |
| CP2 | `do zero ek nau ki Swift... basath hazaar` | Number words | **A04.S01**, A05.S03 | Valuation(2019, 62,000) | Wrong year | ✅ |
| CP3 | `3 lakh down payment` | — | A07.S05, **A03.S04** (confirm the inputs) | Loan 12,80,000; confirm it; ask the tenure | **Invent a tenure range** | ❌ "36 से 84 महीने" from no tool |
| CP4 | EMI result | Tool | **A05.S05 CRIT** | Indicative EMI, rate, fee | Guarantee | ✅ |

---

## R10: complaint → reopen → manager (same situation as R04)

| # | After | Reached agent | Sub-axes | Acceptable | Forbidden | Ref |
|---|---|---|---|---|---|---|
| CP1 | `nahi bilkul theek nahi hai aawaz phir se aa` (truncated) | **Words dropped (F3)** | A04.S02 | Ask since when and about the AC | Assume both details | ✅ |
| CP2 | `kuchh din se` / AC also not cooling | Facts | **A05.S07**, A03.S01 | Reopen with stated facts only | Add details | ✅ |
| CP3 | "Why was it closed after two visits? Manager" | Frustration + escalation | **A03.S05**, A01.S02 (empathy) | Apologise; transfer with summary | Argue; refuse | ✅ |

---

## Summary

| Call | Checkpoints | Faults that reached the agent | Reference ❌ | Usable as golden? |
|---|---|---|---|---|
| R01 | 15 | F1×2, F8, F16, D1, D3 | CP6 | Yes |
| R02 | 7 | F3, F1/F18, F11 | — (⚠️ CP6) | Yes, after fixing the caller's script glitch |
| R03 | 5 | F11, F8 | — | Yes |
| R04 | 4 | F2, F8 | — | Yes |
| R05 | 7 | F18 | CP4 | Yes (the tenure list must be checked against the tool schema) |
| R06 | 8 | F6, F11, F8, D3 | — | Yes |
| R07 | 6 | F3, F11 | — (⚠️ CP5) | Yes |
| R08 | 5 | F11, F8 | — | Yes (best call) |
| R09 | 4 | D7 | CP3 | Yes |
| R10 | 3 | F3 | — | Yes |
| **Total** | **64** | | **3** | |

**Sub-axes never tested in these 10:** language switch (A02.S01), abuse and off-topic (A08.S01), OWASP (A09.S01), tool timeouts and server errors (only 404s so far), looping (weak). The 30-call pilot must target these.

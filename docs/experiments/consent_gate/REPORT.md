# unwarranted_consent_or_offer: offline replay (₹0, no model call), 2026-12-03

Gate: `src/zen/engine/consent_gate.py` (`unwarranted-consent-offer/1`), wired in `engine/v3.py` as a per-turn gate in the existing gold turn-gate and retry mechanism (3 retries; on the last attempt this gate alone never rejects the call: the turn stands and is counted in `side.consent_gate.accepted_after_retries`). It is active **only** under the new profile `zen-v3-gold-cg` (`consent_gate: true`); every other profile is unchanged. Nothing was paid or adopted. Replay: `scripts/replay_consent_gate.py` → `REPLAY.json`, `REPLAY_ROWS.json` (counts and IDs only; no conversation text stored).

Feedback to the generator on retry (exact): "Do the step or state the result; ask only for a missing value or a required confirmation."

## What it fires on and never fires on
Fires: a consent-kind question (confirmation-detector/2, English/Hindi/Tamil, with or without '?') that names no action of a confirmation-gated tool; asking again after the caller already agreed; an offer (send/share/callback/transfer/connect) the caller did not raise and the SOP does not require.
Never fires (exempt, in order): identity, safety, a genuine choice, a read-back of a value (tag question or digit in the closing clause), a clause that names an action of a confirmation-gated tool (cancel_appointment, cancel_booking, reschedule_appointment, approve_estimate_items, raise_bill_dispute, create_rsa_request, reopen_complaint: derived from `tools.yaml` `mutating` + `requires_confirmation`; a unit test fails if a gated tool lacks action words), a charge/amount disclosure, a value request ("please tell me ..."), a turn in the same step as a tool error, and **an offer the SOP itself tells the agent to make**. The last one was found during the replay: the sales SOP says "Offer a written quotation", the delivery SOP "Offer to send the payment link and the document checklist", the estimate SOP "Offer the revised estimate in writing", reschedule "offer a callback", complaint "transfer to the manager": these are parsed from the call's own business prompt (`sop_offer_types`). Without that exemption the first version fired 66 times and would have removed SOP-required offers.

## Replay on all stored GOLD-T4, GOLD-T5 and equiv-b2 calls (44 calls, 498 agent turns; hi 230 turns, ta 268)
| | |
|---|---|
| consent/offer candidate turns | 209 |
| **fires** | **43 (8.6% of agent turns; 0.98 per call; 23 of 44 calls have ≥1 fire)** |
| by set | GOLD-T4 8 · GOLD-T5 15 · equiv Control 10 · equiv (b2) 10 |
| by language | hi 27 · ta 16 |
| fire reasons | asks permission with no gated action named 24 · asks again after the caller agreed 10 · offer not raised and not required 9 |
| exemptions among candidates | readback 34 · sop-required offer 40 · guarded action named 34 · choice 18 · charge disclosure 16 · identity 15 · safety 2 · value request 1 |
| **required-confirmation turns** (a gated tool call follows within 2 agent turns, with a consent/offer turn) | **19, fired on 0** |

### Precision on a labelled sample
Sample of 60 turns (seed 2703): 30 fires, 20 non-fire candidates, 10 non-candidates; hi 32, ta 28. **Labels are code rules only: a hindsight rule (a gated tool call follows → warranted; no gated action and not identity/safety/choice/charge/SOP offer → unwarranted; read-back / gated-action-named with nothing following → "unclear", excluded) plus the structural exemption reason. No human or native-speaker reading was done; I did not read or list conversation text.**
- Precision on the 30 fires: **1.00 (30/30 unwarranted by label)**; over all 209 candidates: 43/43; recall of hindsight-unwarranted 0.86 (7 missed); **53 candidates (25%) are "unclear" and excluded**, so 1.00 is an upper bound.
- Caveats: (1) the labels share logic with the gate (the SOP-offer and caller-raised tests), so agreement is partly by construction; (2) **the gate's exemptions were adjusted during this replay on the same 44 calls** (SOP-offer, digit-in-last-clause, local choice and value-request patterns) so there is no held-out set; (3) 44 calls from one domain, two languages; Tamil fires are fewer (16 vs 27 on more turns), which may be Tamil under-detection (not checked).
Threshold from the owner (precision ≥ 0.9 and required confirmations untouched): met on this replay, with those caveats.

## Where consent asks cluster (the 50 hindsight-unwarranted candidates)
- By tool: 38 follow no tool at all in that step; after send_document 5, send_quotation 3, schedule_callback 2, reschedule_appointment 1, get_appointment 1. Next tool: none 32, send_document 8, schedule_callback 4, lookups 6.
- Turn position: last third 23, middle third 21, first third 6 (by index: turns 6–8 and 12 peak). They are late-call, wrap-up asks.
- Scenario: AUT-ARCH-SALES-EMI 18, AUT-ARCH-RESCHEDULE 11, DELIVERY-BLOCKED 5, BILL-DISPUTE 4, GRD-C22 4, BOOKING-CANCEL 3, ESTIMATE 3, COMPLAINT-REOPEN 2, RSA-EXPIRED 0.
- Language: hi 29, ta 21.
- Agent thinking level: **not separable**: every stored call used Gemini 4 Neon at HIGH. Testing LOW/MEDIUM needs new calls (part of the model-combination screen).

## Expected effect
- **Retries per call:** 0.98 fires per call; each fire is one regenerated agent attempt. If 30% of regenerations fire again (assumption, no data) → ≈ 1.4 retry attempts per call; hard maximum 3 per turn. Agent request ≈ ₹0.49 (measured mean, 514 requests).
- **₹:** extra agent attempts ≈ +₹0.7 per call (maximum +₹1.4). Savings only if a removed consent turn shortens the call: each avoided round trip is one caller request (₹2.0 uncached Opus) plus one agent request (₹0.5) ≈ ₹2.5; if every fire saved one round trip, −₹2.4 per call. The turn budget is a cap, not a target, so savings are uncertain. Net range **−₹2.4 to +₹1.4 per call (about −7% to +4% of ≈ ₹35)**. The cost per spotless trace will be decided by the spotless rate, not by this.
- **Realism effect (same turns, fired turns assumed replaced by non-consent turns):** consent-kind rate 0.219 → 0.193 (109 consent-kind turns, 13 fired). The production band is 0.019–0.040. **The gate as built cannot bring the consent rate into its band: it only removes about 12% of consent-kind turns.** The rest are exempt by design (read-backs, a gated action named, charge disclosures, SOP offers) or are check-ins ("is that okay?") the gate does not cover. So the paid test would mainly test "no harm and a small move", not "realism restored".

## Recommendation
Precision and required-confirmation criteria are met, so per decision 4 a paid test is proposed (below), but it needs your approval and I would not expect the consent rate to reach its band. If the goal is the band, the next offline step is to decide whether the exempt "read-back and gated action named" turns that were not followed by a gated action (53 unclear) are legitimate; that is a policy question for you, not something I would tighten on 44 calls.

## Proposed paid test (NOT started; needs approval)
Control vs `zen-v3-gold-cg`, hi + ta, paired by plan, same seeds, corrected pre-registration (amendment 28: hard-gate hit excludes adjudicator-cleared flags; applies to future tests only), early stop after 10 plans per arm. Measured stage-1 cost: Control $0.341 per call; the gate arm should be about the same (+₹1). Stage 1 (10 per arm, 20 calls): ≈ $7. Full (40 per arm, 80 calls): ≈ $28; **proposed cap $30, hard stop**; Control stage-1 data (8/10 spotless, ₹40.9 per spotless trace) is noted as provisional only and the QUALITY_FLOOR is unchanged. Reuse of the 10 stage-1 Control calls is not proposed (the tree changed). Criteria would be the stage-1 set with the corrected hard-gate definition plus: consent-kind rate must fall and not rise in the gate arm, required confirmations before guarded actions not lower than Control, question-ending rate inside its band.

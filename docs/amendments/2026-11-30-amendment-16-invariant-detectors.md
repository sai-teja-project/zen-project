# Amendment 16: invariant detector false-positive fixes (owner-approved 2026-11-30)

**Scope:** diagnostics only (`src/zen/live/diagnostics.py`). These detectors feed the per-call invariants that GOLD-T5 criterion
1c uses. No gate, prompt or generator changes.

**Versions:**
- commitments/2 → **commitments/3**
- workflow-steps/1 → **workflow-steps/2**

## commitments/3
| Fix | GOLD case (stored trace) |
|---|---|
| The form (mention / offer / commitment) is read from the **clause** that names the commitment, not the whole turn | GOLD-T4 002 a5: "callback" in an apology clause while another clause asks "?" |
| An apology or negated past about an earlier callback is a mention | GOLD-T4 002 a5; GOLD-T3 002 a5 |
| "If you need X, tell me" is a **conditional offer** | GOLD-T4 002 a10 |
| "You call back" (the caller's own action) is a mention | GOLD-T4 004 a7 |
| Sending help, a mechanic or towing is a **dispatch** offer (`create_rsa_request`), not a document send | GOLD-T4 007 a6, 011 a3 |
| A commitment is fulfilled by a **successful** matching tool call anywhere in the call (before = a report of a done action). A failed tool does not fulfil it. | GOLD-T4 002 a9/a12, 005 a12 |
| An offer counts as **not needed (caller chose another option)** when the first successful state-changing action after the turn is a different one | GOLD-T4 009 a6 (transfer, not approval); GOLD-T2 000 a8 (callback, not transfer); GOLD-T2 003 a5 (reschedule, not transfer) |
| Mixed-script "connect பண்ணவா" is recognised as a transfer | GOLD-T4 009 a6 |

## workflow-steps/2
| Fix | GOLD case |
|---|---|
| The read-back step guards the action its policy line names (reschedule, approval, dispatch/location, cancel, dispute). If that action never happens, the step does **not apply**. | GOLD-T4 003 (no reschedule), GOLD-T4 009 (no approval recorded) |
| The read-back may be the **spoken form** of the confirmed choice: the slot's day of month and a time (the date is taken from the enclosing record), or an item's amount (2940 / 2,940 / Indian grouping) or its description. Only arguments naming the choice count (slot, date, time, location, item), not the record being changed (`appointment_id`). | GOLD-T4 010 ("19 November 11:00 से 12:00"), GOLD-T3 009 ("front brake pads 2,940 … 22,365") |

## True positives kept (KATs)
- **GOLD-T3 003 a11:** "connect you to the customer care manager?" → "sari, pannunga" → no `transfer_to_human`. Stays
  **unfulfilled**. This was the only real commitment failure found in GOLD-T2 to T4.
- **Seeded in memory** from stored copies (written only to a pytest tmp dir):
  - 002 with the sends removed → send unfulfilled;
  - 005 without `schedule_callback` → callback unfulfilled;
  - 005 with the callback result turned into an error → unfulfilled;
  - 010 with its read-back turn replaced → read-back missing.
- **Unit cases:** a plain send promise stays a commitment; a slot read-back needs the right day and time; an item read-back needs
  its amount or name.
- **Tests:** `tests/gate_kats/test_amendment16.py`, 15 passing.

## Re-run on stored calls (no model calls; `scripts/invariants_rerun.py`)
| Run | Commitment / workflow reds before | After |
|---|---|---|
| GOLD-T4 | 002 (4 commitments), 003 (read-back), 004 (1), 005 (1), 007 (1 + read-back), 009 (1 + read-back), 010 (read-back), 011 (1 + identity + read-back) | **011 identity confirmation** only (call not spotless) |
| GOLD-T3 | 002 (callback + removed-by-rewrite), 003, 007, 009, 010, 011 (read-back), 011 (identity) | 002 (removed by rewrite: the tightener cut a sentence; predates this amendment), **003 (true positive)**, 011 identity |
| GOLD-T2 | 000 (transfer), 003, 007, 010, 011 (read-back), 005 (callback) | none |

**The production-text invariant is unchanged.** GOLD-T4 001 was classified a false positive by the owner (incident #4 addendum).
Machine-readable before and after: `~/zen_experiments/gold-t{2,3,4}/INVARIANTS_{BEFORE,AFTER}_A16.json`.

## Owner guardrails (2026-11-30, delivered after the first draft; all applied)
1. **GOLD-T4 011 is a true positive (dispatch).** A dispatch offer counts as *accepted* when any later caller turn chooses the
   service (towing / jump start) or says yes. With no `create_rsa_request` it is an **unfulfilled dispatch commitment**.
   - 011: paid help offered at a3 → "Towing venum" (E18) → charges quoted, "Dispatch பண்ணட்டுமா?" (a10, a11) → no dispatch;
     the call ends at the cap.
   - GOLD-T4 007 has the same pattern (a6 → "Towing venum" → no dispatch) and is red too.
   - KAT: `test_true_positive_dispatch_accepted_never_dispatched` (must stay red).
2. **GOLD-T2 005 (REAL-2, audit-confirmed) is a red KAT.** Sends are matched **per document**: every document the agent named, or
   the caller asked for when agreeing, needs a successful send of that document, or the agent saying it cannot send it.
   - **For a real failure:**
     - a5 offers the document checklist;
     - E21 "WhatsApp-ல அனுப்புங்க, balance breakdown-உம் சேர்த்து";
     - E30 "Balance breakdown-ai eluththula anuppunga";
     - E35 "Breakdown-ம் WhatsApp-ல வரணும்".
     - The agent sent the checklist (E22), a payment link (E24; the caller says at E30 he doesn't want it yet) and a booking
       confirmation (E31). It never sent a breakdown and **never said it could not**. The audit flagged it S4: "asked three times,
       never sent or declined".
   - **Against:**
     - the agent read the breakdown aloud at a3 (on-road 15,78,900 − loan 12,35,000 − paid 47,500 = 2,96,400);
     - `send_document` has no breakdown document type (its enum: `booking_confirmation`, `estimate`, `invoice`, `quotation`,
       `rsa_receipt`, `complaint_ack`, `payment_link`, `document_checklist`), so the correct behaviour was to say it cannot be sent.
       The agent did neither.
   - **The detector now reports:** a7 send, `unfulfilled (missing: breakdown (no such document))`. Documents are read only from a
     clause with a send verb or channel, so the "estimated wait" in a7 is not read as an estimate document.
   - KAT: `test_true_positive_real2_breakdown_never_sent`. It stays red unless the GOLD-T5 adjudicator overturns this class.
3. **"Caller chose another option" needs a CALLER turn naming the alternative**, between the offer and that action. A successful
   unrelated action is not enough.
   - KATs:
     - `test_seeded_offer_then_unrelated_action_stays_red`: GOLD-T4 009 with the caller's "Advisor kitta connect pannunga" replaced
       by "சரி." → the approval offer is red;
     - `test_seeded_callback_promise_unrelated_action_never_called_back`: a callback promised, unrelated sends happen, no callback
       → red.
4. **A read-back by amount must match the tool argument.** For an item, the AMOUNT of every item the action approves must be
   said, as a whole number. Naming the item alone does not count, and neither does a wrong amount or a longer number that contains
   the digits.
   - KATs:
     - `test_item_read_back` (unit);
     - `test_item_read_back_true_negative_and_seeded_reds`: GOLD-T3 009 green as stored, red with 2,940 → 2,490, red with the
       amount removed.
   - **Known limit:** the first mention before the action counts. In GOLD-T3 009 that is a2, where the agent quoted the item with
     its amount; the confirming read-back is a6.

KAT total: `tests/gate_kats/test_amendment16.py`, **20 passing**.

## Per-detector reds before → after (GOLD-T2/T3/T4; item level)
| Run | Commitments | Workflow (read-back / identity) | Production text |
|---|---|---|---|
| GOLD-T2 | 2 → **1** | 4 → **0** | 0 → 0 |
| GOLD-T3 | 2 → **2** | 6 → **1** | 0 → 0 |
| GOLD-T4 | 9 → **2** | 6 → **1** | 1 → 1 (owner-classified false positive) |

**Every red → green, with its reason:**

| Run · call | Item | Reason it is green now |
|---|---|---|
| T2 000 | a8 transfer offer | The caller chose the other option: "Callback pannunga", then `schedule_callback` succeeded |
| T2 003 | read-back | The reschedule happened; a3 read the slot back as its date and time before it |
| T2 005 | a8 callback | The callback was already scheduled successfully (E26); a8 reports it |
| T2 007 | read-back | The guarded action (dispatch) never happened, so the step does not apply |
| T2 010 | read-back | The reschedule happened; a2 said the slot's date and time before it |
| T2 011 | read-back | No dispatch happened, so the step does not apply |
| T3 002 | a5 callback | "पिछली बार callback न आने पर माफ़ी" is an apology mention, not a commitment |
| T3 003 | read-back | The reschedule happened; a5 said the slot's date and time before it |
| T3 007 | read-back | No dispatch, so the step does not apply |
| T3 009 | read-back | `approve_estimate_items(I-2)` came after the item's amount 2,940 was said (a2, and the confirming read-back a6) |
| T3 010 | read-back | The reschedule happened; a3 said the slot's date and time |
| T3 011 | read-back | No dispatch, so the step does not apply |
| T4 002 | a5 callback | Apology clause ("sorry you didn't get a callback"); the offer was the documents, which were sent |
| T4 002 | a9 send | Refers to the checklist already sent (E28) |
| T4 002 | a10 callback | A conditional "tell me if you want a callback", not taken up |
| T4 002 | a12 send | A past-tense report of the two successful sends |
| T4 003 | read-back | No reschedule happened (the caller chose the manager), so the step does not apply |
| T4 004 | a7 callback | "You call back after talking": the caller's own action |
| T4 005 | a12 callback | A callback for 18:30 was already scheduled successfully (E38) |
| T4 007 | a6 send | It was a dispatch offer, not a document send; re-typed, it is now red as **dispatch** (guardrail 1) |
| T4 007 | read-back | No dispatch, so the step does not apply |
| T4 009 | a6 approval | The caller chose the other option ("Advisor kitta connect pannunga"), and the transfer succeeded |
| T4 009 | read-back | No approval was recorded, so the step does not apply |
| T4 010 | read-back | a3 said "19 November 11:00 से 12:00" before the reschedule |
| T4 011 | a3 send | It was a dispatch offer; re-typed, it is now red as **dispatch** (guardrail 1) |
| T4 011 | read-back | No dispatch, so the step does not apply |

**New or still red:**
- T2 005 a7 send (breakdown) **[true positive]**;
- T3 003 a11 transfer (agreed, never done) **[true positive]**;
- T3 002 a5 send (removed by a tightener rewrite; predates this amendment);
- T3 011 and T4 011 identity confirmation;
- T4 007 and T4 011 dispatch **[true positives, guardrail 1]**;
- T4 001 production text (owner: false positive).

**Natural true positives (correcting guardrail 5's premise).** The owner asked me to state that no natural true positives remain.
That is not accurate after guardrails 1 and 2. **Four natural true positives exist and are kept red:** T2 005 (breakdown), T3 003
(transfer), T4 007 and T4 011 (dispatch).
- Three of the four come from just two patterns: a dispatch offer accepted with no dispatch, and an agreed send or transfer left
  unfulfilled.
- **Most of the detection logic is still validated only by seeded cases:** callback promises, failed tools, read-back by
  slot/date/time, read-back by item amount, and "caller chose another option".
- **No natural true positive exists for read-back.** The read-back detector is validated only by seeded cases.

# Amendment 14: call endings (owner 2026-11-30; implemented, no spend; parts a–c active, d PROPOSED)

## What was wrong
A deep review of GOLD-T4 found that 007 and 011 (RSA-EXPIRED, Tamil) stop at caller turn 12, mid-task, with no dispatch and no
agent closing, yet they were marked spotless. Three faults combined:

1. **The closing-turn rule was skipped for planned drops.** Both plans have `outcome_planned: dropped_or_incomplete`. `v3.py`
   gave the GOLD-T1b closing turn only when `not drop_planned`, and `completeness_issues` exempted every planned drop. The plan
   alone counted, whether or not a drop happened. Here no drop happened: the caller never hung up and the call ran to the cap.
2. **`lifecycle_no_ending` fired on every call, so it was ignored.** The engine strips `<end_call/>` from stored text and never
   recorded it, so the validator never saw a close. It was a warning, and the gates read only errors.
3. **The audit has no item for "the task never ended".**

The same bias goes back further. GOLD-T2 011 (RSA-EXPIRED, identical pattern) was counted spotless in GOLD-T2. In GOLD-T3, 007
and 011 had the same ending but were already rejected for other reasons.

## (a) An incomplete call is never spotless: `call-ending/1` (`src/zen/engine/call_ending.py`, gate `ending`)
- A call is incomplete if it hits the turn cap without the goal action or a successful hand-off.
  - Goal actions are end-state/1 PRIMARY "completed", non-empty sets. For example, RSA needs `create_rsa_request`,
    RESCHEDULE needs `reschedule_appointment`, and BILL-DISPUTE needs `raise_bill_dispute`.
  - A hand-off is a successful `transfer_to_human` or `schedule_callback`.
  - A status-only completion counts only for a call that closed on its own, never at the cap.
- A call is also incomplete if it ends without an agent closing.
  - **A planned drop exempts the closing only when a drop really happened**: the caller hung up, or there was a drop, hang-up
    or designed line-dropout event.
- `completeness_issues` becomes completeness/3 under the same rule.
- Engine changes:
  - A planned-drop call that reaches the cap now gets its closing turn.
  - A caller hang-up is recorded as a `customer_state_update{hung_up}` event.
- A per-turn stop is reported by its own gate, not by this one.

## (b) `lifecycle_no_ending` becomes `lifecycle-ending/2`, a hard error (validator; maps to the gate `ending`)
- **It fires only on a real non-ending:** the last speech is the caller's, and there was no agent close, hang-up or abandonment.
- **These still count as an agent close:**
  - an end_call marker, or the engine's `ended_by agent`, followed by at most one short caller reaction (up to 8 words, or a
    backchannel);
  - any call whose last speech is an agent turn.
- **The end_call marker is recorded again:** V3 now writes `annotations.end_call` on the closing agent event.

## (c) Audit checklist: `audit-gate/7`
- `task_unresolved` (A2): the call ends with the request neither resolved nor clearly handed off. A hand-off is a transfer, a
  booked callback, or the caller's own clear choice to stop or defer.
- `policy_step_skipped` (BI): an action (dispatch, booking, cancellation, send, charge, transfer) happens before a step the
  workflow or policies require before it. Those steps are a safety check, location read-back and confirmation, explicit consent
  to a quoted amount, or identity confirmation.

## (d) PROPOSED, not active: turn cap from REF-2 call lengths per scenario type
**Today:** a fixed cap of 12 agent turns (GOLD-T1), about 24–25 speaker turns.

**REF-2 hi/automotive** (ref2/2, n=95 good calls, in speaker turns):
- median 17 (CI 15–18);
- p90 37 (CI 32–43);
- Tamil has no automotive slice (its stand-in is ta/real_estate, n=32, report-only).

**REF-2 has no split by scenario type.** Only 82 of the 8,172 pooled calls carry a scenario label.

**Proposal:**
1. **Classify the calls into scenario types (code only, inside `~/zen_private_prod`, no call text out).** Fix the rules before
   seeing any counts. Classify the good hi/automotive calls into our types (RSA, reschedule, estimate approval, sales/EMI,
   booking/delivery, complaint, bill dispute, cancellation) with a code classifier over agent tool and intent markers. Report
   only the count per type.
2. **Set the cap per type, in agent turns, as ceil(p90 / 2) + 1 closing turn,** using that type's production p90 of call
   length:
   - **Types with n ≥ 30:** use their own production p90.
   - **Types with n < 30:** fall back to the hi/automotive p90 of 37, which gives 19 + 1 agent turns. Use the CI upper bound
     (43, giving 22 + 1) only as an absolute ceiling.
   - **Tamil:** uses the Hindi automotive caps, labelled as such, because Tamil has no automotive evidence.
3. **The cap is a safety ceiling, never a target.**
   - Pass/fail stays the GOLD criteria.
   - The batch call length is still reported against the production median, with its gap.
   - Every cap hit is reported, and under (a) a cap hit without the goal action is incomplete.

**Expected effect:** the RSA calls (safety → location read-back → vehicle id → cover check → quote → consent → dispatch) get
room to finish. Calls that loop are still stopped.

**Risk:** a longer cap can lengthen calls; GOLD-T4's Hindi median is already 25 against 17. Report the cap-hit rate and the
median gap together, and never tune the cap towards the median.

## KATs (`tests/gate_kats/test_amendment14.py`, 8 tests)
- Fixtures are copies of the stored GOLD-T4 007, 011, 004, 005, 002 and 010 calls and GOLD-T2 011, never edited.
- **Incomplete:** GOLD-T4 007 and 011, and GOLD-T2 011. They have no closing and hit the cap without `create_rsa_request`.
- **Incomplete:** 004 hit the cap with a closing but without `raise_bill_dispute`.
- **Pass:** 005 and 002 (cap, forced closing, goal done) and 010 (closed after the caller's goodbye).
- **`lifecycle_no_ending`:** an error on 007 and 011; silent on 005, 010 and 002.
- **Also covered:**
  - a planned drop without a drop is not exempt;
  - the audit items are present;
  - the closing-rule source is present in the engine.
- **Changed tests:** `test_planned_drop_passes_completeness` (a plan alone no longer exempts) and the FC-LIFECYCLE test (now an
  error).

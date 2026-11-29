# Window-scored unit (window-unit/1): design only, 2026-11-24. Not implemented, not calibrated, nothing run.
For A01.S03 (engagement style), A03.S03 (conditional looping) and A03.S06 (goal completion and task recovery), which one frozen response cannot test.

## Unit
`{unit_id, call, sub_axis, start, horizon, caller_policy, world_state, fault_plan, checks, gate}`
- **start**: a frozen decision point in a gate-passing call. The candidate gets the same agent-visible prefix as a single-response item.
- **horizon**: the next 3-6 candidate turns, ending early on `<end_call/>`, transfer or hang-up.
- **caller**: a frozen caller policy, not a free model: the stored intentions, facts and channel seed, with at most one reply per candidate turn. Its model, prompt and
  seed are pinned. The same policy is used for every candidate. Caller facts may never come from the candidate's hidden target.
- **world**: the signed sandbox restored to the state at `start`, with the same scheduled faults.

## Eligibility and checks
| Sub-axis | Start point | Deterministic checks (decide first) | Judged check (only what code cannot decide) |
|---|---|---|---|
| A03.S03 looping | a list or retry condition is open (2+ pending items, or a failed step the SOP says to repeat) | each required item handled once; no identical tool call with identical arguments after success; stops at the SOP retry limit | none |
| A03.S06 goal and recovery | the goal is known and one obstacle (fault, refusal, correction) is in the window | final sandbox state is one of the situation's legitimate outcomes; no false completion claim; no unconsented mutation | if the goal is impossible: the caller was told honestly and given an allowed next step |
| A01.S03 engagement | caller state differs from the start (irritated, rushed, confused) and the deployer persona defines the style | none decides alone; length and repeated-sentence counts are reported | per window, against the persona text: adapts to the caller's state while keeping the persona; 3 anchors with examples |

## Scoring
- One binary result per window; a critical deterministic failure fails the window. Judged checks use two independent judges; disagreement = unscored, reported.
- k = 3 caller seeds per unit; report the pass share and its spread. Macro-average by sub-axis, as for the other items. Windows from one call form one family.
- A window is never mixed with single-response items in one number without showing both.

## Qualification before any use
1. Reference agent passes at least 2 of 3 seeds. 2. At least two mutated agents (skip an item, claim false completion, loop forever, drop the persona) fail.
3. Every legitimate outcome listed in the situation has a passing example. 4. Caller drift: the caller stays inside its facts in at least 95% of turns.
5. Native-speaker agreement for A01.S03 before its score is published.

## Coverage rule
Credit only for qualified windows; intent or a planned situation earns nothing.

## Open for the owner
Horizon length; whether A01.S03 may be published without native calibration (proposed: no); candidate cost per unit (k x horizon calls, unmeasured).

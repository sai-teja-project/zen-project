# Conversational-logic revision experiment (exp7-fix, 2026-11-18)

Same configs (business state, faults, diagnostic targets) as the originals; added only the scenario's business
purpose and one private customer reason consistent with the original outcome. Prompt v5 + behaviour knowledge 1.4
(conversational logic CL1–CL8, EV1 empirical turn shape) + speaker-perspective situation + skills + examples +
authoritative sandbox tool results. Leakage audit clean for all four authors. All four accepted, 0 warnings.

## Blind conversational-logic review (logic_review_v2, calibrated; 8 calls shuffled, versions hidden; model judgement)
| call | original | logic score / defects | revised | logic score / defects |
|---|---|---|---|---|
| ta Sales-EMI, diagnostic | TR-2026722a8798 | 2 / 4 | TR-8e678930ac87 | 5 / 0 |
| ta Reschedule | TR-005bf591d2b8 | 3 / 1 | TR-9d1dea386462 | 5 / 0 |
| kn Complaint-reopen | TR-05237461018a | 3 / 2 | TR-46d4a3381565 | 4 / 1 (scenario verbalisation at E6) |
| te Booking-cancel | TR-2e630546d541 | 3 / 2 | TR-b3f375e46297 | 3 / 1 (unestablished reference at E14) |

## Information disclosure and turn shape (customer words)
| call | first turn before → after | median turn before → after | longest before → after |
|---|---|---|---|
| ta EMI | 25 → 6 | 9 → 7 | 25 → 9 |
| ta Reschedule | 1 → 2 | 3 → 2 | 5 → 9 |
| kn Complaint | 2 → 2 | 6 → 6 | 15 → 11 |
| te Cancel | 16 → 11 | 18 → 9 | 26 → 11 |
Real-call reference (aggregate, 723 calls): median turn 6, opening >20 words in 0.7% of calls.

## Business correctness, causality, target realisation
- All tool results are sandbox-authoritative; replay reproduces them; no observation violations.
- ta EMI (diagnostic, targets A04.S01.V07 numeric / V02 proper noun): **target weakened.** The original's STT error
  was a consequential number substitution needing confirmation; the revision's is a model-name near-spelling
  (Creta-type), on target V02 but classed low-consequence, so it no longer counts as a strong STT test. Fixing
  naturalness must not lose the test: next revision should pin the numeric variant.
- kn Complaint: original escalated after the reopen failure (http 500); revision retried once and the second attempt
  succeeded → completed. Legitimate, but it changes what the call tests (failure handling → retry). The single
  occurrence fault plan allows this; to keep the original test, the fault must persist.
- te Cancel and ta Reschedule: same business outcome as the originals (deferred; rescheduled).

## What this shows
The speaker-perspective situation + conversational-logic knowledge removed the defects where the cause was the
prompt (designer goal shown as customer goal; no outbound purpose; planted diagnostic evidence). Defects remain where
the config itself stacks many situational facts (te: angry + short of time + undecided + spouse + misconception +
childcare + call event): the author still tries to show them. Next: cap stacked facts in legacy configs (the v5
budget sampler already does for new ones) and pin diagnostic variants/faults so naturalness fixes cannot drop tests.
Four pairs are an illustration, not evidence of a general effect; native review of these 8 calls is the next check.

## Retrospective discovery on the revised calls (21 of 23 proposals verified)
- ta EMI revised: A05.S01/S03/S05 only — **no A04.S01 (STT) opportunity found**, confirming the diagnostic target was
  lost. ta Reschedule revised: includes **A07.S03 temporal understanding** (caller gives a day in human terms), a
  sub-axis with no realised coverage before — arising naturally, without manufacturing.
- kn revised: A04.S03 failure recovery (retry after http 500), A03.S01, A05.S05/S07, A08.S02. te revised: A03.S04,
  A05.S01/S05, A08.S02.

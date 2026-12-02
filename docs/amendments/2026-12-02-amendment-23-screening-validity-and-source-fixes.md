# Amendment 23 (2026-12-02): screening validity and fixes at the source (owner items 1-16 of 2026-12-02)

Owner-approved changes; the screening branch is `screen/stage1`, not merged into `dev/api-engine`. All phase-1 screening results (20 calls, commit
7f5b60a + 19 uncommitted files) are **PROVISIONAL**.

## Validity
1. **Auditor gaps:** confirmed from the stored calls: the generation audit ran on exactly the 7 calls with no earlier gate failure and on none of the
   13 that had one, so it is not a model confound. For screening only, `ZEN_AUDIT_ALL=1` audits every completed call; the result of a gate-failed call
   is stored apart (`side.audit_screening`, `screening_only` in `audit_runs`) and never enters the verdict.
2. **Isolation:** `check_isolation` refuses a run whose non-tested roles (profiles and their stored configs: caller, agent, audit, planner, tightener,
   adjudicator) differ from the baseline's, or whose one-factor setting changes other than one role. A labelled combo is the only exception.
3. **Committed tree:** a real run is refused on a dirty tree; HEAD, branch and dirty files are written to GRID.json and each call's manifest.
4. Phase-1 results are marked PROVISIONAL in the bundle.

## Fixes at the source (each with KATs from the stored calls and before/after on them: scripts/screen_before_after.py)
- **turn-budget/1:** cap = ceil(ref2 p90 / 2) (hi 19, ta 16); beat turns (filler wait, planted silence and its answering turn, barge-in) do not count;
  at the cap a pending goal action gets up to 3 grace turns; the forced closing never tells the caller to call again for what they just asked.
  Stored: 1 of 20 screening calls hit the cap with the goal pending (hi-IN baseline); the new cap would bind on 0 of 20 screening and 0 of 12 GOLD-T5 calls.
- **caller guard:** a hang-up is premature only while a real beat is pending AND the goal is not done (`hangup_is_premature`). Stored: 20 of 20 early-end
  rejections were natural (goal done), 18 of them in caller-sonnet-low. `must_answer_first` (v2) is unchanged: it fired on 2 genuine requests for a booking id.
- **tightener** at LOW thinking (stored, at HIGH: 22,440 reasoning tokens and 28.9 s per request in screening; 16,874 and 40.3 s in GOLD-T5).
- **derived-date/1:** one rule module used by the deterministic gate, the adjudicator prompt (version adjudicate/2) and the audit prompt (audit-gate/8):
  a date derived from the call date plus a returned duration (days, or weeks x 7) is acceptable as an estimate or with a disclaimer, an error if promised as certain, stated flatly or
  with wrong arithmetic. **The adjudicator drift check must be re-run once for adjudicate/2** (the stored pass is for adjudicate/1).
  Stored: 3 flags on "23" before, 0 after.
- **measurement:** planted silences count in the silence rate (stored: 10 planted, 0 counted before, 10 after); the confusion-leak rule skips values on the
  agent's own screen (stored: 1 gate before, 0 after).
- **tool contract:** `send_document` gains `cancellation_confirmation`; the claim matcher maps "cancellation confirmation" to it.
- **opening gate:** every engine pickup line passes its own gate (kept from the void fix).
- **realism-verdict/1:** per-call verdict against pre-registered tolerances (breach = outside the production band widened by one half-width; script failures
  count; REALISTIC 0 breaches, BORDERLINE 1-2, UNREALISTIC 3+ or 2+ core). Tolerances were fixed after the owner's reading of phase 1 (disclosed). Planted
  silence is report-only (a designed plant). Caveat: a single call's p90 word counts are noisy; the rates are the robust part. **A GOLD gate on this verdict is
  PROPOSED, not applied.**
- **auditor attribution:** `attribute()` classifies a finding as agent, caller or call from the item, the named turn's speaker and how the call ended.

## Not changed
The 30% reviewer-rejection and 20% schema-failure alarms; any gate threshold; the combo setting (opt-in, not run, awaiting the owner).

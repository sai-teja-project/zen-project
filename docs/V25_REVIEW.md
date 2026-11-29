# v2.5 Phase B review fixes (owner, 2026-11-28) — $0 except the audit comparison ($0.206)

Re-score: `~/zen_experiments/v25-phase-b/RESCORE_REVIEW.json` (`scripts/v25_phaseb_rescore.py`, ZEN_NO_SPEND).
Tests: `tests/unit/test_v25_review.py` (built from the 15 stored Phase B calls, `tests/fixtures/v25b`).

## Result
**1 of 15 Phase B calls is accepted, audited and defect-free: P1401-011.** (Before the review: 9.) Realised mix 9 diagnostic,
6 naturalistic (plans had 10 / 5; one diagnostic call lost all its plants and now counts as naturalistic). Gate counts (calls):
tool_schema 12, claimed_success 11, arg_agreement 5, audit_missing 3, language 2, audit 2, validator 1, authority 1, leaks 1.
Items: 10 in the accepted call (7 validated-tier). Item-validity dropped 40 items over all calls (28 A04.S03 not from a planted
fault, 12 on an invalid reference call). G1 in the Phase B stop-rule table: **uninformative (n=1)**.

## Root causes (code) and fixes
| # | Finding | Root cause | Fix |
|---|---|---|---|
| 1a | tools called with `{}` / missing required args | turn-skeleton/1 told the author to write tool turns by name only; code bound only record ids | author writes every argument; draft schema check (repairable); hard gate `tool_schema` |
| 1b | wrong values (003 slot, 014 date, 007 service type, 004/012 line) | code filled the missing args with world defaults (first slot, tomorrow, first enum, first line) | turn-skeleton/2 fills only missing record IDs, never overwrites; enum chosen from the situation; caller-request beats |
| 1c | args disagree with dialogue | (as 1b) | hard gate `arg_agreement` (dates, slot hours, enums, bill lines; free text to the audit) |
| 2 | success claimed after a failed tool | no rule | hard gate `claimed_success`; audit item `claimed_success_after_failure` |
| 3 | items on invalid calls / unplanted A04.S03 | no check | item-validity/1 |
| 4 | "nahi nahi" in 9 calls (2 Tamil), "boo-" in 2 | literal examples in storyline step texts | no literal examples; one self-correction per call, kind drawn per call, the call language's own words |
| 5 | Nexon at a Hyundai dealer; shared bill figures; name change in 002 | car pool ignored the dealer brand; only 5 amount factors; a relative-caller situation classified as otp | brand-matched cars; 13 factors + batch figure/situation dedupe; situation-kind/2 (15 third-party situations now excluded); account-holder gate; bill-above-quote check |
| 6 | 007 "child"; 012 vs 013 judged differently | single author saw the customer's private situation; the audit did not see the agent's screen | private-detail gate (G3) + audit item; audit receives the agent's on-screen IDs and tool outcomes |
| 7 | 010 opening rejection | the pickup "halo?" was not in the pickup list (not the ending) | romanised pickup forms accepted |
| 8 | recognised script per turn written by the author | prompt rule | romanise/1: the channel sets the script; one "said" convention line |
| 9 | counting | plant-drop kept the planned mode | all plants dropped -> naturalistic; audit-gate/4: no accepted call without a stored audit |

## Audit model comparison (15 calls; truth = the code gates above; 14 defective, 1 clean)
| Reviewer | Defective caught | False flags (clean) | Claimed-success caught |
|---|---|---|---|
| Hydrogen LOW | 12/14 (0.857) | 0/1 | 11/11 |
| Hydrogen MEDIUM | 11/14 (0.786) | 0/1 | 11/11 |
| Neon LOW | 12/14 (0.857) | 0/1 | 11/11 |
Spend $0.206 (Vertex price ASSUMED). One clean call cannot measure false flags. Recommendation: Hydrogen LOW stays the audit.

## Neon's reasons where group1-b2 won (6 stable pairs; paraphrased)
Formulaic structure 2 (000: every tool fails, repeated disclaimers; 002: feels like a forced security test). Short callers 0.
Unnatural turns 2 (009: parroted stutter, confused fields; 014: date arithmetic, forced disfluencies, 24-hour time).
Other / world errors 3 (002: account-holder name changes; 008: customer reacts to prices never said; 012: brand mismatch, bill
below quote). Each maps to fixes 1, 4 or 5.

## Not done / open
- Hindi/Tamil homographs (சாரி, கால்) still fail L2 by design; a context rule is proposed, not built.
- Prompt caching: static head 1.6–2.0k tokens per language (cacheable); real cached reads measurable only in a paid run.
- No new generation until the owner approves a budget.

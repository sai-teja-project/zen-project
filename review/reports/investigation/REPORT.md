# C+ investigation, 2026-11-24 (baseline tag baseline/cplus-2026-11-24 = 5319ffc; change 29862c2)
No conversation text. Scripts beside this file: funnel, sites, customer, loop, regex, requalify, compare.

## 1. Root causes (code + stored artifacts)
1. Caller rewritten by style checks. customer_single.check() forces retries for length bucket, keyword "asked slot" and disclosure budget.
   37/115 turns rewritten (batch2); 22 lost a disclosed slot, 19 lost >=2 digits, 19 changed act. RSA Sonnet call: 16/26 turns; 13 rejected as
   "neither asked nor motivated", and in 11 the agent's last line mentioned number/plate/digits (keyword judgement by script, not human).
   All 22 rejections in the batch: the SLOTS keyword list did not match the agent's phrasing (0/22 matched after Unicode normalisation,
   so it is the wording list, not encoding).
2. Hold = timeout. engine: chosen_act hold immediately injected 6 s no_input (3 of the RSA call's 4 no_input events; the 4th is line_dropout).
3. Silent-after-tool (fixed 5319ffc) hit the same call at T12 and T17.
4. Redundant lookup: self-check detected it and it survived the single retry (recorded, not blocked). The caller drafts just before it
   contained registration digits that the style check removed.
5. Prompt conflicts: deployer prompt "write numbers ... in digits" vs tts-profile/1 rejecting digits; act menu offers affirm/deny that the caller
   schema lacks; offered acts taken 0/42.
6. Reviewer sees the reference reply (discovery prompt shows the whole call). Booking T6 was rejected with a reason that cites the reply.
7. Reference success required at 4 places: run_discovery.reference_passes, mutation.qualifies, harden reference_disputed, runner.kept_opportunities.
   Also compute_triggers/requires_reference_speech read the reference continuation, and gates reject whole calls on agent defects (NOT changed).
8. Tool capabilities bound to the event right after the result: at the booking call's later decision A05.S04 was not even a candidate; nor was
   A07.S03 at the callback tool call.

## 2. The 339 "unqualified checkpoints" were mostly never reviewed
They are placements by qa.axes keyword witnesses plus the site builder (mine), not qualifier rejections.
| Status | n |
|---|---|
| never reviewed: same sub-axis reviewed elsewhere in the call (per-call caps) | 137 |
| never reviewed: sub-axis not shortlisted in the call (87 of 122 are formatting) | 122 |
| call stopped at gate | 23 |
| reviewed: not applicable | 19 |
| no scorer (unsupported at single response) | 17 |
| verification 6, ok but not written 6, evaluator error 4, reference disputed 2, mutation 2, no answer 1 | 21 |
Real funnel (9 calls): 504 pairs assessed, 80 applicable, 61 proposed, 50 verified, 35 qualified.
Formatting: 93 placements duplicate an every-turn check; should be removed from checkpoints.

## 3. Brief vs evidence
- "Rakesh Verma" is in the agent's on-screen records: not a leak, but unverified.
- Date and timezone ARE in the agent prompt. waiting_weeks has no definition in the scenario: ambiguity confirmed.
- T3 fault: blinded reviewer also says not applicable. T17 long-term memory: also not applicable. Both rejections stand.
- T6: blinded reviewer says Tool Response Construction and Grounding apply (holding line = allowed alternative). T8: grounding applies. T19: both apply.

## 4. Changes (flags; defaults unchanged)
ZEN_CUSTOMER_GUARD=integrity; ZEN_SILENCE_MODE=typed; ZEN_QUALIFY_REF=independent (positive control: a passing valid alternative; own scoring
version); scripts/blind_qualify.py (proposals only). 6 new tests; suite 485 passed, 6 skipped (network blocked).

## 5. Experiments
a) Requalify stored evidence, no calls: 3 items move to qualified (2 reference_disputed, 1 rejected solely on the reference). 0 of 35 lost.
   The 2 verification-stage reference rejections need a paid rerun to settle.
b) Blinded review, booking call, 13 boundaries, 169 pairs: 41 applicable+sufficient vs 5 in the baseline. NOT a precision gain:
   A03.S01 at 10 of 13 boundaries says it over-accepts. No human labels, so no precision/recall.
c) RSA situation regenerated, n=1 per caller, both changes on:
| | Flash base | Flash new | Sonnet base | Sonnet new |
|---|---|---|---|---|
| status | complete | complete | complete | STOPPED at caller turn 23 by the budget cap |
| caller turns rewritten | 5/12 | 0/16 | 16/26 | 4/23 |
| turns | 22 | 31 | 49 | not comparable |
| no_input | 0 | 1 (line dropout) | 4 | 1 |
| coverage lookups / errors | 3 / 3 | 1 / 0 | 3 / 3 | 1 / - |
| outcome | human transfer | charges quoted, agent ended | human transfer | unfinished |
| caller median words | 10 | 9 | 8 | - |
| agent median words | 27 | 26 | 21 | - |
   Confounded: recognition draws depend on the words, so the plate was recognised this time. Shows rewrites and false timeouts stop;
   does NOT show greater realism. New call is longer (Flash) and Sonnet still used 3 holds. Agent length unchanged.
Spend: $0.16 blind, $0.65 generation, total today $6.61 (governor cap 6.8; stop line $7).

## 6. Deliverable status
Done: 1 (partly, below), 3, 5, 6, 9 (confirmed fixes). Partial: 4, 7 (conflicts, not full composed text; contains private exemplars), 8, 10, 14.
Not done: 2 in full, 11 (rubrics), 12 (full before/after pair with text: kept in run folders), 13 independent/human assessment, 15 beyond below.
1 in brief: situation -> caller (1 request/turn) -> deterministic recognition -> agent (+tools in sandbox) -> validators -> gate -> discovery (whole call)
-> verification -> mutation + judge -> export.
2 in brief: W (single author) had shorter agent turns (18) and fewer questions, with 3/8 eligible before validator fixes; its caller median was 13 against 7. C has real information
boundaries but the caller constraints above. No new architecture is indicated.
15: ICC and prevalence cannot be estimated from 5 situations; need >= 30 independent situations first.

## 7. Limits
n=1 comparisons; no human labels; no held-out production comparison; blinded reviewer is same family as judge; qualification of calls where the agent
is defective is still blocked at the call gate; silence duration is not modelled (requested waits have no length).

## 8. Operational recommendation: NOT ready to scale; not ready for more generation until section 9 of the reply is decided.

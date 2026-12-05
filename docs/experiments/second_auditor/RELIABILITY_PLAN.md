# Second auditor: how to make it reliable (proposal, no spend; owner 2026-12-05)

Status: proposal. Nothing here has run. The second-auditor comparison (DeepSeek V4.1 vs GLM 5.2, ~$3.5) is on hold.

## Why this is needed (screen, 30 calls, counts only)
Shadow (DeepSeek) vs GLM, "call is wrong" yes/no: both fine 15, GLM-only 6, DeepSeek-only 7, both wrong 2.
Raw agreement 17/30 = 57%; Cohen kappa about -0.07, i.e. no better than chance. Both-wrong agreement is 2 of 15 wrong verdicts. Neither judge can be trusted as a veto as it stands.
FILTER-1 had the same shape (J1/J2 kappa 0.43 on 53 calls, better but with Opus as one side).

## Root causes we can see
1. Free-form verdicts: a judge can say "wrong" with a vague reason; nothing forces a checkable claim.
2. Rubric categories are broad ("other"), so judges disagree on whether style counts.
3. One sample at temperature 0 per judge; reasoning models flip on borderline cases.
4. The judges differ in recall by error type (DeepSeek strong on repeats; GLM on grounding) and neither is validated per type.

## Proposed changes (in order; all testable offline)
A. **Specific-claim format** (rubric v2): every defect must carry (i) turn id(s) that exist in the call, (ii) a verbatim quote of at most 12 words from that turn, (iii) the rule broken from a closed list that mirrors our gates (unanswered_request, repeated_line, unreturned_outcome, ungrounded_value, tool_arg_mismatch, early_close, caller_unnatural, language_script, world_inconsistency), (iv) for grounding claims the evidence id (tool result or customer turn) that is missing or contradicts. "other" is removed; style opinions are not defects.
B. **Mechanical claim validator** (deterministic, free): a claim is dropped unless the turn ids exist, the quote occurs in the cited turn, and the type is on the list. A judge's veto exists only if at least one validated claim survives. This kills vague and invented claims before any human or Opus reads them.
C. **Self-consistency**: 3 samples per call at temperature above 0; a veto needs the same validated claim (same turn, same type) in 2 of 3. Raises precision, costs 3x the judge tokens (still cents per call on Vertex MaaS).
D. **Stronger independent model**: pick the second-auditor slot on recall first, false fails second (owner rule), from non-Gemini, non-Anthropic families. Candidates to confirm from the Vertex model catalogue (free list call, no inference): a non-"flash" DeepSeek tier if one is served, GLM 5.x with higher reasoning budget, the largest Qwen, Kimi, gpt-oss-120b, Llama. Availability is not assumed.
E. **Veto-only semantics stay**: the second auditor can reject, never approve; Opus runs on every call.

## Offline test plan (no new paid generation)
1. Labelled set from what we already own: the 53 FILTER-1 calls plus the 30 screen calls (83 calls). Labels: calls where Opus audit, gates and both judges agree keep that label; every other claimed error gets the existing Opus 3-vote fact-check (already paid for 53 + screen), blind to claim source. Neither candidate grades itself.
2. Step 0, free: re-parse the stored DeepSeek and GLM verdicts and measure how many claims would survive validator B (turn id exists; reason names a type). Then compute precision of surviving vs dropped claims against the existing fact-check verdicts. This tells us whether format discipline alone separates real from invented claims before any rerun.
3. If step 2 is promising, one paid rerun of the candidates on the 83 calls with rubric v2 and 3 samples: estimate to be produced before any run (expected under $2 for two cheap candidates; stop for approval if over).
4. Report per candidate: recall of real errors (overall and per type), false-fail rate on calls the labels say are clean, agreement matrix, and kappa against the label set. Wide intervals: about 25 positive labels means roughly +/-15 points on recall; no claim stronger than that.
5. Adoption gate (to be pre-registered before the rerun): recall at least equal to the best candidate in the first comparison and false-fail rate no higher than the Opus auditor's measured false-fail rate, plus kappa to the labels at least 0.4.

## Interaction with the privacy guard (incident 4)
Judge routes now refuse any payload carrying a production-derived string. In the screen 4 of 30 calls (13%) would be unjudgeable by an external model. Options for the owner: accept those as "unjudged" (counted, not silently dropped), or regenerate the flagged turn. Without this decision the second auditor sees a biased 87% of calls.

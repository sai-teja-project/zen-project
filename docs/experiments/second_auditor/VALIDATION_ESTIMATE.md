# Second-auditor paid validation: ESTIMATE ONLY (owner 2026-12-05). Nothing has run; no spend until approved.

## Design requested
- GLM 5.2 as the veto-only second auditor, with the claim format: turn id(s) + verbatim quote (12 words max) + closed defect list (no "other"), a deterministic validator that drops claims whose ids or quote do not check out, and a veto only when the same validated claim (same turn, same type) appears in 2 of 3 samples.
- DeepSeek V4.1 gets the same format as the comparison arm.
- Calls: the 53 FILTER-1 calls and the 30 screen calls, scored against the fact-checked labels. Opus stays the primary auditor on every call and is not part of this test.

## Calls that can be judged
79 of 83. The 4 screen calls flagged by the privacy guard cannot go to an external model (a refusal is never routed around), so they are reported as unjudged, not dropped silently. This leaves the screen portion at 26 calls.

## Cost (assumed Vertex MaaS prices: GLM $1.5/$6.0 per M tokens in/out, DeepSeek $1.0/$4.0; Vertex returns no cost)
Measured per-call tokens from stored runs; the new format adds about 700 input tokens (rubric) and, for GLM, about 25% more output (quotes, closed-list types).

| Arm | Calls x samples | Input tokens | Output tokens | Cost |
|---|---|---|---|---|
| GLM 5.2 | 79 x 3 = 237 | about 9,500 per call = 2.25M | about 5,500 per call = 1.30M (stored mean 4,362, max 9,295; cap 12,000) | about $11.2 (worst case, every call at the 12,000 cap: about $20.8) |
| DeepSeek V4.1 | 79 x 3 = 237 | about 7,000 per call = 1.66M | about 500 per call = 0.12M (stored mean about 30; format adds claims) | about $2.1 |
| New Opus fact-checks for claims the stored labels do not cover (3 cached votes each, stored mean $0.023 to $0.044 per vote) | up to 30 claim-calls x 3 | n/a | n/a | about $2 to $4 |
| **Total** | | | | **about $15.5 expected, about $27 worst case** |

Proposed cap: $20 for the run, hard stop at the cap, with a per-arm progress report.

## Decision rule (pre-registered before the run, from the reliability plan)
Adopt GLM as the veto-only slot only if recall of real errors is at least DeepSeek's, its false-fail rate on calls the labels call clean is no higher than the Opus auditor's measured rate, and kappa to the labels is at least 0.4. About 25 positive labels means roughly +/-15 points on recall; no stronger claim will be made.

## Caveats
- Labels come from Opus fact-checks, so the test measures agreement with Opus. A real error that Opus also missed is invisible.
- Ground truth for recall exists only where a claim was raised and fact-checked. The new fact-checks cover new claims, not silent misses on calls where nobody raised an error; false negatives on those are not measurable.
- Prices are assumed, not billed. The billing console check is still open.
- Step 0 on stored claims (RESCORE_STEP0.md) found the id and lexical checks do not separate real from invented claims. The quote check is untested and is what this run would test.

Needs: approval of a budget (proposed cap $20).

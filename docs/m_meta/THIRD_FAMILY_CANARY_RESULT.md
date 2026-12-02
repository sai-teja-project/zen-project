# Third-family canary result: gpt-oss-120b on Vertex (2026-12-01): NOT PASSED; not used

Pre-registration: `docs/amendments/2026-12-01-m-meta-A7-third-family-canary-preregistration.md` (sha256 5ccde1702a66f20c).
Evidence: `~/zen_experiments/third-family-canary/` (full responses + ledger). Spent $0.00024 (assumed price) plus availability probes.

| Check | Result | Verdict |
|---|---|---|
| (a) routing | response model `openai/gpt-oss-120b-maas` | pass |
| (b) tokenizer deltas | Hindi 117 (predicted 121), Tamil 105 (109), digits 97 (101): each exactly -4 | **fail** (tolerance +/-3) |
| (c) completion overhead | 10, 10, 10 tokens; reasoning text present; echoes exact | pass |

**Likely cause of (b) (not tested):** the availability probes showed the same 1-word prompt billed 72 tokens in `global` and 68 in
`us-central1`, a 4-token template difference between serving backends. If the base-string call and the other calls were served by
different backends, every delta shifts by 4.

**Decision per the rule:** the tolerance is not changed after the result. The route is not added to any profile and is not used.

**Proposed re-run (owner approval):** pre-register (b) on pairwise differences between the three strings (cancels any fixed overhead):
Hindi - Tamil = 12, Hindi - digits = 20, each within +/-3, in a single region (`us-central1`). Cost < $0.001.

**Availability:** no OpenAI or Qwen route on the LiteLLM proxy; Qwen3 MaaS returned 404 for this project. Price is assumed
($0.15 / $0.60 per 1M); confirm against Google's price page. The Vertex service account key is still unrotated.

## Re-run (amendment A8, pre-registration sha256 ca166cea068ccf7a): PASSED
Owner approval: "gpt-oss only if its canary passes; canary approved". Spent $0.00025 (assumed price); evidence in
`~/zen_experiments/screen-s1/gptoss-canary/`. (a) routing pass; (b) Hindi - Tamil observed 12 (predicted 12), Hindi - digits observed
20 (predicted 20); (c) overhead 10, 10, 10 tokens, echoes exact. (b) was designed after the first failure (disclosed in A8).
Use: SCREENING caller only (`screen-gptoss-low`, us-central1). Not a reviewer or judge; nothing adopted. Key still unrotated.

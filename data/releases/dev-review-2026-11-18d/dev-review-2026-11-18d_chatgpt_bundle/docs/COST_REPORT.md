# Cost and token consumption (Claude Sonnet subagents; measured from task usage, 2026-11-17/18)

| activity | calls/items | tokens (measured) | per unit |
|---|---|---|---|
| smoke authoring (authoritative sandbox) | 2 calls | 102k | 51k/call |
| Tamil 2×2 authoring | 4 calls | 186k | 44–49k/call (skills add ~4k) |
| logic-revision authoring | 4 calls | 222k | 53–57k/call (longer prompt, 1.5 knowledge) |
| retrospective discovery | 44 + 6 + 4 calls | 548k + 68k + 66k | ~12–17k/call |
| independent discovery verification | 40 opportunities | 136k | 3.4k/opportunity |
| wording audit | 32 calls | 148k | 4.6k/call |
| conversational-logic audit | 38 calls | 271k | 7.1k/call |
| blind before/after logic review | 8 calls | 61k | 7.7k/call |
| held-out reviewer calibration | 15 items | 81k | 5.4k/item |
Deterministic validation, replay, target checks, coverage, diversity, planning: no model tokens.

## Estimate: bounded readiness pilot (exp8-pilot, 24 configs planned, prompts rendered, NOT generated)
| item | basis | tokens |
|---|---|---|
| authoring | 24 × ~55k | 1.32M |
| re-authoring (~25% rejection observed) | 6 × 55k | 0.33M |
| discovery | 24 × 14k | 0.34M |
| conversational-logic review | 24 × 7.5k | 0.18M |
| independent opportunity verification (sample of 40) | | 0.14M |
| **total** | | **≈2.3M (range 1.9–2.9M)** |
Native review: 24 calls × 2 reviewers × ~15 min ≈ 12 person-hours (+ adjudication). Four-arm experiment for the five
remaining languages: ≈1.8M tokens + ≈10 person-hours (EXP6_PROTOCOL.md). Neither is started; both need approval.

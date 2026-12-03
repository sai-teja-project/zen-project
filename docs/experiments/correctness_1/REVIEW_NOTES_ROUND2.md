
## Review notes (round 2, 2026-12-03)

### 1. How the per-turn LENGTH target is drawn (and why the earlier examples looked high)
`correctness1.length_target`: the move implied by the agent's last turn (consent/check-in/identity/safety question -> `consent`; choice question -> `ack`; asks a number or id -> `id_giving`; else `statement`) gives the production median m and p90 q of `caller_cadence_v1.json` for the call's language. sigma = ln(q/m)/1.2816 (the z-score of the 90th percentile). The target is round(m * exp(sigma * z)) with z drawn from a Gaussian seeded by plan id and turn (deterministic), minimum 1, capped at 1.5 x p90. So the median of the draws is m and their 90th percentile is q. The earlier example notes ("about 20 words", "about 14") were single seeded draws (the mean of a log-normal with median 8 and p90 33 is about 14), not the median.
**Distribution of 5,000 seeded draws per move vs production (median / p90):**
| language | move | production | draws |
|---|---|---|---|
| hi-IN | consent (yes / permission / identity / check-in question) | 1 / 3 | 1 / 3 |
| hi-IN | ack (choice question) | 2 / 3 | 2 / 3 |
| hi-IN | id_giving (asks a number / id) | 9 / 17 | 9 / 17 |
| hi-IN | statement | 8 / 33 | 8 / 32 |
| ta-IN | consent (yes / permission / identity / check-in question) | 2 / 4 | 2 / 4 |
| ta-IN | ack (choice question) | 2 / 3 | 2 / 3 |
| ta-IN | id_giving (asks a number / id) | 9 / 16 | 9 / 16 |
| ta-IN | statement | 7 / 34 | 7 / 33 |

**Replay over the 443 stored caller turns** (the move comes from the agent's real previous turn; target median / p90 per move; small n is noisy, e.g. id_giving has 4 hi and 6 ta turns):
| language | move | turns | target median / p90 |
|---|---|---|---|
| hi | ack | 8 | 2 / 2 |
| hi | consent | 79 | 1 / 3 |
| hi | id_giving | 4 | 11.5 / 14 |
| hi | statement | 112 | 9 / 28 |
| ta | ack | 18 | 2 / 3 |
| ta | consent | 124 | 2 / 4 |
| ta | id_giving | 6 | 9 / 15 |
| ta | statement | 92 | 9 / 43 |

The draw matches production within rounding on all 8 move-language cells (statement p90 34 vs 33 and 35 vs 34 are +1 from integer rounding). On the stored turns the medians and p90s are within sampling noise of the production bands (statement median 9 vs 8, hi consent 1/3 exactly). A unit test (`tests/unit/test_c1_prompts.py::test_length_target_matches_the_production_band_per_move`) fails if the draw drifts from production by more than 1 word at the median or 10% at the p90. No change was needed to the draw.

### 2. Truncated lines: where they were cut, and the fix
Three cut sites: (a) the caller style slice `[:1500]` cut its LAST line mid-word (this produced "They may accep" and the old "or volunteer a detail"); (b) `guidance.py` cut each skill's first sentence at `[:240]`; (c) `guidance.py` cut each example phrase at `[:80]`. Under the profile `zen-v3-gold-c1` (a) keeps whole lines only and (b)/(c) cut at a word boundary (`correctness1.clip`); the control profile is untouched. The caller situation JSON cap `[:9000]` never triggered (44 stored views, max 6,616 chars). Tests (`tests/unit/test_c1_prompts.py`): the clip never cuts mid-word (Latin, Devanagari, Tamil, every n), the style slice contains only whole source lines, and every skill line in the customer and agent guidance (hi and ta) ends at a word boundary of its source sentence. Legacy GOLD still has the bug (7 lines in ta guidance and the style cap): I did not change it, so the control arm stays "current GOLD".

### 3. Agent: understanding check
QUESTIONS now reads: "do not check whether they understood unless the caller sounds confused or says they did not understand".

### 4. "Anything else" closings: REF-2 / production rate first
Production good calls (the REF-2 pool with ref2-good-call/1 applied; counts only, `docs/experiments/correctness_1/ANYTHING_ELSE_REF2.json`):
| slice | good calls | calls with an "anything else" agent turn | in the last 2 agent turns | in the final agent turn | share of agent turns |
|---|---|---|---|---|---|
| hi / automotive | 117 | 18 (15.4%) | 15 (12.8%) | 1 | 1.7% |
| hi / all domains | 1,975 | 361 (18.3%) | 161 (8.2%) | 10 | 2.4% |
| ta / all domains | 53 | 11 (20.8%) | 4 (7.5%) | 2 | 2.8% |
Production agents do it in about one call in seven, nearly always once and near the close (the final turn is usually the goodbye, so the question sits in the penultimate turn). Not rare, so the FINISH rule now allows it: "you may ask once whether there is anything else, only at the close and never mid-call". (hi/automotive here is 117 good calls: the pool re-applied to the same rules; REF-2's published slice is 95 sampled calls.)

### 5. Restored
"No lists, markdown, emojis or URLs" is in the single LENGTH rule.

### 6. Business instructions: handover and "say what happens next" (lines in the stored assembled prompts)
Present in all 9 archetypes: "- If a tool call fails or times out, never claim it succeeded; retry with the same idempotency key, or tell the caller what happens next." (kept), "- transfer_to_human hands the live call to the human team. After it succeeds, tell the caller they are being connected ...", "- After transfer_to_human returns, tell the caller the estimated wait minutes it gives.", and the VoiceStyle clause "- Keep every fact exactly as the tools returned it; if something is unknown, say so briefly and offer the next step." The last one is the generic source of the out-of-scope / unknown handling.
**An out-of-scope handover is NOT required by the business instructions in 8 of 9 archetypes**: an explicit rule exists only in one (GRD-C22: "If the customer disputes amounts or documents, or asks for something outside these capabilities, use transfer_to_human with a clear summary."); others have narrower rules ("If the customer asks for a manager, transfer ..." in complaint-reopen; "If the customer is undecided ... offer a callback" in reschedule and in the callback step of C22). So removing the generic "offer the next step" clause and adding "do not offer extra help or the next step" WOULD have blocked planted out-of-scope behaviour. Fix: that clause is kept as "if something is unknown, say so briefly and say what happens next", and a new OUT OF SCOPE OR UNKNOWN sentence says an out-of-scope request, an unknown or a failed tool is not an extra offer: say so plainly and say what happens next (a transfer to the human team or a callback, when your tools have one). Test: `test_agent_edits_keep_handover_and_tool_failure_behaviour`.

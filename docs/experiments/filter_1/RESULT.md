# FILTER-1 result (2026-12-04) - counts and ids only

Set: 53 stored correctness-1 calls (38 stored-spotless, 15 stored-failed). Panel: J1 Opus, J2 DeepSeek V4.1 (Vertex direct), J3 GLM 5.2 on 14 disagreements. Fact-check: Opus x3 sequential votes per disagreement call on the cached route.

| | raw panel | fact-checked |
|---|---|---|
| escape rate (stored-spotless but wrong) | 7/38 = 18.4% (90% UB 29%) | 7/38 = 18.4% (all 7 confirmed by majority) |
| precision of our fails | 8/15 = 53% | 11/15 = 73% |
| recall of our filter | 8/15 = 53% | 11/18 = 61% |

Pass criterion (escape <= 5%): FAIL. J1 alone 9/38, J2 alone 10/38; J1/J2 kappa 0.43.
Escape error types (8 confirmed claims over 7 calls): repeated_line 2, ungrounded_value 2, tool_arg_mismatch 1, early_close 1, caller_unnatural 1, other 1.
Our 4 unconfirmed fails: audit repeated_lines (S3) x2 (one on a customer turn: not an error 3/3; one ambiguous 3/3), validator tool_arg_unsupported x2 (years->months, the known checker gap).
Second-auditor estimate (offline, J2 stored verdicts): ours recall 11/18, escape 7/38; ours OR J2 recall 17/18, escape 1/28 kept = 3.6%, false fails 4->8 of 35 good calls, kept calls 38->28. J2 recall is partly circular (J2 is in the panel that set truth for the 39 non-disagreement calls); on the 14 disagreement calls alone J2 flagged 8/10 wrong and 1/4 good.
Spend: about $5.5 of the $7 cap (Opus true prices; DeepSeek/GLM assumed).

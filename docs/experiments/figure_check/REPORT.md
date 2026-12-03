# Item 2: caller figures vs sandbox (figure-check/1), derived figures included (offline, ₹0)

Code: `src/zen/engine/figure_check.py` (check), `scripts/figure_audit.py` (audit), `caller_sync.derived_map` (fix). Counts and patterns only.

**Check.** Every figure in the caller's beliefs (not tagged `true_in_world: false`), decision_rules, knows, history and objectives must be (a) a number stored in the sandbox, (b) derived from numbers of the same record (a−b, a+b, a×pct: refund = paid − deduction, balance = price − paid), (c) a date within 120 days of the call date, (d) in a belief tagged as a planted misconception, or (e) a designed grounding exception. A figure in a state with no money record (sales: a quotation, an exchange value, a down payment) is caller-owned or tool-computed and is counted separately as "unverifiable", never as a violation.

**Counts before the fix** (stored views 78 distinct; planned situations 65 plans over equiv-b2, GOLD-T3/T4/T5 plan sets):
| | stored views | planned situations |
|---|---|---|
| views with a record-figure violation | 10 | 10 |
| violations | 10 (decision_rules 6, objectives 3, beliefs 1) | 10 (same split) |
| top figure | **22,500 (5 views: the refund in the cancellation situations)**, then 2,00,000 ×2, 26,000, 4,000, 5,000 | same |

**Root cause (systematic).** Situation texts state derived figures computed from the ORIGINAL records (refund Rs 22,500 = paid 25,000 − deduction 2,500). Record variation changes the base amounts and the value map rewrites those, but not the derived ones: in P2701-001 the sandbox has paid 33,750 and deduction 3,375 (refund 30,375) while the caller's rule still said 22,500. Five distinct cancellation views (P2701-001, -017, -018, -019 and the GOLD-T? situation SYN-4F67BE0D) had the identical defect. Effect on the call: the caller accepts only a refund the agent can never state.

**Fix** (`caller_sync.derived_map`, applied in `synced_view`): each derived value of the original record pair that is not itself a stored number is mapped to the same derivation on the new record (a derived value claimed by two different new values is dropped). Tests: `tests/unit/test_figure_check.py`.

**Counts after the fix** (`AUDIT.json`):
| | stored views (historical calls; unchanged) | planned situations (rebuilt with the fix) |
|---|---|---|
| views with a record-figure violation | 6 (the 5 stale 22,500 calls already run: P2001-001, P2701-001, -017, -018, -019; plus P2601-009) | **1 (P2601-009)**, down from 10 |
| unverifiable figures (sales: exchange values, quotations, down payments) | 17 in 7 views | 13 in 5 views |
Remaining: P2601-009 holds a 5,000 figure in a belief that is neither stored nor derived (not fixed: it needs a look at that situation text, which I have not read or edited); the 2,00,000 / 26,000 / 4,000 figures were reclassified as unverifiable (sales states hold no money record). **The 5 historical calls with the stale refund (the equiv-b2 pair includes P2701-001 and the -017/-018/-019 plans) had a caller whose acceptance rule could never be met**, so they understate caller acceptance of the refund path; stage-1 equiv-b2 results contain P2701-001 only (both arms equally).

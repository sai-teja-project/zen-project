# C+ Phase 0 progress (zero API calls)
Full suite = all tests, every socket blocked by tests/conftest.py. Savings are estimates until a paid run.

| WP | Change | Tests | Expected saving |
|---|---|---|---|
| guard | Network block in tests/conftest.py | 392 passed, 6 skipped | – |
| WP1 | Ledger/2 + cost_report.py (old script kept as cost_breakdown_legacy.py) | 399 passed, 6 skipped (one run covering WP1+WP2) | none; snapshot hi10 and mc10 tables reproduced exactly |
| WP2 | Two system blocks, breakpoint after the stable prefix; text identical | same run | 3 hi10 calls: cached-read share customer 0→66%, agent 27→62%; input cost $0.810→$0.378 for those 3 calls |
| WP3 | customer-single/1 and channel-det/1, flag ZEN_CUSTOMER_MODE=single (default multi) | 407 passed, 6 skipped | Not priced yet (WP10). hi10 made 4 customer/recognition requests per turn; now 1 plus retries |
| WP4 | agent-view reuse by hash; gate order; per_trace mode flagged | 413 passed, 6 skipped | 101 of 119 hi10 gate steps (85%) had identical generation-time input: about ₹3.5 per C call |

## Pause after WP4 (lifted: owner clarified Opus is fine for the coding session, never for data generation)
Not started: WP5, WP6, WP7, WP8, WP9, WP10, WP11, ZEN_PROJECT_STATE.md update, REPRICING.md, OWNER_APPROVALS.md.

Design notes for whoever resumes:
- WP5: Sonnet 5 and 5.5 turn thinking off differently (5.5: thinking type "between_tools"; "disabled" returns 400). The served version is unverified, so "off" on Sonnet needs an explicit profile setting. Sonnet "low" = output_config.effort. Gemini goes through the OpenAI-compatible route (reasoning_effort).
- WP6: judge requests are built in evaluator.evaluate per candidate; mutation.test_checkpoint loops over candidates. Stored rows and candidates in downstream mutation_log history are enough for the offline agreement set.
- WP7: Gemini here is served through LiteLLM's OpenAI-compatible route, so native Gemini batch is not reachable without a direct key. Proxy batch support is unknown.
- WP8: call sites are scripts/final_batch.py (n=2) and simulation/synthesis.py. Reused situations are dependent items; keep one family per situation.
- WP9: enforce in providers/base.make_provider. The Gemma profile exists only on wip/gemma-trial.
- Open owner questions from WP3: barge-in and backchannels never happen in single mode until a rate is chosen; the cohort tail above 7 words is approximate (the exact 228-call selection was not reproducible); channel-det error shapes are hand-made.
| WP5 | reasoning-budget/1, inactive unless ZEN_REASONING_BUDGET=1 | 416 passed, 6 skipped | measured in today's batch |
| WP3b | barge-in draws (default = old-mode rates 20/551 interrupt, 47/551 backchannel); errors tagged source=designed; cohort used: 233 calls (>=4 customer turns) rescaled to 26%, tail approximate. Calibration file has no denominator, so its rates are not directly usable | 416 passed, 6 skipped | - |
| WP6 | per_item judging (flag); agreement set: 30 items, 313 stored verdicts | 449 passed, 6 skipped | measured in today's batch |
| WP7 | SKIPPED: no doc or config shows proxy batch support | - | - |
| WP8 | one proposal, reuse cap 8 | with WP6 | about ₹3 per situation |
| WP9 | allowlist, hard blocks, family separation, budget governor | with WP6 | - |

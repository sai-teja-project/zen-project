---
name: zen-poc-state-2026-11-22
description: "Where the Zen engine qualification stood on 2026-11-22 (Q5 realization round, multilingual refs, user's \"no endless POC\" mandate)"
metadata:
  node_type: memory
  type: project
  originSessionId: ceba82ff-93de-40f8-94ca-0b8c9d103d4d
  modified: 2026-11-22T05:00:32.945Z
---

The repo lives at ~/zen_dev/Zen_Eval_Data_Engine; experiments are in ~/zen_experiments.

On 2026-11-22 the user authorised exactly ONE more refinement round (Q5) and said: "Do not keep repeating similar experiments indefinitely." If Q5 still falls short, state what must fundamentally change, then deliver one consolidated readiness assessment covering bottlenecks B1–B8.

What Q5 tests:
- **realization/1** (ZEN_REALIZE=1): the customer and agent each decide what to do, then a separate realizer that sees only the current moment writes the spoken words.
- **skill-library/1**: `registries/behaviour/skill_library_v1.json`; its real example lines are private, in `~/zen_private_prod/skill_examples_v1.json`.

Why this change: in Q4 the turn plan was given only as prompt advice, and the model ignored it silently. Zero of 189 customer turns declared going beyond the plan, yet customers still spoke a median of 14 words.

Multilingual production references (ta, te, kn, ml, mr) are in `registries/linguistic/realism_reference_multilingual_v1.json`.

A blind real-vs-sim discrimination test is in `scripts/realism_discrimination.py`.

Run long jobs in tmux sessions (user request 2026-11-22), not as Claude background tasks, so they survive the laptop disconnecting. The run scripts are ~/zen_experiments/{q5_run,mt_run,disc_run}.sh.

Related: [[org-data-authorization]]

Update, 2026-11-22: Q6 (realization/2) is done and the consolidated B1–B8 assessment is published in the report artifact https://claude.ai/artifact/4dzfWAaMbYcwxVj8Y7SPr2.
- **Verdict:** Q6 is not an overall improvement.
- **B2 (agent verbosity, ~28 vs 19.5 words) is blocked.** It needs the user to decide the reference-agent standard. Do not run another tuning round.
- **Paused by the user:** the Deployer-vs-Zen candidate evaluation.
- **Next steps:** human review packet at ~/zen_experiments/review_packet_v1; harder multi-turn items; vary the synthesis seed per run.

Update 2026-11-22 (later): the user now reviews the generated calls themselves, so external human review is no longer a blocker. Final-qualification pass done: realization/3, fresh-batch/1 (seed per run), multiturn-hard/1. Report and the 9 fresh calls: https://claude.ai/artifact/GyPNs5ZyEoGdSaQVks59Mg.
- Open blockers: circumstances meant to create opportunities don't show up in calls (0 of 18 targeted sub-axes qualified); agent turns 33 words; multi-turn items pass for candidates 85% of the time; 2 of 9 calls had reference-agent defects; the roadside-assistance (RSA) towing-vs-on-site decision (A/B) is pending with the user.

Update 2026-11-22 (final qualification): the readiness report and 10 calls are at https://claude.ai/artifact/E9JMqLPHyUCWToySc3VdMb (engine commit eb90ff3). The user approved Option A for roadside assistance (RSA).
- Recommendation: CONDITIONAL GO for single-response items only. Blockers: customer intentions are rarely acted on, no zero-coverage sub-axis gained an item, a repeated-lookup regression, multi-turn v2 candidates pass 14/14, and 45 of 67 scenarios lack tools.
- Stop and wait for the user's freeze decision.

Update 2026-11-22 (execution-reliability closure): report at https://claude.ai/artifact/FRjGFS97M7ph8jg4evQpss.
- The 5 engine-derived catalogue rules are now in `pending_approval` (not loaded) until the user approves them.
- Open decision for the user: whether A04.S01 should be credited from a designed recognition change.
- Stopped for user approval.

Update 2026-11-22 (final correctness closure, commit 2d75285): report at https://claude.ai/artifact/XFMAQG8EzSyaAQkdrRus94.
- Authoritative ledger: ~/zen_experiments/verify5-20261122/RECONCILED_LEDGER.json. Verdict: CONDITIONAL GO.
- The user's "Zen Automotive Domain Metadata v2" package was NOT found on disk; the user must supply it before the mapping can be done.
- Stopped for user approval.

Update 2026-11-22 (Metadata v2 integrated, commits 57fee1f and 1ede95b): report at https://claude.ai/artifact/Su7PFGc8Nzwdi6f4ynojWa.
- Source package: metadata_proposals/automotive_v2 (read-only). Adapter outputs are in registries/domains/automotive/metadata_v2/.
- Runnable now: 12 scenarios with event-level evidence, 2 compositions (C05, C22), and 8 packages. C02 is blocked by a policy gate until the user approves it in approvals.yaml.
- The user said: do NOT generate calls or start multilingual work until they explicitly approve. Stopped for their decision.

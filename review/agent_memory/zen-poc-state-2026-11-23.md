---
name: zen-poc-state-2026-11-23
description: "Zen state after the controlled Hindi 10-call batch, the realism closure and the validity report (2026-11-23)"
metadata:
  type: project
---
Report: https://claude.ai/artifact/TU8QAhc2TFV9rP63KpNhzP. Latest commit bb1f28c (335 tests passing).
- hi10-20261122: 10/10 calls eligible, 19 qualified items, $8.71. C02 was approved narrowly (policy P-FIN); all other policy gates and the 5 pending rules stay inactive.
- Callback "after X" and decimal fixes are NOT field-tested; the batch never challenged them.
- realism-control/1 (ZEN_REALISM_CONTROL=1, off by default). Offline it cut question endings 62%→49% and turns 29→26 words; production is 28% / 21 words. Not yet live-tested.
- Verdict: CONDITIONAL GO for foundational single-response items. NO-GO for a model-ranking benchmark (representativeness, coverage, discrimination and ranking validity all unproven).
- Proposed next step: audit the existing both-fail and both-pass items (grading only, no new calls).
- Do not generate calls or start multilingual work without the user's explicit approval. Related: [[zen-poc-state-2026-11-22]]

Update 2026-11-23 (quality closure, commit 8a25e75): report at https://claude.ai/artifact/Tz8fRBTPf4tpztXXfjQpM8.
- The hi10 inventory is 18 items; the earlier report's 19 was an addition error. Amendment A4 records the correction.
- Realised-opportunity anchoring was added to discovery.
- Discovery is non-deterministic.
- Differentiation is low-confidence: 14% of verdicts flip on retest.
- The production labelling plan is in docs/engine/PRODUCTION_LABELLING_PLAN.md.
- Pending user approval: the labelling run, a split re-grade, and a live 10-call batch with realism control on.

Update 2026-11-23 (reliability gate, commit 85a6840, spend $6.97/$8): report https://claude.ai/artifact/WDGvmPSXkTKKJT53UcqfVi.
- discovery/3: deterministic exhaustive enumeration; the LLM stages vary ~30%; the frozen manifest for hi10 is MAN-c432ab325ef9c46f.
- The grader is stable; differentiation instability comes from candidate responses varying. Only 3 splits survive, with no stable model ordering.
- Production automotive calls are mostly short outbound sales/lead/promotion calls, 63% dropped or incomplete and 2% transferred, so Zen's package mix is not representative.
- 23/26 production deployers instruct brevity.
- User lost confidence in the free-running engine. I proposed a checkpoint-first redesign on real-call skeletons, pending 2 decisions: (1) designed customer stimulus turn OK? (2) production/harness calls usable as synthetic skeletons?

Update 2026-11-23 (author pilot): https://claude.ai/artifact/MLezgvYEeh6Rt4wXN2y6An.
- Method W: agent turns 18 words / 40% questions (Method C: 25 / 61%). Targets 8 designed, 7 verified, 2 qualified. $3.20.
- Recommendation: RETAIN AS ALTERNATIVE. Waiting for the owner's decision. The owner set no budget cap ("our goal is important"), but keep spend proportional to the milestone.

Update 2026-11-23 (shared fixes): stt-numeric/2 and proposal-completion/1 are committed and tested offline. The paid replay was blocked by the permission check because the task said no unapproved spend, so it needs the owner's explicit go-ahead. Correction: the pilot's roadside A04.S01 loss was a discovery HTTP 503, not number parsing.

Update 2026-11-23 (completion replay, commit 9b71bd0): proposal-completion/1 ADOPTED and kept in the shared pipeline.
- Added exportable items: W +8 (11→19), C +8 (18→26). Gates unchanged; 0 unresolved; $3.10.
- New items are in a separate manifest, MAN-4bd22eab7b9ba5d5.
- Next priority per the owner: benchmark construction and domain metadata on Method C.

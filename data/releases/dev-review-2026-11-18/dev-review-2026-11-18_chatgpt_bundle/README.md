# ZenVoice-Bench: internal development review (release dev-review-2026-11-18)

NOT a benchmark release. 42 synthetic automotive calls (hi/ta/te/kn/ml/mr): 2 new smoke-test calls written with
AUTHORITATIVE sandbox tool observations (label "smoke-authoritative"), plus the earlier v5/v4.1/v3/v2 calls.

## New in this release
- SKILLS_REPORT.md: every extracted spoken-language skill per language, with evidence rows, usage, counterexamples,
  limits, evidence grade, and the exact block the author receives. Agent speech only.
- Authoritative sandbox observations: the author runs each tool call in the deterministic sandbox and continues from
  the real result (signed log; ingest requires trace == log). See GENERATION_ROOT_CAUSES.md, phase 5.
- DISCOVERY_OUTCOMES.md + subaxis_coverage.csv: valid / invalid / redundant / missed opportunities; coverage ladder
  possible → planned → realized → independently validated → statistically sufficient, for all 35 sub-axes.
- WORDING_AUDIT.md: 15 possible meaning ambiguities across six languages (model judgement, needs native review).
- EXP6_PROTOCOL.md: 2×2 design (examples × skills), matched configs, isolation checks, measures, cost estimate.
  exp6_prompts/: the same call's prompt in all four arms, so the difference between arms is visible.

# Amendment 25 — screening setting `caller-opus-cached` (Option F′ wave 1)

Owner approval 2026-12-02: up to $4.45 for Option F′ inside the cumulative $12 cap; Wave 1 only (cached-Opus caller, hi-IN + ta-IN), then pause for review.

Change: one new entry in `scripts/screen_stage1.py` SETTINGS: `caller-opus-cached` = baseline with ONLY the caller profile swapped to `engine-claude-opus-cached`
(same alias, same deployment as `engine-claude-opus`, Anthropic-protocol route that honours prompt caching; amendment 24). All other roles, prompts, plans (seed 2602),
personas, gates and acceptance criteria are unchanged. The uncached baseline is not replaced. Route equivalence is NOT established; this run tests it.

Not changed: generation semantics. Known open defect carried unchanged for comparability: an armed `stt_confusion` can fail to apply when the value is not a literal
match in the caller's line (Tamil baseline: armed, never applied). Reported as a coverage miss, fixed only after screening.
Monitor-only reporting fixes (zen_monitor, not engine): style rewrites vs model regenerations with separate costs; confusion planned/armed/applied; coverage misses.

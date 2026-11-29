# ZenVoice-Bench: internal development review (release dev-review-2026-11-18b)
NOT a benchmark release. 46 synthetic automotive calls. New: matched Tamil 2×2 comparison (labels ta-arm-A..D) and
2 smoke calls, all written with AUTHORITATIVE sandbox tool observations.
- tamil_2x2/: config, four composed prompts, exact skills/examples blocks, automatic measures (README.md).
- AUTHORITATIVE_TOOLS.md, session.py, test_authoritative_*.py: implementation and 16 deterministic tests.
- DISCOVERY_OUTCOMES.md, subaxis_coverage.csv, discovery/: coverage per sub-axis with trace ids; DIAGNOSTIC_PLAN.md.
- SKILLS_REPORT.md, linguistic_skills/: extracted skills with evidence. WORDING_AUDIT.md, EXP6_PROTOCOL.md (cost).

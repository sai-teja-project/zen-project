# Operating the Zen engine (2026-11-20)

## Production configuration (selected on evidence: Q1, Q2-Hindi, Q3)
- Method C (independent customer and agent, voice runtime, authoritative sandbox, conditional world director with
  deterministic scheduled events). Method A is NOT used for benchmark data: 0 of 8 gated Method A traces were eligible
  (customer-fact leaks and ungrounded figures).
- Models: Sonnet for customer, agent, synthesis and mutation generation; Gemini 3.7 Flash for discovery, judging and the
  agent-view verifier. Opus excluded. The proxy silently substitutes some models (GLM/MiniMax served gemini-3.6), so the
  served model is checked per request.
- Environment: `ZEN_CUSTOMER_FRAMING=conversational`, `ZEN_CUSTOMER_EXEMPLARS=<private>/exemplars_customer_prod_v1.json`,
  `ZEN_AGENT_EXEMPLARS=<private>/exemplars_agent_prod_v1.json`, `ZEN_DEPLOYER_PROMPT=2`. The privacy guard runs in
  audit mode (`ZEN_PRIVACY_BLOCK=1` restores blocking).

## Running a batch (one command, resumable)
`.venv/bin/python scripts/q2_pipeline.py <out_dir> all` runs synth -> screen -> downstream -> dual -> metrics -> cost.
Each stage writes `STAGE_<name>.json`; re-running skips completed stages and never re-runs an attempted cell. Every
attempt is saved as it ends and synced to `~/zen_experiments_backup` with a verified copy. Engine-fault retries use
`run_screening.py --attempt-offset N` and keep the original attempt.

## Eligibility (fail closed)
`zen.simulation.audit.trace_gate(record, agent_view)` requires all of the following:
- a fresh run of the current validator, including authorization, consent chronology and argument provenance;
- no blocking semantic defect;
- for Method A, the agent-view provenance check.

`measure_downstream.py` runs the verifier and exports checkpoints only from eligible traces. Amendments are written as
`AMENDMENT_*.json`; original records are never edited.

## Production data
Raw call text lives only in `~/zen_private_prod` (mode 700/600), and so does the database credential (`.mongo.env`). The
repo holds aggregates only: `registries/linguistic/*.json`. Held-out agents are used for realism validation, never for
conditioning.

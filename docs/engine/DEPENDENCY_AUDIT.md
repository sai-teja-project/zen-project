# Claude Code dependency audit (exp9-hita batch 1, measured) and production replacement

Measured for hi/ta batch 1: 21 authoring subagents (20 + 1 retry), 3 logic-review subagents, 3 discovery subagents,
plus ~40 Claude Code tool invocations by the operator (ingest, validation, retries, ID repair, reports, publishing).
Subagent tokens: 1.50M total (authoring 1.13M, review 0.16M, discovery 0.22M). A subagent is NOT one inference: each
authoring subagent made 3–5 tool calls (read prompt, 1–3 sandbox calls, write file) inside its own agent loop, with
Claude Code's own system context; token counts are not comparable to a single API request.

| operation | current implementation (batch 1) | dev-only? | production implementation | exists? | independence test |
|---|---|---|---|---|---|
| choose configs / allocation | scripts/plan_hita.py run by operator; fixed 5×20 | yes | engine.planner (coverage-ledger, yield-weighted, adaptive per round) | built now | test_engine: under-covered target shifts allocation |
| compile prompt | zen generate (handoff provider writes prompt files) | no | generator.build_prompt (unchanged) | yes | existing tests |
| author trace | Claude Code subagent reads prompt file, runs `zen sandbox-call`, writes response file | yes | generator.generate_one via API provider; modes: single (one inference + replay) or tool_assisted (bounded function-call loop, every inference counted) | yes (tool loop added today) | test_api_tool_loop; engine e2e (mock) |
| authoritative tool execution | subagent runs CLI | yes | session.call inside the generator loop | yes | test_authoritative_* |
| leakage audit of authors | scripts/audit_author_tools.py over subagent transcripts | yes | not needed: API authors have no file/shell access, only the sandbox_call function | n/a | — |
| ingest response files | `zen generate` re-run by operator | yes | engine runner writes traces/attempts directly | built now | e2e |
| validation + replay + signed-log check | `zen validate` by operator | no | validators.validate_trace called by runner | yes | existing |
| retry decision | operator, by hand (archive log, rename -R2, custom generate call) | yes | runner retry policy (≤ N per config, only for parse/provider/hard-rule), new request (cache salt), log archived | built (orchestrator) + engine | test_orchestrator, e2e |
| trace correction | none performed (good); one ID rename by hand | yes | forbidden; IDs assigned by runner | built | — |
| logic review | handoff prompt files + subagents | yes | API reviewer through provider (structured JSON, temperature 0) | built | e2e (mock reviewer) |
| discovery | scripts/run_discovery.py render/collect + subagents | yes | API reviewer per trace + deterministic verification + reference check | built | e2e |
| reference-defect exclusion | scripts/hita_report.py | no | runner | built | e2e |
| target realisation | scripts/target_report.py | no | targets.check in runner | yes | test_diagnostic_targets |
| coverage accounting | scripts (coverage_report, variant_coverage) by operator | partly | engine.ledger (business / evaluation / diversity, unique parents) updated each round | built now | test_engine |
| feasibility | none | — | engine.feasibility | built now | test_engine |
| budget | operator arithmetic from subagent notifications | yes | provider Ledger (real input/output/cached tokens, cost if priced) checked before every model step | built now | test_engine budget stop |
| resume | none (operator memory) | yes | engine run state persisted per round; resume skips finished configs | built now | test_engine resume |
| reports, spoken view, worksheets, page | operator scripts + Artifact publishing | yes (publishing) | engine.export writes all files; publishing to a web page stays outside the runtime | built now | e2e |
| approval between batches | operator waits for user | no (human gate is intended) | `run-batch` gate / engine `max_rounds` + review status | built | test_orchestrator |

# Zen dataset engine — production architecture (no Claude Code at runtime)

```
dataset spec (YAML) ─► validate-spec ─► registry (catalog composites/transitions, tools, outcomes)
                                      ─► opportunity map (sub-axis contracts, priors from realised history)
                                      ─► feasibility (infeasible vs feasible-unmet, cost estimate)
   ┌──────────────────────── round (persisted; resumable) ───────────────────────────┐
   │ planner: deficits × smoothed yield × P(accept), in-flight credit, exploration     │
   │ sampler: config per pick (world variant, private reason, budget-normalised facts, │
   │          diagnostic lever + faults when targeted)                                 │
   │ author (API): single inference + replay, or bounded tool loop (sandbox_call,      │
   │          signed log) — every inference in the provider ledger                    │
   │ validate + replay + signed-log check ─► bounded retry (new request) ─► reject     │
   │ logic review (API, JSON) ─► discovery (API) + deterministic verification          │
   │ reference-defect exclusion ─► target realisation ─► ledger (3 coverage systems)    │
   │ stop check: coverage met | budget | max accepted/attempts | infeasible | CANCEL   │
   └───────────────────────────────────────────────────────────────────────────────────┘
export: canonical JSONL, candidate checkpoints (separate from hidden assertions), traces.md, spoken.html,
coverage.json, cost.json ─► splits (cluster level) + leakage check ─► immutable release manifest
```
Commands: `zen engine validate-spec|plan|run|status|export <spec>`; `zen run-batch` / `approve-batch` for
human-gated batches. Modules: src/zen/engine/{spec,registry,opportunities,feasibility,ledger,planner,runner,export,
splits,release}.py, src/zen/orchestrator.py, src/zen/evaluation/stats.py. Tests: test_engine, test_orchestrator,
test_api_tool_loop, test_research_core (all mock providers; they prove infrastructure, not generation quality).
Claude Code's remaining role: building and changing this code, and monitoring run logs. It authors, reviews, retries
and approves nothing at runtime.

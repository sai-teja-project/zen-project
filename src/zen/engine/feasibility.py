"""Before any generation: which requested targets are impossible, which are feasible-but-unmet, and what it may cost."""
from __future__ import annotations

from typing import Any

from zen.engine.opportunities import opportunity_map
from zen.engine.registry import compile_registry
from zen.engine.spec import DatasetSpec, validate_spec

TOKENS_PER_ACCEPTED = 75_000   # measured on hi/ta batch 1 (subagents, all stages); replaced by live ledger data once a run starts


def scenarios_of(spec: DatasetSpec) -> list[str]:
    reg = compile_registry(spec.industry)
    return sorted(reg["executable"]) if spec.scenarios == "all" else list(spec.scenarios)


def feasibility(spec: DatasetSpec) -> dict[str, Any]:
    om = opportunity_map(spec.industry); reg = compile_registry(spec.industry); scs = scenarios_of(spec)
    rep: dict[str, Any] = {"spec_problems": validate_spec(spec), "targets": [], "business": {}, "registry_problems": reg["problems"],
                           "invalid_compositions": [s for s in scs if not reg["executable"][s]["transitions_valid"]]}
    from zen.domain.composition import feasibility_report
    rep["composition"] = feasibility_report(spec.industry, scs)    # contradictions detected before any allocation
    min_calls = 0
    for t in spec.evaluation:
        c = om.get(t.sub_axis); langs = len(spec.languages) if t.per_language else 1
        if c is None:
            st, why = "infeasible", "unknown sub-axis"
        elif c["status"] == "unsupported":
            st, why = "infeasible", f"unsupported execution mode: {c['unsupported_reason']}"
        elif c["status"] == "no_rubric":
            st, why = "infeasible", "no evaluation rubric defined"
        else:
            best = max(c["compatible"][s]["prior"] for s in scs)
            from zen.evaluation.contracts import contracts as _ct, levers as _lev
            lever = bool(c["diagnostic_levers"]) or bool(_lev(t.sub_axis))
            if best < 0.1 and not lever:
                st, why = "infeasible", ("no selected scenario is known to produce it and no diagnostic or circumstance lever exists"
                                         + ("; " + _ct()[t.sub_axis]["gap"] if (_ct().get(t.sub_axis) or {}).get("gap") else ""))
            else:
                st, why = "feasible", f"best prior {best:.2f} in selected scenarios" + ("; diagnostic lever available" if lever else "")
                min_calls += int(t.min_validated * langs / max(best, 0.2))
        rep["targets"].append({"sub_axis": t.sub_axis, "min_validated": t.min_validated, "per_language": t.per_language, "status": st, "why": why})
    biz = spec.business.get("min_calls_per_scenario", 1) * len(scs)
    need = max(biz, min_calls)
    rep["business"] = {"scenarios": scs, "min_calls_for_business": biz}
    rep["estimate"] = {"min_accepted_calls": need, "tokens_estimate": need * TOKENS_PER_ACCEPTED, "budget_tokens": spec.budget.max_tokens,
                       "fits_budget": need * TOKENS_PER_ACCEPTED <= spec.budget.max_tokens,
                       "note": "rough: assumes current per-call cost and historical realisation priors"}
    return rep

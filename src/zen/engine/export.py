"""Exports from canonical data (JSONL is the source of truth; everything else is a view)."""
from __future__ import annotations

import json
import subprocess
import sys
from typing import Any

from zen import orchestrator as O


def export(spec, name: str) -> dict[str, Any]:
    from zen.checkpoints.extract import extract
    from zen.engine.ledger import RunLedger
    from zen.engine.runner import RUNS, _cost
    from zen.evaluation.discovery import to_opportunity
    from zen.export.review import trace_markdown
    from zen.generation.world import build_world
    from zen.schemas.config import ScenarioConfig
    from zen.schemas.trace import Trace
    from zen.storage.store import Dataset, read_jsonl
    run_dir = RUNS / name; out = run_dir / "export"; out.mkdir(exist_ok=True)
    ds = Dataset(name); led = RunLedger(run_dir / "ledger.json")
    acc = {a["trace_id"] for a in led.d["accepted"]}
    cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}
    traces = [t for t in read_jsonl(ds.raw, Trace)]
    disc = {}
    for f in sorted(x for x in run_dir.glob("discovery_r*.json") if not x.name.endswith(".pre_mutation.json")):
        for x in json.load(open(f)):
            disc[x["trace_id"]] = x
    logic = {}
    for f in sorted(run_dir.glob("logic_r*.json")):
        for x in json.load(open(f)):
            logic[x.get("trace_id")] = x
    cps_out, md, ungated, _dstat, refused = [], [], [], {}, []
    for t in traces:
        ok = t.trace_id in acc
        md.append(f"\n\n---\n# {t.trace_id} · {t.language} · {t.scenario_id} · {t.mode} · {'ACCEPTED' if ok else 'REJECTED attempt'}\n")
        md.append(trace_markdown(t, None, t.final_state) if ok else "(rejected attempt kept for audit; see attempts.jsonl and validation reports)")
        gated = bool(disc.get(t.trace_id, {}).get("harden_version"))
        if ok and t.trace_id in disc and not gated:
            ungated.append(t.trace_id)       # never exported as official checkpoints (measurement gate not applied)
        if ok and t.trace_id in disc and gated:
            w = build_world(cfgs[t.provenance.config_id])
            from zen.engine.runner import kept_opportunities
            kept = kept_opportunities(t, logic.get(t.trace_id, {}), disc[t.trace_id])   # same rule as coverage
            # qualification integrity (2026-11-19): one checkpoint per opportunity via identity.checkpoint_for, exported
            # only if a qualification record exists for this exact item_key AND the current scoring version
            from zen.evaluation.identity import IdentityError, checkpoint_for, item_key, scoring_version
            sv = scoring_version(spec.reviewer.get("mutation_generator", spec.author["profile"]), spec.reviewer.get("judge", spec.reviewer["profile"]))
            for p in kept:
                q = p.get("qualification") or {}
                try:
                    c = checkpoint_for(t, w, p)
                except IdentityError as e:
                    refused.append({"trace": t.trace_id, "boundary": p.get("boundary_event_id"), "sub_axis": p.get("sub_axis_id"), "why": f"identity error: {e}"}); continue
                k = item_key(c, {**p, "opportunity_id": q.get("opportunity_id")}) if c else None
                why = ("no checkpoint" if c is None else "no qualification record" if not q else
                       "item identity changed since qualification (stale)" if q.get("item_key") != k else
                       "scoring instrument changed since qualification (stale)" if q.get("scoring_version") != sv else None)
                if why:
                    refused.append({"trace": t.trace_id, "boundary": p.get("boundary_event_id"), "sub_axis": p.get("sub_axis_id"), "why": why}); continue
                c = c.model_copy(update={"checkpoint_id": f"{t.trace_id}-{q['opportunity_id']}",
                                         "hidden": c.hidden.model_copy(update={"qualification": {**q, "export_item_key": k}})})
                if True:
                    from zen.domain.grounding import readiness
                    dstat = _dstat.setdefault(t.scenario_id, readiness(t.domain, t.scenario_id))
                    cps_out.append({"domain_status": dstat["status"], "benchmark_eligible": dstat["benchmark_eligible"],
                                    "measurement_status": disc[t.trace_id].get("qualification", {}).get("label", "auto_qualified (mutation/1 rule)"),
                                    "item_key": k, "opportunity_id": q["opportunity_id"], "scoring_version": sv, "sub_axis_id": p.get("sub_axis_id"),
                                    "candidate_input": c.candidate_input.model_dump(), "hidden": c.hidden.model_dump(),
                                    "checkpoint_id": c.checkpoint_id, "parent_trace": t.trace_id, "scope": c.execution_scope})
    (out / "checkpoints_candidate.jsonl").write_text("\n".join(json.dumps({"checkpoint_id": c["checkpoint_id"], "scope": c["scope"], "input": c["candidate_input"]}, ensure_ascii=False) for c in cps_out))
    (out / "BENCHMARK_ELIGIBLE_checkpoints.jsonl").write_text("\n".join(json.dumps({"checkpoint_id": c["checkpoint_id"]}) for c in cps_out if c["benchmark_eligible"]))
    (out / "domain_status.json").write_text(json.dumps(_dstat, indent=1))
    (out / "REFUSED_unqualified_or_stale.json").write_text(json.dumps(refused, indent=1, ensure_ascii=False))
    (out / "UNGATED_traces.json").write_text(json.dumps({"traces": ungated, "why": "no mutation gate applied; not exportable as benchmark items"}))
    (out / "checkpoints_hidden.jsonl").write_text("\n".join(json.dumps({"checkpoint_id": c["checkpoint_id"], "parent_trace": c["parent_trace"], "measurement_status": c["measurement_status"], "domain_status": c["domain_status"], "hidden": c["hidden"]}, ensure_ascii=False) for c in cps_out))
    (out / "traces.md").write_text("".join(md))
    adj = [{"trace": tid, **{k: r[k] for k in ("status", "why") if k in r}, "boundary": r["opportunity"].get("boundary_event_id"),
            "sub_axis": r["opportunity"].get("sub_axis_id")} for tid, e in disc.items() for r in e.get("rejected_by_mutation", [])
           if r.get("status") == "reference_disputed"]
    (out / "ADJUDICATION_queue.json").write_text(json.dumps(adj, ensure_ascii=False, indent=1))
    cov = {"business": led.business(), "evaluation": led.evaluation(), "diversity": led.diversity(), "population": led.population(),
           "remaining_deficits": led.d.get("remaining_deficits"), "infeasible": led.d.get("infeasible"), "status": led.d.get("status")}
    (out / "coverage.json").write_text(json.dumps(cov, ensure_ascii=False, indent=1))
    cost = _cost(ds); n_acc = len(acc); n_att = len(led.d["attempts"]); n_cp = len(cps_out)
    subs = sum(len(a["verified_sub_axes"]) for a in led.d["accepted"])
    cost["per"] = {k: (round(cost["tokens"] / v) if v else None) for k, v in
                   {"attempt": n_att, "accepted_trace": n_acc, "checkpoint": n_cp, "parent_sub_axis_opportunity": subs}.items()}
    (out / "cost.json").write_text(json.dumps(cost, indent=1))
    json.dump({"ids": [c for c in cfgs]}, open(out / "ids.json", "w"))
    subprocess.run([sys.executable, str(O.ROOT / "scripts" / "spoken_view.py"), str(out / "spoken.html"), str(out / "spoken_key.json"), name, str(out / "ids.json")],
                   cwd=O.ROOT, capture_output=True)
    # independent-review bundle: prompt, tools, policies, initial/final state, receipts, review, opportunities, checkpoints
    subprocess.run([sys.executable, str(O.ROOT / "scripts" / "review_bundle.py"), name], cwd=O.ROOT, capture_output=True)
    subprocess.run([sys.executable, str(O.ROOT / "scripts" / "review_page.py"), name], cwd=O.ROOT, capture_output=True)
    return {"checkpoints": n_cp, "accepted": n_acc}

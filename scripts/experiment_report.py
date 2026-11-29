"""Experiment report for an engine run (analysis only; no model calls, no engine changes).
Writes <run>/export/EXPERIMENT_REPORT.json and .md with:
 1 opportunity attrition by axis/sub-axis: potential (structural triggers at a boundary, discovery.candidates) ->
   proposed -> initially verified (deterministic) -> mutation-qualified / rejected_by_mutation / reference_disputed /
   mutation_error; unsupported/no-rubric sub-axes from the opportunity contracts
 2 rejection evidence per failed checkpoint as stored by the gate (original rubric + assertions, repaired assertions,
   per-attempt summaries). Per-candidate rows are NOT stored by harden/2: see evidence_replay.py (post-hoc, labelled)
 3 heuristic stage diagnosis per failure (automatic, from stored evidence; needs human confirmation)
 5 intended vs realised vs qualified per diagnostic target and per sampled circumstance
 6 event occurrence vs author-declared cause (caused_by on runtime events) -- declared cause is a CLAIM, not verified
 7 exact delivered / undelivered agent speech at every interruption boundary
 8 model provenance, provider-default reasoning, inference counts, tokens, reasoning tokens, latency, cost per stage
Usage: python scripts/experiment_report.py <run>"""
import collections, json, sys
from pathlib import Path

import yaml

from zen.evaluation.discovery import candidates
from zen.registries.taxonomy import load_taxonomy
from zen.schemas.config import ScenarioConfig
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

name = sys.argv[1]; R = Path("data/runs") / name; ds = Dataset(name)
led = json.load(open(R / "ledger.json")); acc = {a["trace_id"]: a for a in led["accepted"]}
tax = load_taxonomy(); sname = {s.id: s.name.strip() for a in tax.axes for s in a.sub_axes}
axis_of = {s.id: f"{a.id} {a.name.strip()}" for a in tax.axes for s in a.sub_axes}
contracts = yaml.safe_load(open("registries/evaluation/opportunity_contracts.yaml"))["contracts"]
disc = {x["trace_id"]: x for f in sorted(R.glob("discovery_r*.json")) if not f.name.endswith(".pre_mutation.json") for x in json.load(open(f))}
traces = {t.trace_id: t for t in read_jsonl(ds.raw, Trace)}
cfgs = {c.config_id: c for c in read_jsonl(ds.configs, ScenarioConfig)}

# ---------- 1 attrition
STAGES = ["potential", "proposed", "initially_verified", "mutation_qualified", "rejected_by_verification", "rejected_by_mutation",
          "reference_disputed", "mutation_error"]
att = collections.defaultdict(lambda: collections.Counter())
potential_rows = []
for tid, t in traces.items():
    if tid not in acc:
        continue
    for c in candidates(t):
        for s in set(c["candidates"]) | set(c["rollout_only"]):
            att[s]["potential"] += 1
            potential_rows.append({"trace": tid, "boundary": c["boundary_event_id"], "sub_axis": s, "triggers": c["triggers"],
                                   "rollout_only": s in c["rollout_only"]})
    d = disc.get(tid, {})
    for p in d.get("proposed", []): att[p["sub_axis_id"]]["proposed"] += 1
    for p in d.get("verified_before_mutation", []): att[p["sub_axis_id"]]["initially_verified"] += 1
    for p in d.get("verified", []): att[p["sub_axis_id"]]["mutation_qualified"] += 1
    for r in d.get("rejected_by_verification", []):
        att[(r.get("opportunity") or r).get("sub_axis_id", "?")]["rejected_by_verification"] += 1
    for r in d.get("rejected_by_mutation", []):
        att[r["opportunity"]["sub_axis_id"]][r["status"] if r["status"] in STAGES else "rejected_by_mutation"] += 1
by_sub = {s: {"axis": axis_of.get(s, "?"), "name": sname.get(s, "?"), "contract_status": (contracts.get(s) or {}).get("status", "no_contract"),
              **{k: att[s][k] for k in STAGES}} for s in sorted(set(att) | set(contracts))}
by_axis = collections.defaultdict(collections.Counter)
for s, v in by_sub.items():
    for k in STAGES: by_axis[v["axis"]][k] += v[k]
unsupported = {s: c for s, c in contracts.items() if c.get("status") != "supported"}

# ---------- 2+3 rejection evidence + heuristic diagnosis
def diagnose(r, contract):
    hist = r.get("mutation") or []
    kinds = [set(h.get("failing_kinds", [])) for h in hist]
    out = []
    if r.get("repair_error"): out.append("repair_call_failed")
    if r.get("repair_problems"): out.append("repaired_assertions_failed_deterministic_verification")
    if any("reference" in k for k in kinds) or any(h.get("reference_passes") is False for h in hist): out.append("ambiguous_reference_behaviour (reference fails the scorer)")
    if any(any(x.startswith("valid_alternative") for x in k) for k in kinds): out.append("over-constrained rubric/assertions OR mislabelled alternative (valid alternative rejected)")
    if any(h.get("false_accepts", 0) > 0 for h in hist): out.append("insufficient assertions OR semantic-judge leniency OR mislabelled counterexample (invalid reply accepted)")
    if any(h.get("do_nothing_fails") is False for h in hist): out.append("silence not rejected (response_optional or weak assertions)")
    scope = r["opportunity"].get("execution_scope")
    if contract and scope and contract.get("scopes") and not any(scope.startswith(x.split("_")[0]) or x.startswith(scope.split("_")[0]) for x in contract["scopes"]):
        out.append(f"execution scope {scope} not among contract scopes {contract['scopes']}")
    if len(kinds) == 2 and kinds[0] and kinds[1] and not (kinds[0] & kinds[1]): out.append("repair moved the failure (different failing kinds on held-out retest)")
    return out or ["undetermined from stored summaries (needs per-candidate replay)"]

rejections = []
for tid, d in disc.items():
    for r in d.get("rejected_by_mutation", []):
        p = r["opportunity"]; sid = p["sub_axis_id"]
        rejections.append({"trace": tid, "language": d.get("language"), "scenario": d.get("scenario"), "boundary": p.get("boundary_event_id"),
                           "sub_axis": f"{sid} {sname.get(sid, '')}", "status": r["status"],
                           "original": {k: p.get(k) for k in ("decision", "required", "prohibited", "acceptable_alternatives", "execution_scope", "assertions", "why_discriminative")},
                           "repaired_assertions": (r.get("repaired") or {}).get("assertions"),
                           "repaired_required": (r.get("repaired") or {}).get("required"),
                           "attempts": r.get("mutation"), "repair_problems": r.get("repair_problems"), "error": r.get("error") or r.get("repair_error"),
                           "heuristic_diagnosis": diagnose(r, contracts.get(sid)),
                           "per_candidate_rows": "not stored by harden/2 (see EVIDENCE_REPLAY.json: post-hoc, fresh mutants)"})

# ---------- 5 intended vs realised vs qualified ; 6 occurrence vs declared cause ; 7 interruption boundaries
from zen.evaluation.realization import measure_datasets
real = measure_datasets([name])
targets, causes, interruptions = [], [], []
for tid, a in acc.items():
    t = traces[tid]; q = set(a.get("verified_sub_axes", []))
    for x in a.get("targets", []):
        sid = ".".join(x["target"].split(".")[:2])
        targets.append({"trace": tid, "target": x["target"], "intended": True, "realised": x["status"], "qualified_checkpoint": sid in q,
                        "evaluation_deficit_outstanding": sid not in q})
    for e in t.events:
        if getattr(e, "caused_by", None):
            causes.append({"trace": tid, "event": e.id, "type": e.type, "declared_cause": e.caused_by})
        if e.type == "tts_interrupted":
            nxt = next((f for f in t.events[t.events.index(e) + 1:] if f.type == "agent_generated"), None)
            interruptions.append({"trace": tid, "language": t.language, "event": e.id, "interrupted_agent_event": e.source_event_id,
                                  "delivered_text": e.delivered_text, "undelivered_text": e.undelivered_text,
                                  "next_agent_turn": {"id": nxt.id, "text": nxt.raw_text} if nxt else None,
                                  "qualified_A06.S02_here": any(p["sub_axis_id"] == "A06.S02" for p in disc.get(tid, {}).get("verified", []))})
circ = []
for tid, a in acc.items():
    c = cfgs[traces[tid].provenance.config_id]
    from zen.generation.generator import active_circumstances
    from zen.generation.world import build_world
    w = build_world(c)
    for k in active_circumstances(c, w.fault_plan):
        circ.append({"trace": tid, "circumstance": k, "selection": a.get("selection"), "phenomena_occurred": a.get("phenomena")})

# ---------- 8 provenance + usage
use = collections.defaultdict(lambda: collections.Counter()); ident = {}
for l in open(ds.ledger):
    r = json.loads(l); k = (r.get("stage"), r.get("profile"))
    u = use[k]; u["requests"] += 1; u["errors"] += r.get("finish") == "error"
    for f in ("input_tokens", "output_tokens", "cached_tokens", "reasoning_tokens", "latency_ms"): u[f] += r.get(f) or 0
    u["cost_usd_x1e6"] += int((r.get("cost_usd") or 0) * 1e6)
    ident.setdefault(r.get("profile"), r.get("identity"))
profiles = yaml.safe_load(open("configs/providers/profiles.yaml"))["profiles"] if Path("configs/providers/profiles.yaml").exists() else {}
usage = [{"stage": s, "profile": p, **{k: v for k, v in u.items() if k != "cost_usd_x1e6"}, "cost_usd": round(u["cost_usd_x1e6"] / 1e6, 4)} for (s, p), u in sorted(use.items(), key=lambda x: str(x[0]))]
log = [json.loads(l) for l in open(R / "run.log") if l.strip()]
provenance = {"profiles": {p: {"model_alias": (profiles.get(p) or {}).get("model"), "params_sent": (profiles.get(p) or {}).get("params"),
                               "reasoning": (profiles.get(p) or {}).get("identity", {}).get("reasoning", "provider default; no thinking/effort parameter sent (not explicitly configured)"),
                               "verified_identity_sample": ident.get(p)} for p in ident},
              "wall_clock": {"start": log[0]["ts"] if log else None, "end": log[-1]["ts"] if log else None},
              "note": "Reasoning was NOT explicitly configured for either model; provider defaults applied. Reasoning tokens are reported per stage."}

rep = {"run": name, "status": led["status"], "accepted": len(acc),
       "attrition_by_sub_axis": by_sub, "attrition_by_axis": {a: dict(c) for a, c in sorted(by_axis.items())},
       "unsupported_or_unscored_sub_axes": unsupported, "potential_opportunities": potential_rows,
       "rejections": rejections, "intended_realised_qualified": targets, "realisation_measurement": real,
       "circumstances_sampled": circ, "event_declared_causes": causes, "interruption_boundaries": interruptions,
       "allocation_history": led.get("plans"), "remaining_deficits": led.get("remaining_deficits"),
       "provenance": provenance, "usage_by_stage": usage}
(R / "export").mkdir(exist_ok=True)
(R / "export" / "EXPERIMENT_REPORT.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False, default=str))
print(R / "export" / "EXPERIMENT_REPORT.json", len(rejections), "rejections", len(interruptions), "interruptions")

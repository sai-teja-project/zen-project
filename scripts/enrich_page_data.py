"""Add review-interface fields to a release's page_data.json (written to page_data_enriched.json)."""
import glob, json, sys
from pathlib import Path
from zen.generation.generator import extract_json
from zen.registries.domain import load_scenarios
rel = Path(sys.argv[1])
D = json.load(open(rel / "page_data.json"))
SC = load_scenarios("automotive")
cfg = {}
for f in glob.glob("data/datasets/*/configs.jsonl"):
    for l in open(f):
        c = json.loads(l); cfg[(f.split("/")[2], c["config_id"])] = c
logic = {}
for f in sorted(glob.glob("data/handoff/logic-review/LR-*.response.json")) + ["data/handoff/logic-review-ab/AB.response.json"] + sorted(glob.glob("data/handoff/pilot-logic/B*.response.json")) + sorted(glob.glob("data/handoff/hita-logic/B*.response.json")):
    try:
        for c in extract_json(open(f).read())["calls"]:
            logic[c["trace_id"]] = {"overall": c["overall"], "summary": c.get("summary", ""), "findings": c.get("findings", []), "source": Path(f).parent.name}
    except Exception:
        pass
disc = {}
for f in glob.glob("data/experiments/discovery/*.json"):
    try:
        for x in json.load(open(f)):
            disc[x["trace_id"]] = [{"event": v["boundary_event_id"], "sub_axis": v["sub_axis_id"], "decision": v.get("decision", "")[:160]} for v in x["verified"]]
    except Exception:
        pass
valid = set()
try:
    key = {k["id"]: k for k in json.load(open("data/handoff/discovery-verify/key.json"))}
    for i in (1, 2):
        for l in extract_json(open(f"data/handoff/discovery-verify/VERIFY-{i}.response.json").read())["labels"]:
            if l["label"] == "valid":
                valid.add((key[l["id"]]["trace"], key[l["id"]]["boundary"], key[l["id"]]["sub_axis"]))
except Exception:
    pass
targets = {}
for r in json.load(open("data/experiments/targets/target_realisation.json")):
    targets.setdefault(r["trace_id"], []).append({"target": r["target"], "status": r["status"], "evidence": r["evidence"][:2]})
EXCL = set()
for f in glob.glob("data/experiments/pilot/BATCH*_REPORT.json"):
    EXCL |= {tuple(x) for x in json.load(open(f))["summary"]["excluded_opportunities"]}
SUPERSEDED = {"TR-2026722a8798": "TR-8e678930ac87", "TR-005bf591d2b8": "TR-9d1dea386462", "TR-05237461018a": "TR-46d4a3381565", "TR-2e630546d541": "TR-b3f375e46297"}
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
traces = {}
for ds in {t["dataset"] for t in D}:
    for tr in read_jsonl(Dataset(ds).raw, Trace):
        traces[(ds, tr.trace_id)] = tr
for t in D:
    tr = traces.get((t["dataset"], t["trace_id"]))
    if tr:
        sd = SC[tr.scenario_id]; c = cfg.get((t["dataset"], tr.provenance.config_id), {})
        speech = [e for e in tr.events if e.type in ("agent_generated", "customer_speech") and e.phase != "pre_call"]
        t["direction"] = sd.direction
        t["initiator"] = "enterprise (agent calls)" if sd.direction == "outbound" else "customer calls"
        t["first_speaker"] = ("agent" if speech and speech[0].type == "agent_generated" else "customer") if speech else "?"
        t["purpose"] = sd.business_purpose if sd.direction == "outbound" else (c.get("customer", {}).get("reason") or sd.customer_objective)
        t["private_context"] = {"customer_reason": c.get("customer", {}).get("reason"), "customer": c.get("customer"), "environment": c.get("environment"),
                                "world_variant": c.get("business", {}).get("world_variant"), "faults": c.get("business_system"), "target_variants": c.get("target_variants")}
        t["precall"] = [e.model_dump(exclude_none=True) for e in tr.events if e.phase == "pre_call"]
for t in D:
    sid = next((k for k, v in SC.items() if v.title.lower().replace(" ", "") in t["scenario"].lower().replace(" ", "") or t["scenario"].lower().replace(" ", "") in k.lower().replace("-", "")), None)
    c = next((v for (d, cid), v in cfg.items() if d == t["dataset"] and t["trace_id"]), None)
    tid = t["trace_id"]
    # find this trace's own config via the trace record
    t["status"] = ("superseded by " + SUPERSEDED[tid]) if tid in SUPERSEDED else ("historical (pre-v5 prompt, development/calibration only)" if t["dataset"] in ("exp-v2", "exp-v3", "pilot-v4", "pilot-v4.1")
                 else "current — readiness pilot v1" if t["dataset"] == "exp8-pilot"
                 else ("REJECTED attempt (kept for the record)" if not t.get("accepted", True) else "current — hi/ta batch 1") if t["dataset"] == "exp9-hita"
                 else "current-development")
    t["benchmark_eligible"] = False
    t["native_review"] = "not reviewed"
    t["logic_review"] = logic.get(tid)
    t["opportunities"] = [{**o, "independently_validated": (tid, o["event"], o["sub_axis"]) in valid,
                           "excluded_reference_defect": (tid, o["event"], o["sub_axis"]) in EXCL} for o in disc.get(tid, [])]
    t["diagnostic_targets"] = targets.get(tid, [])
    if tr:
        t["config_id"] = tr.provenance.config_id; t["generation_version"] = f"{tr.provenance.prompt_version} · {tr.provenance.generator}"
        t["final_state"] = tr.final_state
json.dump(D, open(rel / "page_data_enriched.json", "w"), ensure_ascii=False)
print(len(D), "traces;", sum(1 for t in D if t["logic_review"]), "with logic review;", sum(1 for t in D if t["opportunities"]), "with opportunities;", sum(1 for t in D if t["status"] == "current"), "current")

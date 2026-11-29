"""v25_salvage_measure (owner B3 addition, 2026-11-28; free, measurement only): for every call, the checkpoints that would qualify under
strict prefix salvage (A8: designed_items.salvage; never for G1/G2/G3/W1/W2/V1; evidence must lie entirely after the boundary).
Reports counts per sub-axis, the share from the early vs late half of calls, and items per dollar for whole-call vs salvage counting.
SALVAGED ITEMS DO NOT COUNT TOWARD QUALIFICATION. Usage: v25_salvage_measure.py <run_dir>"""
import os
os.environ["ZEN_NO_SPEND"] = "1"
import collections, glob, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from zen.evaluation.designed_items import salvage
from zen.qa.score_call import score_call
run = Path(os.path.expanduser(sys.argv[1]))
late = json.loads((run / "LATE_AUDIT.json").read_text())["calls"] if (run / "LATE_AUDIT.json").exists() else {}
spend = sum((json.loads(l).get("cost_usd") or 0) for f in run.rglob("api_ledger.jsonl") for l in f.read_text().splitlines() if l.strip())
whole, salv, rows = [], [], []
for f in sorted(glob.glob(str(run / "calls/*.json"))):
    d = json.load(open(f)); pid = d["plan"]["plan_id"]; r = score_call(d, late.get(pid))
    ev = [e["id"] for e in d["trace"]["events"]]; half = len(ev) / 2
    pos = lambda b: "early" if b in ev and ev.index(b) < half else "late"
    if r["accepted"]:
        its = [{**x, "half": pos(x["boundary_event_id"])} for x in r["items_full"]]; whole += its
        rows.append({"call": pid, "accepted": True, "whole_items": len(its), "salvaged": 0, "valid_up_to": None, "refused": []})
    else:
        g = {k: v for k, v in r["gates"].items() if k != "audit_missing"}          # unaudited because a code gate failed first
        sv = salvage(d["trace"], g, r["validation"], r["items_full"])
        its = [{**x, "half": pos(x["boundary_event_id"])} for x in sv["salvaged"]]; salv += its
        rows.append({"call": pid, "accepted": False, "whole_items": 0, "salvaged": len(its), "valid_up_to": sv.get("valid_up_to_event"),
                     "refused": sv.get("refused"), "gates": sorted(g)})
by = lambda L: dict(sorted(collections.Counter(x["sub_axis_id"] for x in L).items()))
half = lambda L: dict(collections.Counter(x["half"] for x in L))
res = {"version": "salvage-measure/1", "note": "salvaged items do NOT count toward qualification (owner)", "spend_usd": round(spend, 4),
       "whole_call": {"items": len(whole), "by_sub_axis": by(whole), "by_half": half(whole), "items_per_usd": round(len(whole) / spend, 1) if spend else None},
       "salvage": {"items": len(salv), "by_sub_axis": by(salv), "by_half": half(salv)},
       "whole_plus_salvage_items_per_usd": round((len(whole) + len(salv)) / spend, 1) if spend else None, "calls": rows}
# salvage floors (owner, pre-B4): >= 40% of each sub-axis's items come from whole clean calls (salvage <= 1.5 x whole), and late-half
# checkpoints come only from whole clean calls. Still NOT counted toward qualification.
wc = collections.Counter(x["sub_axis_id"] for x in whole); early = [x for x in salv if x["half"] == "early"]; floored = []
for sa in sorted({x["sub_axis_id"] for x in early}):
    cap = int(1.5 * wc.get(sa, 0)); floored += [x for x in early if x["sub_axis_id"] == sa][:cap]
res["salvage_with_floors"] = {"items": len(floored), "by_sub_axis": by(floored), "rule": ">= 40% whole per sub-axis; no late-half salvage",
                              "whole_plus_floored_items_per_usd": round((len(whole) + len(floored)) / spend, 1) if spend else None}
(run / "SALVAGE_MEASURE.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
print(json.dumps({k: v for k, v in res.items() if k != "calls"}, ensure_ascii=False, indent=1))
for x in rows: print(" ", x["call"], "accepted" if x["accepted"] else f"rejected {x.get('gates')} -> salvaged {x['salvaged']} (up to {x['valid_up_to']}; refused {x['refused']})")

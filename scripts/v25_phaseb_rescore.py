"""v25_phaseb_rescore (ZEN_NO_SPEND): every current gate on a stored run via zen.qa.score_call (the same scorer as the gate defect bank
and diagnose.py). Usage: v25_phaseb_rescore.py <run_dir>"""
import os
os.environ["ZEN_NO_SPEND"] = "1"
import collections, glob, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from zen.evaluation.tiers import tier_of
from zen.qa.score_call import score_call
run = Path(os.path.expanduser(sys.argv[1]))
late = json.loads((run / "LATE_AUDIT.json").read_text())["calls"] if (run / "LATE_AUDIT.json").exists() else {}
res = {}
for f in sorted(glob.glob(str(run / "calls/*.json"))):
    d = json.load(open(f)); res[d["plan"]["plan_id"]] = score_call(d, late.get(d["plan"]["plan_id"]))
(run / "RESCORE_REVIEW.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
acc = [k for k, v in res.items() if v["accepted"]]
print("accepted (audited-only, defect-free):", len(acc), "/", len(res), acc)
print("by mode now:", dict(collections.Counter(v["mode"] for v in res.values())))
print("gate counts:", dict(collections.Counter(g for v in res.values() for g in v["gates"]).most_common()))
it = [s for k in acc for s in res[k]["items_kept"]]
print("items in accepted:", len(it), "| validated tier:", sum(1 for s in it if tier_of(s) == "validated"), "| dropped by item-validity:",
      sum(len(v["items_dropped"]) for v in res.values()))
for k, v in res.items(): print(" ", k, v["mode"], sorted(v["gates"]) or "ACCEPTED")

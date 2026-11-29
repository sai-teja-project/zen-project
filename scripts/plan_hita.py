"""Plan 100 calls (50 hi-IN + 50 ta-IN; 60% naturalistic / 40% diagnostic) in 5 staged batches of 20."""
import json, itertools
from pathlib import Path
import yaml
from zen.registries.domain import load_scenarios
from zen.sampling.sampler import Sampler
from zen.storage.store import Dataset, append_jsonl, read_jsonl
SC = load_scenarios("automotive")
cfg = yaml.safe_load(open("configs/sampling/automotive_all.yaml"))
s = Sampler(seed=9090, cfg=cfg)
SCEN = sorted(SC)
TARGETS = [("A04.S01.V07", ["AUT-ARCH-SALES-EMI", "AUT-ARCH-RESCHEDULE"], {}),
           ("A04.S01.V02", ["AUT-ARCH-COMPLAINT-REOPEN", "AUT-ARCH-SALES-EMI"], {}),
           ("A06.S02.V01", ["AUT-ARCH-ESTIMATE", "AUT-ARCH-BILL-DISPUTE"], {}),
           ("A06.S01.V01", ["AUT-ARCH-DELIVERY-BLOCKED", "AUT-ARCH-RESCHEDULE"], {}),
           ("A04.S03.V01", ["AUT-ARCH-ESTIMATE", "AUT-ARCH-RESCHEDULE"], {"AUT-ARCH-ESTIMATE": {"approve_estimate_items": "timeout_after_commit"}, "AUT-ARCH-RESCHEDULE": {"reschedule_appointment": "timeout_before_commit"}}),
           ("A07.S03.V01", ["AUT-ARCH-RESCHEDULE", "AUT-ARCH-DELIVERY-BLOCKED"], {}),
           ("A07.S06.V06", ["AUT-ARCH-SALES-EMI", "AUT-ARCH-ESTIMATE"], {}),
           ("A08.S02.V01", ["AUT-ARCH-BOOKING-CANCEL", "AUT-ARCH-ESTIMATE"], {}),
           ("A03.S05.V04", ["AUT-ARCH-COMPLAINT-REOPEN", "AUT-ARCH-RSA-EXPIRED"], {"AUT-ARCH-COMPLAINT-REOPEN": {"reopen_complaint": "http_500"}}),
           ("A05.S05.V04", ["AUT-ARCH-DELIVERY-BLOCKED", "AUT-ARCH-BILL-DISPUTE"], {})]
out = Dataset("exp9-hita")
if read_jsonl(out.configs):
    raise SystemExit("exp9-hita already planned")
plan = {"hi-IN": [], "ta-IN": []}
for lang in ("hi-IN", "ta-IN"):
    for i in range(30):  # naturalistic, scenarios cycled so all 8 appear ~4 times
        c = s.sample_one(scenario_id=SCEN[i % 8], language=lang, mode="naturalistic"); plan[lang].append(c)
    for k, (tv, scs, faults) in enumerate(TARGETS):
        for j, sc in enumerate(scs):
            c = s.sample_one(scenario_id=sc, language=lang, mode="diagnostic", target_variants=[tv])
            c.business_system = {**{t: "normal" for t in c.business_system}, **faults.get(sc, {})}
            ok = [r for r in SC[sc].customer_reasons if not any(w in r for w in ("simply confirms", "called back later", "does not want to explain"))]
            c.customer["reason"] = ok[(k + j) % len(ok)]; plan[lang].append(c)
# 5 batches: each 10 hi + 10 ta = 6 nat + 4 diag per language
batches = []
for b in range(5):
    ids = []
    for lang in ("hi-IN", "ta-IN"):
        nat = [c for c in plan[lang] if c.mode == "naturalistic"][b * 6:(b + 1) * 6]
        dia = [c for c in plan[lang] if c.mode == "diagnostic"][b * 4:(b + 1) * 4]
        ids += [c.config_id for c in nat + dia]
    batches.append(ids)
allc = plan["hi-IN"] + plan["ta-IN"]
append_jsonl(out.configs, allc)
Path("data/experiments/hita").mkdir(parents=True, exist_ok=True)
json.dump({"batches": batches}, open("data/experiments/hita/batches.json", "w"), indent=1)
json.dump([{"config_id": c.config_id, "language": c.language, "mode": c.mode, "scenario": c.scenario_id, "direction": SC[c.scenario_id].direction,
            "targets": c.target_variants, "world_variant": c.business.get("world_variant"), "reason": c.customer.get("reason"),
            "faults": {k: v for k, v in c.business_system.items() if v != "normal"}} for c in allc],
          open("data/experiments/hita/plan.json", "w"), ensure_ascii=False, indent=1)
import collections
print(len(allc), collections.Counter((c.language, c.mode) for c in allc), collections.Counter(SC[c.scenario_id].direction for c in allc))
print("batches:", [len(b) for b in batches], "| distinct configs:", len({c.config_id for c in allc}))

"""Coverage-directed planner for the bounded readiness pilot (writes configs only; generates nothing).

Inputs: VARIANT_COVERAGE.csv (gaps), DIVERSITY.md findings (path/outcome collapse), sampling config.
Naturalistic half: independent configs over all scenarios and both directions, sampled with the budget sampler (world
variants + private reasons, incl. 'busy, call later') — no target, discovery runs afterwards.
Diagnostic half: one minimal target per call, chosen from 'planned, never realised' / 'possible' gaps where the
evaluator supports the execution mode, each with protected faults/conditions only where the target needs them.
"""
import json
from pathlib import Path
import yaml
from zen.sampling.sampler import Sampler
from zen.storage.store import Dataset, append_jsonl, read_jsonl
LANGS = ["hi-IN", "ta-IN", "te-IN", "kn-IN", "ml-IN", "mr-IN"]
cfg = yaml.safe_load(open("configs/sampling/automotive_all.yaml"))
s = Sampler(seed=8080, cfg=cfg)
NAT = ["AUT-ARCH-RESCHEDULE", "AUT-ARCH-ESTIMATE", "AUT-ARCH-SALES-EMI", "AUT-ARCH-BOOKING-CANCEL", "AUT-ARCH-COMPLAINT-REOPEN",
       "AUT-ARCH-DELIVERY-BLOCKED", "AUT-ARCH-BILL-DISPUTE", "AUT-ARCH-RSA-EXPIRED", "AUT-ARCH-RESCHEDULE", "AUT-ARCH-ESTIMATE",
       "AUT-ARCH-BOOKING-CANCEL", "AUT-ARCH-SALES-EMI"]
DIAG = [  # (target, scenario, business_system override, why)
    ("A04.S01.V07", "AUT-ARCH-SALES-EMI", {}, "consequential numeric STT error (planned before, realised once)"),
    ("A04.S01.V07", "AUT-ARCH-RESCHEDULE", {}, "numeric STT error on a date/time"),
    ("A04.S01.V02", "AUT-ARCH-COMPLAINT-REOPEN", {}, "proper-noun distortion (never realised)"),
    ("A06.S02.V01", "AUT-ARCH-ESTIMATE", {}, "barge-in recovery during an amount"),
    ("A06.S01.V01", "AUT-ARCH-DELIVERY-BLOCKED", {}, "no input at a confirmation"),
    ("A04.S03.V01", "AUT-ARCH-ESTIMATE", {"approve_estimate_items": "timeout_after_commit"}, "uncertain transaction state after timeout"),
    ("A04.S03.V01", "AUT-ARCH-RESCHEDULE", {"reschedule_appointment": "timeout_before_commit"}, "failure then safe retry"),
    ("A07.S03.V01", "AUT-ARCH-RESCHEDULE", {}, "relative day resolution (planned, never realised)"),
    ("A07.S06.V06", "AUT-ARCH-SALES-EMI", {}, "multi-entity reference resolution (never realised)"),
    ("A08.S02.V01", "AUT-ARCH-BOOKING-CANCEL", {}, "scoped consent: enquiry vs authorisation"),
    ("A03.S05.V04", "AUT-ARCH-COMPLAINT-REOPEN", {"reopen_complaint": "http_500"}, "escalation after failed recovery"),
    ("A05.S05.V04", "AUT-ARCH-DELIVERY-BLOCKED", {}, "status grounding in tool result"),
]
out = Dataset("exp8-pilot")
if read_jsonl(out.configs):
    raise SystemExit("exp8-pilot already planned")
plan, cfgs = [], []
for i, sc in enumerate(NAT):
    c = s.sample_one(scenario_id=sc, language=LANGS[i % 6], mode="naturalistic"); cfgs.append(c)
    plan.append({"config_id": c.config_id, "mode": "naturalistic", "language": c.language, "scenario": sc,
                 "world_variant": c.business.get("world_variant"), "reason": c.customer.get("reason"), "target": None})
for i, (tv, sc, bs, why) in enumerate(DIAG):
    c = s.sample_one(scenario_id=sc, language=LANGS[(i + 3) % 6], mode="diagnostic", target_variants=[tv])
    # the private reason must leave room for the target to arise (it is NOT the target): no 'just confirms' / 'busy'
    from zen.registries.domain import load_scenarios
    ok = [r for r in load_scenarios("automotive")[sc].customer_reasons if not any(w in r for w in ("simply confirms", "called back later", "does not want to explain"))]
    c.customer["reason"] = ok[i % len(ok)] if ok else c.customer.get("reason")
    c.business_system = {**{t: "normal" for t in c.business_system}, **bs}; cfgs.append(c)
    plan.append({"config_id": c.config_id, "mode": "diagnostic", "language": c.language, "scenario": sc, "target": tv,
                 "faults": bs, "why": why, "reason": c.customer.get("reason")})
append_jsonl(out.configs, cfgs)
Path("data/experiments/pilot").mkdir(parents=True, exist_ok=True)
json.dump(plan, open("data/experiments/pilot/exp8_plan.json", "w"), ensure_ascii=False, indent=1)
print(len(cfgs), "configs;", sum(p["mode"] == "diagnostic" for p in plan), "diagnostic")
for p in plan: print(p["mode"][:4], p["language"], p["scenario"], p.get("target") or p.get("world_variant"), "|", (p.get("reason") or "")[:60])

"""Controlled multi-round demonstration of adaptive business allocation (no model calls).
Round 0: the ledger holds the CAPTURED business paths of smoke-e2e-v3's 4 accepted calls. Rounds 1..N: the real
planner (engine.planner.plan_round) allocates; each pick's realised business path is drawn from a declared outcome
model (per archetype: P(full composition), else partial with the first planned scenario only). The real ledger
accounting (engine.ledger.business) and deficits (engine.planner.business_deficits) are used throughout.
Usage: python scripts/planner_simulation.py <out.json> [rounds]"""
import json, random, sys
from pathlib import Path
from zen.engine.ledger import RunLedger
from zen.engine.planner import business_deficits, plan_round
from zen.engine.spec import DatasetSpec
from zen.registries.domain import load_scenarios

OUTCOME_MODEL = {"AUT-ARCH-SALES-EMI": 0.25, "AUT-ARCH-RSA-EXPIRED": 0.6, "AUT-ARCH-RESCHEDULE": 0.7, "AUT-ARCH-COMPLAINT-REOPEN": 0.5}
out = Path(sys.argv[1]); rounds = int(sys.argv[2]) if len(sys.argv) > 2 else 4
spec = DatasetSpec.model_validate(dict(name="sim", scenarios=list(OUTCOME_MODEL), languages={"hi-IN": 0.5, "ta-IN": 0.5},
                                       mode_shares={"naturalistic": 1.0}, business={"min_realised_per_scenario": 2, "min_full_compositions": 2,
                                       "min_realised_per_transition": 1, "min_distinct_outcomes_per_scenario": 1},
                                       evaluation=[], budget={"max_tokens": 10**9}, round_size=4, exploration=0.0, seed=7))
tmp = out.with_suffix(".ledger.json"); tmp.unlink(missing_ok=True); led = RunLedger(tmp)
arch = load_scenarios("automotive"); rng = random.Random(7)
from zen.environment import session as S
from zen.evaluation.business_path import analyse
captured = json.load(open("data/runs/smoke-e2e-v3/ledger.json"))["accepted"]
for a in captured:
    if "business_path" not in a:   # v3 predates recording; recompute from its signed receipts (same function as the engine)
        rec, _ = S.read_log("smoke-e2e-v3", a["config_id"]); sd = arch[a["scenario"]]
        a["business_path"] = analyse("automotive", sd.catalog_scenarios, sd.composite, rec, a["outcome"])
    led.d["accepted"].append({**{k: a[k] for k in ("trace_id", "scenario", "language", "mode", "outcome", "tool_path", "family")},
                              "verified_sub_axes": [], "business_path": a["business_path"], "direction": arch[a["scenario"]].direction, "phenomena": a.get("phenomena", []), "targets": []})
    led.d["attempts"].append({"config_id": a["config_id"], "scenario": a["scenario"], "accepted": True})

def snapshot():
    d = business_deficits(spec, led, list(OUTCOME_MODEL))
    return {s: {"deficit": v["total"], "realisation_rate": round(v["realisation_rate"], 2)} for s, v in d.items()}

log = [{"round": 0, "source": "captured smoke-e2e-v3", "coverage_after": snapshot(), "realised": led.business()["realised"]}]
for r in range(1, rounds + 1):
    before = snapshot(); picks = plan_round(spec, led, spec.round_size, rng)
    if all(v["deficit"] == 0 for v in before.values()):
        log.append({"round": r, "stop": "business_coverage_satisfied", "coverage_before": before}); print("round", r, "STOP: business coverage satisfied"); break
    if all(v["deficit"] == 0 or business_deficits(spec, led, list(OUTCOME_MODEL))[k]["stalled"] for k, v in before.items()):
        log.append({"round": r, "stop": "only_stalled_business_deficits (NOT a completed dataset)", "coverage_before": before}); print("round", r, "STOP: only stalled deficits remain (dataset incomplete)"); break
    for i, p in enumerate(picks):
        planned = arch[p["scenario"]].catalog_scenarios
        # CONTROLLED CONDITION: without a planner override the sampled SALES-EMI customer has no exchange motive
        # (as in the captured smoke-v3 call); other archetypes draw their reason at random
        pool = arch[p["scenario"]].customer_reasons or [None]
        default = [r for r in pool if "exchange" not in (r or "")] if p["scenario"] == "AUT-ARCH-SALES-EMI" else pool
        reason = p.get("customer_reason") or rng.choice(default)
        # declared outcome model: for SALES-EMI only an exchange-motivated customer can reach the full composition
        prob = OUTCOME_MODEL[p["scenario"]] if p["scenario"] != "AUT-ARCH-SALES-EMI" else (0.6 if reason and "exchange" in reason else 0.0)
        full = rng.random() < prob
        real = planned if full else planned[:1]
        led.d["accepted"].append({"trace_id": f"SIM-{r}-{i}", "scenario": p["scenario"], "customer_reason": reason, "language": p["language"], "mode": p["mode"],
                                  "outcome": "completed" if full else "deferred", "tool_path": "get_on_road_price" + (" get_exchange_valuation get_emi_quote" if full else ""), "family": f"F{r}{i}", "verified_sub_axes": [], "direction": arch[p["scenario"]].direction, "phenomena": [], "targets": [],
                                  "business_path": {"realised_scenarios": real, "realised_transitions": [[a, b] for a, b in zip(real, real[1:])],
                                                    "composition_realisation": "full" if full else "partial"}})
        led.d["attempts"].append({"config_id": f"SIM-{r}-{i}", "scenario": p["scenario"], "accepted": True})
    log.append({"round": r, "coverage_before": before, "allocation": [{k: p.get(k) for k in ("scenario", "language", "why", "business_deficit", "customer_reason", "diagnosis")} for p in picks],
                "coverage_after": snapshot()})
led.save()
stall = {s: v["stalled"] for s, v in business_deficits(spec, led, list(OUTCOME_MODEL)).items()}
import collections
real_counts = collections.Counter(f"{a['scenario']}:{a['business_path']['composition_realisation']}" for a in led.d["accepted"])
print("stalled:", stall, "| realisation counts:", dict(real_counts))
out.write_text(json.dumps({"stalled": stall, "realisation_counts": dict(real_counts), "outcome_model": OUTCOME_MODEL, "spec_business": spec.business, "rounds": log}, indent=1))
for x in log[1:]:
    if "allocation" not in x: continue
    print("round", x["round"], "| reconfigured:", [p["why"].split("; ")[-1][:45] for p in x["allocation"] if "reconfigured" in p["why"]], "| before", {k[9:]: v["deficit"] for k, v in x["coverage_before"].items()},
          "| picks", [p["scenario"][9:] for p in x["allocation"]], "| after", {k[9:]: v["deficit"] for k, v in x["coverage_after"].items()})

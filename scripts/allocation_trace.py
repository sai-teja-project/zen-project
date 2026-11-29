"""Reconstruct the planner's score decomposition at the start of each round of a finished run (analysis only).
For every scenario: acceptance factor acc_p, business term bdef, evaluation gain (sum over open deficits of deficit x
empirical realisation probability p(s,t)), and the top contributing deficits -- the quantities plan_round multiplies
to rank candidates. Uses the ledger's accepted/attempt lists truncated to what existed before the round.
Usage: python scripts/allocation_trace.py <run> <spec.yaml>"""
import copy, json, sys
from pathlib import Path

from zen.engine import planner as P
from zen.engine.ledger import RunLedger
from zen.engine.spec import load_spec

run, spec_path = sys.argv[1], sys.argv[2]
spec = load_spec(spec_path)
full = json.load(open(Path("data/runs") / run / "ledger.json"))
om = P.opportunity_map(spec.industry); feas = P.feasibility(spec); scs = P.scenarios_of(spec)
out = []
for r in range(1, full["rounds"] + 1):
    led = RunLedger.__new__(RunLedger); led.d = copy.deepcopy(full)
    n = spec.round_size * (r - 1)
    led.d["accepted"] = full["accepted"][:n]
    ids = {a["trace_id"] for a in led.d["accepted"]}
    led.d["attempts"] = [a for a in full["attempts"] if a.get("trace_id") in ids] if isinstance(full["attempts"], list) else []
    y = led.yields(); bus = led.business(); defs = P.deficits(spec, led, feas); bdefs = P.business_deficits(spec, led, scs)
    rows = {}
    for s in scs:
        acc_p = (y["accepted"][s] + 1) / (y["attempts"][s] + 2)
        bdef = (0 if bdefs[s]["stalled"] else bdefs[s]["total"] * bdefs[s]["realisation_rate"]) + \
               max(0, spec.business.get("min_distinct_outcomes_per_scenario", 1) - len(bus["outcomes_per_scenario"].get(s, [])))
        contrib = []
        for (t, tl), dv in defs.items():
            prior = om[t]["compatible"][s]["prior"]
            p = (prior * P.K + y["realised"][(s, t)]) / (P.K + y["accepted"][s])
            contrib.append((round(dv * p, 3), t, tl, round(prior, 2), y["realised"][(s, t)]))
        contrib.sort(reverse=True)
        gain = sum(c[0] for c in contrib if c[2] is None)
        rows[s] = {"calls_so_far": y["accepted"][s], "acc_p": round(acc_p, 2), "business_term": round(bdef, 2),
                   "business_deficit_total": bdefs[s]["total"], "realisation_rate": round(bdefs[s]["realisation_rate"], 2),
                   "stalled": bdefs[s]["stalled"], "evaluation_gain": round(gain, 2),
                   "score_excl_language": round((gain + bdef) * acc_p, 2),
                   "top_gain_terms (dv*p, sub_axis, lang, prior, realised_so_far)": contrib[:5]}
    out.append({"round": r, "accepted_before": n, "open_deficits": {f"{t}|{tl}": round(v, 2) for (t, tl), v in defs.items() if v > 0},
                "scenarios": rows})
dst = Path("data/runs") / run / "export" / "ALLOCATION_TRACE.json"
dst.write_text(json.dumps(out, indent=1, default=str))
for r in out:
    print("ROUND", r["round"], "open deficits", r["open_deficits"])
    for s, v in r["scenarios"].items():
        print(f"  {s:28s} calls={v['calls_so_far']} acc_p={v['acc_p']} bus={v['business_term']} (deficit {v['business_deficit_total']} x rr {v['realisation_rate']}) gain={v['evaluation_gain']} score~{v['score_excl_language']}")
        print("     ", v["top_gain_terms (dv*p, sub_axis, lang, prior, realised_so_far)"][:3])

"""Price the screening re-run from the stored ledgers (₹0). Usage: screen_price.py <screen run> [--cap 12]. Every assumption is printed with its value.

Per (setting, language) the observed generation cost per call of phase 1 is the base; adjustments (all stated):
- audit on every call: calls whose audit did not run get the mean audit cost per audited call (observed);
- longer calls: a call that hit the legacy 12-turn cap may now run EXTRA_TURNS more turns at its own cost per turn;
- tightener at LOW: no saving assumed (conservative);
Fixed: model check (observed), adjudicator drift check for adjudicate/2 (observed GOLD-T5 figure)."""
from __future__ import annotations

import argparse
import glob
import json
import sys
from collections import defaultdict
from pathlib import Path

INR = 100.0
EXTRA_TURNS = 3
DRIFT_USD = 1.3202            # observed GOLD-T5 drift check (33 cases x 3 Opus votes + the unparseable retries)
JUDGES_REMAINING_USD = 0.5    # remaining adjudicator/auditor candidates (flash38, lite); estimated from the first candidate's observed $0.568 scaled by list price


def stats(run: Path) -> dict:
    per = defaultdict(list); audit_costs = []
    for d in sorted(glob.glob(str(run / "jobs/*"))):
        name = Path(d).name; setting, plan = name.split("__")[0], name.split("__")[1].split("__")[0]
        rows = [json.loads(l) for l in open(Path(d) / "api_ledger.jsonl") if l.strip()] if (Path(d) / "api_ledger.jsonl").exists() else []
        calls = glob.glob(str(Path(d) / "calls/*.json"))
        if not calls: continue
        c = json.load(open(calls[0])); usd = sum(r.get("cost_usd") or 0 for r in rows if "-drift-" not in str(r.get("ref")))
        a_usd = sum(r.get("cost_usd") or 0 for r in rows if r.get("stage") == "audit_gate"); audited = bool(c["side"].get("audit_runs"))
        if audited: audit_costs.append(a_usd)
        n_turns = sum(1 for e in c["trace"]["events"] if e.get("type") in ("agent_generated", "customer_speech"))
        cap_hit = any(str(n).startswith("ended_by turn_cap") for n in (c["trace"].get("provenance") or {}).get("notes") or [])
        per[(setting, c["plan"]["language"])].append({"usd": usd, "audited": audited, "turns": n_turns, "cap_hit": cap_hit})
    return {"per": per, "audit_mean": sum(audit_costs) / len(audit_costs) if audit_costs else 0.0}


def call_cost(r: dict, audit_mean: float) -> float:
    c = r["usd"] + (0.0 if r["audited"] else audit_mean)
    if r["cap_hit"] and r["turns"]: c += EXTRA_TURNS * (r["usd"] / r["turns"])
    return c


def price(run: Path, cap: float) -> dict:
    s = stats(run); spent = sum((json.loads(l).get("cost_usd") or 0) for f in glob.glob(str(run / "**/api_ledger.jsonl"), recursive=True) for l in open(f) if l.strip())
    per = {k: sum(call_cost(r, s["audit_mean"]) for r in v) / len(v) for k, v in s["per"].items()}
    settings = sorted({k[0] for k in per}); langs = ("hi-IN", "ta-IN")
    dear = sorted(settings, key=lambda x: -sum(per.get((x, l), 0) for l in langs))
    def opt(name, sel):
        usd = sum(per.get(k, 0) for k in sel); n = len(sel); fixed = DRIFT_USD + 0.05
        return {"option": name, "calls": n, "generation_usd": round(usd, 2), "fixed_usd": round(fixed, 2), "total_usd": round(usd + fixed, 2), "inr": round((usd + fixed) * INR),
                "fits_remaining_cap": (usd + fixed) <= cap - spent, "headroom_usd": round(cap - spent - usd - fixed, 2)}
    full = [(s_, l) for s_ in settings for l in langs]
    two = [x for x in dear if x != "baseline"][:2]            # the baseline is never dropped
    opts = [opt("A: all settings, hi-IN and ta-IN (20 calls)", full),
            opt("B: drop the 2 costliest settings (" + ", ".join(two) + ") (16 calls)", [k for k in full if k[0] not in two]),
            opt("C: all settings on hi-IN, baseline also on ta-IN (11 calls)", [(s_, "hi-IN") for s_ in settings] + [("baseline", "ta-IN")]),
            opt("D: baseline + 4 cheapest settings, hi-IN and ta-IN (10 calls)", [(s_, l) for s_ in (["baseline"] + [x for x in dear[::-1] if x != "baseline"][:4]) for l in langs]),
            opt("E: option A without the drift check (keep adjudicate/1 prompt: no derived-date rule in the adjudicator)", full)]
    opts[4].update(total_usd=round(opts[4]["generation_usd"] + 0.05, 2), fixed_usd=0.05, inr=round((opts[4]["generation_usd"] + 0.05) * INR)); opts[4]["fits_remaining_cap"] = opts[4]["total_usd"] <= cap - spent; opts[4]["headroom_usd"] = round(cap - spent - opts[4]["total_usd"], 2)
    return {"cap_usd": cap, "spent_so_far_usd": round(spent, 3), "remaining_usd": round(cap - spent, 3), "assumptions": {"audit_mean_usd_per_audited_call": round(s["audit_mean"], 4), "extra_turns_for_calls_that_hit_the_legacy_cap": EXTRA_TURNS,
            "tightener_saving_assumed": 0, "drift_check_usd_observed_gold_t5": DRIFT_USD, "model_check_usd": 0.05, "judges_remaining_usd_not_in_options": JUDGES_REMAINING_USD},
            "per_call_usd": {f"{k[0]}/{k[1]}": round(v, 3) for k, v in sorted(per.items())}, "options": opts}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("run"); ap.add_argument("--cap", type=float, default=12.0); a = ap.parse_args()
    print(json.dumps(price(Path(a.run).expanduser(), a.cap), indent=1))

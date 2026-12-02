"""cost-breakdown/1 (owner 2026-12-01, cost optimisation step 1; read-only, no calls). From api_ledger.jsonl rows only.

input_tokens INCLUDES cached tokens (all adapters); output_tokens INCLUDES reasoning. Prices are the configured profile prices
(several are ASSUMED; see profiles.yaml). Usage: cost_breakdown.py <run_dir> [<run_dir> ...] [--calls <run_dir>/calls] [--out f.json]"""
from __future__ import annotations

import argparse
import collections
import glob
import json
from pathlib import Path

REF2 = Path(__file__).resolve().parents[1] / "registries/linguistic/production_aggregates/ref2_reference_v2.json"
KEYS = ("input_tokens", "cached_tokens", "cache_write_tokens", "output_tokens", "reasoning_tokens", "cost_usd")


def component(r: dict) -> str:
    st, ref = r.get("stage") or "", str(r.get("ref") or "")
    if st == "adjudicate": return "drift_check" if "-drift-" in ref else "adjudication"
    return {"v3_caller": "caller", "v3_agent": "agent", "v3_tighten": "tightener", "storyline_planner": "planner", "audit_gate": "audit",
            "canary": "canary", "meta_author": "authoring", "meta_reviewer": "review", "meta_reviewer2": "review_second"}.get(st, st or "other")


def ledgers(root: Path) -> list[dict]:
    return [json.loads(l) for f in glob.glob(str(root / "**/api_ledger.jsonl"), recursive=True) for l in open(f) if l.strip()]


def breakdown(rows: list[dict]) -> dict:
    out: dict = {}
    for r in rows:
        c = out.setdefault(component(r), collections.Counter())
        c["requests"] += 1; c["retried_requests"] += 1 if (r.get("retry_index") or 0) > 0 else 0
        for k in KEYS: c[k] += r.get(k) or 0
    for c in out.values():
        c["cost_usd"] = round(c["cost_usd"], 4)
        c["cache_hit_rate"] = round(c["cached_tokens"] / c["input_tokens"], 3) if c["input_tokens"] else 0.0
    return {k: dict(v) for k, v in sorted(out.items(), key=lambda kv: -kv[1]["cost_usd"])}


def call_stats(calls_dir: Path) -> dict:
    per = []
    for f in sorted(glob.glob(str(calls_dir / "*.json"))):
        d = json.load(open(f)); ev = (d.get("trace") or {}).get("events") or []; side = d.get("side") or {}
        caller = sum(1 for e in ev if e.get("type") == "customer_speech" and (e.get("reference_text") or "").strip())
        agent = sum(1 for e in ev if e.get("type") == "agent_generated" and (e.get("raw_text") or "").strip())
        per.append({"call": d["plan"]["plan_id"], "language": (d.get("trace") or {}).get("language"), "caller_turns": caller, "agent_turns": agent,
                    "turns": caller + agent, "rejected_attempts": len(side.get("turn_attempts") or []) + len(side.get("caller_attempts") or [])})
    if not per: return {}
    med = lambda xs: sorted(xs)[len(xs) // 2]
    ref = json.loads(REF2.read_text())["reference"]
    prod = {lang: {"median": ref[lang]["stats"]["call_length_turns.median"]["value"], "p90": ref[lang]["stats"]["call_length_turns.p90"]["value"],
                   "slice": ref[lang]["stats"]["call_length_turns.median"]["source_slice"]} for lang in ("hi", "ta")}
    return {"calls": len(per), "turns_median": med([p["turns"] for p in per]), "turns_max": max(p["turns"] for p in per),
            "rejected_attempts_total": sum(p["rejected_attempts"] for p in per),
            "rejected_attempts_per_call": round(sum(p["rejected_attempts"] for p in per) / len(per), 2),
            "production_call_length_turns": prod, "per_call": per}


def main() -> None:
    ap = argparse.ArgumentParser(); ap.add_argument("roots", nargs="+"); ap.add_argument("--calls"); ap.add_argument("--out"); a = ap.parse_args()
    rows = [r for root in a.roots for r in ledgers(Path(root).expanduser())]
    res = {"roots": [r.replace(str(Path.home()), "~") for r in a.roots], "requests": len(rows),
           "total_usd": round(sum(r.get("cost_usd") or 0 for r in rows), 4), "components": breakdown(rows)}
    if a.calls: res["calls"] = call_stats(Path(a.calls).expanduser())
    if a.out: Path(a.out).write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "calls"}, indent=1))
    if a.calls: print(json.dumps({k: v for k, v in res["calls"].items() if k != "per_call"}))


if __name__ == "__main__":
    main()

"""Method-wise request, token and expenditure accounting for a screening run (POC). Writes <run>/COST_BREAKDOWN.json.
Attribution: request refs name situation and method; requests without a ref (recognition realiser, semantic review)
inherit the call of the preceding request (calls run strictly sequentially). Token categories are DISJOINT:
fresh_input = input - cached_read - cache_write; reasoning is INSIDE output (reported, never added).
Cost basis per request: proxy-reported cost when the proxy returns one (Gemini route); otherwise computed from the
configured profile prices (Sonnet route: the proxy returns no cost) -> labelled "estimate_configured_price".
Neither is provider billing; actual invoices were not available.
Usage: python scripts/cost_breakdown_legacy.py <run_dir> [<run_dir> ...]"""
import collections, json, re, sys
from pathlib import Path

import yaml

PROFILES = yaml.safe_load(Path(__file__).resolve().parents[1].joinpath("configs/providers/profiles.yaml").read_text())["profiles"]
CATEGORY = {"situation_synthesis": "01 situation construction", "single_author": "02 single-author generation",
            "customer_turn": "03 customer simulation", "agent_turn": "04 reference-agent simulation",
            "recognition_realisation": "05 recognition realisation", "customer_listen": "06 playback / turn-taking decisions",
            "director": "07 director decisions", "logic_review": "09 semantic validity review", "discovery": "10 evaluation opportunity discovery",
            "mutation_generation": "11 measurement qualification", "judge": "11 measurement qualification",
            "assertion_repair": "11 measurement qualification"}
ALL_CATS = ["01 situation construction", "02 single-author generation", "03 customer simulation", "04 reference-agent simulation",
            "05 recognition realisation", "06 playback / turn-taking decisions", "07 director decisions",
            "08 structural validation (deterministic, no inference)", "09 semantic validity review",
            "10 evaluation opportunity discovery", "11 measurement qualification", "12 failed attempts and retries"]


def price(profile):
    return (PROFILES.get(profile) or {}).get("pricing") or {}


def attribute(rows):
    cur = ("?", "?")
    for r in rows:
        ref = str(r.get("ref") or "")
        m = re.match(r"(SIT-[A-Z]+-\d+)-(A|B|C)-", ref) or re.match(r"(SIT-[A-Z]+-\d+)-(dir)-", ref)
        if m:
            cur = (m.group(1), "C" if m.group(2) == "dir" else m.group(2))
        r["_call"] = cur
    return rows


def analyse(run: Path) -> dict:
    rows = attribute([json.loads(l) for l in open(run / "api_ledger.jsonl")])
    man = json.loads((run / "MANIFEST.json").read_text())
    agg = lambda: collections.Counter()
    by = collections.defaultdict(agg)
    for r in rows:
        sit, meth = r["_call"]; stage = r["stage"]; cat = CATEGORY.get(stage, "other: " + stage)
        if r.get("finish") == "error" or (r.get("attempt") or 1) > 1:
            cat = "12 failed attempts and retries"
        inp, cr, cw = r.get("input_tokens") or 0, r.get("cached_tokens") or 0, r.get("cache_write_tokens") or 0
        proxy = (r.get("identity") or {}).get("proxy_cost_usd")
        cost = proxy if proxy is not None else (r.get("cost_usd") or 0.0)
        for key in [("method", meth), ("situation", sit), ("role", stage), ("category", cat), ("cell", f"{sit}/{meth}"),
                    ("method_category", f"{meth}|{cat}"), ("total", "all")]:
            c = by[key]
            c["requests"] += 1; c["successful"] += r.get("finish") not in ("error",); c["failed"] += r.get("finish") == "error"
            c["retries"] += (r.get("attempt") or 1) > 1
            c["fresh_input"] += max(0, inp - cr - cw); c["cached_read"] += cr; c["cache_write"] += cw
            c["output"] += r.get("output_tokens") or 0; c["reasoning_inside_output"] += r.get("reasoning_tokens") or 0
            c["latency_ms"] += r.get("latency_ms") or 0
            c["usd_x1e6"] += int(cost * 1e6); c["proxy_reported_requests"] += proxy is not None
    blocked = sum(sum(1 for x in json.loads((run / c["file"]).read_text()).get("privacy_log", []) if x.get("blocked")) for c in man["calls"])
    out = {k[0] + ":" + k[1]: {**{x: v for x, v in c.items() if x != "usd_x1e6"}, "usd": round(c["usd_x1e6"] / 1e6, 4)} for k, c in by.items()}
    tot = out["total:all"]
    # reconciliation: recompute every Sonnet request from tokens x configured price and compare with the ledger
    recomputed = 0.0
    for r in rows:
        p = price(r["profile"]); proxy = (r.get("identity") or {}).get("proxy_cost_usd")
        if proxy is not None:
            recomputed += proxy; continue
        inp, cr, cw = r.get("input_tokens") or 0, r.get("cached_tokens") or 0, r.get("cache_write_tokens") or 0
        recomputed += (max(0, inp - cr - cw) * p.get("input_per_mtok", 0) + cr * p.get("cached_input_per_mtok", 0) +
                       cw * p.get("cache_write_per_mtok", 0) + (r.get("output_tokens") or 0) * p.get("output_per_mtok", 0)) / 1e6
    calls = {f"{c['situation']}/{c['method']}/a{c['attempt']}": {"status": c["status"], "accepted_auto": (c.get("automated_acceptance") or {}).get("accepted")}
             for c in man["calls"]}
    return {"run": run.name, "requests": tot["requests"], "blocked_requests_not_sent": blocked,
            "cost_basis": {"sonnet": "estimate_configured_price (proxy returns no cost; profile prices: " + json.dumps(price("litellm-sonnet")) + ")",
                           "gemini": "proxy_reported"},
            "reconciliation": {"ledger_total_usd": tot["usd"], "recomputed_from_tokens_usd": round(recomputed, 4),
                               "difference_usd": round(tot["usd"] - recomputed, 4)},
            "unmeasured_categories": [c for c in ALL_CATS if f"category:{c}" not in out and not c.startswith("08")],
            "calls": calls, "breakdown": out}


if __name__ == "__main__":
    res = [analyse(Path(p)) for p in sys.argv[1:]]
    for r in res:
        (Path(sys.argv[1 + res.index(r)]) / "COST_BREAKDOWN.json").write_text(json.dumps(r, indent=1))
        print("==", r["run"], "requests", r["requests"], "blocked", r["blocked_requests_not_sent"], r["reconciliation"])
        for k, v in sorted(r["breakdown"].items()):
            if k.startswith(("method:", "category:")):
                print(f"  {k:55s} req {v['requests']:4d} fresh {v['fresh_input']:8d} cached {v['cached_read']:8d} write {v['cache_write']:7d} out {v['output']:6d} (reason {v['reasoning_inside_output']:6d}) ${v['usd']:.3f} {v['latency_ms']/1000:.0f}s")
        print("  unmeasured:", r["unmeasured_categories"])

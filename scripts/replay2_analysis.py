"""Summarise a replay2 stage: per configuration and role -> turn shape, integrity, both judges (self-preference shown),
paired wins, served models, cost. Usage: python scripts/replay2_analysis.py <replay2_dir> <stage>"""
import collections, json, statistics as st, sys
from pathlib import Path

d, stage = Path(sys.argv[1]), sys.argv[2]
rows = [json.loads(l) for l in (d / "results.jsonl").read_text().splitlines() if l.strip()]
rows = [r for r in rows if r["stage"] == stage]
out = {}
for role in ("customer", "agent"):
    rr = [r for r in rows if r["role"] == role]
    if not rr:
        continue
    confs = list(rr[0]["outputs"])
    res = {}
    for c in confs:
        w = [r["outputs"][c]["metrics"]["words"] for r in rr]
        jd = {}
        for jn in ("gemini", "sonnet"):
            js = [next((j for j in r["judges"] if j["judge"] == jn), None) for r in rr]
            js = [j for j in js if j and j["ranking"]]
            ranks = [j["ranking"].index(c) + 1 for j in js if c in j["ranking"]]
            sc = [j["scores"].get(c) or {} for j in js]
            keys = [k for k in ("relevance", "rhythm", "length_fit", "pacing", "expression", "agency", "business_integrity") if any(isinstance(s.get(k), (int, float)) for s in sc)]
            jd[jn] = {"mean_rank": round(st.mean(ranks), 2) if ranks else None, "first": sum(1 for j in js if j["ranking"][0] == c),
                      "scores": {k: round(st.mean([s[k] for s in sc if isinstance(s.get(k), (int, float))]), 2) for k in keys}}
        m = {"n": len(w), "median_words": st.median(w), "p90": sorted(w)[int(.9 * (len(w) - 1))], "share_le3": round(sum(1 for x in w if 0 < x <= 3) / len(w), 3),
             "served": dict(collections.Counter(r["outputs"][c]["served_model"] for r in rr)), "judges": jd}
        if role == "customer":
            m.update({"invalid": sum(not r["outputs"][c]["metrics"]["valid"] for r in rr), "markup": sum(r["outputs"][c]["metrics"]["markup"] for r in rr),
                      "latin_script": sum(r["outputs"][c]["metrics"]["script"] == "latin" for r in rr),
                      "numbers_unknown_to_customer": sum(bool(r["outputs"][c]["metrics"]["numbers_not_known_to_customer"]) for r in rr),
                      "questions_median": st.median([r["outputs"][c]["metrics"]["questions"] for r in rr])})
        else:
            m.update({"tool_call_instead": sum(not r["outputs"][c]["metrics"]["spoke"] for r in rr),
                      "tool_calls": [t for r in rr for t in r["outputs"][c]["metrics"]["tool_calls"]][:6],
                      "numbers_not_in_context": sum(bool(r["outputs"][c]["metrics"]["numbers_not_in_context"]) for r in rr),
                      "latin_script": sum(r["outputs"][c]["metrics"]["script"] == "latin" for r in rr), "tool_name_leak": sum(r["outputs"][c]["metrics"]["tool_name_leak"] for r in rr)})
        res[c] = m
    out[role] = res
    orig = [len((r["original_v3"] or "").split()) for r in rr]
    out[role + "_original_v3_median_words"] = st.median(orig)
led = [json.loads(l) for l in (d / "api_ledger.jsonl").read_text().splitlines() if l.strip()]
cost = collections.defaultdict(lambda: collections.Counter())
for r in led:
    if (r.get("stage") or "").startswith(("c_", "a_", "judge_")):
        k = r["stage"]; c = cost[k]; c["requests"] += 1; c["in"] += r.get("input_tokens") or 0; c["out"] += r.get("output_tokens") or 0
        c["usd_u"] += int(1e6 * (r.get("cost_usd") or 0))
out["cost_all_stages"] = {k: {"requests": v["requests"], "in": v["in"], "out": v["out"], "usd": round(v["usd_u"] / 1e6, 4)} for k, v in sorted(cost.items())}
(d / f"ANALYSIS_{stage}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for role in ("customer", "agent"):
    if role not in out:
        continue
    print("==", role, "original V3 median", out[role + "_original_v3_median_words"])
    for c, m in out[role].items():
        print(f"  {c:18} med {m['median_words']:5} p90 {m['p90']:4} le3 {m['share_le3']}  judgeG {m['judges']['gemini']['mean_rank']} judgeS {m['judges']['sonnet']['mean_rank']} served {list(m['served'])}",
              {k: m[k] for k in m if k in ("invalid", "latin_script", "numbers_unknown_to_customer", "tool_call_instead", "numbers_not_in_context", "tool_name_leak")})
        print("       G", m["judges"]["gemini"]["scores"]); print("       S", m["judges"]["sonnet"]["scores"])

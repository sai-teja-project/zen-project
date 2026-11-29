"""Aggregate the realisation replay: per mechanism and role -> turn shape, integrity, blind-judge scores, paired
wins vs R0, requests, tokens, cost. Usage: python scripts/replay_analysis.py <replay_dir>"""
import collections, json, statistics as st, sys
from pathlib import Path

d = Path(sys.argv[1])
rows = [json.loads(l) for l in (d / "results_incremental.jsonl").read_text().splitlines() if l.strip()]
M = ["R0", "R1", "R2", "R3"]
out = {"contexts": collections.Counter(r["role"] for r in rows), "by_role": {}, "by_label": {}}
for role in ("customer", "agent"):
    rr = [r for r in rows if r["role"] == role]
    res = {}
    for m in M:
        w = [r["metrics"][m]["words"] for r in rr if m in r["metrics"]]
        sc = [r["judge"]["scores"].get(m) or {} for r in rr]
        crit = ["relevance", "rhythm", "length_fit", "disclosure", "expression", "agency" if role == "customer" else "business_integrity"]
        res[m] = {"n": len(w), "median_words": st.median(w) if w else None, "p90_words": sorted(w)[int(.9 * (len(w) - 1))] if w else None,
                  "share_le3": round(sum(1 for x in w if 0 < x <= 3) / len(w), 3) if w else None,
                  "ranked_first": sum(1 for r in rr if (r["judge"]["ranking"] or [None])[0] == m),
                  "mean_rank": round(st.mean([r["judge"]["ranking"].index(m) + 1 for r in rr if m in (r["judge"]["ranking"] or [])]), 2) if rr else None,
                  "mean_scores": {c: round(st.mean([s[c] for s in sc if isinstance(s.get(c), (int, float))]), 2) for c in crit
                                  if any(isinstance(s.get(c), (int, float)) for s in sc)},
                  "requests_per_context": rr[0]["metrics"][m]["requests"] if rr else None}
        if role == "customer":
            res[m].update({"markup": sum(r["metrics"][m]["markup"] for r in rr), "invalid_reply": sum(not r["metrics"][m]["valid_reply"] for r in rr),
                           "new_numbers_beyond_intention": sum(bool(r["metrics"][m]["new_numbers_vs_intention_and_heard"]) for r in rr),
                           "intended_numbers_dropped": sum(bool(r["metrics"][m]["intended_numbers_dropped"]) for r in rr)})
        else:
            res[m].update({"called_tool_instead": sum(r["metrics"][m]["called_tool_instead"] for r in rr),
                           "numbers_not_in_context": sum(bool(r["metrics"][m]["numbers_not_in_context"]) for r in rr),
                           "intended_numbers_dropped": sum(bool(r["metrics"][m]["intended_numbers_dropped"]) for r in rr),
                           "tool_name_leak": sum(r["metrics"][m]["tool_name_leak"] for r in rr)})
        if m != "R0":
            res[m]["paired_vs_R0"] = {"better": sum(1 for r in rr if m in r["judge"]["ranking"] and "R0" in r["judge"]["ranking"]
                                                     and r["judge"]["ranking"].index(m) < r["judge"]["ranking"].index("R0")),
                                      "of": sum(1 for r in rr if m in r["judge"]["ranking"] and "R0" in r["judge"]["ranking"])}
    out["by_role"][role] = res
    lab = collections.defaultdict(dict)
    for r in rr:
        for m in M:
            lab[r["label"]].setdefault(m, []).append(r["metrics"][m]["words"])
    out["by_label"][role] = {k: {m: st.median(v) for m, v in mm.items()} | {"n": len(mm["R0"])} for k, mm in lab.items()}
led = [json.loads(l) for l in (d / "api_ledger.jsonl").read_text().splitlines() if l.strip()]
cost = collections.defaultdict(lambda: collections.Counter())
for r in led:
    st_ = r["stage"]
    key = {"replay_R0": "customer R0", "replay_R1": "customer R1", "replay_R2": "customer R2", "replay_R3_cog": "customer R3", "replay_R3_speech": "customer R3",
           "replay_agent_R0": "agent R0", "replay_agent_R1": "agent R1", "replay_agent_R2": "agent R2", "replay_agent_R3_cog": "agent R3",
           "replay_agent_R3_speech": "agent R3", "replay_judge": "judge"}.get(st_, st_)
    c = cost[key]
    c["requests"] += 1; c["input"] += r.get("input_tokens") or 0; c["cached"] += r.get("cached_tokens") or 0
    c["output"] += r.get("output_tokens") or 0; c["usd_micro"] += int(1e6 * (r.get("cost_usd") or 0))
out["cost"] = {k: {**{x: v for x, v in c.items() if x != "usd_micro"}, "usd": round(c["usd_micro"] / 1e6, 4)} for k, c in sorted(cost.items())}
out["total_usd"] = round(sum(v["usd"] for v in out["cost"].values()), 4)
(d / "REPLAY_ANALYSIS.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))

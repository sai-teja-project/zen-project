"""register-guidance/1 verification (aggregates only; never prints conversation text). Baseline hi10 Method C vs the same
10 situations with ZEN_REGISTER_GUIDANCE=1, against the acceptance criteria fixed in
docs/engine/METHOD_C_REGISTER_VERIFICATION_PLAN.md. Usage: register_verify_compare.py <out.json>"""
import importlib.util, json, statistics as st, sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; EXP = Path.home() / "zen_experiments"
spec = importlib.util.spec_from_file_location("apc", REPO / "scripts/author_pilot_compare.py")
src = (REPO / "scripts/author_pilot_compare.py").read_text().split("\ndef call_metrics")[1].split("\ndef ")[0]
ns = {}
exec("import re\nfrom zen.evaluation.turn_function import classify\n" + "def call_metrics" + src, ns)
call_metrics = ns["call_metrics"]
ARMS = {"baseline_hi10": ("screening-hi10-20261122", "hi10-20261122"),
        "register_on": ("screening-register-verify-20261123", "register-verify-20261123")}


def words(t): return len(t.split())


def arm(sdir, odir):
    from zen.evaluation.behaviour_contracts import provenance_report
    recs = {f.stem: json.loads(f.read_text()) for f in sorted((EXP / sdir).glob("SYN-*__C__a*.json"))}
    A, C, calls, prov = [], [], [], Counter(); unsupported = []
    for k, r in recs.items():
        if not (r.get("trace") or {}).get("events"):
            calls.append({"call": k, "status": r.get("status")}); continue
        m = call_metrics(r); A += [t for t, _ in m["agent"]]; C += m["cust"]
        p = provenance_report(r); prov.update(p["counts"])
        unsupported += [{"call": k, "tool": a["tool"], "argument": a["argument"], "value": a["value"]} for a in p["unsupported"]]
        calls.append({"call": k, "status": r.get("status"), "turns": m["turns"], "tools": m["tools"], "ended_by": m["ended_by"]})
    aw = [words(t) for t in A]; cw = [words(t) for t in C]
    el = json.loads((EXP / odir / "ELIGIBILITY.json").read_text())
    real = json.loads((EXP / odir / "REALISATION.json").read_text())
    led = json.loads((EXP / odir / "LEDGERS.json").read_text())
    des = [d for v in real.values() for d in (v["designs"] if isinstance(v["designs"], list) else v["designs"].get("designs", []))]
    il = [x for v in led.values() for x in (v.get("intentions") or [])]
    ds = EXP / odir / "downstream"
    q = sum(1 for l in open(ds / "qualified_checkpoints.jsonl") if l.strip()) if (ds / "qualified_checkpoints.jsonl").exists() else None
    fail_classes = Counter(c for v in el.values() for c in (v.get("failure_classes") or v.get("reasons") or []))
    cost = sum(json.loads(l).get("cost_usd") or 0 for p in [EXP / sdir / "api_ledger.jsonl", ds / "api_ledger.jsonl"] if p.exists() for l in open(p) if l.strip())
    return {"calls": len(recs), "realised": sum(1 for c in calls if c.get("turns")), "per_call": calls,
            "agent_turns": len(aw), "agent_median_words": st.median(aw), "agent_q_end": round(sum(t.rstrip().endswith("?") for t in A) / len(A), 3),
            "agent_gt30": round(sum(w > 30 for w in aw) / len(aw), 3), "agent_p75": sorted(aw)[3 * len(aw) // 4],
            "cust_turns": len(cw), "cust_median_words": st.median(cw), "cust_le3": round(sum(w <= 3 for w in cw) / len(cw), 3),
            "turns_per_call": st.median([c["turns"] for c in calls if c.get("turns")]),
            "tools_per_call": st.median([c["tools"] for c in calls if c.get("turns")]),
            "eligible": sum(1 for v in el.values() if v.get("eligible")), "ineligible_reasons": dict(fail_classes),
            "designs": len(des), "designs_realised": sum(1 for d in des if d.get("realised")),
            "intentions": len(il), "intentions_acted": sum(1 for x in il if x.get("acted")),
            "intentions_reached": sum(1 for x in il if x.get("reached_agent")),
            "provenance": dict(prov), "unsupported": unsupported, "qualified_items_downstream": q, "cost_usd": round(cost, 2)}


out = {k: arm(*v) for k, v in ARMS.items()}
r = out["register_on"]
out["criteria"] = {
    "agent_median_le_22": r["agent_median_words"] <= 22, "agent_q_end_le_40pct": r["agent_q_end"] <= 0.40,
    "agent_gt30_le_15pct": r["agent_gt30"] <= 0.15, "cust_median_4_to_8": 4 <= r["cust_median_words"] <= 8,
    "eligible_ge_9": r["eligible"] >= 9,
    "designs_realised_ge_baseline": r["designs_realised"] >= out["baseline_hi10"]["designs_realised"],
    "unsupported_args": len(r["unsupported"])}
out["held_out_reference"] = {k: v for k, v in json.loads((REPO / "registries/linguistic/realism_reference_automotive_v1.json").read_text()).items()
                             if k in ("agent_median_words", "cust_median_words", "cust_share_le3", "cust_answer_median")}
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
for k in ("agent_turns", "agent_median_words", "agent_q_end", "agent_gt30", "agent_p75", "cust_turns", "cust_median_words", "cust_le3",
          "turns_per_call", "tools_per_call", "eligible", "designs", "designs_realised", "intentions", "intentions_acted",
          "intentions_reached", "qualified_items_downstream", "cost_usd", "provenance", "ineligible_reasons"):
    print(f"{k:28} {str(out['baseline_hi10'][k]):30} {r[k]}")
print("criteria", out["criteria"])

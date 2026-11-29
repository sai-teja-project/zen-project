"""Conversation turn-shape and pragmatics proxies per run/method vs the production aggregate (registries/empirical).
Deterministic, text-free output (counts only). Proxies, not naturalness judgements:
 customer: median words, share <=3 words, answer-to-agent-question median, first-turn words, acknowledgement-only share
 agent: median/p90 words, multi-question share, numbers per turn (information density), repeated 4-gram share across turns
Usage: python scripts/turn_shape.py <experiments_root> <out.json> <run> [<run> ...]"""
import collections, json, re, statistics as st, sys
from pathlib import Path

root, outp, runs = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
ACK = {"हाँ", "हां", "हा", "जी", "अच्छा", "ठीक", "है", "हम्म", "ओके", "ok", "okay", "हाँजी", "जी।", "अच्छा।", "हाँ।"}
prod = json.loads((Path(__file__).parents[1] / "registries/empirical/turn_shape_2026-11-18.json").read_text())["production_sample_723_calls_multi_domain"]


def q(xs, p):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(p * len(xs)))] if xs else None


def grams(t, n=4):
    w = t.split(); return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


calls, agg = [], collections.defaultdict(lambda: collections.defaultdict(list))
for run in runs:
    for f in sorted((root / run).glob("SIT-*__*__a*.json")):
        r = json.loads(f.read_text()); ev = (r.get("trace") or {}).get("events", [])
        if not any(e["type"] in ("customer_speech", "agent_generated") for e in ev):
            continue
        seq = [(e["type"], (e.get("reference_text") if e["type"] == "customer_speech" else e.get("raw_text")) or "")
               for e in ev if e["type"] in ("customer_speech", "agent_generated") and ((e.get("reference_text") if e["type"] == "customer_speech" else e.get("raw_text")))]
        cu = [len(t.split()) for k, t in seq if k == "customer_speech"]
        ag = [t for k, t in seq if k == "agent_generated"]
        aw = [len(t.split()) for t in ag]
        ans = [len(seq[i + 1][1].split()) for i in range(len(seq) - 1) if seq[i][0] == "agent_generated" and "?" in seq[i][1] and seq[i + 1][0] == "customer_speech"]
        ack = [t for k, t in seq if k == "customer_speech" and t.split() and all(w.strip("।,.!?") in ACK for w in t.split())]
        rep, seen = 0, set()
        for t in ag:
            g = grams(t); rep += bool(g & seen); seen |= g
        m = f.stem.split("__")[1]
        c = {"run": run, "record": f.stem, "method": m, "customer_turns": len(cu), "agent_turns": len(aw),
             "cust_median": st.median(cu) if cu else None, "cust_le3": round(sum(x <= 3 for x in cu) / len(cu), 3) if cu else None,
             "cust_first": cu[0] if cu else None, "answer_to_q_median": st.median(ans) if ans else None,
             "ack_only_share": round(len(ack) / len(cu), 3) if cu else None, "agent_median": st.median(aw) if aw else None,
             "agent_p90": q(aw, .9), "agent_multi_q": round(sum(t.count("?") >= 2 for t in ag) / len(ag), 3) if ag else None,
             "agent_numbers_median": st.median([len(re.findall(r"\d[\d,]*", t)) for t in ag]) if ag else None,
             "agent_repeat_4gram_turn_share": round(rep / len(ag), 3) if ag else None,
             "barge_ins": sum(e["type"] == "tts_interrupted" for e in ev)}
        calls.append(c)
        for k, v in c.items():
            if isinstance(v, (int, float)) and v is not None and k not in ("customer_turns", "agent_turns"):
                agg[(run, m)][k].append(v)
        agg[(run, m)]["_cust_words"] += cu; agg[(run, m)]["_agent_words"] += aw
summary = {}
for (run, m), d in sorted(agg.items()):
    cw, aw = d.pop("_cust_words"), d.pop("_agent_words")
    summary[f"{run}/{m}"] = {"calls": len(d["cust_median"]), "pooled_cust_median": st.median(cw) if cw else None,
                             "pooled_cust_le3": round(sum(x <= 3 for x in cw) / len(cw), 3) if cw else None, "pooled_cust_p90": q(cw, .9),
                             "pooled_agent_median": st.median(aw) if aw else None, "pooled_agent_p90": q(aw, .9),
                             **{f"mean_{k}": round(st.mean(v), 3) for k, v in d.items() if v and k != "barge_ins"},
                             "barge_ins_total": sum(d["barge_ins"])}
out = {"production_reference": {"customer_turn_median": prod["turn_words"]["median"], "customer_share_le3": prod["turn_words"]["share_le3"],
                                "customer_p90": prod["turn_words"]["p90"], "answer_to_question_median": prod["answer_to_question_words"]["median"],
                                "first_turn_median": prod["first_turn_words"]["median"], "agent_turn_median": 15,
                                "basis": "723 production calls, 10 days, multi-domain (mostly real estate), Hindi-heavy; NOT automotive; calibration only"},
       "summary": summary, "calls": calls}
outp.write_text(json.dumps(out, indent=1)); print(json.dumps(out["production_reference"])); [print(k, v) for k, v in summary.items()]

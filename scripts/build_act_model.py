"""Empirical dialogue-act model from labelled production pairs (aggregates only; no text). Agent-balanced: each pair is
weighted 1/(pairs of its agent) so no single agent dominates. Conditioning agents -> model; validation agents -> held-out
reference statistics only. Usage: python scripts/build_act_model.py <out.json> <labels.jsonl> [...]"""
import collections, json, statistics as st, sys

rows = [json.loads(l) for f in sys.argv[2:] for l in open(f) if l.strip()]
CA = ["answer_slot", "affirm", "deny", "acknowledge", "ask_question", "give_unsolicited_info", "object_or_negotiate",
      "conditional_accept", "defer_or_hesitate", "request_repeat", "complain_or_narrate", "close", "off_topic"]


def model(rs):
    per_agent = collections.Counter(r["agent_id"] for r in rs)
    w = lambda r: 1.0 / per_agent[r["agent_id"]]
    cond = collections.defaultdict(lambda: collections.defaultdict(float)); tot = collections.defaultdict(float)
    units = collections.defaultdict(list); words = collections.defaultdict(list); unsol = collections.defaultdict(list); support = collections.defaultdict(set)
    for r in rs:
        a, c = r.get("agent_act"), r.get("customer_act")
        if not a or c not in CA:
            continue
        cond[a][c] += w(r); tot[a] += w(r); support[a].add(r["agent_id"])
        units[c].append(int(r.get("info_units") or 0)); words[c].append(r["cust_words"]); unsol[a].append(bool(r.get("unsolicited")))
    out = {"p_customer_act_given_agent_act": {a: {"n_pairs": sum(1 for r in rs if r.get("agent_act") == a), "n_agents": len(support[a]),
                                                  "dist": {c: round(v / tot[a], 3) for c, v in sorted(cond[a].items(), key=lambda x: -x[1])}} for a in cond},
           "info_units_by_customer_act": {c: {"n": len(v), "dist": {str(k): round(n / len(v), 3) for k, n in sorted(collections.Counter(min(x, 4) for x in v).items())},
                                              "median_words": st.median(words[c])} for c, v in units.items() if v},
           "p_unsolicited_given_agent_act": {a: round(sum(v) / len(v), 3) for a, v in unsol.items() if len(v) >= 10},
           "agents": len(per_agent), "pairs": len(rs)}
    return out


res = {"version": "dialogue-act-model/1", "provenance": "empirical: production call_dispositions, AI-agent calls, Gemini-annotated acts (annotation not human-validated)",
       "weighting": "agent-balanced", "conditioning": model([r for r in rows if r["split"] == "conditioning"]),
       "validation_reference": model([r for r in rows if r["split"] == "validation"]),
       "inventories": {"customer_acts": CA}}
json.dump(res, open(sys.argv[1], "w"), indent=1); c = res["conditioning"]
print("conditioning agents", c["agents"], "pairs", c["pairs"])
for a, v in sorted(c["p_customer_act_given_agent_act"].items(), key=lambda x: -x[1]["n_pairs"])[:7]:
    print(f" after {a} (n={v['n_pairs']}, agents={v['n_agents']}):", list(v["dist"].items())[:4])
for k, v in c["info_units_by_customer_act"].items():
    if v["n"] >= 20: print(f" {k}: info_units {v['dist']} median_words {v['median_words']}")

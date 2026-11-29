"""Category-1 production knowledge (aggregates only, no text): generation half vs held-out half, split by agent so no agent is in both.
Domain relevance of the sample rests on its earlier selection and is NOT independently verified here."""
import hashlib, json, statistics as st
from pathlib import Path
L = [json.loads(x) for x in (Path.home() / "zen_private_prod/auto_sample.jsonl").read_text().splitlines()]
half = lambda a: "generation" if int(hashlib.sha256(f"split1|{a}".encode()).hexdigest(), 16) % 2 == 0 else "heldout"
out = {"version": "automotive-aggregates/1", "split": "sha256 of agent id", "domain_relevance": "unverified (earlier selection, 26 agents)"}
for h in ("generation", "heldout"):
    C = [c for c in L if half(c["agent_id"]) == h and sum(m["role"] == "user" for m in c["chat_history"]) >= 4]
    u = [len(m["content"].split()) for c in C for m in c["chat_history"] if m["role"] == "user" and isinstance(m["content"], str) and m["content"].strip()]
    a = [len(m["content"].split()) for c in C for m in c["chat_history"] if m["role"] == "assistant" and isinstance(m["content"], str) and m["content"].strip()]
    q = [m["content"].strip().endswith(("?", "？")) for c in C for m in c["chat_history"] if m["role"] == "assistant" and isinstance(m["content"], str) and m["content"].strip()]
    out[h] = {"calls": len(C), "agents": len({c["agent_id"] for c in C}), "caller_median_words": st.median(u), "caller_le3": round(sum(x <= 3 for x in u) / len(u), 3), "caller_p90": sorted(u)[int(.9 * len(u))],
              "agent_median_words": st.median(a), "agent_p90": sorted(a)[int(.9 * len(a))], "agent_question_end": round(sum(q) / len(q), 3), "turns_median": st.median(len(c["chat_history"]) for c in C)}
Path("registries/empirical/automotive_aggregates_v1.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out))

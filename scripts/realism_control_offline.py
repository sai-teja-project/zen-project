"""Offline evaluation of realism-control/1 on STORED decision contexts (no record is modified). For each agent turn of the
given batches: the context the agent had (last recognised customer turn, earlier agent turns, tool result before it), the
controller's triggers, its revision and guard verdict. Writes <out>/REALISM_OFFLINE.json. Usage:
  realism_control_offline.py <out_dir> <label>=<glob> ..."""
import asyncio, json, statistics as st, sys, glob
from pathlib import Path

from zen.evaluation.turn_function import classify
from zen.providers.base import make_client
from zen.simulation import realism_control as RC


async def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    cl = make_client("litellm-sonnet", ledger_path=out / "api_ledger.jsonl", cache=False)
    res = {}
    for spec in sys.argv[2:]:
        lab, g = spec.split("=", 1); rows = []
        for f in sorted(glob.glob(g)):
            r = json.loads(Path(f).read_text()); ev = (r.get("trace") or {}).get("events") or []
            gens = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").replace("<end_call/>", "").strip()]
            for k, i in enumerate(gens):
                prev = gens[k - 1] if k else -1
                text = ev[i]["raw_text"]
                after_tool = any(ev[j]["type"] in ("tool_result", "tool_error") for j in range(prev + 1, i))
                fn = classify(text.replace("<end_call/>", ""), after_tool, k == len(gens) - 1)
                cust = next((ev[j].get("text") or "" for j in range(i - 1, -1, -1) if ev[j]["type"] == "stt_final"), "")
                earlier = [ev[j]["raw_text"] for j in gens[:k]]
                new, rec = await RC.control(text, function=fn, customer_last=cust, earlier_agent=earlier, client=cl, ref=f"offline-{Path(f).stem}-{ev[i]['id']}")
                rows.append({"call": Path(f).stem, "event": ev[i]["id"], "function": fn, "customer_last": cust, "original": text,
                             "final": new, **{k2: v for k2, v in rec.items() if k2 not in ("original",)}})
        def agg(key):
            ts = [x[key] for x in rows]
            return {"median_words": st.median(len(t.split()) for t in ts), "q_end": round(sum(t.rstrip().endswith("?") for t in ts) / len(ts), 3)}
        byf = {}
        for x in rows:
            byf.setdefault(x["function"], []).append(x)
        res[lab] = {"turns": len(rows), "triggered": sum(1 for x in rows if x["triggers"]), "revised": sum(1 for x in rows if x["decision"] == "revised"),
                    "kept_by_reviser": sum(1 for x in rows if x["decision"] == "kept (reviser: keep)"),
                    "guard_failed": sum(1 for x in rows if x["decision"] == "kept (guard failed)"),
                    "before": agg("original"), "after": agg("final"),
                    "by_function": {f: {"n": len(v), "before_median": st.median(len(x["original"].split()) for x in v),
                                        "after_median": st.median(len(x["final"].split()) for x in v),
                                        "before_q": round(sum(x["original"].rstrip().endswith("?") for x in v) / len(v), 2),
                                        "after_q": round(sum(x["final"].rstrip().endswith("?") for x in v) / len(v), 2)} for f, v in byf.items()},
                    "rows": rows}
        print(lab, {k: v for k, v in res[lab].items() if k not in ("rows", "by_function")}, flush=True)
    (out / "REALISM_OFFLINE.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print("== OFFLINE DONE", flush=True)

asyncio.run(main())

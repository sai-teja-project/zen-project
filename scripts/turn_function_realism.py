"""Agent turn-function realism (turn-function/1, 2026-11-23). The SAME deterministic classifier is applied to generated
agent turns and to good real production agent turns, so populations are comparable. Aggregates only; never prints text.
Functions (first match wins): closing, escalation, consent, tool_result, clarification, acknowledgement, simple_answer,
multi_part. Usage: turn_function_realism.py <label>=<glob> ... [--good]  -> JSON"""
import glob, json, re, statistics as st, sys
from pathlib import Path

from zen.evaluation.turn_function import classify  # noqa: E402


def turns_sim(f):
    r = json.loads(Path(f).read_text()); ev = (r.get("trace") or {}).get("events") or []
    gens = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").replace("<end_call/>", "").strip()]
    out = []
    for k, i in enumerate(gens):
        prev = gens[k - 1] if k else -1
        after_tool = any(ev[j]["type"] in ("tool_result", "tool_error") for j in range(prev + 1, i))
        out.append((ev[i]["raw_text"].replace("<end_call/>", "").strip(), after_tool, k == len(gens) - 1))
    return out


def turns_good(c):
    a = [(i, t) for i, (r, t) in enumerate(c["turns"]) if r == "agent" and t.strip()]
    return [(t, False, k == len(a) - 1) for k, (i, t) in enumerate(a)]    # production logs carry no tool events


def summarise(rows):
    by = {}
    for t, at, last in rows:
        by.setdefault(classify(t, at, last), []).append(t)
    allw = [len(t.split()) for t, _, _ in rows]
    res = {"turns": len(rows), "median_words": st.median(allw) if allw else None,
           "q_end": round(sum(t.rstrip().endswith("?") for t, _, _ in rows) / max(1, len(rows)), 3), "by_function": {}}
    for k, v in sorted(by.items()):
        w = [len(x.split()) for x in v]
        res["by_function"][k] = {"share": round(len(v) / len(rows), 3), "median_words": st.median(w), "p75_words": sorted(w)[int(0.75 * (len(w) - 1))],
                                 "q_end": round(sum(x.rstrip().endswith("?") for x in v) / len(v), 3)}
    return res


if __name__ == "__main__":
    out = {}
    for a in sys.argv[1:]:
        if a == "--good":
            G = [json.loads(l) for l in (Path.home() / "zen_private_prod/good_calls/good_calls.jsonl").read_text().splitlines() if l.strip()]
            out["good_all"] = summarise([x for c in G for x in turns_good(c)])
            auto = [c for c in G if c.get("automotive_matched")]
            if auto:
                out["good_auto"] = summarise([x for c in auto for x in turns_good(c)])
            continue
        lab, g = a.split("=", 1)
        out[lab] = summarise([x for f in sorted(glob.glob(g)) for x in turns_sim(f)])
    print(json.dumps(out, indent=1))

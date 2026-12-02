"""GOLD-T2 question-rate analysis (owner 2026-11-30; no model calls). Classifies every agent turn that ends with '?' by question kind
(question-mix/1) and turn function (turn-function/1), for GOLD-T2 and for the production good-call reference.

Production side: the same 318 good calls the agent-turn-function reference was built from (~/zen_private_prod/good_calls), restricted
to the languages the classifiers cover (hi_or_mr, ta). Read in code; ONLY counts are written (registries/linguistic/production_aggregates/
question_kinds_v1.json); no production text leaves ~/zen_private_prod or is printed.
Turn function on both sides uses after_tool=False: production logs carry no tool events (as in the reference).
Usage: question_rate_analysis.py <gold_t2_run_dir> <out.json>"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
PROD = Path.home() / "zen_private_prod/good_calls/good_calls.jsonl"
LANGS = {"hi_or_mr", "ta"}
AGG = REPO / "registries/linguistic/production_aggregates/question_kinds_v1.json"


def tally(turns_by_call):
    """turns_by_call: [[agent_text, ...], ...] -> counts by kind, by function, by (function, kind)."""
    from zen.evaluation.question_mix import kind, readback, ending_clause
    from zen.evaluation.turn_function import classify
    n = 0; q = 0; by_k = Counter(); fn_n = Counter(); fn_q = Counter(); fk = defaultdict(Counter); rb = 0; calls_with = Counter()
    for turns in turns_by_call:
        seen = set()
        for i, t in enumerate(turns):
            t = (t or "").replace("<end_call/>", "").strip()
            if not t: continue
            fn = classify(t, False, i == len(turns) - 1); n += 1; fn_n[fn] += 1
            k = kind(t)
            if k is None: continue
            q += 1; by_k[k] += 1; fn_q[fn] += 1; fk[fn][k] += 1; seen.add(k)
            if k == "missing_value" and readback(ending_clause(t)): rb += 1
        for k in seen: calls_with[k] += 1
    return {"agent_turns": n, "question_endings": q, "rate": round(q / n, 3) if n else None,
            "by_kind": {k: {"n": by_k[k], "rate_per_turn": round(by_k[k] / n, 3)} for k in by_k},
            "by_function": {f: {"turns": fn_n[f], "q_end": round(fn_q[f] / fn_n[f], 3), "by_kind": dict(fk[f])} for f in fn_n},
            "readback_in_missing_value": rb, "calls": len(turns_by_call), "calls_with_kind": dict(calls_with)}


def gold_t2(run: Path):
    from zen.engine.v3 import final_turns
    out = []
    for f in sorted((run / "calls").glob("*.json")):
        d = json.loads(f.read_text())
        out.append([x["text"] for x in final_turns(d["trace"]) if x["speaker"] == "agent"])
    return out


def production():
    out = []
    for ln in open(PROD, encoding="utf-8"):
        d = json.loads(ln)
        if d.get("language") in LANGS:
            out.append([t for sp, t in d["turns"] if sp == "agent"])
    return out


def main(run: Path, dst: Path):
    from zen.evaluation.question_mix import ORDER, VERSION
    g = tally(gold_t2(run)); p = tally(production())
    agg = {"version": "question-kinds-aggregate/1", "classifier": VERSION, "source": "good-call reference set (realism-reference/good-calls-1), "
           f"languages {sorted(LANGS)}; counts only", **p}
    AGG.write_text(json.dumps(agg, ensure_ascii=False, indent=1))
    excess = {}
    for k in ORDER:
        gr = g["by_kind"].get(k, {}).get("rate_per_turn", 0.0); pr = p["by_kind"].get(k, {}).get("rate_per_turn", 0.0)
        excess[k] = {"gold_t2": gr, "production": pr, "excess": round(gr - pr, 3)}
    tot = round(g["rate"] - p["rate"], 3)
    res = {"gold_t2": g, "production": p, "per_kind_rate_per_agent_turn": excess, "total_excess": tot,
           "share_of_excess": {k: round(v["excess"] / tot, 3) for k, v in excess.items()} if tot else {}}
    dst.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    return res


if __name__ == "__main__":
    r = main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]))
    print("GOLD-T2", r["gold_t2"]["agent_turns"], r["gold_t2"]["rate"], "| production", r["production"]["agent_turns"], r["production"]["rate"], "| excess", r["total_excess"])
    for k, v in r["per_kind_rate_per_agent_turn"].items(): print(f"{k:14s} {v['gold_t2']:.3f} {v['production']:.3f} {v['excess']:+.3f} share {r['share_of_excess'].get(k)}")

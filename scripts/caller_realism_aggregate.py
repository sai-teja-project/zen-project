"""caller_realism_v2.json from the REF-2 pool (amendment 10 bands, Hindi per-call STT mode). Counts only. ref2/2 (amendment 13b): the pool
no longer contains logged metadata blocks as caller turns. Usage: caller_realism_aggregate.py"""
import json, statistics as st, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
from zen.evaluation.ref2_rules import evaluate  # noqa: E402
from zen.simulation.stt_channel import script_of  # noqa: E402
import ref2_build as B  # noqa: E402
BK = {"1-2": (1, 2), "3-5": (3, 5), "6-10": (6, 10), "11-20": (11, 20), "21-40": (21, 40)}
pool = [json.loads(l) for l in open(B.POOL, encoding="utf-8")]
out = {"version": "caller-realism-aggregate/2", "reference": "ref2/2", "source": "REF-2 good calls (ref2-good-call/1); counts only",
       "principle": "ranges, not targets"}
for lang, dom, label in (("hi", "automotive", "hi/automotive"), ("ta", "real_estate", "ta/real_estate")):
    cs = [c for c in pool if c["language"] == lang and c["domain"] == dom]
    good = [c for c in B.stratified(cs, 200, B.SEED) if evaluate(c["turns"], c.get("duration"), c.get("outcome"))["good"]]
    w = [len(t.split()) for c in good for r, t in c["turns"] if r == "caller" and t.strip()]
    bk = {b: round(sum(1 for x in w if lo <= x <= hi) / len(w), 3) for b, (lo, hi) in BK.items()}; bk["41+"] = round(sum(1 for x in w if x > 40) / len(w), 3)
    per = []
    for c in good:
        s = [x for x in (script_of(t) for r, t in c["turns"] if r == "caller" and t.strip()) if x != "empty"]
        if s: per.append({k: sum(x == k for x in s) / len(s) for k in ("latin", "native", "mixed")} | {"n": len(s)})
    allL = [p for p in per if p["latin"] >= 0.95]; mix = [p for p in per if p["latin"] < 0.95]
    out[lang] = {"source_slice": label + " (good calls)", "n_calls": len(good), "n_caller_turns": len(w), "status": "normal" if len(good) >= 30 else "low-n",
                 "use": "generation style only (ranges, not targets)" + ("" if lang == "hi" else "; Tamil: report-only in criteria (no automotive evidence)"),
                 "caller_words": {"median": st.median(w), "p90": sorted(w)[int(.9 * (len(w) - 1))], "buckets": bk},
                 "stt_script_per_call": {"all_latin_call_share": round(len(allL) / len(per), 3),
                                         "mixed_call_turn_mix": {k: round(sum(p[k] * p["n"] for p in mix) / max(1, sum(p["n"] for p in mix)), 3) for k in ("latin", "native", "mixed")} if mix else None,
                                         "turn_weighted": {k: round(sum(p[k] * p["n"] for p in per) / sum(p["n"] for p in per), 3) for k in ("latin", "native", "mixed")}}}
(REPO / "registries/linguistic/production_aggregates/caller_realism_v2.json").write_text(json.dumps(out, indent=1))
print(json.dumps({l: {"n_calls": out[l]["n_calls"], "turns": out[l]["n_caller_turns"], "words": out[l]["caller_words"], "script": out[l]["stt_script_per_call"]} for l in ("hi", "ta")}, indent=1))

"""Item 4 (owner 2026-12-03, offline ₹0): every length instruction the caller receives, their conflicts, adherence per LENGTH note, 'driving' share. Counts only."""
import glob, json, re, sys
from collections import Counter
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments"
BANDS = {"1-2": (1, 2), "3-5": (3, 5), "6-10": (6, 10), "11-20": (11, 20), "21-40": (21, 40), "41+": (21, 40)}


def main():
    from zen.evaluation.question_mix import kind
    calls = [Path(f) for p in ("gold-t4/calls", "gold-t5/calls", "equiv-b2/run/jobs/*/calls") for f in glob.glob(str(EXP / p / "*.json"))]
    ad = Counter(); byband = {}; prev_kind_bands = {}; views = {}; n_plan = 0
    for f in calls:
        d = json.loads(f.read_text()); side = d["side"]; ev = d["trace"]["events"]; plan = side.get("caller_length_plan") or []
        cv = side.get("caller_view") or {}; views[d["plan"]["plan_id"]] = cv
        if not plan: continue
        last = {}
        for e in plan: last[e["turn"]] = e                                   # the accepted attempt of each turn is the last recorded
        ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip()]
        cust = [i for i, e in enumerate(ev) if e["type"] == "customer_speech"]
        for t, e in last.items():
            if "words" not in e: continue
            lo, hi = BANDS[e["band"]]; w = e["words"]; ok = lo <= w <= hi if e["band"] != "1-2" else w <= 2
            ad["turns"] += 1; ad["within"] += ok; ad["over"] += w > hi; ad["under"] += w < lo
            b = byband.setdefault(e["band"], Counter()); b["n"] += 1; b["within"] += ok; b["over"] += w > hi; b["under"] += w < lo; b["words_sum"] += w
            ci = int(t) - 1                                                  # customer turn index (1-based turn)
            if 0 <= ci < len(cust):
                prior = [i for i in ag if i < cust[ci]]
                if prior:
                    k = kind((ev[prior[-1]].get("raw_text") or "").replace("<end_call/>", "")) or "statement"
                    pk = prev_kind_bands.setdefault(k, Counter()); pk["n"] += 1; pk[e["band"]] += 1; pk["over2"] += (BANDS[e["band"]][0] > 2); pk["words_gt3"] += w > 3
        n_plan += 1
    drv = Counter()
    for pid, cv in views.items():
        txt = json.dumps({k: cv.get(k) for k in ("constraints", "speech_profile")}, ensure_ascii=False).lower()
        drv["views"] += 1; drv["driving"] += "driving" in txt or "on the road" in txt; drv["very_low_verbosity"] += "very low" in txt or "one short sentence" in txt
        drv["brief_call_constraint"] += bool(re.search(r"brief|short answers|in a hurry|little time", txt))
    print(json.dumps({"calls_with_length_plan": n_plan, "adherence": dict(ad), "adherence_rate": round(ad["within"] / max(ad["turns"], 1), 3),
                      "by_band": {k: {**{a: v[a] for a in ("n", "within", "over", "under")}, "mean_words": round(v["words_sum"] / v["n"], 1)} for k, v in sorted(byband.items())},
                      "planned_band_after_agent_turn_kind": {k: dict(v) for k, v in prev_kind_bands.items()}, "caller_views": dict(drv)}, indent=1))


if __name__ == "__main__":
    main()

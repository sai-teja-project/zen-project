"""Offline replay of the stored caller turns against the correctness-1 (move-conditioned) length source. The stored turns were generated under the OLD notes, so this measures how well
the old notes matched the production band of the move the agent's last turn called for, and how the actual stored word counts sit against the new bands. No model call, counts only."""
import glob, json, os, sys
from collections import Counter
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); os.environ["ZEN_PROFILE"] = "zen-v3-gold-c1"
EXP = Path.home() / "zen_experiments"
BANDS = {"1-2": (1, 2), "3-5": (3, 5), "6-10": (6, 10), "11-20": (11, 20), "21-40": (21, 40), "41+": (21, 40)}


def main():
    from zen.engine import correctness1 as C1
    c = Counter(); by = {}
    for f in [Path(x) for p in ("gold-t4/calls", "gold-t5/calls", "equiv-b2/run/jobs/*/calls") for x in glob.glob(str(EXP / p / "*.json"))]:
        d = json.loads(f.read_text()); ev = d["trace"]["events"]; lang = d["trace"]["language"]; plan = d["side"].get("caller_length_plan") or []
        ag = [i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip()]; cust = [i for i, e in enumerate(ev) if e["type"] == "customer_speech"]
        last = {e["turn"]: e for e in plan}
        for t, e in last.items():
            if "words" not in e or not (0 <= int(t) - 1 < len(cust)): continue
            prior = [i for i in ag if i < cust[int(t) - 1]]
            tg = C1.length_target(d["plan"]["plan_id"], int(t), lang, (ev[prior[-1]].get("raw_text") if prior else None)); lo, hi = BANDS[e["band"]]; w = e["words"]
            c["turns"] += 1; c["old_band_lo_above_new_p90"] += lo > tg["p90"]; c["old_band_hi_below_new_median"] += hi < tg["median"]
            c["actual_words_le_new_p90"] += w <= tg["p90"]; c["actual_words_le_new_target_x1.5"] += w <= max(2, 1.5 * tg["target"]); c["old_note_followed"] += lo <= w <= hi if e["band"] != "1-2" else w <= 2
            m = by.setdefault(tg["move"], Counter()); m["n"] += 1; m["old_lo_above_p90"] += lo > tg["p90"]; m["actual_over_p90"] += w > tg["p90"]; m["mean_target"] += tg["target"]; m["mean_actual"] += w
    out = {"turns": c["turns"], **{k: v for k, v in c.items() if k != "turns"}, "by_move": {k: {"n": v["n"], "old_band_lo_above_new_p90": v["old_lo_above_p90"], "actual_over_new_p90": v["actual_over_p90"],
           "mean_new_target": round(v["mean_target"] / v["n"], 1), "mean_actual_words": round(v["mean_actual"] / v["n"], 1)} for k, v in by.items()}}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

"""GOLD-T1 post-run (owner 2026-11-29). No model calls. Reads calls/*.json + blind/rows.json; writes SPOTLESS.json (metrics only, no
conversation text) and spotless_rescore.json ({plan: {"after": [reasons]}}) for the probe build.
Spotless = accepted under every hard per-turn gate, every end-of-call gate and BOTH blocking auditors, AND not lost in the blind check
(a call fails the blind check when the counted verdict of all judges, stable in both orders, is 'old'; tie / new / unstable pass).
Usage: gold_t1_post.py <run_dir>"""
import collections, glob, json, os, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.engine.v3_turn_gates import Q_SOFT, reference  # noqa: E402


def p90(xs):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(round(0.9 * (len(xs) - 1))))] if xs else None


def main(run: Path):
    calls = {json.load(open(f))["plan"]["plan_id"]: json.load(open(f)) for f in sorted(glob.glob(str(run / "calls/*.json")))}
    blind = {r["new"]: r for r in json.loads((run / "blind/rows.json").read_text())} if (run / "blind/rows.json").exists() else {}
    res, by_gate, fail_reason = {}, collections.Counter(), {}
    _rf = run / os.environ.get("ZEN_RESCORE_FILE", "RESCORE_FINAL.json")   # amendment 5: RESCORE_C.json for re-score (c)
    RF = json.loads(_rf.read_text()) if _rf.exists() else None
    for pid, d in calls.items():
        why = sorted((d.get("gates") or {}).keys())
        if RF:                                       # GOLD-T1b FINAL: the code re-score (s2-batch/1 + 005 fixes + audit) replaces stored gates
            r_ = RF.get(pid) or {"status": "missing"}
            why = [] if r_["status"] == "spotless" else [r_.get("first_gate") or r_["status"]]
        if not why and os.environ.get("ZEN_BLIND_REJECTS") == "1":   # blind-report-only/1 (amendment 5): the blind check is REPORTED, it
            b = blind.get(pid)                                        # no longer rejects a call (set ZEN_BLIND_REJECTS=1 for the old rule)
            if b is None: why = ["blind:not_judged"]
            elif b["winner"] == "old": why = ["blind:old_preferred"]
        res[pid] = {"after": why}
        for g in why: by_gate[g.split(":")[0] if g.startswith(("blind", )) else g] += 1
        if why: fail_reason[pid] = why[0]
    spot = sorted(p for p, v in res.items() if not v["after"])
    def agent_turns(ds):
        return [re.sub(r"<end_call\s*/>", "", t.get("text") or "").strip() for d in ds for t in (d.get("side") or {}).get("final_turns") or []
                if t.get("speaker") == "agent" and (t.get("text") or "").strip()]
    def batch(ds):
        a = agent_turns(ds); w = [len(x.split()) for x in a]
        return {"agent_turns": len(a), "median_words": sorted(w)[len(w) // 2] if w else None, "p90_words": p90(w),
                "question_end_rate": round(sum(x.endswith("?") for x in a) / len(a), 3) if a else None}
    ref = reference()
    sb = batch([calls[p] for p in spot]); ab = batch(list(calls.values()))
    retries = collections.Counter(); tight = collections.Counter(); plants = collections.Counter(); planned = collections.Counter(); turns = []
    for d in calls.values():
        for k, v in ((d.get("side") or {}).get("retries_by_gate") or {}).items(): retries[k] += v
        for k, v in ((d.get("side") or {}).get("tightener") or {}).items(): tight[k] += v
        for c in d["plan"].get("conditions") or []: plants[c["condition"].split(":")[0] + (":" + c["condition"].split(":")[1] if c["condition"].startswith("call_event") else "")] += 1
        for c in d["plan"].get("dropped_unrealised") or []: planned[c.split(":")[0]] += 1
        turns.append((d.get("side") or {}).get("agent_turns"))
    out = {"calls": len(calls), "spotless": len(spot), "spotless_ids": spot, "failures_by_gate": dict(by_gate), "first_failure": fail_reason,
           "retries_by_gate": dict(retries), "tightener": dict(tight), "plants_realised": dict(plants), "plants_dropped_unrealised": dict(planned),
           "agent_turns_per_call": turns, "batch_spotless": sb, "batch_all": ab,
           "reference": {"p90_words": ref["word_cap"], "question_end_rate": ref["q_rate"], "question_cap": Q_SOFT},
           "criteria": {"spotless_ge_9": len(spot) >= 9, "length_le_ref_p90": sb["p90_words"] is not None and sb["p90_words"] <= ref["word_cap"],
                        "question_rate_le_0.35": sb["question_end_rate"] is not None and sb["question_end_rate"] <= Q_SOFT, "fail_lt_6": len(spot) < 6},
           "blind": {k: sum(1 for p in calls if (blind.get(p) or {}).get("winner") == k) for k in ("new", "old", "tie", "unstable")}}
    (run / "SPOTLESS.json").write_text(json.dumps(out, indent=1)); (run / "spotless_rescore.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main(Path(sys.argv[1]).expanduser())

"""Price audit (owner 2026-12-04): recompute run cost from the api ledgers' token counts with the corrected price table; old = the cost the ledger recorded.
Usage: price_audit.py [--out docs/cost/PRICE_AUDIT_2026-12-04.json]. Counts and money only."""
import argparse, glob, json, os
HOME = os.path.expanduser("~"); EXP = HOME + "/zen_experiments"; INR = 96.0
TRUE = {"vertex-gemini-4-neon": (3.0, 0.15, 15.0, 0.0), "engine-claude-opus": (4.0, 0.2, 20.0, 5.0)}      # (input, cached read, output, cache write) $/Mtok; sonnet 5.5 $2/$10 unchanged
def new_usd(r):
    p = TRUE.get(r["profile"])
    if not p: return r["cost_inr"] / INR
    fresh = max(0, r["input_tokens"] - r["cached_tokens"] - r.get("cache_write_tokens", 0))
    return (fresh * p[0] + r["cached_tokens"] * p[1] + r.get("cache_write_tokens", 0) * p[3] + r["output_tokens"] * p[2]) / 1e6
def arm_of(job):  # job folder name -> arm
    return job.split("__")[0] if "__" in job else "single"
def collect(name, pattern_dirs):
    arms = {}
    for d in pattern_dirs:
        for f in glob.glob(f"{d}/**/api_ledger.jsonl", recursive=True):
            if any(x in f for x in ("canary", "turn_replay", "attempt1")): continue
            job = f.split("/jobs/")[1].split("/")[0] if "/jobs/" in f else "single"; a = arms.setdefault(arm_of(job), {"old": 0.0, "new": 0.0, "by_profile": {}})
            for l in open(f):
                r = json.loads(l)
                if r.get("cached") or "input_tokens" not in r: continue
                o, n = r["cost_inr"] / INR, new_usd(r); a["old"] += o; a["new"] += n; b = a["by_profile"].setdefault(r["profile"], [0.0, 0.0]); b[0] += o; b[1] += n
    return arms
def calls(dirs):
    out = {}
    for d in dirs:
        for f in glob.glob(f"{d}/**/calls/*.json", recursive=True):
            if "attempt1" in f or "turn_replay" in f: continue
            job = f.split("/jobs/")[1].split("/")[0] if "/jobs/" in f else "single"; c = json.load(open(f)); a = out.setdefault(arm_of(job), [0, 0]); a[0] += 1; a[1] += 0 if (c.get("gates") or {}) else 1
    return out
RUNS = {"gold-t5": [EXP + "/gold-t5"], "equiv-b2": [EXP + "/equiv-b2/run"], "correctness-1 attempt2": [EXP + "/correctness-1/run"],
        "correctness-1 round4": [EXP + "/correctness-1/round4", EXP + "/correctness-1/round4_rerun007"], "correctness-1 final": [EXP + "/correctness-1/final"]}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="docs/cost/PRICE_AUDIT_2026-12-04.json"); a = ap.parse_args(); res = {}
    for name, dirs in RUNS.items():
        costs = collect(name, dirs); cl = calls(dirs); res[name] = {}
        for arm, c in costs.items():
            n, sp = cl.get(arm, [0, 0])
            res[name][arm] = {"calls": n, "spotless": sp, "old_usd": round(c["old"], 2), "new_usd": round(c["new"], 2), "old_inr_per_call": round(c["old"] * INR / n, 1) if n else None, "new_inr_per_call": round(c["new"] * INR / n, 1) if n else None,
                              "old_inr_per_spotless": round(c["old"] * INR / sp, 1) if sp else None, "new_inr_per_spotless": round(c["new"] * INR / sp, 1) if sp else None,
                              "by_profile_usd_old_new": {k: [round(v[0], 2), round(v[1], 2)] for k, v in c["by_profile"].items()}}
    os.makedirs(os.path.dirname(a.out), exist_ok=True); json.dump(res, open(a.out, "w"), indent=1); print(json.dumps({k: {kk: {x: vv[x] for x in ("calls", "spotless", "old_inr_per_call", "new_inr_per_call", "old_inr_per_spotless", "new_inr_per_spotless", "old_usd", "new_usd")} for kk, vv in v.items()} for k, v in res.items()}, indent=0))
if __name__ == "__main__": main()

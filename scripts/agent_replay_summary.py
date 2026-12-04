"""Summarise agent_model_replay rows (counts, tokens, $ only)."""
import json, glob, os, collections
D = os.path.expanduser("~/zen_experiments/agent_replay"); rows = [r for f in sorted(glob.glob(D + "/REPLAY_ROWS_s*.json")) for r in json.load(open(f))]
by = collections.defaultdict(list)
for r in rows: by[r["arm"]].append(r)
out = {}
for a, rs in by.items():
    ok = [r for r in rs if "usd" in r]; g = [r for r in ok if r.get("gate_recurs") is not None]; j = [r for r in ok if r.get("judge_recurs") is not None]
    out[a] = {"samples": len(rs), "answered": len(ok), "errors_or_skipped": len(rs) - len(ok), "empty": sum(1 for r in ok if r.get("empty")), "tool_call_instead": sum(1 for r in ok if r.get("tool_call")),
              "gate_recurs": f"{sum(1 for r in g if r['gate_recurs'])}/{len(g)}", "judge_recurs": f"{sum(1 for r in j if r['judge_recurs'])}/{len(j)}",
              "in_tok_mean": round(sum(r["in_tokens"] for r in ok) / max(1, len(ok))), "out_tok_mean": round(sum(r["out_tokens"] for r in ok) / max(1, len(ok))), "reasoning_tok_mean": round(sum(r["reasoning_tokens"] or 0 for r in ok) / max(1, len(ok))),
              "usd_per_turn": round(sum(r["usd"] for r in ok) / max(1, len(ok)), 4), "seconds_mean": round(sum(r["seconds"] for r in ok) / max(1, len(ok)), 1), "usd_total": round(sum(r["usd"] for r in ok), 3)}
per = collections.defaultdict(dict)
for r in rows:
    if "judge_recurs" in r and r["judge_recurs"] is not None: per[r["target"]].setdefault(r["arm"], []).append(int(r["judge_recurs"]))
json.dump({"arms": out, "judge_recurs_by_target": {t: {a: f"{sum(v)}/{len(v)}" for a, v in d.items()} for t, d in per.items()}}, open(D + "/REPLAY_SUMMARY.json", "w"), indent=1)
for a, x in out.items(): print(a, x)

"""Structural diversity of the accepted corpus -> data/experiments/diversity/DIVERSITY.md (aggregate only)."""
import collections, json
from pathlib import Path
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl
SETS = ["exp5-B", "exp5-C", "pilot-v4.1", "exp-v3", "exp-v2", "exp6-A", "exp6-B", "exp6-C", "exp6-D", "exp6-smoke", "exp7-fix"]
paths = collections.defaultdict(collections.Counter); outc = collections.defaultdict(collections.Counter)
trope = collections.Counter(); n = 0; matched = collections.Counter()
for d in SETS:
    cf = {c["config_id"]: c for c in read_jsonl(Dataset(d).configs)}
    for t in read_jsonl(Dataset(d).validated, Trace):
        n += 1; c = cf[t.provenance.config_id]
        p = " → ".join(e.tool_name for e in t.events if e.type == "tool_call") or "(no tools)"
        paths[t.scenario_id][p] += 1; outc[t.scenario_id][t.terminal_state] += 1
        env, cu = c.get("environment", {}), c.get("customer", {})
        for k, v in (("setting", env.get("setting")), ("distraction", env.get("distraction")), ("consult", cu.get("needs_to_consult")),
                     ("emotion", cu.get("initial_emotion")), ("misconception", cu.get("misconception")), ("time_pressure", cu.get("time_pressure"))):
            if v not in (None, "none", "unremarkable", "calm", "low"):
                trope[f"{k}={v}"] += 1
        matched[c.get("strategy", "independent")] += 1
L = ["# Structural and semantic diversity (accepted corpus)\n", f"{n} accepted calls across {len(SETS)} datasets; strategies: {dict(matched)}.",
     "Matched-family and four-arm calls share a world by design: they are NOT independent evidence.\n",
     "## Business paths and outcomes per scenario", "| scenario | calls | distinct tool paths | most common path (share) | outcomes |", "|---|---|---|---|---|"]
for s in sorted(paths):
    tot = sum(paths[s].values()); top, k = paths[s].most_common(1)[0]
    L.append(f"| {s} | {tot} | {len(paths[s])} | {top} ({k/tot:.0%}) | {dict(outc[s])} |")
L += ["", "## Situational devices configured (share of calls)", "| device | calls | share |", "|---|---|---|"]
L += [f"| {k} | {v} | {v/n:.0%} |" for k, v in trope.most_common()]
L += ["", "## Reading", "- A scenario whose top path has a high share is close to a single workflow; world variants and private reasons",
      "  (added 2026-11-18) are the intended lever; their effect is not yet measured on new calls.",
      "- Devices above ~15% (childcare, at-work, family consultation, frustration) were legacy profile stacking; the",
      "  budget sampler and legacy normalisation reduce them without banning them.",
      "- Not measured: lexical/semantic similarity of customer speech across calls (needs native-aware methods)."]
Path("data/experiments/diversity").mkdir(parents=True, exist_ok=True)
Path("data/experiments/diversity/DIVERSITY.md").write_text("\n".join(L) + "\n")
print("\n".join(L[5:5 + len(paths) + 2])); print(trope.most_common(8))

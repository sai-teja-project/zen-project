"""correctness-1 step 4 (₹0): every flag the 3-vote adjudicator cleared (a false positive) on stored GOLD-T4/T5, equiv-b2 and screen-s1 calls, replayed through the CURRENT gate code.
Counts by gate and stage: before (the stored flags) vs still flagged now. Also: every flag the adjudicator KEPT (a true positive) must still be flagged now. No conversation text is printed."""
import glob, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
EXP = Path.home() / "zen_experiments"


def main():
    from zen.engine import v3_turn_gates as PT, tool_integrity as TI, v2_gates as G
    out = defaultdict(Counter)
    for pat in ("gold-t4/calls/*.json", "gold-t5/calls/*.json", "equiv-b2/run/jobs/*/calls/*.json", "screen-s1/**/calls/*.json"):
        for f in glob.glob(str(EXP / pat), recursive=True):
            d = json.loads(Path(f).read_text()); ev = d["trace"]["events"]; st = d["trace"].get("initial_state") or {}; sysp = d["trace"].get("agent_system_prompt") or ""
            for a in d["side"].get("adjudications") or []:
                g = str(a.get("gate") or "").split(" ")[0]; dec = a.get("decision"); stg = a.get("stage"); key = (g, stg, dec)
                still = None
                try:
                    if stg == "per-turn":
                        txt = (a.get("text") or "").strip(); idx = next((i for i, e in enumerate(ev) if e["type"] == "agent_generated" and (e.get("raw_text") or "").strip() == txt), None)
                        if idx is None: out[key]["turn_not_found"] += 1; continue
                        if g == "promise": still = bool(PT.promise_turn_issues(ev[:idx + 1]))
                        elif g == "arg_agreement":
                            eid = re.match(r"(\S+):", a.get("message") or ""); still = any(x.startswith((eid.group(1) if eid else "?") + ":") for x in TI.agreement_issues(ev[:idx + 1], st, sysp))
                        elif g == "unreturned_outcome": still = bool(PT.unreturned_issues(ev[:idx + 1], st, sysp))
                    else:
                        if g == "promise":
                            from zen.engine.tool_integrity import action_promise_issues
                            still = bool(G.promise_issues({"events": ev})) if (a.get("message") or "").find("the agent promises") >= 0 else bool(action_promise_issues(ev))
                        elif g == "arg_agreement": still = bool(TI.agreement_issues(ev, st, sysp))
                except Exception:
                    out[key]["replay_error"] += 1; continue
                out[key]["total"] += 1
                if still is None: out[key]["not_replayed"] += 1
                elif still: out[key]["still_flagged"] += 1
    res = {"|".join(map(str, k)): dict(v) for k, v in sorted(out.items(), key=lambda kv: str(kv[0]))}
    fp_before = sum(v["total"] for k, v in out.items() if k[2] == "clear"); fp_after = sum(v.get("still_flagged", 0) + v.get("not_replayed", 0) for k, v in out.items() if k[2] == "clear")
    tp_lost = sum(v["total"] - v.get("still_flagged", 0) - v.get("not_replayed", 0) for k, v in out.items() if k[2] == "keep")
    print(json.dumps({"false_positives_before": fp_before, "false_positives_after_replayed_or_unreplayed": fp_after, "kept_flags_no_longer_flagged": tp_lost, "by_gate": res}, indent=1))


if __name__ == "__main__":
    main()

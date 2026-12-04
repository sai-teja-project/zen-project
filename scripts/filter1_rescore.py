"""FILTER-1 item 2d: re-score the 53 stored calls with the fixed gates (spoken-unit validator, S3 not on customer turns) against the fact-checked labels. Counts and ids only."""
import json, os, re, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))
F = Path.home() / "zen_experiments/filter1"


def main():
    os.environ["ZEN_PROFILE"] = "zen-v3-gold-c1"          # the c1 checks (time-grounding/1) are active in this re-score
    from filter1_panel import manifest
    from zen.schemas.trace import Trace
    from zen.validation import validators as V
    from zen.engine import correctness1 as C1
    rows = {r["id"]: r for r in json.loads((F / "FILTER1_RESULT.json").read_text())["rows"]}; fc = json.loads((F / "FACTCHECK_RESULT.json").read_text())["calls"]; out = []
    for m in manifest():
        c = json.loads(Path(m["file"]).read_text()); g = dict(c.get("gates") or {}); r = rows[m["id"]]
        truth_wrong = any(x["verdict"] == "real_error" for x in fc[m["id"]]) if m["id"] in fc else bool(r["panel_wrong"])
        t_ = Trace.model_validate(c["trace"]); rep_ = V.ValidationReport(trace_id=t_.trace_id); V.check_tool_args_dialogue(t_, rep_)
        tg_ = [e for e in rep_.errors if e.code == "tool_arg_unsupported" and re.search(r"the (?:date|time) ", e.message or "")]
        if tg_: g["time_grounding"] = [e.message for e in tg_]
        if "validator" in g and (c.get("validation") or {}).get("errors") == ["tool_arg_unsupported"]:
            g.pop("time_grounding", None) if False else None
            t = Trace.model_validate(c["trace"]); rep = V.ValidationReport(trace_id=t.trace_id); V.check_tool_args_dialogue(t, rep)
            if not any(e.code == "tool_arg_unsupported" for e in rep.errors): g.pop("validator")
        if "audit" in g:
            run0 = (c["side"].get("audit_runs") or [{}])[0]; kept, _ = C1.refine_audit(run0.get("failures") or {}, c["side"].get("final_turns") or [])
            if not kept: g.pop("audit")
        out.append({"id": m["id"], "truth_wrong": truth_wrong, "old_fail": not m["stored_spotless"], "new_fail": bool(g), "new_gates": sorted(g)})
    wrong = [o for o in out if o["truth_wrong"]]; good = [o for o in out if not o["truth_wrong"]]; kept = [o for o in out if not o["new_fail"]]
    res = {"calls": len(out), "truth_wrong": len(wrong), "truth_good": len(good),
           "before": {"recall": f"{sum(o['old_fail'] for o in wrong)}/{len(wrong)}", "false_fails": f"{sum(o['old_fail'] for o in good)}/{len(good)}", "kept": sum(not o['old_fail'] for o in out), "escapes": sum(1 for o in wrong if not o['old_fail'])},
           "after": {"recall": f"{sum(o['new_fail'] for o in wrong)}/{len(wrong)}", "false_fails": f"{sum(o['new_fail'] for o in good)}/{len(good)}", "kept": len(kept), "escapes": sum(1 for o in wrong if not o['new_fail']),
                     "escape_rate_of_kept": round(sum(1 for o in wrong if not o['new_fail']) / len(kept), 3), "precision": f"{sum(o['new_fail'] for o in wrong)}/{sum(o['new_fail'] for o in out)}"},
           "stored_true_positives_lost": [o["id"] for o in wrong if o["old_fail"] and not o["new_fail"]], "false_fails_cleared": [o["id"] for o in good if o["old_fail"] and not o["new_fail"]]}
    (F / "RESCORE_2D.json").write_text(json.dumps({**res, "rows": out}, indent=1)); print(json.dumps(res, indent=1))


if __name__ == "__main__": main()

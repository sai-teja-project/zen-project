"""v25_rescore (v2.5 A3, owner 2026-11-28): free re-score of stored runs on ONE frozen gate_suite_version, before vs after.
- baseline = current gates with the v2.5 changes switched OFF (tool-args-dialogue/1, no loanword normaliser);
- after    = the same gates with A4 (tool-args-dialogue/2) and A6 (loanword-normaliser/1) ON; A2 classifies budget-refused / truncated
             drafts as infra_error or not_run instead of call failures.
A5, A7, A9 and A11 change generation and are NOT measurable here (Phase B). No-spend mode: any provider call raises.
Clean first draft (estimate): the stored first-draft issues minus those the deterministic passes now remove (A6 replacements; an A2
issue the new validator passes). Usage: v25_rescore.py <out.json> <run_dir> [<run_dir> ...]"""
import os
os.environ["ZEN_NO_SPEND"] = "1"
import collections, copy, json, re, sys
from pathlib import Path
from types import SimpleNamespace

ARGS = sys.argv[1:]
sys.argv = [sys.argv[0], "--profile", "zen-v2-single"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import v2_run as R
from zen.engine.gate_suite import version as gsv, components
from zen.schemas.trace import Trace
from zen.simulation.loanword_normaliser import normalise_text
from zen.validation.validators import ValidationReport, check_tool_args_dialogue

GSV = gsv()


def _a2_issues(trace: dict) -> list:
    t = Trace.model_validate(trace); r = ValidationReport(trace_id=t.trace_id); check_tool_args_dialogue(t, r)
    return [{"code": x.code, "message": getattr(x, "message", ""), "event_id": getattr(x, "event_id", None) or getattr(x, "eid", None)}
            for x in r.errors if x.code == "tool_arg_unsupported"]


def score(d: dict, v25: bool) -> tuple[dict, dict]:
    d = copy.deepcopy(d); lang = d["plan"]["language"]; log = []
    if v25:
        os.environ.pop("ZEN_TOOL_ARGS_V1", None)
        for e in d["trace"]["events"]:                                  # A6 on agent turns only
            if e["type"] == "agent_generated" and e.get("raw_text"):
                e["raw_text"], lg = normalise_text(e["raw_text"], lang); log += lg
        for t in d["side"].get("final_turns") or []:
            if t.get("speaker") == "agent" and t.get("text"): t["text"], _ = normalise_text(t["text"], lang)
    else:
        os.environ["ZEN_TOOL_ARGS_V1"] = "1"
    planted = {x["customer_turn"] for x in d["side"].get("planted_applied") or []}
    cturn = 0; src_turn = {}
    for e in d["trace"]["events"]:
        if e["type"] in ("customer_speech", "no_input"): cturn += 1; src_turn[e["id"]] = cturn
    for e in d["trace"]["events"]:
        if e["type"] == "stt_final" and e.get("stt_errors") and src_turn.get(e.get("source_event_id")) not in planted: e["stt_errors"] = []
    v = d["validation"]; v["errors"] = [c for c in v.get("errors") or [] if c != "tool_arg_unsupported"]
    v["issues"] = [x for x in v.get("issues") or [] if x.get("code") != "tool_arg_unsupported"]
    new = _a2_issues(d["trace"])
    if new: v["errors"].append("tool_arg_unsupported"); v["issues"] += new
    from zen.simulation.world_check import plate_issues
    region = plate_issues(d["trace"]["initial_state"])
    rec = SimpleNamespace(trace=d["trace"], validation=v, runtime_decisions=d.get("runtime_decisions") or d["side"].get("runtime_decisions") or [],
                          ended_by=d["trace"].get("ended_by") or d["side"].get("ended_by"),
                          replay={"replay_verified": "replay" not in d["gates"], "problems": d["gates"].get("replay") or []})
    g, *_ = R.all_gates(rec, d["side"], d["plan"])
    R.drop_unrealised(g, d["plan"])
    if region: g["region"] = region
    if d["side"].get("audit_failures"): g["audit"] = [x for vv in d["side"]["audit_failures"].values() for x in vv]
    os.environ.pop("ZEN_TOOL_ARGS_V1", None)
    return g, {"replacements": len(log)}


def clean_first_draft(d: dict, v25: bool) -> bool:
    fi = d["side"].get("first_draft_issues") or {}
    left = []
    for k, msgs in fi.items():
        for m in msgs:
            if v25 and m.startswith("English words must be written in Latin script"):
                words = re.findall(r"(\S+) -> ", m.split(": ", 1)[1])
                if all(normalise_text(w, d["plan"]["language"])[1] for w in words): continue
            if v25 and m.startswith("tool_arg_unsupported") and not _a2_issues(d["trace"]): continue
            left.append(m)
    return not left


def main(out, runs):
    res = {"gate_suite_version": GSV, "gate_suite_components": components(), "runs": {}}
    for run in runs:
        run = Path(os.path.expanduser(run)); led = json.loads((run / "ledger.json").read_text())
        rows = {}
        for f in sorted((run / "calls").glob("*.json")):
            d = json.loads(f.read_text())
            gb, _ = score(d, False); ga, info = score(d, True)
            rows[d["plan"]["plan_id"]] = {"stratum": d["plan"].get("mode"), "language": d["plan"]["language"], "stored": sorted(d["gates"]),
                                          "before": {k: [str(x)[:160] for x in v] for k, v in gb.items()},
                                          "after": {k: [str(x)[:160] for x in v] for k, v in ga.items()},
                                          "clean_first_draft_before": clean_first_draft(d, False), "clean_first_draft_after": clean_first_draft(d, True),
                                          "a6_replacements": info["replacements"], "audited": bool(d["side"].get("audit_runs"))}
        for x in led.get("rejected") or []:                         # A2: never generated (budget refusal) -> not_run, not a call failure
            if x.get("plan_id") not in rows:
                why = " ".join(map(str, x.get("reasons") or x.get("detail") or []))
                rows[x["plan_id"]] = {"stratum": None, "stored": [x.get("gate")], "before": {"realisation": [why[:120]]},
                                      "after": {}, "not_run": "budget" if "BudgetExhausted" in why else "infra_error",
                                      "clean_first_draft_before": False, "clean_first_draft_after": None}
        res["runs"][run.name] = rows
    Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    table(res)


def table(res):
    for run, rows in res["runs"].items():
        gen = {k: v for k, v in rows.items() if not v.get("not_run")}
        print(f"\n== {run}: {len(gen)} generated calls, {len(rows) - len(gen)} not run (budget/infra) | gate suite {res['gate_suite_version']}")
        for st in ("diagnostic", "naturalistic", "all"):
            sub = {k: v for k, v in gen.items() if st == "all" or v["stratum"] == st}
            if not sub: continue
            acc_b = sum(1 for v in sub.values() if not v["before"]); acc_a = sum(1 for v in sub.values() if not v["after"])
            cfd_b = sum(v["clean_first_draft_before"] for v in sub.values()); cfd_a = sum(v["clean_first_draft_after"] for v in sub.values())
            gb = collections.Counter(g for v in sub.values() for g in v["before"]); ga = collections.Counter(g for v in sub.values() for g in v["after"])
            aud = sum(1 for v in sub.values() if not v["after"] and v.get("audited"))
            print(f"  [{st}] n={len(sub)} accepted {acc_b}->{acc_a} (audited {aud}, never audited {acc_a - aud}) | clean first draft (est.) {cfd_b}->{cfd_a}")
            for g in sorted(set(gb) | set(ga)):
                print(f"      {g:24s} {gb.get(g, 0):3d} -> {ga.get(g, 0):3d}")


if __name__ == "__main__":
    main(ARGS[0], ARGS[1:])

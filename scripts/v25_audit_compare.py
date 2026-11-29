"""v25_audit_compare (owner fix 10, 2026-11-28): audit the 15 stored Phase B calls with several reviewers and compare each with the
defects the code gates find (tool_schema, claimed_success, arg_agreement, private leak). Catch rate = defective calls the reviewer
fails / defective calls; false-flag rate = defect-free calls it fails. Usage: v25_audit_compare.py <run_dir> <out_dir> <profile>..."""
import asyncio, glob, json, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src"))
from zen.engine.audit_gate import audit, mark_tool_outcomes, screen_view
from zen.engine.tool_integrity import agreement_issues, claimed_success_issues, private_leak_issues, private_terms, schema_issues
from zen.providers.base import make_client
from zen.registries.domain import load_tools


def defects(d):
    t = d["trace"]; tl = load_tools("automotive"); sid = d["plan"].get("situation_id")
    f = REPO / f"registries/domains/automotive/situations/{sid}.yaml"
    out = {"tool_schema": schema_issues(t["events"], tl), "claimed_success": claimed_success_issues(t["events"]),
           "arg_agreement": agreement_issues(t["events"], t["initial_state"], t.get("agent_system_prompt") or ""),
           "private_leak": private_leak_issues(t["events"], private_terms(f.read_text() if f.exists() else ""))}
    return {k: v for k, v in out.items() if v}


async def main(run, out, profiles):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    calls = [json.load(open(f)) for f in sorted(glob.glob(str(Path(run) / "calls/*.json")))]
    truth = {d["plan"]["plan_id"]: defects(d) for d in calls}; res = {"truth": truth, "reviewers": {}}
    for p in profiles:
        cl = make_client(p, ledger_path=out / "api_ledger.jsonl", cache=False); rows = {}
        for d in calls:
            try:
                r = await audit(mark_tool_outcomes(d["side"]["final_turns"], d["trace"]["events"]), d["plan"], d["plan"]["language"], cl,
                                screen=screen_view(d["trace"].get("agent_system_prompt") or ""))
                rows[d["plan"]["plan_id"]] = {str(k): v for k, v in r.items()}
            except Exception as e:  # noqa: BLE001
                rows[d["plan"]["plan_id"]] = {"error": [str(e)[:120]]}
        bad = [k for k, v in truth.items() if v]; clean = [k for k, v in truth.items() if not v]
        caught = [k for k in bad if rows[k] and "error" not in rows[k]]; ff = [k for k in clean if rows[k] and "error" not in rows[k]]
        cs = [k for k in bad if "claimed_success" in truth[k]]
        cs_c = [k for k in cs if any("claimed_success" in x or "contradiction" in x for v in rows[k].values() for x in v)]
        res["reviewers"][p] = {"rows": rows, "defective": len(bad), "caught": len(caught), "catch_rate": round(len(caught) / max(len(bad), 1), 3),
                               "clean": len(clean), "false_flags": len(ff), "claimed_success_calls": len(cs), "claimed_success_caught": len(cs_c),
                               "errors": sum(1 for v in rows.values() if "error" in v)}
        print(p, {k: v for k, v in res["reviewers"][p].items() if k != "rows"}, flush=True)
    (out / "AUDIT_COMPARE.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

asyncio.run(main(sys.argv[1], sys.argv[2], sys.argv[3:]))

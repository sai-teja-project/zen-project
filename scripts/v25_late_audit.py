"""v25_late_audit (audit-gate/4 repair, 2026-11-28): blocking audit for calls a run accepted without one (plant-drop ran after the audit
decision). Same audit function and reviewer as the run; no repair afterwards, so a failure rejects the call. Writes LATE_AUDIT.json;
never edits the stored call. Usage: v25_late_audit.py <run_dir> <audit_profile>"""
import asyncio, glob, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from zen.engine.audit_gate import audit, mark_tool_outcomes, screen_view
from zen.providers.base import make_client


async def main(run, prof):
    run = Path(run); cl = make_client(prof, ledger_path=run / "api_ledger.jsonl", cache=False); out = {}
    for f in sorted(glob.glob(str(run / "calls/*.json"))):
        d = json.load(open(f))
        if d["gates"] or d["side"].get("audit_runs"): continue
        r = await audit(mark_tool_outcomes(d["side"].get("final_turns") or [], d["trace"]["events"]), d["plan"], d["plan"]["language"], cl,
                        screen=screen_view(d["trace"].get("agent_system_prompt") or ""))
        out[d["plan"]["plan_id"]] = {"failures": {str(k): v for k, v in r.items()}, "accepted": not r}
        print(d["plan"]["plan_id"], "PASS" if not r else f"FAIL {list(r.values())[0][0][:110]}")
    (run / "LATE_AUDIT.json").write_text(json.dumps({"version": "audit-gate/4-late", "reviewer": prof, "calls": out}, ensure_ascii=False, indent=1))

asyncio.run(main(sys.argv[1], sys.argv[2]))

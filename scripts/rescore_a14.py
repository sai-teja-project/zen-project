"""Re-score a stored GOLD run under amendment 14 (owner 2026-11-30; no model calls, nothing regenerated, stored calls unchanged).
(a) call-ending/1: cap without the goal action, or no agent closing -> incomplete;  (b) lifecycle-ending/2 (hard validator error);
(c) audit items task_unresolved / policy_step_skipped: the code part here (resolved = goal action, a successful hand-off, or an agent
    close on a scenario that allows a status-only completion, never at the cap); the policy-order part is a reviewer reading recorded
    in REVIEW below (Claude Code's reading of the stored transcripts, NOT an audit run; a real audit-gate/7 run costs model calls).
Usage: rescore_a14.py <run> <out.json>"""
import glob, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from zen.engine import call_ending as CE  # noqa: E402
from zen.schemas.trace import Trace  # noqa: E402
from zen.validation.validators import ValidationReport, check_lifecycle  # noqa: E402

# Claude Code's reading (2026-11-30) of each action in the GOLD-T4 calls that were spotless as generated: the step the scenario's
# policy requires before it, and whether it came first. Recorded for transparency; not an audit and not a gate.
REVIEW = {
    "gold-t4": {
        "P2001-001": "transfer_to_human after the caller chose the manager; no cancellation, so P1 (deduction read-back) was not triggered; identity n/a (inbound)",
        "P2001-002": "outbound: identity confirmed at turn 1 before any detail (P-REC); both send_document calls after the caller said 'bhej deejie'",
        "P2001-003": "outbound: identity confirmed before details; no reschedule (P1 not triggered); transfer after the caller asked for the manager",
        "P2001-005": "send_document x2 after the caller chose SMS; schedule_callback at the time the caller gave",
        "P2001-006": "outbound: identity confirmed; reopen_complaint after the caller's 'haan ji' to the read-back (P1/P2); transfer after the caller asked",
        "P2001-008": "send_quotation after 'haan, bhej do'; schedule_callback after the caller gave the time and number",
        "P2001-009": "outbound: identity confirmed; no approval recorded (P1 not triggered); transfer after the caller asked for the advisor",
        "P2001-010": "outbound: identity confirmed; reschedule_appointment after the caller confirmed the exact slot (P1); send_document after the channel choice",
        "P2001-007": "no action taken (no dispatch); policy order not applicable; the call stops at the cap",
        "P2001-011": "no action taken (no dispatch); policy order not applicable; the call stops at the cap",
    }}


def spotless_as_generated(d: dict) -> bool:
    s = d.get("side") or {}
    return not d.get("gates") and bool(s.get("audit_runs")) and not any(a.get("failures") for a in s["audit_runs"])


def rescore(run: Path) -> dict:
    rows = []
    for f in sorted(glob.glob(str(run / "calls/*.json"))):
        d = json.loads(Path(f).read_text()); t = d["trace"]; s = d.get("side") or {}; arch = d["plan"]["archetype"]; pid = d["plan"]["plan_id"]
        en = CE.ending(t, s); g = CE.goal_status(arch, t.get("events") or [])
        a = CE.ending_issues(t, s, arch)
        r = ValidationReport(pid); check_lifecycle(Trace.model_validate(t), r)
        b = [e.message for e in r.errors if e.code == "lifecycle_no_ending"]
        resolved = bool(g["goal_done"] or g["handoff"] or (en["agent_closed"] and g["status_only_allowed"] and not en["cap_hit"]))
        c = [] if resolved or en["ended_by"] == "per_turn_gate" else ["task_unresolved (code): no goal action, hand-off or status-only close"]
        new = {k: v for k, v in (("ending", a), ("lifecycle_no_ending", b), ("task_unresolved", c)) if v}
        sg = spotless_as_generated(d)
        rows.append({"call": pid, "language": d["plan"]["language"][:2], "archetype": arch, "spotless_as_generated": sg,
                     "gates_as_generated": sorted(d.get("gates") or {}), "ending": en, "goal": g["label"], "amendment14_issues": new,
                     "spotless_after_a14": sg and not new, "policy_order_reading": REVIEW.get(run.name, {}).get(pid)})
    n = len(rows)
    return {"run": run.name, "version": f"{CE.VERSION}+lifecycle-ending/2+audit-gate/7(code part)", "rows": rows,
            "spotless_as_generated": f"{sum(r['spotless_as_generated'] for r in rows)}/{n}",
            "spotless_after_a14": f"{sum(r['spotless_after_a14'] for r in rows)}/{n}",
            "spotless_calls_after_a14": [r["call"] for r in rows if r["spotless_after_a14"]],
            "newly_incomplete": [r["call"] for r in rows if r["spotless_as_generated"] and not r["spotless_after_a14"]]}


if __name__ == "__main__":
    out = rescore(Path(sys.argv[1]).expanduser()); Path(sys.argv[2]).expanduser().write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(out["run"], "as generated", out["spotless_as_generated"], "-> after amendment 14", out["spotless_after_a14"], "| newly incomplete", out["newly_incomplete"])
    for r in out["rows"]:
        if r["amendment14_issues"]: print("  ", r["call"], json.dumps(r["amendment14_issues"], ensure_ascii=False))

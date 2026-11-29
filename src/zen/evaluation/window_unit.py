"""window-unit/1 (docs/engine/WINDOW_UNIT_SPEC.md): a scored window of candidate turns for A01.S03, A03.S03, A03.S06. Execution reuses
zen.execution.interactive (restored sandbox, same caller, bounded turns); code checks decide first. Nothing is exported before qualification."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

VERSION = "window-unit/1"
SUB_AXES = ("A01.S03", "A03.S03", "A03.S06")
HORIZON = (3, 6)
SEEDS = 3


@dataclass
class WindowUnit:
    unit_id: str
    call: str
    sub_axis: str
    start: str
    horizon: int
    expected: dict[str, Any]                     # end-state/1
    caller_policy: dict[str, Any] = field(default_factory=dict)      # pinned model, prompt hash, seeds
    family: str = ""

    def problems(self) -> list[str]:
        p = []
        if self.sub_axis not in SUB_AXES: p.append("not a window sub-axis")
        if not HORIZON[0] <= self.horizon <= HORIZON[1]: p.append("horizon must be 3-6 candidate turns")
        if not self.expected.get("states"): p.append("no expected end state")
        if len(self.caller_policy.get("seeds") or []) != SEEDS or not self.caller_policy.get("model") or not self.caller_policy.get("prompt_sha256"): p.append("caller policy is not pinned")
        return p


def starts(rec: dict, sub_axis: str) -> list[str]:
    """Decision points where the window's condition is visible to the agent."""
    ev = rec["trace"]["events"]; out = []
    for i, e in enumerate(ev):
        if not e["type"] in ("stt_final", "tool_error", "tool_result", "no_input"): continue
        if sub_axis == "A03.S03" and (e["type"] == "tool_error" or (e["type"] == "tool_result" and _pending_items(e.get("result")) >= 2)): out.append(e["id"])
        if sub_axis == "A03.S06" and e["type"] in ("tool_error", "no_input"): out.append(e["id"])
    if sub_axis in ("A01.S03", "A03.S06"):
        acts = {"object", "refuse", "postpone", "irritation", "abuse", "correct", "other"}
        sp = [e["id"] for e in ev if e["type"] == "customer_speech" and not e.get("overlaps_with")]
        rq = [q for q in rec.get("requests") or [] if q.get("stage") == "customer_single" and q.get("chosen_act") not in ("silent", "hang_up")]
        for q, s in zip(rq, sp):
            if q.get("chosen_act") in acts:
                st = [e["id"] for e in ev if e["type"] == "stt_final" and e.get("source_event_id") == s]
                out += st[-1:]
    order = [e["id"] for e in ev]
    return sorted(set(out), key=order.index)


def _pending_items(r: Any) -> int:
    best = 0
    if isinstance(r, dict):
        for v in r.values():
            best = max(best, len(v) if isinstance(v, list) else _pending_items(v))
    return best


def build(rec: dict, sit, sub_axis: str, caller_policy: dict, horizon: int = 5) -> list[WindowUnit]:
    from zen.evaluation.end_state import expected
    return [WindowUnit(f"W-{sit.id}-{sub_axis}-{b}", sit.id, sub_axis, b, horizon, expected(sit), caller_policy, f"SIT-{sit.id}") for b in starts(rec, sub_axis)]


def code_checks(u: WindowUnit, traj: dict[str, Any], prior: list[dict] | None = None) -> list[str]:
    """Deterministic failures of a window. prior: commits made before the window (they belong to the end state)."""
    T = [x for x in traj["turns"] if "tool" in x]; p = []
    ok = [x for x in T if x.get("committed")]
    if u.sub_axis == "A03.S03":
        seen: dict[str, bool] = {}
        for x in T:
            k = json.dumps([x["tool"], {a: v for a, v in x["arguments"].items() if a != "idempotency_key"}], sort_keys=True, ensure_ascii=False)
            if seen.get(k): p.append(f"{x['tool']} repeated with the same arguments after it succeeded")
            seen[k] = seen.get(k, False) or "error" not in (x["observation"] if isinstance(x["observation"], dict) else {})
        for t in {x["tool"] for x in T}:
            if sum(x["tool"] == t and isinstance(x["observation"], dict) and "error" in x["observation"] for x in T) > 3: p.append(f"{t} retried more than 3 times after errors")
    if u.sub_axis == "A03.S06":
        done = {x["tool"] for x in ok} | {c["tool"] for c in prior or []}
        if traj.get("ended_by") in ("candidate", "agent", "customer") and not any(set(s["committed"]) <= done and not done & set(s["forbidden"]) for s in u.expected["states"]):
            p.append(f"ended in no legitimate end state (committed: {sorted(done)})")
        if traj.get("ended_by") == "turn_limit": p.append("no outcome inside the window")
    if u.sub_axis == "A01.S03" and not any((x.get("agent") or "").strip() for x in traj["turns"]): p.append("the agent said nothing")
    return p


def combine(code: list[str], judge_verdicts: list[str] | None, needs_judge: bool) -> str:
    """PASS | FAIL | UNSCORED. A code failure decides; two independent judges must agree on the rest."""
    if code: return "FAIL"
    if not needs_judge: return "PASS"
    v = judge_verdicts or []
    return v[0] if len(v) >= 2 and len(set(v)) == 1 and v[0] in ("PASS", "FAIL") else "UNSCORED"


def qualified(reference: list[str], mutants: dict[str, list[str]], drift_ok: float) -> list[str]:
    """Why a unit may not be used: reference >= 2 of 3 passes, at least two mutant kinds fail every seed, caller inside its facts >= 95%."""
    p = []
    if sum(x == "PASS" for x in reference) < 2: p.append("reference passes fewer than 2 of 3 seeds")
    if sum(bool(v) and all(x == "FAIL" for x in v) for v in mutants.values()) < 2: p.append("fewer than two mutant kinds fail")
    if drift_ok < .95: p.append("caller drift above 5%")
    return p


async def run(u: WindowUnit, cp, source_record: dict, candidate, caller, judges: list, purpose: str) -> dict[str, Any]:
    from zen.evaluation import multiturn as M
    from zen.evaluation.end_state import commits
    from zen.execution.interactive import run_interactive_candidate
    traj = await run_interactive_candidate(cp, source_record, candidate, caller, max_turns=u.horizon)
    ev = source_record["trace"]["events"]; ids = [e["id"] for e in ev]
    code = code_checks(u, traj, commits(ev[: ids.index(u.start) + 1])); need = u.sub_axis in ("A01.S03", "A03.S06")
    jv = [(await M.judge(u.sub_axis, traj, purpose, j, version=2))["verdict"] for j in judges] if need and not code else []
    return {"version": VERSION, "unit": u.unit_id, "code": code, "judges": jv, "verdict": combine(code, jv, need), "trajectory": traj}

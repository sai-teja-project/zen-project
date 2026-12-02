"""Before/after numbers for the screening fixes, computed on the STORED calls only (₹0, no generation). Where a fix changes what a model would say next, the
'after' column is what the NEW rule decides about the stored text, not a prediction of new calls. Usage: screen_before_after.py <screen run> <gold-t5 run> <out.md>"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(REPO / "src")); sys.path.insert(0, str(REPO / "scripts"))


def calls(root: Path, pattern="jobs/*/calls/*.json"):
    for f in sorted(glob.glob(str(root / pattern))):
        yield Path(f).parts[-3] if "jobs" in f else Path(f).stem, json.loads(Path(f).read_text())


def main(screen: Path, t5: Path, out: Path) -> dict:
    from zen.engine import call_ending as CE, turn_budget as TB
    from zen.engine.caller_guard import must_answer_first
    from zen.engine.v3_turn_gates import unreturned_issues
    from zen.evaluation import ref2_metrics as M
    res: dict = {}
    # 10. turn cap
    rows = []
    for name, d in list(calls(screen)) + [(f"gold-t5/{n}", c) for n, c in calls(t5, "calls/*.json")]:
        lang = d["plan"]["language"]; side = d["side"]; en = CE.ending(d["trace"], side); g = CE.goal_status(d["plan"].get("archetype") or "", d["trace"]["events"])
        n = en["agent_turns"] - (1 if (side.get("closing_turn") or {}).get("after") == "turn_cap" else 0); free = TB.free_turns(side.get("beats") or [])
        pending = en["cap_hit"] and not (g["goal_done"] or g["handoff"]); cap = TB.agent_turn_cap(lang)
        rows.append({"call": name, "lang": lang, "cap_hit_before": en["cap_hit"], "goal_pending_before": pending, "agent_turns": n, "free": free, "cap_after": cap, "binds_after": (n - free) >= cap})
    scr = [r for r in rows if not r["call"].startswith("gold-t5")]; gt = [r for r in rows if r["call"].startswith("gold-t5")]
    res["turn_cap"] = {"screening_calls": len(scr), "cap_hits_before": sum(r["cap_hit_before"] for r in scr), "goal_pending_at_cap_before": sum(r["goal_pending_before"] for r in scr), "cap_would_bind_after": sum(r["binds_after"] for r in scr),
                       "gold_t5_calls": len(gt), "gold_t5_cap_hits_before": sum(r["cap_hit_before"] for r in gt), "gold_t5_goal_pending_before": sum(r["goal_pending_before"] for r in gt), "gold_t5_cap_would_bind_after": sum(r["binds_after"] for r in gt)}
    # 11. caller guard
    c_ = {"answer_first_before": 0, "answer_first_after": 0, "early_end_before": 0, "early_end_natural": 0, "per_turn_hangup_before": 0, "per_turn_hangup_natural": 0}
    from zen.engine.v3 import GENERIC_BEATS
    for name, d in calls(screen):
        side, tr, plan = d["side"], d["trace"], d["plan"]; sp = [e for e in tr["events"] if e.get("type") in ("agent_generated", "customer_speech") and ((e.get("raw_text") or e.get("reference_text") or "").strip())]
        cs = [i for i, e in enumerate(tr["events"]) if e.get("type") == "customer_speech" and (e.get("reference_text") or "").strip()]
        for a in side.get("caller_attempts") or []:
            n = a["turn"]; ix = cs[n - 1] if 1 <= n <= len(cs) else None; kind = "answer_first" if a["nudge"].startswith("Answer") else "early_end"
            if kind == "answer_first":
                c_["answer_first_before"] += 1
                prev = next((e for e in reversed(tr["events"][:ix]) if e.get("type") == "agent_generated"), None) if ix else None
                c_["answer_first_after"] += bool(prev and must_answer_first(prev.get("raw_text"), a["first"]))
            else:
                c_["early_end_before"] += 1; gs = CE.goal_status(plan.get("archetype") or "", tr["events"][:ix] if ix else [])
                c_["early_end_natural"] += bool(gs["goal_done"] or gs["handoff"])
        for t in side.get("turn_attempts") or []:
            if t.get("role") == "customer" and "hangup_pending_beat" in json.dumps(t.get("gates")):
                c_["per_turn_hangup_before"] += 1; n = t["turn"]; ix = cs[n - 1] if 1 <= n <= len(cs) else None
                gs = CE.goal_status(plan.get("archetype") or "", tr["events"][:ix] if ix else []); c_["per_turn_hangup_natural"] += bool(gs["goal_done"] or gs["handoff"])
    res["caller_guard"] = c_
    # 12. tightener
    tr_rows = [json.loads(l) for f in glob.glob(str(screen / "jobs/*/api_ledger.jsonl")) for l in open(f) if '"v3_tighten"' in l]
    tr5 = [json.loads(l) for l in open(t5 / "api_ledger.jsonl") if '"v3_tighten"' in l]
    stat = lambda rs: {"requests": len(rs), "reasoning_tokens": sum(r.get("reasoning_tokens") or 0 for r in rs), "output_tokens": sum(r.get("output_tokens") or 0 for r in rs), "usd": round(sum(r.get("cost_usd") or 0 for r in rs), 4),
                       "latency_s_mean": round(sum(r.get("latency_ms") or 0 for r in rs) / 1000 / max(1, len(rs)), 1)}
    res["tightener"] = {"screening_before_high": stat(tr_rows), "gold_t5_before_high": stat(tr5), "after": "configured LOW (profiles.yaml); the effect on tokens and time cannot be observed on stored data"}
    # 6. derived dates
    flags_before = flags_after = 0
    for name, d in calls(screen):
        ev = d["trace"]["events"]
        for i, e in enumerate(ev):
            if e.get("type") != "agent_generated": continue
            got = unreturned_issues(ev[:i + 1], d["trace"]["initial_state"], d["trace"]["agent_system_prompt"])
            flags_after += sum(1 for x in got if "states 23" in x)
        flags_before += sum(1 for a in d["side"].get("adjudications") or [] if "states 23" in str(a.get("message")))
    res["derived_date"] = {"flags_on_23_before": flags_before, "flags_on_23_after": flags_after}
    # 9. silence, confusion leak
    sil_b = sil_a = 0; planted = 0
    for name, d in calls(screen):
        tr = d["trace"]; planted += sum(1 for e in tr["events"] if e.get("type") == "no_input")
        turns_old = [("agent" if e["type"] == "agent_generated" else "caller", e.get("raw_text") or e.get("text") or "") for e in tr["events"] if e["type"] in ("agent_generated", "stt_final")]
        sil_b += M.features(turns_old)["silence"]; sil_a += M.features(M.turns_from_trace(tr))["silence"]
    from zen.engine.v2_gates import confusion_leaks
    leaks_b = sum(1 for n, d in calls(screen) if "leaks" in (d.get("gates") or {})); leaks_a = sum(1 for n, d in calls(screen) if confusion_leaks(d["trace"], d["side"]))
    res["measurement"] = {"planted_silences": planted, "silences_counted_before": sil_b, "silences_counted_after": sil_a, "confusion_leak_gates_before": leaks_b, "confusion_leaks_after": leaks_a}
    out.write_text("# Before / after on the stored calls\n\n" + "\n".join(f"## {k}\n\n```json\n{json.dumps(v, indent=1, ensure_ascii=False)}\n```\n" for k, v in res.items()))
    (out.with_suffix(".json")).write_text(json.dumps(res, indent=1)); return res


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser(), Path(sys.argv[3]).expanduser()), indent=1))

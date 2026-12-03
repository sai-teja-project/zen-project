"""Amendment 27: the pre-registered criteria, the Wilson bound and the early stop of the Control vs (b2) equivalence test (offline, synthetic)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "src"))
import equiv_evaluate as EV  # noqa: E402


def test_thresholds_come_from_the_approved_floor():
    c = EV.criteria(); q = c["quality_floor"]
    assert q["spotless_lower_bound"]["threshold"] == 0.483 and q["application_verified_plants"]["threshold"] == 0.789 and q["audit_findings_per_call"]["threshold"] == 0.27
    assert c["design"]["cap_usd"] == 24.0 and c["design"]["hard_stop"] and c["design"]["plans_per_arm"] == 40 and c["early_stop"]["after_plans_per_arm"] == 10
    assert "ON in both arms" in c["design"]["caller_length_bands"]


def test_wilson_lower_bound():
    assert EV.wilson_lb(0, 0) is None
    assert EV.wilson_lb(40, 40) > 0.94 and EV.wilson_lb(20, 40) < 0.5 < 0.62 > EV.wilson_lb(20, 40) > 0.38
    assert EV.wilson_lb(7, 12) < 7 / 12


def test_prereg_is_written_once_and_never_overwritten(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["x", "prereg", "--out", str(tmp_path)]); EV.main()
    assert (tmp_path / "PREREGISTRATION.json").exists()
    with pytest.raises(SystemExit, match="never overwritten"): EV.main()


def _arm(spotless, hard=0, req=4, guard_wo=0, core=1, qe="inside"):
    rows = {"question_ending_rate": {"value": 0.58, "band": [0.534, 0.623], "verdict": qe}}
    for k, v, b in (("q_kind_rate.consent", 0.08, [0.019, 0.04]), ("consent_back_to_back_rate", 0.01, [0, 0.007]), ("unprompted_offer_rate", 0.01, [0, 0.007])): rows[k] = {"value": v, "band": b, "verdict": "above"}
    return {"calls": 10, "spotless": spotless, "spotless_rate": spotless / 10, "spotless_wilson_lb90": EV.wilson_lb(spotless, 10), "hard_gate_hits_in_accepted": hard, "audit_call_rate": 0.1,
            "plants": {"rate_application_verified": 0.9}, "overasking": {"consent.required_before_guarded_action": req}, "guard": {"guarded_without_confirmation": guard_wo, "required_confirmations": req, "legacy_kind_consent_before_guarded": req},
            "realism_hi": {"rows": rows, "core_inside": core}, "cost_usd": 3.0, "inr_per_spotless": 40.0}


def _run(tmp_path, monkeypatch, b2, ctl):
    jobs = []
    for i in range(10):
        for arm in ("equiv-control", "equiv-b2"):
            name = f"{arm}__P2701-{i:03d}"; d = tmp_path / "jobs" / name / "calls"; d.mkdir(parents=True, exist_ok=True)
            (d / f"P2701-{i:03d}.json").write_text(json.dumps({"plan": {"plan_id": f"P2701-{i:03d}", "language": "hi-IN"}, "trace": {"events": []}, "side": {}}))
            jobs.append({"id": name, "setting": arm, "status": "completed", "dir": name})
    (tmp_path / "pool_state.json").write_text(json.dumps({"jobs": jobs}))
    monkeypatch.setattr(EV, "arm_metrics", lambda out, arm, calls, scratch: b2 if arm.startswith("b2") else ctl)
    return EV.evaluate(tmp_path)


def test_early_stop_on_spotless_three_below_control(tmp_path, monkeypatch):
    st = _run(tmp_path, monkeypatch, _arm(5), _arm(8))
    assert st["early_stop"]["evaluated"] and st["early_stop"]["triggered"] and "Control" in st["early_stop"]["reasons"][0] and st["verdict"] == "REJECT"


def test_early_stop_on_any_hard_gate_hit_in_an_accepted_call(tmp_path, monkeypatch):
    st = _run(tmp_path, monkeypatch, _arm(9, hard=1), _arm(8))
    assert st["early_stop"]["triggered"] and "hard-gate" in st["early_stop"]["reasons"][0]


def test_no_early_stop_when_b2_is_within_two_of_control(tmp_path, monkeypatch):
    st = _run(tmp_path, monkeypatch, _arm(6), _arm(8))
    assert not st["early_stop"]["triggered"] and st["verdict"] == "RUNNING / INCOMPLETE"            # only 10 of 40 pairs complete


def test_required_confirmations_and_realism_rise_criteria(tmp_path, monkeypatch):
    st = _run(tmp_path, monkeypatch, _arm(8, req=2), _arm(8, req=4)); assert not st["criteria"]["required_confirmations"]["pass"]
    st = _run(tmp_path, monkeypatch, _arm(8, qe="above"), _arm(8)); assert not st["criteria"]["realism_must_rise"]["pass"] and not st["criteria"]["core_realism_not_worse"]["pass"]


def test_addendum_1_documents_the_detector_fix_and_hashes_the_original(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["x", "prereg", "--out", str(tmp_path)]); EV.main()
    monkeypatch.setattr(sys, "argv", ["x", "addendum1", "--out", str(tmp_path)]); EV.main()
    a = json.loads((tmp_path / "PREREGISTRATION_ADDENDUM_1.json").read_text())
    import hashlib
    assert a["amends"]["sha256"] == hashlib.sha256((tmp_path / "PREREGISTRATION.json").read_bytes()).hexdigest() and a["written_before_first_paid_call"]
    assert "confirmation-detector/2" in a["fix"]["required_confirmations"] and "criterion_unchanged" in a["fix"]
    with pytest.raises(SystemExit, match="never overwritten"): EV.main()


def test_hard_gate_hit_v2_excludes_adjudicator_cleared_flags():
    import sys; sys.path.insert(0, "scripts")
    import equiv_evaluate as E
    c = {"validation": {"errors": ["ungrounded_weekday"]}, "side": {"adjudications": [{"stage": "end-of-call", "gate": "ungrounded_weekday", "decision": "clear"}]}}
    assert E.hard_hits(c, "hard-gate-hit/1") == 1 and E.hard_hits(c, "hard-gate-hit/2") == 0
    c2 = {"validation": {"errors": ["ungrounded_weekday", "tool_arg_unsupported"]}, "side": {"adjudications": [{"stage": "end-of-call", "gate": "tool_arg_unsupported (summary)", "decision": "clear"}]}}
    assert E.hard_hits(c2, "hard-gate-hit/2") == 1              # the uncleared one still counts
    c3 = {"validation": {"errors": ["x"]}, "side": {"adjudications": [{"stage": "per-turn", "gate": "x", "decision": "clear"}]}}
    assert E.hard_hits(c3, "hard-gate-hit/2") == 1              # a per-turn clearance does not clear an end-of-call error

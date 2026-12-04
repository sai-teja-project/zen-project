import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("f1e", Path(__file__).resolve().parents[2] / "scripts/filter1_evaluate.py"); f1e = importlib.util.module_from_spec(spec); sys.modules["f1e"] = f1e; spec.loader.exec_module(f1e)


def J(jn, i, usable): return {"judge": jn, "id": i, "result": {"usable": usable, "defects": [] if usable else [{"kind": "agent_error", "turn_ids": ["E1"], "reason": "x"}]}}


def test_escape_rate_third_vote_and_bounds():
    man = [{"id": f"c{i}", "source": "final", "setting": "c1", "stored_spotless": i < 4} for i in range(6)]       # c0..c3 spotless, c4,c5 failed
    res = {"opus": {}, "deepseek": {}, "glm": {}}
    for i in range(6):
        res["opus"][f"c{i}"] = J("opus", f"c{i}", i not in (1, 4)); res["deepseek"][f"c{i}"] = J("deepseek", f"c{i}", i not in (4, 5))
    res["glm"]["c1"] = J("glm", "c1", False)               # c1: J1 wrong, J2 usable -> 3rd says wrong -> escape
    r = f1e.evaluate(man, res)
    assert r["primary"]["escapes"] == 1 and r["primary"]["stored_spotless_judged"] == 4 and r["primary"]["escape_rate"] == 0.25 and r["primary"]["pass_point_estimate_le_5pct"] is False
    assert r["secondary"]["precision_of_fails"] == 1.0 and r["secondary"]["recall"] == 0.5
    assert r["third_votes_used"] == 2 and r["no_answer_or_pending"] == ["c5"]


def test_cp_upper_bound_zero_events():
    assert abs(f1e.cp_upper(0, 38) - 0.059) < 0.002          # the pre-registered power note: 0/38 cannot show <= 5% at 90%
    assert f1e.cp_upper(0, 0) is None

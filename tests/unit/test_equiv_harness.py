"""Amendment 27: the screening harness runs the Control vs (b2) equivalence test (phase 3): paired plans, same roles, arms differ only by engine profile."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "src"))
import screen_stage1 as S  # noqa: E402

PLANS = [{"plan_id": f"P2701-{i:03d}", "language": "hi-IN" if i % 2 == 0 else "ta-IN", "archetype": "AUT-ARCH-X", "conditions": [], "persona": {"name": "n"}} for i in range(40)]


@pytest.fixture
def pf(tmp_path):
    f = tmp_path / "plans.json"; f.write_text(json.dumps(PLANS)); return f


def test_phase3_pairs_every_plan_in_both_arms_with_one_seed(pf):
    jobs = S.jobs_for(3, ["equiv-control", "equiv-b2"], pf, (0, 10))
    assert len(jobs) == 20 and {j["setting"] for j in jobs} == {"equiv-control", "equiv-b2"}
    by = {}
    for j in jobs: by.setdefault(j["plan"]["plan_id"], []).append(j)
    assert len(by) == 10 and all(len(v) == 2 and {x["setting"] for x in v} == {"equiv-control", "equiv-b2"} for v in by.values())
    assert {j["seed"] for j in jobs} == {S.PHASE3_SEED} and {j["plan"]["persona"]["name"] for j in jobs} == {"n"}      # personas come from the pinned file
    assert [j["setting"] for j in jobs][:2] == ["equiv-control", "equiv-b2"]                                            # plan-major: the pair runs together


def test_arms_have_identical_roles_and_differ_only_in_the_profile(pf):
    jobs = S.jobs_for(3, ["equiv-control", "equiv-b2"], pf, (0, 40))
    assert len(jobs) == 80 and S.check_isolation(jobs) == []
    a = [j for j in jobs if j["setting"] == "equiv-control"]; b = [j for j in jobs if j["setting"] == "equiv-b2"]
    assert all(x["roles"] == y["roles"] == S.BASE for x, y in zip(a, b))
    assert {j["profile"] for j in a} == {"zen-v3-gold"} and {j["profile"] for j in b} == {"zen-v3-gold-b2"}


def test_phase3_runs_only_the_two_equivalence_arms(pf):
    for bad in (None, ["baseline"], ["equiv-b2", "caller-sonnet-low"]):
        with pytest.raises(ValueError, match="equivalence arms"): S.jobs_for(3, bad, pf, (0, 3))
    assert not [j for j in S.jobs_for(1, None, None or S.PLAN_SOURCE) if j["setting"].startswith("equiv")]      # the default screening grid never includes them


def test_environment_is_the_same_for_both_arms_caller_bands_on():
    class A: mock = True; canary_file = "x"; drift_file = "y"
    env = S.environment(Path("/tmp/x"), A())
    assert env["ZEN_CALLER_REALISM"] == "1" and "ZEN_V3_GOLD" not in env                          # one environment for both arms; the profile is per job


def test_cost_projection_fits_the_24_dollar_cap(pf):
    jobs = S.jobs_for(3, ["equiv-control", "equiv-b2"], pf, (0, 40))
    assert sum(j["est_usd"] for j in jobs) + S.JUDGE_RESERVE <= 24.0


def test_cap_above_the_experiment_ceiling_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["x", "--out", str(tmp_path), "--cap-usd", "25", "--owner-cap-usd", "24", "--mock"])
    with pytest.raises(SystemExit, match="\\$24"): S.main()

import importlib.util, os, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]


def _load(name):
    sys.path.insert(0, str(R / "scripts")); sys.path.insert(0, str(R / "src"))
    spec = importlib.util.spec_from_file_location(name, R / f"scripts/{name}.py"); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


def test_adjudicator_defaults_to_the_uncached_baseline_and_is_overridable(monkeypatch):
    v = _load("v2_run")
    monkeypatch.delenv("ZEN_ADJUDICATOR_PROFILE", raising=False); assert v.adjudicator_profile() == "engine-claude-opus"
    monkeypatch.setenv("ZEN_ADJUDICATOR_PROFILE", "engine-claude-opus-cached"); assert v.adjudicator_profile() == "engine-claude-opus-cached"


def test_cached_canary_setting_caches_caller_and_adjudicator_but_not_the_audit():
    s = _load("screen_stage1")
    jobs = s.jobs_for(3, ["c1-cached"], source=R / "docs/experiments/correctness_1_final/plans.json")
    assert jobs and all(j["roles"]["caller"] == "engine-claude-opus-cached" and j["roles"]["adjudicator"] == "engine-claude-opus-cached" and j["roles"]["audit"] == "engine-claude-opus" for j in jobs)
    assert all(j["profile"] == "zen-v3-gold-c1" for j in jobs)
    base = s.jobs_for(3, ["c1"], source=R / "docs/experiments/correctness_1_final/plans.json")
    assert all("adjudicator" not in j["roles"] for j in base)            # the baseline arms are untouched

import importlib.util, os, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]


def _load(name):
    sys.path.insert(0, str(R / "scripts")); sys.path.insert(0, str(R / "src"))
    env = dict(os.environ)                       # importing scripts/v2_run.py runs os.environ.update(profile env) at import; restore it so later tests do not inherit the profile (test hygiene, 2026-12-05)
    try:
        spec = importlib.util.spec_from_file_location(name, R / f"scripts/{name}.py"); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    finally:
        os.environ.clear(); os.environ.update(env)
    return m


def test_adjudicator_defaults_to_the_cached_route_and_the_uncached_route_is_one_env_away(monkeypatch):
    v = _load("v2_run")
    monkeypatch.delenv("ZEN_ADJUDICATOR_PROFILE", raising=False); assert v.adjudicator_profile() == "engine-claude-opus-cached"
    monkeypatch.setenv("ZEN_ADJUDICATOR_PROFILE", "engine-claude-opus"); assert v.adjudicator_profile() == "engine-claude-opus"


def test_f1_profile_takes_the_c1_fixes_but_not_the_c1_prompts(monkeypatch):
    from zen.engine import correctness1 as C1
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3-gold-f1"); assert C1.active() and not C1.prompts_active()
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3-gold-c1"); assert C1.active() and C1.prompts_active()
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3-gold"); assert not C1.active() and not C1.prompts_active()

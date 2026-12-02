"""Amendment 26: GOLD is a named engine profile (registries/engine_profiles.yaml: zen-v3-gold), not an env flag."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.delenv("ZEN_V3_GOLD", raising=False)


def test_gold_profile_selects_the_v3_generator_and_gold(monkeypatch):
    from zen.simulation.opening import is_gold, profile
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3-gold")
    p = profile(); assert p["generator"] == "engine_v3" and p["gold"] is True and is_gold()


def test_plain_v3_and_v2_are_not_gold(monkeypatch):
    from zen.simulation.opening import is_gold
    for name in ("zen-v3", "zen-v2"):
        monkeypatch.setenv("ZEN_PROFILE", name); assert not is_gold()


def test_legacy_env_still_works_as_a_shim(monkeypatch):
    from zen.simulation.opening import is_gold
    monkeypatch.setenv("ZEN_PROFILE", "zen-v3"); monkeypatch.setenv("ZEN_V3_GOLD", "1"); assert is_gold()


def test_src_does_not_read_the_gold_env_directly():
    """the only reader of ZEN_V3_GOLD in src is the compatibility shim in simulation/opening.py"""
    bad = [str(f.relative_to(ROOT)) for f in (ROOT / "src").rglob("*.py")
           if f.name != "opening.py" and re.search(r"environ(?:\.get)?\(?\[?\s*[\"']ZEN_V3_GOLD", f.read_text())]
    assert bad == []


def test_screening_harness_selects_the_gold_profile_not_the_env():
    s = (ROOT / "scripts/screen_stage1.py").read_text()
    assert '"zen-v3-gold"' in s and '"ZEN_V3_GOLD"' not in s

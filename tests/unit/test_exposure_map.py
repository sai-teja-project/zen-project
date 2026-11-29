"""FINAL PLAN A3: exposure-map/1."""
import pytest
import yaml
from zen.engine import exposure as _X
from zen.engine.exposure import build, gaps, steps_for


@pytest.fixture(autouse=True)
def _profile_env(monkeypatch):
    from zen.simulation.opening import PROFILE_ENV
    for k, v in PROFILE_ENV.items(): monkeypatch.setenv(k, v)
    _X.build.cache_clear(); _X.screen.cache_clear(); yield; _X.build.cache_clear(); _X.screen.cache_clear()
from zen.evaluation.tiers import tiers
from zen.paths import PROMPTS


def test_only_in_scope_sub_axes_and_valid_locators():
    m = build(); t = tiers(); scope = set(t["validated"]) | set(t["provisional"])
    sids = {x["sub_axis"] for v in m["archetypes"].values() for x in v["steps"]}
    assert sids <= scope and not sids & set(t["out"]) and m["locators_checked"]
    for v in m["archetypes"].values():
        for x in v["steps"]:
            assert x["condition"] and x["precondition"] and x["locator"]


def test_conditions_match_the_plan_kinds():
    kinds = {x["condition"].split(":")[0] for v in build()["archetypes"].values() for x in v["steps"]}
    assert kinds <= {"none", "tool_fault", "stt_confusion", "caller_act", "call_event"}


def test_examples():
    m = build()
    assert any(x["condition"] == "tool_fault:approve_estimate_items" for x in steps_for(m, "AUT-ARCH-ESTIMATE", "A04.S03"))
    assert steps_for(m, "AUT-ARCH-RESCHEDULE", "A07.S03")                        # get_service_slots takes a date
    assert not steps_for(m, "AUT-ARCH-ESTIMATE", "A03.S04")                       # out of scope


def test_written_map_is_current_and_reports_gaps():
    on_disk = yaml.safe_load((PROMPTS.parent / "registries/evaluation/exposure_map.yaml").read_text())
    m = build()
    assert on_disk["archetypes"] == m["archetypes"] and on_disk["gaps_use_case_x_sub_axis"] == gaps(m)
    assert "AUT-03" in gaps(m)                                                    # no executable archetype for AUT-03

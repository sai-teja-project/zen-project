from zen.registries.domain import (
    check_scenarios_against_catalog, load_catalog, load_scenarios, load_tools,
)


def test_catalog_counts():
    c = load_catalog("automotive")
    assert len(c.use_cases) == 6
    assert sum(len(u.scenarios) for u in c.use_cases) == 67
    assert len(c.composites) == 51 and len(c.transitions) == 116
    assert len(c.call_events) == 8 and len(c.call_shapes) == 6


def test_composites_reference_known_scenarios():
    c = load_catalog("automotive")
    ids = c.scenario_ids()
    for comp in c.composites:
        assert set(comp.scenarios) <= ids, comp.id


def test_transitions_resolve_to_ids():
    c = load_catalog("automotive")
    ids = c.scenario_ids()
    for t in c.transitions:
        assert t.from_scenario in ids and t.to_scenario in ids


def test_directions_match_source_counts():
    c = load_catalog("automotive")
    dirs = [s.direction for u in c.use_cases for s in u.scenarios]
    assert dirs.count("inbound") == 44 and dirs.count("outbound") == 23


def test_scenarios_consistent_with_catalog_and_tools():
    assert check_scenarios_against_catalog("automotive") == []
    assert len(load_scenarios("automotive", include_grounded=False)) == 8          # hand-written archetypes
    grounded = set(load_scenarios("automotive")) - set(load_scenarios("automotive", include_grounded=False))
    assert all(load_scenarios("automotive")[g].grounding for g in grounded)          # compiled ones carry provenance
    assert len(load_tools("automotive")) == 25          # +get_delivery_estimate (read-only, screening v2, documented)


def test_pilot_scenarios_are_labelled_synthetic():
    for sd in load_scenarios("automotive").values():
        assert all(p.synthetic for p in sd.policies), sd.id

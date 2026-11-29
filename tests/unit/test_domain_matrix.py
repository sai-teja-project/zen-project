"""The implementation matrix must separate imported from executable definitions and never over-credit."""
from zen.domain import matrix


def test_counts_and_separation():
    m = matrix.build("automotive"); s = m["summary"]
    assert (s["scenarios"]["imported"], s["compositions"]["imported"], s["transitions"]["imported"]) == (67, 51, 116)
    assert s["scenarios"]["executable"] <= s["scenarios"]["imported"]
    # a composition is executable only if ONE archetype covers all of its scenarios
    for r in m["compositions"]:
        if r["execution_ready"]:
            assert r["archetype"] and r["scenario_support"].split("/")[0] == r["scenario_support"].split("/")[1]
    # a transition is executable only inside an executable composition
    ex = {(a, b) for r in m["compositions"] if r["execution_ready"] for a, b in zip(r["scenarios"], r["scenarios"][1:])}
    assert all(((t["from"], t["to"]) in ex) == t["execution_ready"] for t in m["transitions"])


def test_standalone_archetype_is_not_a_composition():
    s = matrix.build("automotive")["summary"]
    assert s["archetypes"]["AUT-ARCH-ESTIMATE"]["kind"] == "standalone scenario"

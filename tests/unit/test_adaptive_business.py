"""Allocation follows REALISED business coverage; satisfied configurations stop receiving calls; repeatedly unrealised
compositions are marked stalled instead of absorbing the budget."""
import random
from zen.engine.ledger import RunLedger
from zen.engine.planner import business_deficits, plan_round
from zen.engine.spec import DatasetSpec
from zen.registries.domain import load_scenarios

SC = ["AUT-ARCH-SALES-EMI", "AUT-ARCH-RESCHEDULE"]


def _spec():
    return DatasetSpec.model_validate(dict(name="t", scenarios=SC, languages={"hi-IN": 1.0}, mode_shares={"naturalistic": 1.0},
                                           business={"min_realised_per_scenario": 1, "min_full_compositions": 1, "stall_after": 4},
                                           evaluation=[], budget={"max_tokens": 10**9}, round_size=4, exploration=0.0))


def _add(led, sc, full, i, reason=None, tools="get_on_road_price"):
    arch = load_scenarios("automotive"); planned = arch[sc].catalog_scenarios; real = planned if full else planned[:1]
    led.d["accepted"].append({"trace_id": f"T{i}", "scenario": sc, "customer_reason": reason, "language": "hi-IN", "mode": "naturalistic", "outcome": "x",
                              "tool_path": tools, "family": f"F{i}", "verified_sub_axes": [], "direction": arch[sc].direction, "phenomena": [],
                              "targets": [], "business_path": {"realised_scenarios": real, "realised_transitions": [[a, b] for a, b in zip(real, real[1:])],
                                                               "composition_realisation": "full" if full else "partial"}})
    led.d["attempts"].append({"config_id": f"T{i}", "scenario": sc, "accepted": True})


def test_diagnosis_reconfigures_instead_of_stalling(tmp_path):
    from zen.engine.planner import diagnose
    led = RunLedger(tmp_path / "l.json"); spec = _spec()
    _add(led, "AUT-ARCH-RESCHEDULE", True, 0)                                       # satisfied
    first = load_scenarios("automotive")["AUT-ARCH-SALES-EMI"].customer_reasons[0]  # no exchange motive
    for i in range(1, 5):
        _add(led, "AUT-ARCH-SALES-EMI", False, i, reason=first)                     # never reaches exchange valuation
    dg = diagnose(spec, led, "AUT-ARCH-SALES-EMI")
    assert dg["AUT-01-S3"]["class"] == "never_attempted"
    assert "exchange" in dg["AUT-01-S3"]["remedy"]["customer_reason"]             # credible motive family chosen
    d = business_deficits(spec, led, SC)
    assert d["AUT-ARCH-RESCHEDULE"]["total"] == 0 and d["AUT-ARCH-SALES-EMI"]["total"] > 0
    assert not d["AUT-ARCH-SALES-EMI"]["stalled"]                                  # another family remains: not suppressed
    picks = plan_round(spec, led, 2, random.Random(0))
    s_picks = [p for p in picks if p["scenario"] == "AUT-ARCH-SALES-EMI"]
    assert s_picks and all("exchange" in (p.get("customer_reason") or "") for p in s_picks)


def test_stalls_only_when_every_relevant_family_is_exhausted(tmp_path):
    led = RunLedger(tmp_path / "l.json"); spec = _spec()
    for i, r in enumerate(load_scenarios("automotive")["AUT-ARCH-SALES-EMI"].customer_reasons * 4):
        _add(led, "AUT-ARCH-SALES-EMI", False, i, reason=r)
    assert business_deficits(spec, led, SC)["AUT-ARCH-SALES-EMI"]["stalled"]       # deficit stays open, reported


def test_partial_calls_do_not_credit_planned_scenarios(tmp_path):
    led = RunLedger(tmp_path / "l.json"); spec = _spec()
    _add(led, "AUT-ARCH-SALES-EMI", False, 0)
    real = led.business()["realised"]["scenarios"]
    assert real == {"AUT-01-S1": 1}                                  # exchange and EMI scenarios not credited


def test_single_outcome_scenario_does_not_absorb_a_whole_round(tmp_path):
    """quality-v7-integrated regression: a scenario with one distinct outcome kept an undiscounted outcome-diversity
    deficit and took 4/4 picks of round 3. Now: discounted per in-round pick, stalled after n calls, and diminishing
    returns per family (all configurable via spec.allocation)."""
    led = RunLedger(tmp_path / "l.json"); spec = _spec()
    spec.business["min_distinct_outcomes_per_scenario"] = 2
    for i in range(3):
        _add(led, "AUT-ARCH-RESCHEDULE", True, i)            # fully realised, one outcome, 3 calls (>= stall_attempted_after)
    _add(led, "AUT-ARCH-SALES-EMI", True, 9)
    picks = plan_round(spec, led, 4, random.Random(0))
    assert sum(p["scenario"] == "AUT-ARCH-RESCHEDULE" for p in picks) < 4


def test_max_scenario_share_is_optional_and_configurable(tmp_path):
    led = RunLedger(tmp_path / "l.json"); spec = _spec()
    spec.allocation["max_scenario_share"] = 0.25; spec.budget.max_calls_accepted = 8
    for i in range(2):
        _add(led, "AUT-ARCH-SALES-EMI", False, i)
    picks = plan_round(spec, led, 4, random.Random(0))
    assert all(p["scenario"] != "AUT-ARCH-SALES-EMI" for p in picks)   # 2 of 8 already = 25%


def test_contradictory_composition_detected_before_allocation():
    """AUT-C38 as an implicit conjunction requires towing (AUT-05-S1) and on-site service (AUT-05-S2), realised only by
    different service_type values of the single-commit create_rsa_request: flagged infeasible, never redefined by the
    engine. Since the domain decision of 2026-11-22 (Option A) the archetype carries an explicit contract with the two
    as alternative branches, which removes the conflict; the detector still flags the implicit form."""
    from zen.domain.composition import conflicts, contract
    sd = load_scenarios("automotive")["AUT-ARCH-RSA-EXPIRED"]
    implicit = sd.model_copy(update={"composition": None})
    assert contract(implicit)["semantics"].startswith("implicit_conjunction")
    assert [x["kind"] for x in conflicts("automotive", implicit) if x["severity"] == "infeasible"] == ["mutually_exclusive_single_action"]
    assert contract(sd)["semantics"] == "explicit" and contract(sd)["alternatives"] == [["AUT-05-S1"], ["AUT-05-S2"]]
    assert not [x for x in conflicts("automotive", sd) if x["severity"] == "infeasible"]
    assert not [x for x in conflicts("automotive", load_scenarios("automotive")["AUT-ARCH-SALES-EMI"]) if x["severity"] == "infeasible"]


def test_explicit_alternative_branches_make_composition_full_with_one_branch():
    from zen.evaluation.business_path import analyse
    comp = {"semantics": "explicit", "required": ["AUT-05-S7"], "alternatives": [["AUT-05-S1"], ["AUT-05-S2"]]}
    rec = [{"n": 1, "tool": "check_rsa_coverage", "arguments": {}, "observation": {"type": "tool_result", "result": {}}},
           {"n": 2, "tool": "create_rsa_request", "arguments": {"service_type": "towing"}, "committed": True, "observation": {"type": "tool_result", "result": {"status": "dispatched"}}}]
    assert analyse("automotive", ["AUT-05-S1", "AUT-05-S7", "AUT-05-S2"], "AUT-C38", rec, "completed", comp)["composition_realisation"] == "full"
    assert analyse("automotive", ["AUT-05-S1", "AUT-05-S7", "AUT-05-S2"], "AUT-C38", rec, "completed")["composition_realisation"] == "partial"

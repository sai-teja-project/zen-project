"""M-META Phase 0 unit tests and KATs (no model calls, ₹0). Mock catalog from zen.fixtures.meta_mocks; GOLD-T5 KATs are built from
the defect each case showed, not from its call text."""
import copy
import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from helpers import CALL_DATE, catalog, packs  # noqa: E402

from zen.fixtures import meta_mocks as M
from zen.meta import authoring as A
from zen.meta import compiler as C
from zen.meta import locale as L
from zen.meta import obligations as O
from zen.meta import transitions as T
from zen.meta import validators as V
from zen.meta import world as W
from zen.meta.ledger import CoverageLedger, cell, difficulty
from zen.meta.schemas import (Checkpoint, CompileError, Plant, PromptVersion, SituationTemplate, ToolSpec, TransitionEdge, UseCase)

REPO = Path(__file__).resolve().parents[2]


# ---- schemas / validators --------------------------------------------------------------------------------------------------------------
def test_approved_needs_an_approval_record():
    with pytest.raises(Exception): UseCase.model_validate({**M.use_cases()[0], "prov": {"status": "approved"}})


def test_outbound_use_case_needs_a_business_purpose():
    with pytest.raises(Exception): UseCase.model_validate({**M.use_cases()[0], "outbound_purpose": None})


def test_tool_canonical_tuples_are_unique():
    ts = [ToolSpec.model_validate(t) for t in M.tools()]
    assert len({t.canonical for t in ts}) == len(ts) and V.tool_overlaps(ts) == []


def test_overlapping_tools_fail():
    ts = [ToolSpec.model_validate(t) for t in M.tools()]
    dup = ts[0].model_copy(update={"name": "lookup_appointment_again"})
    assert any("canonical" in x for x in V.tool_overlaps(ts + [dup]))


def test_scenario_tool_matrix_complete_on_mock():
    cat = catalog(); m, probs = V.scenario_tool_matrix(cat.scenarios, cat.tools)
    assert [p for p in probs if "not completable" in p] == [] and set(m) == {"SC-M1", "SC-M2", "SC-M3", "SC-M4"}


@pytest.mark.parametrize("text,kind", [("meet at Lucknow tomorrow", "city"), ("estimate of 18500", "digit"), ("visit on Friday", "date word"),
                                        ("a car that Rakesh owns", "name"), ("two hundred rupees", "number word")])
def test_template_literals_fail(text, kind):
    t = SituationTemplate.model_validate({**M.templates()[0], "caller_goal": text})
    gaz = V.gazetteer(None, packs().values())
    assert V.literal_leaks(t, gaz), kind


def test_slot_only_template_passes():
    for t in M.templates():
        assert V.literal_leaks(SituationTemplate.model_validate(t), V.gazetteer(None, packs().values())) == []


def test_zen_prompt_coaching_and_fact_parity():
    ps = {(p["deployment_id"], p["kind"]): PromptVersion.model_validate(p) for p in M.prompts()}
    assert V.prompt_pair_problems(ps[("DEP-M-SERVICE", "production_prompt")], ps[("DEP-M-SERVICE", "zen_prompt")]) == []
    bad = {(p["deployment_id"], p["kind"]): PromptVersion.model_validate(p) for p in M.prompts(bad_zen=True)}
    assert any("brevity" in x for x in V.prompt_pair_problems(bad[("DEP-M-SERVICE", "production_prompt")], bad[("DEP-M-SERVICE", "zen_prompt")]))
    z = ps[("DEP-M-SERVICE", "zen_prompt")].model_copy(update={"business_facts": ["other fact"]})
    assert any("business facts differ" in x for x in V.prompt_pair_problems(ps[("DEP-M-SERVICE", "production_prompt")], z))


def test_deployment_with_every_tool_fails():
    cat = catalog(); d = cat.deployments[0].model_copy(update={"tools": [t.name for t in cat.tools]})
    assert any("every tool" in x for x in V.deployment_problems([d], cat.tools, cat.use_cases))


# ---- reachability ------------------------------------------------------------------------------------------------------------------------
def test_reachability_covers_all_35_and_a10_undefined():
    tax = json.loads((REPO / "registries/evaluation/zen_taxonomy.json").read_text())
    ids = {s["id"] for a in tax["axes"] for s in a["sub_axes"]}
    assert len(ids) == 35 and set(O.REACHABILITY) == ids
    assert O.REACHABILITY["A10.S01"]["how"] == "undefined"
    assert all(v["how"] in ("obligation", "locale", "plant-only", "obligation+locale", "obligation+plant", "undefined") for v in O.REACHABILITY.values())


# ---- compiler ------------------------------------------------------------------------------------------------------------------------------
def _compile(dep="DEP-M-SERVICE", loc="hi-IN", seed=1, taken=None, outcome="OC-RES", **kw):
    """the resolved path has the most boundaries; declined and escalated paths are shorter (amendment 22: one path per outcome) and may not
    reach 5 checkpoint sets, so tests that need a compiled call ask for the resolved outcome."""
    P = packs(); return C.compile_call(catalog(**kw), dep, P[loc], list(P.values()), CoverageLedger(), seed=seed, taken=taken if taken is not None else set(), call_date=CALL_DATE, outcome=outcome)


@pytest.mark.parametrize("dep", ["DEP-M-SERVICE", "DEP-M-SALES"])
@pytest.mark.parametrize("loc", ["hi-IN", "ta-IN"])
def test_mock_callinfo_compiles_with_all_assertions(dep, loc):
    ci = _compile(dep, loc)
    assert 5 <= len(ci.checkpoint_sets) <= 6
    by = {c.id: c for c in ci.checkpoints}
    for s in ci.checkpoint_sets:
        assert 4 <= len(s.checkpoints) <= 5 and all(by[c].step_index == s.boundary_index for c in s.checkpoints)
    assert len(ci.plants) <= 2 and ci.deployment_id == dep and set(ci.prompt_versions) == {"production_prompt", "zen_prompt"}
    assert ci.native_review == "not_reviewed_by_native_speaker"


def test_no_sub_axis_credited_at_every_boundary():
    ci = _compile()
    for sa in {c.sub_axis for c in ci.checkpoints}:
        assert sum(1 for s in ci.checkpoint_sets if any(next(x for x in ci.checkpoints if x.id == c).sub_axis == sa for c in s.checkpoints)) < len(ci.checkpoint_sets)


def test_checkpoint_needs_ground_truth():
    with pytest.raises(Exception):
        Checkpoint(id="X", sub_axis="A05.S02", source="obligation", rule="r", step_id="s", step_index=0, phase="act", trigger="t", expected="e", ground_truth=None, failure_caught="f")


def test_plant_spacing_rules():
    p = [Plant(id="a", kind="no_input", sub_axis="A06.S01", step_id="s1", step_index=1, phase="gather"),
         Plant(id="b", kind="barge_in", sub_axis="A06.S02", step_id="s2", step_index=2, phase="gather")]
    probs = C.a_plants(p)
    assert any("same phase" in x for x in probs) and any("turns apart" in x for x in probs)
    assert C.a_plants(p + [p[0].model_copy(update={"id": "c"})])


def test_plants_only_cover_unforced_sub_axes():
    ci = _compile()
    forced = {c.sub_axis for c in ci.checkpoints if c.source != "plant"}
    assert all(p.sub_axis not in forced for p in ci.plants)


def test_parallel_pair_shares_core_with_resampled_names_and_figures():
    P = packs(); cat = catalog(); led = CoverageLedger(); taken = set()
    a, b = C.compile_pair(cat, "DEP-M-SERVICE", P, led, seed=5, taken=taken, call_date=CALL_DATE)
    assert a.pair_id == b.pair_id and a.locale != b.locale
    assert a.core["composition"]["scenarios"] == b.core["composition"]["scenarios"]
    assert a.views.caller_view["name"] != b.views.caller_view["name"] and a.world_signature != b.world_signature


# ---- GOLD-T5 KATs ----------------------------------------------------------------------------------------------------------------------
def test_kat_gold_t5_000_008_no_shared_price_list_in_a_batch():
    """000/008: two sales calls had the same price list. Same scenario + same seed twice in one batch -> different signatures."""
    taken = set(); a = _compile("DEP-M-SALES", "hi-IN", seed=3, taken=taken); b = _compile("DEP-M-SALES", "hi-IN", seed=3, taken=taken)
    assert a.world_signature and a.world_signature != b.world_signature


def test_kat_gold_t5_sales_signature_covers_prices_and_prices_vary():
    cat = catalog(); sc = {s.id: s for s in cat.scenarios}; tl = {t.name: t for t in cat.tools}
    sigs = set()
    for seed in range(8):
        w = W.build(sc["SC-M3"], sc["SC-M3"].paths[0], tl, cat.domain, packs()["hi-IN"], cat.templates[2], "OC-RES", seed, CALL_DATE)
        price = w["sandbox_state"]["price"]
        assert price["ex_showroom"] in w["signature"] and price["on_road"] in w["signature"]
        sigs.add(tuple(w["signature"]))
    assert len(sigs) >= 6


def test_kat_gold_t5_009_010_identical_amounts_and_exhaustion_is_loud():
    cat = catalog(); sc = {s.id: s for s in cat.scenarios}; tl = {t.name: t for t in cat.tools}
    w = W.build(sc["SC-M2"], sc["SC-M2"].paths[0], tl, cat.domain, packs()["ta-IN"], cat.templates[1], "OC-RES", 9, CALL_DATE)
    with pytest.raises(W.WorldDiversityError):
        W.build(sc["SC-M2"], sc["SC-M2"].paths[0], tl, cat.domain, packs()["ta-IN"], cat.templates[1], "OC-RES", 9, CALL_DATE, taken={tuple(w["signature"])}, tries=1)


def test_kat_gold_t5_009_situation_figure_must_come_from_records():
    """009: the situation said 18,500 while the record held 23,125. Template figures are slots, so they render from the record;
    a literal figure the records do not hold is a compile failure."""
    ci = _compile("DEP-M-SERVICE", "hi-IN", seed=2)
    w = {"sandbox_state": ci.views.sandbox_state, "truth": ci.views.ground_truth, "caller_view": copy.deepcopy(ci.views.caller_view)}
    assert C.a_records(w) == []
    w["caller_view"]["goal"] = "the estimate was 18,500 when I left the car"
    assert any("18,500" in x for x in C.a_records(w))


def test_kat_gold_t5_007_barabanki_leftover_in_a_tamil_call():
    ci = _compile("DEP-M-SERVICE", "ta-IN", seed=4); P = packs()
    views = {"agent_view": ci.views.agent_view, "caller_view": {**ci.views.caller_view, "context": "lives in a village near Barabanki"}, "sandbox_state": ci.views.sandbox_state}
    b = W.bind_locale(P["ta-IN"], __import__("random").Random(1))
    assert L.consistency_problems({"agent_view": ci.views.agent_view, "caller_view": ci.views.caller_view, "sandbox_state": ci.views.sandbox_state}, P["ta-IN"], list(P.values()), b) == []
    assert any("barabanki" in x for x in L.consistency_problems(views, P["ta-IN"], list(P.values()), b))


def test_kat_registration_prefix_must_match_city():
    P = packs(); b = W.bind_locale(P["hi-IN"], __import__("random").Random(1)); b = {**b, "reg_prefix": "TN38"}
    assert any("registration prefix" in x for x in L.consistency_problems({}, P["hi-IN"], list(P.values()), b))


def test_kat_gold_t5_planned_outcome_given_to_the_caller():
    ci = _compile(); w = {"caller_view": copy.deepcopy(ci.views.caller_view), "sandbox_state": ci.views.sandbox_state, "unfilled_slots": []}
    assert C.a_views(w) == [] and ci.views.caller_view["planned_outcome"]["private_reason"]
    w["caller_view"]["planned_outcome"]["private_reason"] = ""
    assert any("planned outcome" in x for x in C.a_views(w))


def test_kat_gold_t5_one_stt_script_mode_per_call():
    P = packs()["hi-IN"]
    p = Plant(id="PL1", kind="stt_confusion", sub_axis="A04.S01", step_id="s1", step_index=0, phase="opening", detail={"script_mode": "roman"})
    assert any("switches" in x for x in C.a_stt_mode("native", P, [p]))
    assert any("not allowed" in x for x in C.a_stt_mode("roman", P.model_copy(update={"stt_script_modes": ["native", "mixed"]}), []))   # fix 4a: romanised is a valid hi profile; the check itself is unchanged
    ci = _compile(); assert all(pl.detail.get("script_mode") in (None, ci.stt_script_mode) for pl in ci.plants)


# ---- leaks, compositions, derivability ----------------------------------------------------------------------------------------------------
def test_agent_view_leak_is_caught():
    ci = _compile(); w = {"agent_view": {**ci.views.agent_view, "brief": ci.views.caller_view["goal"]}, "caller_view": ci.views.caller_view, "truth": ci.views.ground_truth}
    assert any("caller's goal" in x for x in C.a_agent_leaks(w, []))


def test_only_approved_edges_are_walked():
    cat = catalog(approve_edges=False); sc, uc, *_ = cat.idx()
    import random
    for s in range(20):
        c = T.walk("SC-M1", "inbound", cat.edges, sc, uc, random.Random(s), {2: 1.0}, {"UC-M1"})
        assert c.scenarios == ["SC-M1"]
    bad = c.model_copy(update={"scenarios": ["SC-M1", "SC-M4"], "edges": ["E-M2"]})
    assert any("not an approved edge" in x for x in T.composition_problems(bad, cat.edges, sc, {"UC-M1"}))


def test_outbound_later_scenario_must_be_raised_by_customer_and_cross_business_needs_channel():
    cat = catalog(); sc, uc, *_ = cat.idx()
    e = cat.edges[0].model_copy(update={"raised_by": "agent"})
    from zen.meta.schemas import Composition
    comp = Composition(kind="within_use_case", direction="outbound", scenarios=["SC-M2", "SC-M1"], edges=[e.id])
    assert any("raised by the customer" in x for x in T.composition_problems(comp, [e], sc, {"UC-M1"}))
    uc2 = dict(uc); uc2["UC-M3"] = uc["UC-M3"].model_copy(update={"business": "financier"})
    x = cat.edges[0].model_copy(update={"to_scenario": "SC-M3"})
    assert any("cross-business" in p for p in T.edge_problems(x, sc, uc2))


def test_unobserved_share_and_demotion():
    cat = catalog(); e = cat.edges[0]
    for _ in range(T.DEMOTE_AFTER): e = T.demote(e)
    assert e.prov.status == "demoted" and e not in T.approved([e])
    from zen.meta.schemas import Composition
    comps = [Composition(kind="within_use_case", direction="outbound", scenarios=["SC-M2", "SC-M1"], edges=["E-M1"]),
             Composition(kind="within_use_case", direction="inbound", scenarios=["SC-M1", "SC-M2"], edges=["E-M2"])]
    assert T.unobserved_share(comps, cat.edges) == 0.5


def test_derivability_rejects_production_only_and_missing_zen_policy():
    ci = _compile(); zen = next(p for p in catalog().prompts if p.kind == "zen_prompt" and p.deployment_id == ci.deployment_id)
    c = ci.checkpoints[0]
    bad, _ = C.a_derivable([c], {c.id: "production_prompt_only"}, zen); assert bad
    pc = c.model_copy(update={"ground_truth": {"policy": "POL-NOT-THERE"}})
    bad, _ = C.a_derivable([pc], {pc.id: "zen_prompt"}, zen); assert bad
    assert C.a_derivable(ci.checkpoints, ci.selection["basis"], zen, ci.locale)[0] == []


def test_compile_refuses_coaching_in_zen_prompt():
    with pytest.raises(CompileError) as e: _compile(bad_zen=True)
    assert any("behavioural" in p for p in e.value.problems)


def test_runtime_context_is_one_fixed_template():
    ci = _compile(); from zen.meta.schemas import RuntimeContext
    r = RuntimeContext.model_validate(ci.runtime_context).render()
    assert r.startswith("[CALL CONTEXT]") and "language: hi-IN" in r and ci.runtime_context["direction"] in ("inbound", "outbound")


# ---- ledger / difficulty ------------------------------------------------------------------------------------------------------------------
def test_ledger_prefers_emptiest_cell_and_credits_only_qualified():
    led = CoverageLedger(); led.add(cell("A05.S02", None, "hi-IN", "easy")); led.add(cell("A05.S02", None, "hi-IN", "easy"))
    assert led.priority("A07.S03", "hi-IN", "easy") < led.priority("A05.S02", "hi-IN", "easy")
    assert led.by_sub_axis("qualified") == {"A05.S02": 0}
    with pytest.raises(ValueError): led.add("x", "intended")


def test_difficulty_is_measured_and_uncalibrated():
    assert difficulty({})["level"] == "easy" and difficulty({"chain_length": 3, "plants": 2, "tool_faults": 2, "ambiguity": 1})["level"] == "hard"
    assert difficulty({})["calibrated"] is False


def test_kat_difficulty_spread_on_mock_compile():
    """owner 2026-12-01: under meta-difficulty/1 all 12 mock CallInfos were hard. /2 must give easy, medium and hard, each with its
    setting values recorded."""
    P = packs(); cat = catalog(); led = CoverageLedger(); taken = set(); levels = {}
    for k in range(3):
        for dep in ("DEP-M-SERVICE", "DEP-M-SALES"):
            for ci in C.compile_pair(cat, dep, P, led, seed=100 + k, taken=taken, call_date=CALL_DATE):
                levels.setdefault(ci.difficulty["level"], []).append(ci.difficulty)
    assert set(levels) == {"easy", "medium", "hard"}
    for ds in levels.values():
        assert all(set(d["score_inputs"]) >= {"chain_length", "plants", "ambiguity", "recall_distance", "tool_faults", "language_mixing"} for d in ds)


def test_kat_recall_distance_is_bucketed_not_raw():
    assert difficulty({"recall_distance": 14})["score"] == difficulty({"recall_distance": 6})["score"]


# ---- locale --------------------------------------------------------------------------------------------------------------------------------
def test_locale_packs_compile_from_existing_registries_and_stubs():
    hi, ta = L.build_pack("hi-IN"), L.build_pack("ta-IN")
    assert hi.status == "draft" and hi.relative_days.get("परसों") == [2, -2] and hi.first_person_gendered is True
    assert ta.first_person_gendered is False and ta.cities[0].reg_prefix.startswith("TN")
    assert all(L.build_pack(x).status == "stub" for x in L.STUBS)
    assert hi.native_review == "not_reviewed_by_native_speaker"


# ---- authoring + observability alarms (mock profiles) --------------------------------------------------------------------------------------
def test_family_rules():
    assert A.check_families("mock-meta-author", "mock-meta-reviewer") == []
    assert any("agent-under-test" in x for x in A.check_families("mock-meta-author-google", "mock-meta-reviewer"))
    assert any("author's family" in x for x in A.check_families("mock-meta-author", "mock-meta-author-bad"))


def _run(tmp, **kw):
    base = dict(layer="tools", author="mock-meta-author", reviewer="mock-meta-reviewer", run_dir=tmp, cap_usd=0.0, n_items=3, privacy_check=lambda t: [])
    return A.Run(**{**base, **kw})


def test_authoring_keeps_every_attempt_and_records_observability(tmp_path):
    out = A.run_sync(_run(tmp_path))
    assert [o["status"] for o in out] == ["mock"] * 3
    recs = [json.loads(l) for l in (tmp_path / "authoring.jsonl").read_text().splitlines()]
    a = recs[0]
    for k in ("system", "user", "template", "input_refs", "profile", "raw_output", "parsed", "stop_reason", "schema_fields", "usage", "latency_s"):
        assert k in a
    ev = [json.loads(l) for l in (tmp_path / "live/events.jsonl").read_text().splitlines()]
    assert {"request", "meta_authoring", "meta_review"} <= {e["type"] for e in ev}
    assert len((tmp_path / "api_ledger.jsonl").read_text().splitlines()) == 6


def test_alarm_schema_failure_rate(tmp_path):
    with pytest.raises(A.AlarmStop) as e: A.run_sync(_run(tmp_path, author="mock-meta-author-bad", n_items=8))
    assert e.value.alarm["kind"] == "schema_failure_rate"
    ids = [json.loads(l)["id"] for l in (tmp_path / "authoring.jsonl").read_text().splitlines()]
    assert len(ids) == len(set(ids)) and any(i.endswith("-R2") for i in ids)


def test_alarm_reviewer_rejection_rate(tmp_path):
    with pytest.raises(A.AlarmStop) as e: A.run_sync(_run(tmp_path, reviewer="mock-meta-reviewer-reject", n_items=8))
    assert e.value.alarm["kind"] == "reviewer_rejection_rate"


def test_alarm_production_text_blocks_before_sending(tmp_path):
    with pytest.raises(A.AlarmStop) as e: A.run_sync(_run(tmp_path, privacy_check=lambda t: [{"n": 1}]))
    assert e.value.alarm["kind"] == "production_text_in_request" and not (tmp_path / "api_ledger.jsonl").exists()


def test_alarm_projection_over_cap(tmp_path):
    r = _run(tmp_path, n_items=10, cap_usd=0.01)
    (tmp_path).mkdir(exist_ok=True); (tmp_path / "api_ledger.jsonl").write_text(json.dumps({"cost_usd": 0.005}) + "\n")
    r.records = []
    with pytest.raises(A.AlarmStop) as e: A.check_alarms(r, 1)
    assert e.value.alarm["kind"] == "projection_over_cap" and (tmp_path / "alarms.jsonl").exists()


def test_lineage_diffs_between_versions(tmp_path):
    A.run_sync(_run(tmp_path / "v1", n_items=1)); A.run_sync(_run(tmp_path / "v2", n_items=1))
    reg = tmp_path / "v2/registry.jsonl"; r = json.loads(reg.read_text()); r["item"]["description"] = "MOCK changed"
    reg.write_text(json.dumps(r) + "\n")
    lin = A.lineage([tmp_path / "v1", tmp_path / "v2"], {"tools:get_appointment": {"by": "owner"}})
    v = lin["tools:get_appointment"]
    assert [x["version"] for x in v] == [1, 2] and "MOCK changed" in v[1]["diff_from_previous"] and v[0]["request_ids"]


def test_page_renders_on_mock_run(tmp_path):
    from zen.live import meta_page as MP
    A.run_sync(_run(tmp_path, n_items=2))
    d = MP.collect(tmp_path, 0.0, [], None, {"tools": 2})
    html = MP.render(d)
    assert "Per-layer progress" in html and "Sub-axis reachability" in html and "tools-001-R1" in html


# ---- miner ---------------------------------------------------------------------------------------------------------------------------------
def test_miner_rules_label_and_collapse():
    sys.path.insert(0, str(REPO / "scripts")); import meta_mine_production as MM
    assert MM.label_turns([["A", "the on-road price please"], ["U", "and the EMI?"], ["A", "EMI is"], ["U", "ok"]]) == ["sales", "finance"]


# ---- owner fixes 2026-12-01 ------------------------------------------------------------------------------------------------------------
def test_kat_mixed_direction_chain_fails():
    """SC-M1 (inbound) chained with SC-M2 (outbound) in one call must fail the compiler's direction assertion."""
    from zen.meta.schemas import Composition
    cat = catalog(); sc, *_ = cat.idx()
    mixed = Composition(kind="within_use_case", direction="inbound", scenarios=["SC-M1", "SC-M2"], edges=[])
    assert any("mixed-direction" in x for x in T.direction_problems(mixed, sc))
    same = Composition(kind="within_use_case", direction="inbound", scenarios=["SC-M1", "SC-M4"], edges=[])
    assert T.direction_problems(same, sc) == []


def test_kat_walker_never_takes_a_mixed_direction_edge():
    cat = catalog(); sc, uc, *_ = cat.idx()
    import random
    for s in range(40):
        c = T.walk("SC-M2", "outbound", cat.edges, sc, uc, random.Random(s), {2: 1.0}, {"UC-M1"})
        assert c.scenarios == ["SC-M2"] and "E-M3" not in c.edges      # E-M3 (weight 5) goes outbound -> inbound
    for seed in range(6):
        ci = _compile("DEP-M-SERVICE", "hi-IN", seed=seed)
        assert {sc[x].direction for x in ci.core["composition"]["scenarios"]} == {ci.core["composition"]["direction"]}


def test_kat_tamil_weights_are_borrowed_never_observed():
    e = M.edges()[1]
    ok = TransitionEdge.model_validate({**e, "prov": {"status": "mock"}})
    assert ok.locale_weights["ta-IN"].evidence == "borrowed_from_hi_en"
    bad = copy.deepcopy(e); bad["locale_weights"]["ta-IN"] = {"weight": 1.0, "evidence": "observed", "n_calls": 400}
    with pytest.raises(Exception): TransitionEdge.model_validate(bad)
    low = copy.deepcopy(e); low["locale_weights"]["hi-IN"]["n_calls"] = 4
    with pytest.raises(Exception): TransitionEdge.model_validate(low)


def test_miner_reports_labelled_share_per_language():
    p = REPO / "registries/meta/production_aggregates_dryrun.json"
    d = json.loads(p.read_text())
    assert d["labelled_by_language"]["ta"]["calls"] == 4 and "share" in d["labelled_by_language"]["hi"]
    assert d["locale_evidence"]["ta-IN"].startswith("borrowed_from_hi_en") and d["used_for_selection"] is False


def test_general_norm_group_only_for_three_sub_axes_with_several_behaviours():
    base = dict(id="X", source="obligation", rule="r", step_id="s", step_index=0, phase="act", trigger="t", expected="e", ground_truth={"x": 1},
                failure_caught="f", group="general_norm")
    with pytest.raises(Exception): Checkpoint(sub_axis="A05.S02", accepted_behaviours=["a", "b"], **base)
    with pytest.raises(Exception): Checkpoint(sub_axis="A01.S01", accepted_behaviours=["a"], **base)
    Checkpoint(sub_axis="A06.S01", accepted_behaviours=["a", "b"], **base)
    ci = _compile()
    gn = [c for c in ci.checkpoints if c.group == "general_norm"]
    assert gn and all(c.sub_axis in ("A01.S01", "A06.S01", "A06.S02") and len(c.accepted_behaviours) >= 2 for c in gn)
    assert ci.selection["general_norm_group"]


def test_register_makes_codemix_and_colloquial_derivable_from_zen_prompt():
    ci = _compile()
    assert any(c.sub_axis == "A02.S02" for c in ci.checkpoints)
    assert all(ci.selection["basis"][c.id] == "zen_prompt_register" for c in ci.checkpoints if c.sub_axis in ("A02.S02", "A02.S04"))
    cat = catalog(); cat.prompts = [PromptVersion.model_validate(p) for p in M.prompts(no_register=True)]
    P = packs()
    with pytest.raises(CompileError) as e:
        C.compile_call(cat, "DEP-M-SERVICE", P["hi-IN"], list(P.values()), CoverageLedger(), seed=1, taken=set(), call_date=CALL_DATE)
    assert any("agent register" in p for p in e.value.problems)


def test_pilot_runs_on_mock_and_reports_every_metric(tmp_path):
    sys.path.insert(0, str(REPO / "scripts")); import meta_pilot as MP
    import subprocess
    r = subprocess.run([sys.executable, str(REPO / "scripts/meta_pilot.py"), "--mock", "--out", str(tmp_path), "--items", "2"], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stderr[-800:]
    rep = json.loads((tmp_path / "pilot_report.json").read_text())
    assert len(rep["rows"]) == len(MP.LAYERS)
    for k in ("schema_pass_first", "schema_pass_final", "reviewer_reject", "realism_mean", "near_dup_pairs", "unique_token_ratio", "cost_usd", "served_models"):
        assert k in rep["rows"][0]


def test_pilot_pairs_reviewer_from_another_family():
    sys.path.insert(0, str(REPO / "scripts")); import meta_pilot as MP
    for au, rv in MP.AUTHORS.items():
        assert A.family(au) != A.family(rv) and A.family(au) != "google"


def test_pilot_wide_projection_stops(tmp_path):
    r = _run(tmp_path, n_items=5, projector=lambda: (6.0, 13.0, 12.0))
    with pytest.raises(A.AlarmStop) as e: A.run_sync(r)
    assert e.value.alarm["kind"] == "projection_over_cap" and "pilot-wide" in e.value.alarm["detail"]


def test_model_never_writes_provenance(tmp_path):
    A.run_sync(_run(tmp_path, n_items=1))
    item = json.loads((tmp_path / "registry.jsonl").read_text().splitlines()[0])["item"]
    assert item["prov"]["status"] == "mock" and item["prov"]["request_ids"]


def test_option2_second_reviewer_must_agree_and_disagreements_are_recorded(tmp_path):
    """owner option 2 (2026-12-01): Gemini's verdict is advisory; the other Anthropic model must also accept. Mock: first accepts,
    second rejects -> every item is a recorded disagreement and the layer's rejection counts both."""
    r = _run(tmp_path, n_items=5, second_reviewer="mock-meta-reviewer-reject")
    with pytest.raises(A.AlarmStop) as e: A.run_sync(r)
    assert e.value.alarm["kind"] == "reviewer_rejection_rate"
    recs = [json.loads(l) for l in (tmp_path / "authoring.jsonl").read_text().splitlines()]
    r2 = [x for x in recs if x["role"] == "reviewer2"]
    assert r2 and all(x["disagrees_with_first"] and x["verdict"] == "reject" for x in r2)


def test_pilot_option2_pairs():
    sys.path.insert(0, str(REPO / "scripts")); import meta_pilot as MP
    for au, (rv, second) in MP.OPTION2.items():
        assert A.family(au) == "anthropic" and A.family(rv) == "google" and A.family(second) == "anthropic" and second != au


def test_pilot_option2_mock_report(tmp_path):
    import subprocess
    r = subprocess.run([sys.executable, str(REPO / "scripts/meta_pilot.py"), "--mock", "--option2", "--out", str(tmp_path), "--items", "1"], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stderr[-800:]
    rep = json.loads((tmp_path / "pilot_report.json").read_text())
    assert all("disagreements" in x for x in rep["rows"]) and any(x["disagreements"] for x in rep["rows"])


def test_kat_pilot_preflight_refuses_held_profile():
    """LES-031: the original case (pilot named the unpinned DeepSeek profile on integrity hold) is refused before any request."""
    sys.path.insert(0, str(REPO / "scripts")); import meta_pilot as MP
    bad = MP.preflight(["litellm-deepseek-v4.1-flash", "mock-meta-author"])
    assert len(bad) == 1 and "integrity hold" in bad[0]


def test_lessons_ledger_is_valid_and_enforced_lessons_have_existing_tests():
    sys.path.insert(0, str(REPO / "scripts")); import lessons_report as LR
    ls = LR.load(); assert ls and LR.problems(ls) == []


def test_kat_les036_fenced_reviewer_json_is_parsed_not_rejected():
    """LES-036 original case: the Gemini reviewer's exact output in the option-2 pilot (coverage_map-001-REV)."""
    raw = '```json\n{\n  "verdict": "accept",\n  "reasons": [],\n  "semantic_overlaps": [],\n  "realism": 5\n}\n```'
    assert A.parse_json(raw)["verdict"] == "accept" and A.parse_json(raw)["realism"] == 5 and A.review_problems(A.parse_json(raw)) == []
    assert A.parse_json('{"verdict": "reject", "reasons": [], "realism": 2}')["verdict"] == "reject"


@pytest.mark.parametrize("bad", ['{"verdict": "accept", "realism": 4} {"verdict": "reject", "realism": 1}',      # two objects
                                 '{"verdict": "accept", "reasons": ["ok"], "realism": 4',                         # truncated
                                 'I accept this item; it looks realistic.',                                         # prose only
                                 'Here is my review: {"verdict": "reject", "reasons": ["x"], "realism": 2}',        # prose around an object
                                 '```json\n{"verdict": "accept"}\n{"verdict": "reject"}\n```'])                    # two objects inside a fence
def test_kat_strict_parser_never_infers_a_verdict(bad):
    with pytest.raises(json.JSONDecodeError): A.parse_json(bad)


def test_review_schema_failure_is_unparseable_not_reject():
    assert A.review_problems({"verdict": "maybe", "realism": 3}) and A.review_problems({"verdict": "accept", "realism": 9})


def test_unparseable_reviews_are_retried_with_distinct_ids_and_never_count_as_reject(tmp_path, monkeypatch):
    from zen.fixtures import meta_mocks as MM
    monkeypatch.setattr(MM, "reviewer", lambda req, cfg: {"text": "I think it is fine."})
    out = A.run_sync(_run(tmp_path, n_items=5))            # 5 items x 3 unparseable reviews: no rejection alarm, no inferred verdict
    recs = [json.loads(l) for l in (tmp_path / "authoring.jsonl").read_text().splitlines() if '"role": "reviewer"' in l]
    assert len(recs) == 15 and len({r["id"] for r in recs}) == 15 and all(r["verdict"] is None and not r["parse_ok"] for r in recs)
    assert not (tmp_path / "alarms.jsonl").exists()


# ---- LES-038..041 and amendment A6 ---------------------------------------------------------------------------------------------------
def test_kat_les038_tool_operation_enum_is_in_the_schema_shown_to_authors():
    s = json.dumps(ToolSpec.model_json_schema())
    assert all(op in s for op in ("dispatch", "escalate", "quote")) and "get" not in json.loads(s)["$defs"].get("Operation", {}).get("enum", [])
    assert "operation is one of read|create|update|cancel|quote|dispatch|escalate|list" in A.rules_text("tools")


def test_kat_les039_scenario_cross_field_rules_are_stated():
    t = A.rules_text("scenarios")
    assert "inform_result must name a tool" in t and "SAME path" in t and A.template_id("scenarios").startswith("meta-scenarios@2#")


@pytest.mark.parametrize("ok", ["the customer may want a callback on {customer_phone}", "share the quote on WhatsApp and set up NACH for the EMIs",
                                "I've checked the job card.\nCheck the slot first.\n- Confirm the visit"])
def test_kat_les040_literal_validator_false_positives_pass(ok):
    t = SituationTemplate.model_validate({**M.templates()[0], "agent_brief": ok})
    assert V.literal_leaks(t, V.gazetteer(None, packs().values())) == []


def test_kat_les041_transition_refs_carry_scenario_names():
    sys.path.insert(0, str(REPO / "scripts")); import meta_pilot as MP
    r = MP.refs()["unobserved_transitions"]
    assert all(x.startswith("from AUT-") and "'" in x and " to AUT-" in x for x in r)


def test_owner_layer_authors_and_repilot_plan():
    sys.path.insert(0, str(REPO / "scripts")); import meta_pilot as MP
    assert MP.LAYER_AUTHOR["prompts"] == "engine-claude-opus" and MP.LAYER_AUTHOR["tools"] == "litellm-sonnet"
    assert [l for l, _, _ in MP.REPILOT] == ["tools", "scenarios", "situation_templates", "unobserved_transitions", "locale_phrasing", "prompts"]


def test_repilot_runs_on_mock(tmp_path):
    import subprocess
    r = subprocess.run([sys.executable, str(REPO / "scripts/meta_pilot.py"), "--mock", "--repilot", "--out", str(tmp_path)], capture_output=True, text=True, cwd=REPO)
    assert r.returncode == 0, r.stderr[-800:]
    st = json.loads((tmp_path / "pilot_status.json").read_text()); assert len(st) == 6


def test_a6_variant_carries_basis_asof_fuel_cc_and_tolerance_capped():
    from zen.meta.schemas import Domain, Variant
    with pytest.raises(Exception): Variant(name="x", price=1, price_basis="ex_showroom", price_as_of="2026-01-01", fuel="petrol")   # no cc
    Variant(name="ev", price=1, price_basis="on_road", price_as_of="2026-01-01", fuel="electric")
    with pytest.raises(Exception): Domain.model_validate({**M.domain(), "price_tolerance": 0.15})


def test_a6_regulatory_claims_need_approved_sourced_facts():
    from zen.meta.schemas import SourcedFact, Approval
    item = {"id": "UC-X", "policies": [{"text": "GST on small cars is 18 percent"}], "regulatory_limits": {"gst": "FACT-GST-CAR-SMALL-PETROL"}}
    probs = V.regulatory_fact_problems(item, {})
    assert any("literal regulatory" in p for p in probs) and any("not an approved" in p for p in probs)
    f = SourcedFact(id="FACT-GST-CAR-SMALL-PETROL", key="gst_rate_percent", value=18, scope={"vehicle_category": "car"}, source_url="https://example.gov/x",
                    source_title="t", as_of="2025-09-22", recheck_by="2026-03-01", evidence={"value_found_in_source": True},
                    status="approved", approval=Approval(by="test-fixture", at="2026-12-01", batch="T"))
    ok = {"id": "UC-X", "policies": [{"text": "GST applies as {fact:FACT-GST-CAR-SMALL-PETROL}"}], "regulatory_limits": {"gst": f.id}}
    assert V.regulatory_fact_problems(ok, {f.id: f}) == []
    with pytest.raises(Exception): SourcedFact(**{**f.model_dump(), "evidence": {}})                   # approved without the value found


def test_a6_reviewer_needs_source_is_neither_accept_nor_reject():
    assert A.review_problems({"verdict": "needs_source", "realism": 3, "regulatory_claims": ["GST 18%"]}) == []
    assert A.review_problems({"verdict": "needs_source", "realism": 3})            # must list the claims


# ---- owner fix 4 (stt-profile/1, amendment A7) ---------------------------------------------------------------------------------------
def test_fix4_caller_stt_profile_is_a_deployment_property_not_a_draw():
    P = packs(); cat = catalog()
    for seed in range(4):
        a = C.compile_call(cat, "DEP-M-SALES", P["hi-IN"], list(P.values()), CoverageLedger(), seed=seed, taken=set(), call_date=CALL_DATE)
        assert a.stt_script_mode == "roman"                                  # DEP-M-SALES hi-IN = romanised, every call
    d = cat.deployments[0].model_copy(update={"caller_stt_profile": {}}); cat.deployments = [d] + cat.deployments[1:]
    with pytest.raises(CompileError): C.compile_call(cat, d.id, P["hi-IN"], list(P.values()), CoverageLedger(), seed=1, taken=set(), call_date=CALL_DATE)


def test_fix4b_romanised_or_mixed_profile_adds_a02s03_on_the_first_reply():
    P = packs(); cat = catalog()
    ci = C.compile_call(cat, "DEP-M-SALES", P["hi-IN"], list(P.values()), CoverageLedger(), seed=2, taken=set(), call_date=CALL_DATE)
    first = [c for c in ci.checkpoints if c.sub_axis == "A02.S03"]
    assert first and first[0].step_index == 0 and first[0].rule.endswith("first-reply") and first[0].ground_truth["caller_profile"] == "roman"


def test_fix4b_script_convention_required_in_both_prompts():
    ps = {(p["deployment_id"], p["kind"]): PromptVersion.model_validate(p) for p in M.prompts()}
    z = ps[("DEP-M-SERVICE", "zen_prompt")]
    reg = {k: {kk: vv for kk, vv in v.items() if kk != "script"} for k, v in z.agent_register.items()}
    p2 = ps[("DEP-M-SERVICE", "production_prompt")].model_copy(update={"agent_register": reg})
    assert any("no script convention" in x for x in V.prompt_pair_problems(p2, z.model_copy(update={"agent_register": reg})))


def test_kat_les047_locale_item_status_reflects_the_reviews(tmp_path):
    """re-pilot 2026-12-01: locale items kept prov.status 'proposed' next to _prov, so the registry hid the reviewed/rejected outcome."""
    r = _run(tmp_path, layer="locale_phrasing", n_items=1, refs=["hi-IN"])
    r.author = "mock-meta-author"
    A.run_sync(r)
    item = json.loads((tmp_path / "registry.jsonl").read_text().splitlines()[0])["item"]
    assert "prov" not in item and item["_prov"]["status"] == "mock" and item["_prov"]["reviewer"]

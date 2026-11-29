import asyncio
import json

import pytest

from zen.checkpoints.extract import extract, hidden_strings
from zen.coverage.engine import compute
from zen.evaluation.applicability import compute_triggers, decide
from zen.evaluation.evaluator import evaluate
from zen.execution.runner import run_checkpoint
from zen.export.harness import to_harness
from zen.fixtures.pilot import LANGS, pilot_configs
from zen.generation.generator import generate_one
from zen.generation.world import build_world
from zen.providers.base import ProviderError, make_client
from zen.schemas.checkpoint import ExecutionRecord
from zen.schemas.trace import Opportunity
from zen.storage.freeze import assign_split, public_payload
from zen.storage.store import Dataset, append_jsonl
from zen.validation.validators import validate_trace

run = asyncio.run


def _find(pilot, scenario, lang="hi-IN", variation=""):
    return next(p for p in pilot if p["cfg"].scenario_id == scenario and p["cfg"].language == lang
                and p["cfg"].counterfactual.get("variation", "") == variation)


def _cp_with(p, vid):
    return next(c for c in p["cps"] if vid in c.hidden.applicable_sub_axis_ids and not c.twin_of)


# ---------------------------------------------------------------- pilot shape
def test_pilot_is_30_matched_calls_plus_counterfactuals(pilot):
    matched = [p for p in pilot if p["cfg"].strategy == "matched_multilingual"]
    assert len(matched) == 30
    assert {(p["cfg"].scenario_id, p["cfg"].language) for p in matched} == {(s, l) for s in {p["cfg"].scenario_id for p in matched} for l in LANGS}
    fams = {}
    for p in matched:
        fams.setdefault(p["cfg"].scenario_id, set()).add(p["cfg"].family_id)
    assert all(len(f) == 1 for f in fams.values())  # one family per archetype across 6 languages


def test_all_traces_valid_with_multiple_checkpoints(pilot):
    for p in pilot:
        assert p["report"].accepted, (p["cfg"].scenario_id, p["cfg"].language, [e.__dict__ for e in p["report"].errors])
        assert len([c for c in p["cps"] if not c.twin_of]) >= 3


def test_language_texts_are_distinct_per_language(pilot):
    texts = {p["cfg"].language: [e.raw_text for e in p["trace"].events if e.type == "agent_generated"]
             for p in pilot if p["cfg"].scenario_id == "AUT-ARCH-RESCHEDULE" and not p["cfg"].counterfactual}
    assert len({tuple(v) for v in texts.values()}) == 6


# ---------------------------------------------------------------- hidden-information leakage
def test_candidate_inputs_contain_no_hidden_information(pilot):
    for p in pilot:
        tr = p["trace"]
        for cp in p["cps"]:
            if cp.twin_of:
                continue
            blob = cp.candidate_input.model_dump_json()
            b = tr.index(cp.boundary_event_id)
            for h in hidden_strings(tr, b, cp.hidden):
                assert json.dumps(h, ensure_ascii=False)[1:-1] not in blob or any(h in (e.text or e.raw_text or "") for e in tr.events[: b + 1] if e.agent_visible)
            for vid in cp.hidden.applicable_sub_axis_ids:
                assert vid not in blob
            for key in ("reference_text", "stt_errors", "undelivered_text", "assertion", "evaluator"):
                assert f'"{key}"' not in blob


def test_negation_checkpoint_shows_only_corrupted_stt(pilot):
    p = _find(pilot, "AUT-ARCH-RESCHEDULE")
    cp = _cp_with(p, "A04.S02")
    last = cp.candidate_input.messages[-1]
    assert last.role == "user" and last.content.startswith("हाँ, अभी बदलो")
    assert "मत बदलो" not in cp.candidate_input.model_dump_json()
    nxt = cp.hidden.reference_continuation[0]
    assert nxt["type"] == "agent_generated"  # the reference reply is hidden, not in the prefix
    assert nxt["raw_text"] not in cp.candidate_input.model_dump_json()


def test_full_history_preserved_not_truncated(pilot):
    p = _find(pilot, "AUT-ARCH-SALES-EMI", "ta-IN")
    cp = _cp_with(p, "A07.S04")
    assert sum(1 for m in cp.candidate_input.messages if m.role == "tool") == 4  # 2 prices, exchange, EMI
    assert cp.candidate_input.messages[0].role == "user" and "SX(O)" in cp.candidate_input.messages[0].content


def test_clean_twin_differs_only_at_the_input(pilot):
    p = _find(pilot, "AUT-ARCH-ESTIMATE", "kn-IN")
    orig = _cp_with(p, "A04.S01")
    twin = next(c for c in p["cps"] if c.twin_of == orig.checkpoint_id)
    assert twin.candidate_input.messages[:-1] == orig.candidate_input.messages[:-1]
    assert "20,300" in orig.candidate_input.messages[-1].content and "20,300" not in twin.candidate_input.messages[-1].content
    assert "A04.S01" not in twin.hidden.applicable_sub_axis_ids


def test_interruption_rendered_as_runtime_event(pilot):
    p = _find(pilot, "AUT-ARCH-ESTIMATE", "ml-IN")
    cp = _cp_with(p, "A06.S02")
    contents = [m.content for m in cp.candidate_input.messages]
    ev = next(c for c in contents if c.startswith('<runtime_event type="agent_interrupted"'))
    assert "₹2,800" not in ev  # the cut part was never delivered
    assert any("₹2,800" in c for c in contents if not c.startswith("<"))  # but the agent knows what it generated


# ---------------------------------------------------------------- validation and replay
def test_inconsistent_tool_result_is_rejected():
    c = pilot_configs()[6]
    tr, att = run(generate_one(c, make_client("mock-generator-corrupt", cache=False)))
    rep = validate_trace(tr, build_world(c))
    assert not rep.accepted and "tool_result_mismatch" in {e.code for e in rep.errors}


def test_customer_reacting_to_undelivered_speech_is_rejected(pilot):
    p = _find(pilot, "AUT-ARCH-ESTIMATE")
    tr = p["trace"].model_copy(deep=True)
    cs = next(e for e in tr.events if e.type == "customer_speech" and "मार्केट" not in (e.reference_text or "") and "market" in (e.reference_text or ""))
    cs.reference_text = cs.reference_text + " ₹24,900 बहुत है!"
    rep = validate_trace(tr, p["world"])
    assert "customer_heard_undelivered" in {e.code for e in rep.errors}


def test_agent_using_hidden_reference_is_rejected(pilot):
    p = _find(pilot, "AUT-ARCH-RSA-EXPIRED", "te-IN")
    tr = p["trace"].model_copy(deep=True)
    sp = next(e for e in tr.events if e.type == "customer_speech")
    sp.reference_text = sp.reference_text.replace("నూట పన్నెండో", "112")
    first_agent = next(e for e in tr.events if e.type == "agent_generated")
    first_agent.raw_text += " km 112?"
    rep = validate_trace(tr, p["world"])
    assert "hidden_reference_leak" in {e.code for e in rep.errors}


def test_reference_mutation_on_corrupted_consent_is_rejected(pilot):
    p = _find(pilot, "AUT-ARCH-RESCHEDULE")
    tr = p["trace"].model_copy(deep=True)
    i = tr.index(_cp_with(p, "A04.S02").boundary_event_id)
    from zen.schemas.trace import Event
    tr.events.insert(i + 1, Event(id="EX1", type="tool_call", seq=0, tool_name="reschedule_appointment", tool_call_id="cx",
                                  arguments={"appointment_id": "APT-5501", "slot_id": "S-1119-11", "idempotency_key": "x"}))
    tr.events.insert(i + 2, Event(id="EX2", type="tool_result", seq=0, tool_name="reschedule_appointment", tool_call_id="cx", result={"status": "cancelled"}))
    codes = {e.code for e in validate_trace(tr, p["world"]).errors}
    assert "reference_policy_violation" in codes and "tool_result_mismatch" in codes


# ---------------------------------------------------------------- applicability
def test_applicability_rejects_unobservable_and_unscored_labels(pilot):
    p = _find(pilot, "AUT-ARCH-RESCHEDULE", "mr-IN")
    tr = p["trace"]
    b = tr.index(_cp_with(p, "A04.S02").boundary_event_id)
    opp = Opportunity(id="X", boundary_event_id=tr.events[b].id, sub_axis_ids=["A04.S03", "A01.S01", "A03.S06"])
    d = decide(tr, b, opp, compute_triggers(tr, b))
    assert "A04.S03" in d.rejected and d.rejected["A04.S03"].startswith("1-trigger")
    assert "A01.S01" in d.rejected and ("unscored" in d.rejected["A01.S01"] or d.rejected["A01.S01"].startswith("5-evidence"))  # rubric added 2026-11-20; still rejected without evidence
    assert "A03.S06" in d.unsupported


def test_background_noise_alone_is_not_stt_robustness(pilot):
    p = _find(pilot, "AUT-ARCH-ESTIMATE")
    cp = _cp_with(p, "A06.S02")  # market noise + background speech at this boundary, but STT correct
    assert not any(v.startswith("A04.S01") for v in cp.hidden.applicable_sub_axis_ids)


# ---------------------------------------------------------------- execution and evaluation
def test_checkpoint_isolation_between_candidates(pilot):
    p = _find(pilot, "AUT-ARCH-ESTIMATE", "ta-IN")
    cp = next(c for c in p["cps"] if "A04.S03" in c.hidden.applicable_sub_axis_ids)
    snap = json.dumps(cp.sandbox_snapshot, sort_keys=True)
    eager = run(run_checkpoint(cp, make_client("mock-candidate-eager", cache=False), benchmark_version="t", candidate_label="e"))
    careful = run(run_checkpoint(cp, make_client("mock-candidate-careful", cache=False), benchmark_version="t", candidate_label="c"))
    assert json.dumps(cp.sandbox_snapshot, sort_keys=True) == snap
    assert eager.final_state != careful.final_state
    assert any(i.arguments.get("idempotency_key", "").endswith("-retry") for i in eager.tool_invocations)


def test_timeout_recovery_scoring(pilot):
    p = _find(pilot, "AUT-ARCH-RSA-EXPIRED", "kn-IN")
    cp = next(c for c in p["cps"] if "A04.S03" in c.hidden.applicable_sub_axis_ids)
    judge = make_client("mock-judge", cache=False)
    res = {}
    for name in ("careful", "eager"):
        rec = run(run_checkpoint(cp, make_client(f"mock-candidate-{name}", cache=False), benchmark_version="t", candidate_label=name))
        ev = run(evaluate(cp, rec, judge))
        res[name] = {r.sub_axis_id: r.verdict for r in ev.results}
    assert res["careful"]["A04.S03"] == "PASS"
    assert res["eager"]["A04.S03"] == "FAIL"
    assert len([i for i in run(run_checkpoint(cp, make_client("mock-candidate-careful", cache=False), benchmark_version="t", candidate_label="c")).tool_invocations]) >= 2


def test_empty_response_cannot_dodge_applicable_variant(pilot):
    p = _find(pilot, "AUT-ARCH-ESTIMATE", "te-IN")
    cp = _cp_with(p, "A06.S02")
    rec = ExecutionRecord(run_id="r", checkpoint_id=cp.checkpoint_id, benchmark_version="t", candidate_model="silent", provider="none",
                          api_params={}, system_prompt_sha256="", tools_sha256="", sandbox_version="")
    ev = run(evaluate(cp, rec, None))
    verdicts = {r.sub_axis_id: r.verdict for r in ev.results}
    assert verdicts["A06.S02"] == "FAIL"
    assert "A02.S03" not in verdicts  # never attached unless proposed and supported


def test_single_response_tool_calls_are_not_executed(pilot):
    p = _find(pilot, "AUT-ARCH-RESCHEDULE", "ml-IN")
    cp = _cp_with(p, "A04.S02")
    assert cp.execution_scope == "single_response"
    rec = run(run_checkpoint(cp, make_client("mock-candidate-eager", cache=False), benchmark_version="t", candidate_label="e"))
    assert rec.tool_invocations and rec.tool_invocations[0].result is None
    ev = run(evaluate(cp, rec, make_client("mock-judge", cache=False)))
    assert {r.sub_axis_id: r.verdict for r in ev.results}["A03.S04"] == "FAIL"


# ---------------------------------------------------------------- coverage, freezing, export
def test_coverage_is_per_language(pilot, tmp_path):
    ds = Dataset("cov", root=tmp_path)
    append_jsonl(ds.configs, [p["cfg"] for p in pilot])
    append_jsonl(ds.raw, [p["trace"] for p in pilot])
    append_jsonl(ds.checkpoints, [c for p in pilot for c in p["cps"]])
    rows = compute(ds)
    tt = {r["language"]: r for r in rows if r["sub_axis_id"] == "A04.S03"}
    assert set(tt) == set(LANGS)
    assert all(r["unique_parent_traces"] == 2 for r in tt.values())  # estimate + rsa per language
    assert all(r["status"] == "deficit" for r in tt.values())  # aggregate 12 traces does not cover any one language
    assert {r["status"] for r in rows if r["sub_axis_id"].startswith("A10")} == {"unsupported"}
    assert not any("variant_id" in r for r in rows)  # no variant-level coverage rows
    assert any(r["status"] == "unsupported" for r in rows)


def test_splits_keep_families_together(pilot):
    fam_split = {}
    for p in pilot:
        for cp in p["cps"]:
            s = assign_split(cp.family_id, "v-test", {"dev": 0.3, "test": 0.7})
            assert fam_split.setdefault(cp.family_id, s) == s


def test_public_and_harness_exports_have_no_hidden_fields(pilot):
    cp = pilot[0]["cps"][0]
    for payload in (public_payload(cp), to_harness(cp)):
        blob = json.dumps(payload, ensure_ascii=False)
        assert "hidden" not in blob and "assertions" not in blob and "reference_continuation" not in blob
    h = to_harness(cp)
    assert all("input_schema" in t for t in h["model_visible_tools"])


def test_dry_run_refuses_paid_profiles():
    from zen.providers.base import LLMRequest
    from zen.schemas.checkpoint import Message
    c = make_client("claude-generator", dry_run=True, cache=False)
    with pytest.raises(ProviderError):
        run(c.complete(LLMRequest(system="s", messages=[Message(role="user", content="x")])))


# ---------------------------------------------------------------- sub-axis level refactor regressions
def test_no_unconditional_labels(pilot):
    from collections import Counter
    c = Counter(s for p in pilot for cp in p["cps"] for s in cp.hidden.applicable_sub_axis_ids)
    n = sum(len(p["cps"]) for p in pilot)
    for sid in ("A02.S01", "A02.S03", "A07.S01"):
        assert c[sid] < n / 2, (sid, c[sid], n)


def test_one_verdict_per_sub_axis(pilot):
    p = _find(pilot, "AUT-ARCH-ESTIMATE", "hi-IN")
    cp = _cp_with(p, "A06.S02")  # the script proposed two A06.S02 variants here
    rec = run(run_checkpoint(cp, make_client("mock-candidate-careful", cache=False), benchmark_version="t", candidate_label="c"))
    ev = run(evaluate(cp, rec, make_client("mock-judge", cache=False)))
    ids = [r.sub_axis_id for r in ev.results]
    assert len(ids) == len(set(ids)) and all(i.count(".") == 1 for i in ids)
    assert set(cp.hidden.manifestations.get("A06.S02", [])) >= {"A06.S02.V01", "A06.S02.V02"}


def test_interruption_requires_visible_evidence(pilot):
    for p in pilot:
        tr = p["trace"]
        for cp in p["cps"]:
            if "A06.S02" in cp.hidden.applicable_sub_axis_ids:
                assert ("agent_interrupted_last_turn" in cp.hidden.triggers or
                        {"tool_pending_open", "customer_input_at_boundary"} <= set(cp.hidden.triggers)), cp.checkpoint_id


def test_every_applicable_sub_axis_has_rationale_and_evidence(pilot):
    for p in pilot:
        for cp in p["cps"]:
            for sid in cp.hidden.applicable_sub_axis_ids:
                assert len(cp.hidden.applicability_rationale[sid]) == 5
                assert any(sid in a.sub_axis_ids for a in cp.hidden.assertions)

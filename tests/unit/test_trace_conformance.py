import asyncio
import copy
import json
from pathlib import Path

import pytest

from zen.evaluation import mutation_split as MS
from zen.providers.base import LLMResponse
from zen.qa import trace_conformance as TC
from zen.qa.trace_export import build, render
from zen.qa.tts_profile import check as tts
from zen.schemas.checkpoint import Usage
from zen.simulation import fault_bank as FB

FIX = sorted((Path(__file__).parents[1] / "fixtures/integrity").glob("hi10_*.json"))


def good():
    e = [{"id": "E1", "type": "call_started"}, {"id": "E2", "type": "agent_generated", "raw_text": "जी, आपका booking number बताइए?"},
         {"id": "E3", "type": "customer_speech", "reference_text": "BK दो तीन… zero एक"},
         {"id": "E4", "type": "stt_final", "source_event_id": "E3", "text": "BK 2307", "stt_errors": [{"type": "numeric", "source": "designed", "calibrated": False}]},
         {"id": "E5", "type": "tool_call", "tool_name": "get_booking", "arguments": {"booking_id": "BK-2307"}, "tool_call_id": "t1"},
         {"id": "E6", "type": "tool_error", "tool_name": "get_booking", "tool_call_id": "t1", "error": "not_found"},
         {"id": "E7", "type": "agent_generated", "raw_text": "यह number नहीं मिला, एक बार फिर बता दीजिए?"},
         {"id": "E8", "type": "customer_speech", "reference_text": "अच्छा"}, {"id": "E9", "type": "barge_in"},
         {"id": "E10", "type": "tts_interrupted", "source_event_id": "E7", "delivered_text": "यह number नहीं मिला,", "undelivered_text": "एक बार फिर बता दीजिए?"},
         {"id": "E11", "type": "stt_final", "source_event_id": "E8", "text": "acha", "stt_errors": []}, {"id": "E12", "type": "no_input", "duration_ms": 6000}]
    rec = {"status": "realised", "ended_by": "agent", "trace": {"trace_id": "SIM-1", "family_id": "SIT-1", "scenario_id": "X", "language": "hi-IN", "initial_state": {}, "events": e},
           "receipts": [{"tool": "get_booking", "arguments": {"booking_id": "BK-2307"}, "n": 1, "hmac": "abcdef0123", "committed": False}], "runtime_decisions": [], "requests": []}
    sit = {"seed": 5, "direction": "inbound", "customer": {"persona": "p", "intentions": []}, "customer_reason_for_call": "r", "opportunity_designs": []}
    q = {"CP1": {"acceptable": ["re-ask"], "forbidden": ["act on it"], "required": "r"}}
    cp = {"checkpoint_id": "CP1", "boundary_event_id": "E6", "twin_of": None, "hidden": {"applicable_sub_axis_ids": ["A04.S01"], "assertions": [{"type": "semantic", "params": {}}], "qualification": {"status": "qualified"}}}
    return build(rec, sit, {"agent": "a"}, [cp], q, [{"stage": "judge", "inr": 1.0}])


def test_good_trace_passes_and_renders():
    g = good()
    assert TC.check(g, [], stage="final") == []
    md = render(g)
    for x in ("CLEAN   BK दो तीन… zero एक", "LLM_IN  BK 2307", "agent_reply_interrupted at_word=4", "receipt=R1-abcdef01", "no_input 6000ms", "G10_opportunities"):
        assert x in md, x
    blind = render(g, reveal=False)
    assert "SIM-1" not in blind and "header" not in blind and "A04.S01" not in blind


BREAK = {"tool_without_receipt": lambda g: next(x for x in g["turns"] if x["who"] == "tool").update(receipt_id=None),
         "header_missing:G4": lambda g: g["header"].pop("G4_world_state"), "header_version_missing:tts_profile": lambda g: g["header"]["G8_release"].pop("tts_profile"),
         "customer_clean_missing": lambda g: next(x for x in g["turns"] if x["who"] == "customer").update(clean=""),
         "cut_without_unspoken": lambda g: next(x for x in g["turns"] if x.get("cut"))["cut"].update(unspoken=""),
         "fault_source_bad": lambda g: g["realised"]["faults"][0].update(source="?"), "fault_claims_real_component": lambda g: g["realised"]["faults"][0].update(source="real_component"),
         "fault_log_missing": lambda g: g.pop("realised"), "hidden_material": lambda g: next(x for x in g["turns"] if x["who"] == "customer").update(llm_in=["the sub_axis is"]),
         "ledger_missing": lambda g: g.update(ledger=[]), "checkpoint_forbidden_missing": lambda g: g["checkpoints"][0].update(forbidden=None), "no_turns": lambda g: g.update(turns=[])}


@pytest.mark.parametrize("k", sorted(BREAK))
def test_broken_traces_fail(k):
    g = copy.deepcopy(good()); BREAK[k](g)
    assert any(p.startswith(k) for p in TC.check(g, [], stage="final")), k


def test_canary_and_grounding_and_tts():
    g = good(); next(x for x in g["turns"] if x["who"] == "customer")["llm_in"] = ["when the customer accepts"]
    assert any("hidden_material" in p for p in TC.check(g, [], hidden=["when the customer accepts"]))
    assert "ungrounded:ungrounded_number" in TC.check(good(), ["ungrounded_number"])
    g = good(); x = next(x for x in g["turns"] if x["who"] == "agent"); x["tts_findings"] = tts("₹5 ठीक है")
    assert any("tts_ascii_digits" in p for p in TC.check(g, []))


@pytest.mark.parametrize("t,code", [("ठीक है 5 बजे", "tts_ascii_digits"), ("**ठीक** है", "tts_markup"), ("- पहला", "tts_markup"), ("₹ देना है", "tts_symbols"), ("aapka booking ho gaya", "tts_romanised_hindi")])
def test_tts_findings(t, code):
    assert code in {f["code"] for f in tts(t)}


def test_tts_clean():
    for t in ("आपकी booking हो गई, number BK दो तीन शून्य एक। Driver दस बजे आएगा।", "जी, EMI ग्यारह हज़ार चार सौ पचास रुपये है।<end_call/>", "Saturday का slot खाली है, book कर दूँ?"):
        assert tts(t) == [], t


def test_fault_bank(tmp_path):
    assert FB.load() == []
    f = tmp_path / "b.yaml"; f.write_text("entries: [{id: x, fault: F1, provenance: made_up, evidence: e, pattern: {find: a, replace: b}}]")
    with pytest.raises(ValueError):
        FB.load(f)
    e = [{"id": "x", "fault": "F1", "provenance": "real_call", "evidence": "agg", "pattern": {"find": "4507", "replace": "4570"}}]
    assert FB.under_produced({"F1": 1}, {"F1": 5, "F2": 0}) == {"F1"}
    out, tag = FB.inject("mh 4507", {"F1"}, e); assert out == "mh 4570" and tag["source"] == "fault_bank"
    assert FB.inject("mh 4507", set(), e) == ("mh 4507", None)


def test_mutation_split_two_requests_per_family_disjoint_sets(monkeypatch):
    monkeypatch.setenv("ZEN_MUTATION_MODE", "split")
    from zen.schemas.checkpoint import Checkpoint
    D = Path.home() / "zen_experiments/cplus-smoke2-20261124/calls"
    fs = list(D.glob("*/downstream/qualified_checkpoints.jsonl"))
    if not fs:
        pytest.skip("stored items not on this host")
    cps = [Checkpoint.model_validate_json(l) for l in fs[0].read_text().splitlines()][:3]

    class G:
        n = 0

        async def complete(self, req):
            G.n += 1; v = req.stage == "mutation_valid"
            mk = lambda s: [{"kind": f"{'valid' if v else 'bad'}_{s}{i}", "text": f"{s}{i}", "tool_calls": [], "why": ""} for i in range(2 if v else 3)]
            return LLMResponse(json.dumps({"items": [{"item": f"I{k}", "A": mk("A"), "B": mk("B")} for k in (1, 2)]}), [], Usage(), "m", "p")
    asyncio.run(MS.prepare(cps, [{} for _ in cps], G(), G()))
    assert G.n == 2
    ref = {"text": "r", "tool_calls": [{"name": a.params["name"], "arguments": a.params.get("args_subset") or {}} for a in cps[0].hidden.assertions if a.type == "tool_called" and a.params.get("name")]}
    a, b = MS.take(cps[0], ref), MS.take(cps[0], ref)
    assert {c["text"] for c in a if c["label"] == "generated"}.isdisjoint({c["text"] for c in b if c["label"] == "generated"})
    assert {c["expected"] for c in a if c["kind"].startswith("bad")} == {"FAIL"} and MS.take(cps[0], ref) is None and MS.take(cps[2], ref) is None
    assert all(c["expected"] == "FAIL" for c in MS.programmatic(cps[0], ref))

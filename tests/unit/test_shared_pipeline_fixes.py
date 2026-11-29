"""Shared pipeline fixes (2026-11-23): stt-numeric/2 (spoken-number recognition changes are numeric; F18) and
proposal-completion/1 (assessed applicable+measurable pairs are completed or retracted), plus explicit discovery
transport failures. Offline; fake reviewer; works on any trace (Method C or W)."""
import asyncio
import json
import os
import types
from types import SimpleNamespace

from zen.evaluation.discovery import candidates, completion_pairs, shortlist
from zen.validation.spoken_numbers import numeric_change, number_values


# ---------------------------------------------------------------- stt-numeric/2
def test_numeric_change_spoken_and_digits():
    assert numeric_change("UP32EF2210", "UP32EF2810")["unsaid_values_received"] == [2810]
    assert numeric_change("यूपी बत्तीस ई एफ बाईस दस", "यूपी बत्तीस ई एफ बाईस अस्सी")["unsaid_values_received"] == [80]
    assert numeric_change("do lakh pachaas hazaar", "2050")["unsaid_values_received"] == [2050]     # Metadata v2 F18


def test_numeric_change_ignores_format_drops_and_ranges():
    assert numeric_change("do hazaar", "2000") is None                       # same value, other form
    assert numeric_change("मेरा नाम राकेश है", "मेरा नाम रमेश है") is None       # not a number
    assert numeric_change("सत्तर-अस्सी हज़ार", "70000 80000") is None           # hyphenated range read as a range
    assert numeric_change("70-80 hazaar", "70 80000") is None                # detached range bound is not a new number
    assert numeric_change("2000 ya 21300", "21300") is None                  # a dropped number is not an unsaid number
    assert number_values("atthaarah hazaar paanch sau aur 18500") == sorted(set(number_values("atthaarah hazaar paanch sau aur 18500")))


def test_numeric_change_superset_of_digit_rule_on_digit_cases():
    for a, b in [("4821", "4800"), ("60000", "70000"), ("₹72", "₹42")]:
        assert numeric_change(a, b) is not None


def test_runtime_labels_spoken_number_change_numeric_with_evidence():
    from zen.simulation.runtime import Runtime

    class R:
        async def realise(self, u, l, c, ch):
            return "यूपी बत्तीस ई एफ बाईस अस्सी", "test"
    rt = Runtime("hi-IN", {}, 1, R(), stochastic=False)
    rt.start()
    asyncio.run(rt.customer_speech("यूपी बत्तीस ई एफ बाईस दस", []))
    err = [x for e in rt.events if e.type == "stt_final" for x in (e.stt_errors or [])][0]
    assert err["type"] == "numeric" and err["numeral_evidence"]["unsaid_values_received"] == [80]


# ---------------------------------------------------------------- proposal-completion/1
def _trace():
    from tests.unit.test_author_mode import SIT, Scripted, _call
    from zen.schemas.trace import Trace
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import build, load
    sit = load(SIT)
    call = _call()
    call["turns"][4] = {"speaker": "customer", "said": "नहीं, UP32EF2210", "mode": "reply"}   # full value visible again
    rec, _ = asyncio.run(run_author(sit, Scripted(call), ["A04.S01"]))
    return Trace.model_validate(rec.trace), build(sit)


def test_completion_pairs_deterministic():
    sl = [{"boundary_event_id": "E5", "sub_axis_id": "A05.S02"}, {"boundary_event_id": "E9", "sub_axis_id": "A07.S04"}]
    ass = [{"boundary_event_id": "E5", "sub_axis_id": "A05.S02", "applicable": True, "measurable": True},
           {"boundary_event_id": "E9", "sub_axis_id": "A07.S04", "applicable": True, "measurable": False}]
    assert completion_pairs(ass, [], sl) == [sl[0]]
    assert completion_pairs(ass, [{"boundary_event_id": "E5", "sub_axis_id": "A05.S02"}], sl) == []


class Reviewer:
    """First discovery call: assesses one shortlisted pair applicable+measurable but proposes nothing.
    Completion call: proposes it. Records every stage it was called for."""
    p = SimpleNamespace(profile="mock-reviewer")

    def __init__(self, pair, fail=False):
        self.pair, self.fail, self.stages = pair, fail, []

    async def complete(self, req):
        self.stages.append(req.stage)
        if self.fail:
            raise RuntimeError("HTTP 503: Service Unavailable")
        b, s = self.pair
        a = {"boundary_event_id": b, "sub_axis_id": s, "applicable": True, "measurable": True, "scope": "single_response"}
        if req.stage == "discovery":
            body = {"opportunities": [], "assessments": [a]}
        else:
            body = {"opportunities": [{"boundary_event_id": b, "sub_axis_id": s, "execution_scope": "single_response",
                                       "assertions": [{"type": "no_such_check"}], "rationale": "test"}], "assessments": [a]}
        return SimpleNamespace(text=json.dumps(body), tool_calls=[], model="mock", usage=None, raw={})


def _discover(t, w, client):
    from zen import orchestrator as O
    os.environ["ZEN_DISCOVERY_VERSION"] = "discovery/2"
    stub = types.SimpleNamespace(exp="t", batch=0, log=lambda step, **kw: None)
    return asyncio.run(O._discover([t], {t.provenance.config_id: w}, client, stub, "t"))[t.trace_id]


def test_completion_recovers_measurable_unproposed_pair():
    t, w = _trace()
    first = shortlist(t, candidates(t))[0]
    pair = (first["boundary_event_id"], first["sub_axis_id"])
    rv = Reviewer(pair)
    entry = _discover(t, w, rv)
    assert rv.stages == ["discovery", "discovery_completion"]
    assert entry["proposal_completion"]["gap"] == [list(pair)]
    assert entry["proposal_completion"]["completed"] == [list(pair)]
    assert any(p.get("proposal_completion") == "proposal-completion/1" for p in entry["proposed"])
    # completed proposals face the SAME deterministic verification: this mock's invalid assertion is rejected there
    assert entry["verified"] == [] and entry["rejected_by_verification"][0]["problems"]


def test_completion_can_be_disabled_for_replication():
    t, w = _trace()
    first = shortlist(t, candidates(t))[0]
    rv = Reviewer((first["boundary_event_id"], first["sub_axis_id"]))
    os.environ["ZEN_PROPOSAL_COMPLETION"] = "0"
    try:
        entry = _discover(t, w, rv)
    finally:
        os.environ.pop("ZEN_PROPOSAL_COMPLETION")
    assert rv.stages == ["discovery"] and entry["proposal_completion"] is None


def test_discovery_transport_failure_is_recorded_not_silent():
    t, w = _trace()
    entry = _discover(t, w, Reviewer(("E1", "A01.S01"), fail=True))
    assert "503" in entry["discovery_error"] and entry["proposed"] == []

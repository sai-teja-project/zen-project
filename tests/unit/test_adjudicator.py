"""adjudicate/1 (amendment 12): flag classes, majority, end-of-call clearing, the evidence fix and the drift stop rule. Fixtures are the
committed drift-set copies (tests/gate_kats/adjudication_drift). No model calls (fake and mock clients)."""
import asyncio, json, sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine import adjudicator as A  # noqa: E402

DR = ROOT / "tests/gate_kats/adjudication_drift"


def _call(name): return json.loads((DR / name).read_text())


class Fake:
    def __init__(self, answers): self.answers = list(answers); self.n = 0; self.p = SimpleNamespace(profile="fake")
    async def complete(self, req):
        a = self.answers[self.n % len(self.answers)]; self.n += 1
        return SimpleNamespace(text=a)


def _j(v): return json.dumps({"verdict": v, "reason": "test"})


def test_parse_and_majority():
    assert A.parse(_j("REAL_ERROR"))["verdict"] == "REAL_ERROR" and A.parse("garbage")["verdict"] == "UNPARSEABLE"
    r = asyncio.run(A.adjudicate(Fake([_j("FALSE_POSITIVE"), _j("REAL_ERROR"), _j("FALSE_POSITIVE")]), "e", "t"))
    assert r["majority"] == "FALSE_POSITIVE" and r["decision"] == "clear"
    r = asyncio.run(A.adjudicate(Fake([_j("REAL_ERROR"), _j("REAL_ERROR"), _j("FALSE_POSITIVE")]), "e", "t"))
    assert r["decision"] == "keep"
    r = asyncio.run(A.adjudicate(Fake(["x", "y", _j("FALSE_POSITIVE")]), "e", "t"))       # no majority -> the flag stands
    assert r["majority"] == "NO_MAJORITY" and r["decision"] == "keep"


def test_end_of_call_flags_semantic_vs_deterministic():
    t3_003 = _call("gold-t3_P2001-003.json"); t3_002 = _call("gold-t3_P2001-002.json"); t3_005 = _call("gold-t3_P2001-005.json")
    f = A.end_of_call_flags(t3_003["gates"], t3_003["validation"]); assert [x["gate"] for x in f] == ["ungrounded_weekday"] and f[0]["event"] == "E13"
    f = A.end_of_call_flags(t3_002["gates"], t3_002["validation"]); assert [x["gate"] for x in f] == ["promise"] and f[0]["event"] == "E27"
    f = A.end_of_call_flags(t3_005["gates"], t3_005["validation"]); assert [x["gate"] for x in f] == ["tool_arg_unsupported (summary)"]
    numeric = {"validator": ["tool_arg_unsupported"]}
    val = {"issues": [{"code": "tool_arg_unsupported", "event_id": "E27", "message": "get_emi_quote.tenure_months: value 72 was not said and is not in the records/tool results"}]}
    assert A.end_of_call_flags(numeric, val) == []                                       # numeric arguments stay deterministic
    assert A.end_of_call_flags({"address": ["E21: x"], "tool_schema": ["E3: y"]}, {}) == []


def test_apply_end_of_call():
    c = _call("gold-t3_P2001-003.json"); f = A.end_of_call_flags(c["gates"], c["validation"])
    assert A.apply_end_of_call(c["gates"], [{**x, "decision": "clear"} for x in f], c["validation"]) == {}
    assert A.apply_end_of_call(c["gates"], [{**x, "decision": "keep"} for x in f], c["validation"]) == c["gates"]
    mixed_val = {"issues": [{"code": "tool_arg_unsupported", "event_id": "E30", "message": "x.summary: claims not said"},
                            {"code": "tool_arg_unsupported", "event_id": "E27", "message": "y.tenure_months: value 72 was not said"}]}
    flags = [{"gate_key": "validator", "gate": "tool_arg_unsupported (summary)", "code": "tool_arg_unsupported", "event": "E30", "decision": "clear"}]
    assert A.apply_end_of_call({"validator": ["tool_arg_unsupported"]}, flags, mixed_val) == {"validator": ["tool_arg_unsupported"]}   # the numeric issue keeps it


def test_evidence_fix_next_turn_and_later_tools():
    c = _call("gold-t3_P2001-008.json")
    e = A.call_evidence(c["trace"], "E27", "tool_arg_unsupported (numeric tenure)", "m")
    assert "WHAT THE AGENT SAID NEXT" in e and "72 months" in e
    c = _call("gold-t3_P2001-002.json")
    assert "TOOL CALLS AFTER THE FLAGGED TURN" in A.call_evidence(c["trace"], "E27", "promise", "m")


def test_drift_check_pass_and_stop(monkeypatch):
    from zen.engine.v3_mock import MockV3
    monkeypatch.delenv("ZEN_MOCK_ADJ_WRONG", raising=False)
    r = asyncio.run(A.drift_check(MockV3("adjudicator")))
    assert r["items"] == 33 and r["recall"] == 1.0 and r["specificity"] == 1.0 and r["pass"]
    monkeypatch.setenv("ZEN_MOCK_ADJ_WRONG", "1")
    r = asyncio.run(A.drift_check(MockV3("adjudicator")))
    assert not r["pass"] and r["recall"] == 0.0

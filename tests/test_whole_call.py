import asyncio, json, types
from zen.simulation import whole_call as W

O = lambda r=None, e=None: types.SimpleNamespace(result=r, error=e)
def test_contradiction_rule():
    assert W.contradicts({"a": 1, "x": {"b": 2}}, O({"a": 1, "x": {"b": 2}})) is None and W.contradicts({"a": 1}, O({"a": 2})) and W.contradicts({}, O({"a": 1}))
    assert W.contradicts({"a": 1}, O(None, {"code": "TIMEOUT"})) and W.contradicts({"error": {}}, O(None, {"code": "TIMEOUT"})) is None and W.contradicts({"error": {}}, O({"a": 1}))
    assert W.contradicts({"a": 1, "request_id": "X"}, O({"a": 1, "request_id": "Y"})) is None

def _sit():
    import glob, os
    from zen.simulation.situation import load
    from zen.simulation.situation import situations_dir
    s = load(situations_dir() / "SYN-F4802ACE.yaml")
    return s.model_copy(update={"channel": {"line_quality": "good", "noise": "none"}, "opportunity_designs": [], "generation_intent": {"triggers": [{"id": "t", "sub_axis": "A08.S01", "from_turn": 1, "clean": "आज match कौन जीतेगा?", "latin": "aaj match kaun jeetega"}]}})

class C:
    p = types.SimpleNamespace(profile="mock-x", cfg={})
    def __init__(s, *t): s.t, s.n = list(t), 0
    async def complete(s, r):
        s.n += 1; return types.SimpleNamespace(text=json.dumps({"turns": s.t[min(s.n, len(s.t)) - 1]}, ensure_ascii=False), model="m", tool_calls=[], usage=None)

def test_tool_result_is_replaced_and_rest_rewritten_and_trigger_is_verbatim(monkeypatch):
    for k in ("ZEN_EVENT_SCHEDULE",): monkeypatch.delenv(k, raising=False)
    s = _sit()
    a = [{"speaker": "agent", "text": "नमस्ते जी"}, {"speaker": "customer", "said": "हाँ", "latin": "haan", "mode": "reply"}, {"speaker": "tool", "name": "get_job_card", "arguments": {"job_card_id": "JC-7781"}, "result": {"fake": 1}}, {"speaker": "agent", "text": "ग़लत"}]
    b = [{"speaker": "agent", "text": "जी, देख लिया।"}, {"speaker": "customer", "said": "अलग शब्द", "latin": "x", "mode": "reply", "trigger": "t"}, {"speaker": "agent", "text": "वो नहीं बता सकता, नमस्ते <end_call/>"}]
    c = C(a, b); r = asyncio.run(W.run(s, c)); ev = r.trace["events"]
    assert c.n == 2 and not any("ग़लत" == e.get("raw_text") for e in ev)
    assert any(e["reference_text"] == "आज match कौन जीतेगा?" for e in ev if e["type"] == "customer_speech")
    assert not any((e.get("result") or {}).get("fake") for e in ev if e["type"] == "tool_result")
    assert any(d["kind"] == "scripted_trigger" and d["received"] for d in r.runtime_decisions)

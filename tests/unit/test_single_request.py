"""zen-v2-single: planted-lines/1 and single-request authoring."""
import asyncio
import json
from types import SimpleNamespace

from zen.engine.planted_lines import issues, lines


def test_planted_lines_from_records_and_word_for_word_gate():
    plan = {"conditions": [{"condition": "caller_act:temporal_expression", "caller_turn": 2}, {"condition": "call_event:no_input", "caller_turn": 4},
                           {"condition": "caller_act:gives_key", "caller_turn": 6, "tool": "get_booking"},
                           {"condition": "stt_confusion:booking_id", "caller_turn": 8}]}
    pre = {"get_booking": {"arguments": {"booking_id": "BK-1015"}, "returns": {}}}
    pl = lines(plan, "hi-IN", pre, {})
    assert pl[6]["said"] == "मेरा booking number BK-1015 है।" and pl[4]["mode"] == "silent" and pl[2]["critical"][0] in pl[2]["said"]   # A07.S03 pool (harder plants)
    good = [{"speaker": "agent", "text": "x"}, {"speaker": "customer", "said": "hi"}, {"speaker": "customer", "said": pl[2]["said"]},
            {"speaker": "customer", "said": "a"}, {"speaker": "customer", "mode": "silent", "said": ""}, {"speaker": "customer", "said": "b"},
            {"speaker": "customer", "said": "हाँ जी, नंबर लिख लीजिए BK-1015"}, {"speaker": "customer", "said": "c"}, {"speaker": "customer", "said": "BK-1015 वाली booking"}]
    assert issues(good, pl) == {}
    bad = [dict(t) for t in good]; bad[2]["said"] = "kal shaam ko call karna"; bad[4]["mode"] = "reply"; bad[6]["said"] = "BK 1015"
    got = issues(bad, pl)
    assert 2 in got and 4 in got and 6 in got and "exactly" in got[2][0]
    assert pl[6]["critical"] == ["BK-1015"] and pl[2]["critical"][1] == "call" and pl[2]["critical"][0] in {x[0] for x in __import__("zen.engine.planted_lines", fromlist=["x"]).TEMPORAL_POOL["hi-IN"]}          # only the critical part is exact


def test_tamil_lines():
    pl = lines({"conditions": [{"condition": "call_event:barge_in", "caller_turn": 3}]}, "ta-IN", {}, {})
    from zen.engine.planted_lines import BARGE                       # planted-lines/7: a cut-in line from the ta-IN pool
    assert pl[3]["said"] in BARGE["ta-IN"] and pl[3]["mode"] == "interrupt" and pl[3]["critical"] == []


def test_single_request_executes_authored_tool_turns_and_checks_args(monkeypatch):
    monkeypatch.setenv("ZEN_PROFILE", "zen-v2-single")
    from zen.simulation.author_mode import run_author
    from zen.simulation.situation import load, situations_dir
    sit = load(situations_dir() / "SYN-C44E4AA2.yaml")

    class S:
        p = SimpleNamespace(profile="mock-author"); reqs = []
        def __init__(self, args): self.args = args
        async def complete(self, req):
            S.reqs.append(req)
            if "(fix this)" in (req.messages[-1].content or ""):
                return SimpleNamespace(text=json.dumps({"replace": {}}), tool_calls=[], model="mock")
            turns = [{"speaker": "agent", "text": "नमस्ते, RSA desk, बताइए?"}, {"speaker": "customer", "said": "गाड़ी बंद है", "mode": "reply"},
                     {"speaker": "agent_tool", "name": "check_rsa_coverage", "arguments": self.args},
                     {"speaker": "agent", "text": "जी, देख लिया। <end_call/>"}]
            return SimpleNamespace(text=json.dumps({"turns": turns, "decision_points": [], "ended_by": "agent"}, ensure_ascii=False), tool_calls=[], model="mock")

    from zen.simulation import author_mode as AM
    S.reqs = []; rec, side = asyncio.run(run_author(sit, S({"vehicle_reg": "WRONG1"}), [], {"plan_id": "T", "conditions": [], "outcome_planned": None}))
    assert all(not r.tools for r in S.reqs if r.stage == "whole_call_author")               # one request, no tool loop
    assert any("precomputed arguments" in " ".join(v) for v in side["first_draft_issues"].values())   # wrong lookup args are caught
    pre = {k: v for k, v in side.items()}
    assert side["fabrication"]["calls_match"] is True                                         # code executed the authored tool turn

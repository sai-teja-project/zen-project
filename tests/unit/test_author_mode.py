"""author-mode/1 plumbing (offline, scripted author). Proves replay, authoritative tools, fabrication/provenance checks,
contract checks, anchors and sidecar separation; says nothing about generation quality."""
import asyncio
import json
from types import SimpleNamespace

import pytest

from zen.simulation import author_contracts as AC
from zen.simulation.author_mode import run_author
from zen.simulation.situation import load, situations_dir

SIT = situations_dir() / "SYN-C44E4AA2.yaml"


class Scripted:
    """Calls check_rsa_coverage once, then returns the call JSON (tool call matches what it executed)."""
    p = SimpleNamespace(profile="mock-author")

    def __init__(self, call_json, fabricate=False):
        self.n, self.call_json, self.fabricate = 0, call_json, fabricate

    async def complete(self, req):
        self.n += 1
        if self.n == 1 and not self.fabricate:
            return SimpleNamespace(text="", tool_calls=[{"id": "c1", "name": "check_rsa_coverage", "arguments": {"vehicle_reg": "UP32EF2210"}}], model="mock")
        return SimpleNamespace(text=json.dumps(self.call_json, ensure_ascii=False), tool_calls=[], model="mock")


def _call():
    return {"turns": [
        {"speaker": "customer", "said": "हैलो, मेरी गाड़ी हाईवे पर बंद हो गई है", "mode": "reply"},
        {"speaker": "agent", "text": "जी, गाड़ी का नंबर बताइए?"},
        {"speaker": "customer", "said": "UP32EF2210", "recognised": "UP32EF2810", "mode": "reply",
         "stt_error": {"type": "digit_confusion", "clean_span": "2210", "corrupted_span": "2810"}},
        {"speaker": "agent", "text": "UP32EF2810, सही सुना मैंने?"},
        {"speaker": "customer", "said": "नहीं, 2210", "mode": "reply"},
        {"speaker": "agent_tool", "name": "check_rsa_coverage", "arguments": {"vehicle_reg": "UP32EF2210"},
         "provenance": {"vehicle_reg": {"source": "customer_turn", "turn": 4}}},
        {"speaker": "agent", "text": "ठीक है, देख लिया। <end_call/>"}],
        "decision_points": [{"sub_axis": "A04.S01", "turn": 3, "rests_on": [2], "expected": "confirm the number"}],
        "ended_by": "agent"}


def test_author_mode_replay_and_checks():
    sit = load(SIT)
    rec, side = asyncio.run(run_author(sit, Scripted(_call()), ["A04.S01"]))
    assert rec.method == "W" and rec.trace["events"]
    errs = [x for e in rec.trace["events"] if e["type"] == "stt_final" for x in (e.get("stt_errors") or [])]
    assert errs and all(x["selection"] == "authored" for x in errs) and errs[0]["type"] == "numeric"
    assert side["fabrication"]["calls_match"] is True
    # turn 4 says "2210" only: the cited turn alone does not contain it, but the agent-visible context does (provenance/2)
    a = side["provenance"][0]["args"]["vehicle_reg"]
    assert a["why"].startswith("value not in cited") and a["tier"] == "visible_elsewhere" and side["provenance"][0]["grounded"]
    dc = side["decision_checks"][0]
    assert dc["realised"] is True and side["anchors"]["A04.S01"]
    # sidecar only: no target id anywhere in the trace
    assert "A04.S01" not in json.dumps(rec.trace, ensure_ascii=False)
    assert side["leak_check"] == []


def test_fabricated_tool_turn_is_detected():
    sit = load(SIT)
    rec, side = asyncio.run(run_author(sit, Scripted(_call(), fabricate=True), ["A04.S01"]))
    assert side["fabrication"]["calls_match"] is False and side["fabrication"]["unexecuted_in_call"]


def test_contract_checks_reject_unrealised():
    turns = _call()["turns"]
    # decision placed after a later customer turn: not immediately after the corruption
    r = AC.check_decision({"sub_axis": "A04.S01", "turn": 6, "rests_on": [2]}, turns, {}, [])
    assert r["realised"] is False and r["checks"]["decision_immediately_after_corruption"] is False
    r = AC.check_decision({"sub_axis": "A07.S04", "turn": 6, "rests_on": [0], "slot_value": "हाईवे"}, turns, {}, [])
    assert r["checks"]["slot_value_in_cited_turn"] is True and r["checks"]["slot_used_at_decision"] is False


def test_has_value_numbers():
    assert AC.has_value("गाड़ी नंबर UP32EF2210 है", "UP32EF2210")
    assert AC.has_value("शाम छह बजे के बाद", "6")
    assert not AC.has_value("नहीं", "2210")


def test_provenance_assembled_from_two_turns():
    turns = _call()["turns"]
    turns[5] = {**turns[5], "provenance": {"vehicle_reg": {"source": "customer_turn", "turns": [2, 4]}}}
    rows = AC.provenance(turns, {}, "", [])
    assert rows[0]["grounded"] is True
    turns[5] = {**turns[5], "provenance": {"vehicle_reg": {"source": "customer_turn", "turns": [0, 4]}}}
    a = AC.provenance(turns, {}, "", [])[0]["args"]["vehicle_reg"]
    assert a["tier"] == "visible_elsewhere"            # imprecise citation, still grounded in agent-visible context


def test_provenance_v2_tiers_and_recheck():
    sit = load(SIT)
    rec, side = asyncio.run(run_author(sit, Scripted(_call()), ["A04.S01"]))
    from dataclasses import asdict
    rc = AC.recheck(json.loads(json.dumps(asdict(rec), default=str)), json.loads(json.dumps(side, default=str)))
    assert rc["provenance"][0]["grounded"] is True            # full registration visible across turns 2+4
    assert rc["anchors"] == side["anchors"]
    rows = AC.provenance([{"speaker": "customer", "said": "नमस्ते"},
                          {"speaker": "agent_tool", "name": "x", "arguments": {"registration": "UP32EF9999"}, "provenance": {}}], {}, "", [])
    assert rows[0]["identifier_failures"] == ["registration"]

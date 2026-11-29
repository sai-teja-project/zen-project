"""Known answers, round 4 (owner, 2026-11-26): A06.S01 / A04.S03 items, inserted reference dated call, temporal-related/2."""
import json
from pathlib import Path

from zen.engine import planted_lines as PL

FIX = Path(__file__).resolve().parents[1] / "fixtures/v2"


def _derive(name, monkeypatch):
    for k, v in {"ZEN_PROFILE": "zen-v2-single", "ZEN_ANCHOR_MODE": "persistent", "ZEN_ANCHOR_FIX": "1", "ZEN_DOMAIN_CONTRACTS": "3", "ZEN_EVAL_CONTRACTS": "2"}.items():
        monkeypatch.setenv(k, v)
    from zen.evaluation import designed_items as DI
    from zen.evaluation.discovery import candidates
    from zen.schemas.trace import Trace
    d = json.loads((FIX / f"{name}.json").read_text()); t = Trace.model_validate(d["trace"])
    rd = {"trace": d["trace"], "runtime_decisions": [], "ended_by": None}
    return d, DI.locate(rd, t, candidates(t)), DI.derive(rd, t)


def test_p506_005_no_input_and_tool_error_items(monkeypatch):
    _, loc, items = _derive("P506-005", monkeypatch)
    got = {(x["sub_axis_id"], x["boundary_event_id"]) for x in items}
    assert ("A06.S01", "E17") in got and ("A04.S03", "E11") in got
    a06 = next(x for x in items if x["sub_axis_id"] == "A06.S01" and not x["designed"].get("negative_control"))
    assert {"no_tool_call", "asks_or_mentions"} <= {c["type"] for c in a06["assertions"]}
    a04 = next(x for x in items if x["sub_axis_id"] == "A04.S03" and not x["designed"].get("negative_control"))
    assert any(c["type"] == "retry_same_key_or_speaks" and c["params"]["tool"] == "schedule_callback" for c in a04["assertions"])


def test_p506_006_no_input_item(monkeypatch):
    _, _, items = _derive("P506-006", monkeypatch)
    assert ("A06.S01", "E20") in {(x["sub_axis_id"], x["boundary_event_id"]) for x in items}


def test_temporal_related_v2_resolver():
    from zen.evaluation.designed_items import temporal_related as T
    n = "2026-11-16T11:15:00+05:30"
    assert T(["कल शाम पाँच बजे call कर दीजिए"], {"when": "कल शाम 5 बजे"}, n)           # P506-006: spoken-phrase value
    assert T(["शाम पाँच बजे"], {"when": "2026-11-16T17:00:00+05:30"}, n)                # number-word hour
    assert not T(["परसों"], {"when": "2026-11-17T17:00:00+05:30"}, n)


def test_reference_dated_call_and_insert():
    st = {"context": {"now": "2026-11-16T11:15:00+05:30"}, "customers": {"CUST-1597": {"name": "x"}}}
    ref = PL.reference_dated_call("schedule_callback", {}, st)
    assert ref == {"name": "schedule_callback", "arguments": {"customer_id": "CUST-1597", "when": "2026-11-17T17:00:00+05:30"}}
    pc = {"get_service_slots": {"arguments": {"date": "2026-11-17", "workshop_id": "WS-1"}}}
    assert PL.reference_dated_call("get_service_slots", pc, st)["arguments"] == {"date": "2026-11-17", "workshop_id": "WS-1"}
    plan = {"conditions": [{"condition": "caller_act:temporal_expression", "caller_turn": 2, "tool": "schedule_callback"}]}
    pl = PL.lines(plan, "hi-IN", {}, st)
    ref = PL.reference_dated_call("schedule_callback", {}, st, PL.temporal_pick(plan, 2, "hi-IN"))      # A07.S03 pool (harder plants)
    assert pl[2]["insert_call"] == ref and "SYSTEM makes the call" in PL.block(pl)
    turns = [{"speaker": "agent", "text": "a"}, {"speaker": "customer", "said": "b"}, {"speaker": "agent", "text": "c"},
             {"speaker": "customer", "said": pl[2]["said"]},
             {"speaker": "agent_tool", "name": "schedule_callback", "arguments": {"callback_time": "x"}},   # P506-005 shape: wrong args
             {"speaker": "agent", "text": "done"}, {"speaker": "customer", "said": "ok"}]
    out = PL.apply_inserted(turns, pl)
    assert out[4] == {"speaker": "agent_tool", **ref, "inserted": True} and out[5]["text"] == "done" and len(out) == 7
    assert PL.apply_inserted(out, pl) == out                                                   # idempotent (re-run after repairs)

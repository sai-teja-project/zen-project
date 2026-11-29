"""Authoritative sandbox observations during authoring: integrity and ingest verification on real accepted traces."""
import json

import pytest

from zen.environment import session as S
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl

DS = "exp5-B"


@pytest.fixture(autouse=True)
def _iso(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "SESS_DIR", tmp_path / "sess")
    monkeypatch.setattr(S, "KEY_FILE", tmp_path / "key")


def _trace_with_tools():
    for t in read_jsonl(Dataset(DS).validated, Trace):
        if sum(e.type == "tool_call" for e in t.events) >= 2:
            return t
    pytest.skip("no fixture trace with tools")


def _author(t):
    """Simulate an author who obtains each observation from the session and copies it verbatim."""
    obs = {}
    for e in t.events:
        if e.type == "tool_call":
            obs[e.tool_call_id] = S.call(DS, t.provenance.config_id, e.tool_name, e.arguments or {})
    for e in t.events:
        if e.type in ("tool_result", "tool_error") and e.tool_call_id in obs:
            o = obs[e.tool_call_id]
            e.type = o["type"]; e.result = o.get("result"); e.error = o.get("error")
    return t


def test_faithful_author_verifies():
    t = _author(_trace_with_tools())
    assert S.verify_trace(t, DS) == []


def test_edited_observation_is_detected():
    t = _author(_trace_with_tools())
    e = next(e for e in t.events if e.type == "tool_result")
    e.result = {**(e.result or {}), "amount": 1}
    assert any("differs from the authoritative" in p for p in S.verify_trace(t, DS))


def test_forged_log_entry_is_detected():
    t = _author(_trace_with_tools())
    p = S.log_path(DS, t.provenance.config_id)
    lines = p.read_text().splitlines()
    x = json.loads(lines[0]); x["observation"] = {"type": "tool_result", "result": {"forged": True}}
    p.write_text("\n".join([json.dumps(x)] + lines[1:]) + "\n")
    assert any("integrity" in m for m in S.verify_trace(t, DS))


def test_unrecorded_exploratory_call_is_detected():
    t = _author(_trace_with_tools())
    c = next(e for e in t.events if e.type == "tool_call")
    S.call(DS, t.provenance.config_id, c.tool_name, c.arguments or {})   # executed but never put in the trace
    assert any("session executed" in p for p in S.verify_trace(t, DS))


def test_no_session_is_an_error():
    assert S.verify_trace(_trace_with_tools(), DS)


def test_call_without_tools_needs_no_session():
    t = _trace_with_tools()
    t2 = t.model_copy(update={"events": [e for e in t.events if e.type not in ("tool_call", "tool_result", "tool_error")]})
    assert S.verify_trace(t2, DS) == []
    assert S.verify_trace(t, DS)  # with tools and no log it is still an error

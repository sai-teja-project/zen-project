import asyncio, json
from zen.engine import shadow_auditor as SA


def _trace():
    return {"language": "hi-IN", "agent_system_prompt": "policy", "tools": ["t"], "events": [{"id": "E1", "type": "stt_final", "text": "hello"}, {"id": "E2", "type": "agent_generated", "raw_text": "namaste"}]}


def test_render_is_blind_to_gates_and_annotations():
    t = _trace(); t["events"][0]["annotations"] = {"secret": "x"}; r = SA.render({**t, "gates": {"audit": ["bad"]}})
    assert "secret" not in r and "audit" not in r and "E1 CUSTOMER: hello" in r


def test_identity_mismatch_voids_the_verdict_and_errors_never_raise(monkeypatch, tmp_path):
    monkeypatch.setattr(SA, "_post", lambda s, u: {"model": "gemini-3.6-flash", "choices": [{"message": {"content": '{"usable": true, "defects": []}'}}], "usage": {"prompt_tokens": 10, "completion_tokens": 5}})
    r = asyncio.run(SA.shadow_audit(_trace(), tmp_path / "l.jsonl")); assert r["usable"] is None and r["identity_ok"] is False
    monkeypatch.setattr(SA, "_post", lambda s, u: (_ for _ in ()).throw(RuntimeError("boom")))
    assert asyncio.run(SA.shadow_audit(_trace()))["usable"] is None
    monkeypatch.setattr(SA, "_post", lambda s, u: {"model": SA.MODEL, "choices": [{"message": {"content": '{"usable": false, "defects": [{"turn_ids": ["E2"], "kind": "agent_error", "reason": "x"}]}'}}], "usage": {"prompt_tokens": 1000, "completion_tokens": 100}})
    r = asyncio.run(SA.shadow_audit(_trace(), tmp_path / "l2.jsonl")); assert r["usable"] is False and r["identity_ok"] and r["usd_assumed"] > 0 and json.loads((tmp_path / "l2.jsonl").read_text())["price_assumed"] is True

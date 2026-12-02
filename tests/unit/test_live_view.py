"""live-view/1: observation only (byte-identical traces on/off), loopback only, no CDN, replay, snapshot, redaction."""
import json, os, re, subprocess, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))


def _mock_run(out: Path, live: bool):
    env = {**os.environ, "ZEN_SIM_RUN_ID": "fixed", "ZEN_PROFILE": "zen-v3", "ZEN_V3_GOLD": "1"}; env.pop("ZEN_LIVE_DIR", None)
    cmd = [sys.executable, str(ROOT / "scripts/v2_run.py"), str(out), "--mock", "--calls", "1", "--profile", "zen-v3", "--no-world-register"]
    subprocess.run(cmd + (["--live"] if live else []), env=env, cwd=ROOT, check=True, capture_output=True, timeout=600)


def test_traces_byte_identical_with_stream_on_and_off(tmp_path):
    _mock_run(tmp_path / "off", False); _mock_run(tmp_path / "on", True)
    a = sorted((tmp_path / "off/calls").glob("*.json")); b = sorted((tmp_path / "on/calls").glob("*.json"))
    assert a and [x.name for x in a] == [x.name for x in b]
    for x, y in zip(a, b):
        assert x.read_bytes() == y.read_bytes()
    assert not (tmp_path / "off/live").exists()
    ev = [json.loads(l) for l in (tmp_path / "on/live/events.jsonl").read_text().splitlines()]
    types = {e["type"] for e in ev}
    assert {"plan", "situation", "storyline", "sandbox_init", "caller_said", "stt_heard", "agent_said", "verdict"} <= types
    assert all(set(e) >= {"ts", "call_id", "turn", "role", "profile", "type", "payload"} for e in ev)
    assert {"run_manifest", "request", "decision", "gate_eval", "gate_result", "file_written", "completeness"} <= types
    rep = json.loads((tmp_path / "on/live/COMPLETENESS.json").read_text()); assert rep["ok"], rep
    whats = {e["payload"].get("what") for e in ev if e["type"] == "decision"}
    assert {"world_build", "id_remap", "record_variation", "caller_view_build", "caller_view_sync_check", "storyline_sampling",
            "stt_corruption", "beat_check", "loanword_normaliser", "plans", "situation_sampling"} <= whats


def test_emit_is_noop_when_disabled_and_never_raises(tmp_path, monkeypatch):
    from zen.live import events as E
    monkeypatch.delenv("ZEN_LIVE_DIR", raising=False); E.set_run(None)
    E.emit("plan", "planner", {"x": 1}); assert not (tmp_path / "live").exists()
    E.set_run(tmp_path); E.emit("plan", "planner", {"x": object()}); E.set_run(None)
    assert len(E.read(tmp_path)) == 1


def test_redaction(tmp_path, monkeypatch):
    from zen.live import events as E
    priv = tmp_path / "priv"; priv.mkdir(); (priv / "a.json").write_text(json.dumps({"t": "this is a private production line of text"}))
    from zen.privacy import prod_index as PI
    monkeypatch.setenv("ZEN_PRIVATE_PROD_DIR", str(priv)); PI.reset()
    r = E.redact({"a": "this is a private production line of text", "b": "/home/u/zen_private_prod/x", "c": "synthetic line ok, long enough"})
    assert r["a"].startswith("[redacted: production-derived text")
    assert r["b"].startswith("[redacted: mentions a path") and r["c"] == "synthetic line ok, long enough"
    log = []; E.redact({"x": ["this is a private production line of text"]}, "payload", log)
    assert log == [{"path": "payload.x[0]", "reason": PI.index().reason("this is a private production line of text"), "chars": 41}]
    PI.reset()


def test_loopback_only():
    from zen.live.server import check_loopback
    for h in ("127.0.0.1", "localhost", "::1"):
        check_loopback(h)
    for h in ("0.0.0.0", "10.0.0.5", "example.com", "::"):
        with pytest.raises(SystemExit):
            check_loopback(h)


def test_viewer_has_no_external_resources():
    html = (ROOT / "src/zen/live/static/viewer.html").read_text()
    assert not re.search(r"""(src|href)\s*=\s*["']?(https?:)?//""", html)
    assert "fetch(\"http" not in html and "import(" not in html


def _fake_run(tmp_path):
    run = tmp_path / "run"; (run / "calls").mkdir(parents=True)
    d = {"plan": {"plan_id": "P9-000"}, "trace": {"initial_state": {"x": 1}, "events": [
        {"type": "agent_generated", "raw_text": "hello"}, {"type": "customer_speech", "reference_text": "hi"},
        {"type": "stt_final", "text": "hi"}, {"type": "tool_call", "tool_name": "t", "tool_call_id": "c1", "arguments": {}},
        {"type": "tool_result", "tool_name": "t", "tool_call_id": "c1", "result": {"ok": 1}, "state_delta": {"a": 1}}]},
         "side": {"turn_attempts": [{"role": "agent", "turn": 0, "attempt": 1, "gates": {"promise": ["x"]}, "text": "bad"}],
                  "code_confusions": [{"turn": 1}]}, "gates": {}, "meta": {}}
    (run / "calls/P9-000.json").write_text(json.dumps(d))
    (run / "api_ledger.jsonl").write_text(json.dumps({"ref": "P9-000-c1", "ts": "2026-11-29T10:00:00+00:00", "cost_usd": 0.5, "role": "caller"}) + "\n")
    return run


def test_replay_marks_missing_and_keeps_stored_files(tmp_path):
    from zen.live.replay import NR, convert
    run = _fake_run(tmp_path); before = (run / "calls/P9-000.json").read_bytes()
    ev = [json.loads(l) for l in convert(run).read_text().splitlines()]
    assert (run / "calls/P9-000.json").read_bytes() == before
    t = {e["type"]: e for e in ev}
    assert t["situation"]["payload"] == NR and t["prompt"]["payload"] == NR
    assert t["stt_heard"]["payload"]["planted"] is True and t["sandbox_diff"]["payload"]["delta"] == {"a": 1}
    assert t["gate_fail"]["payload"]["gates"] == {"promise": ["x"]} and t["request"]["payload"]["cost"]["usd"] == 0.5


def test_snapshot_is_self_contained(tmp_path):
    from zen.live.server import snapshot
    run = _fake_run(tmp_path); out = snapshot(run, tmp_path / "s.html"); h = out.read_text()
    assert "window.ZEN_SNAPSHOT=" in h and "P9-000" in h and "</script" not in h.split("window.ZEN_SNAPSHOT=")[1].split("</script>")[0]
    assert not re.search(r"""(src|href)\s*=\s*["']?(https?:)?//""", h)


def test_app_routes(tmp_path):
    from fastapi.testclient import TestClient
    from zen.live.replay import convert
    from zen.live.server import make_app
    run = _fake_run(tmp_path); convert(run); c = TestClient(make_app(run))
    assert "Zen Live View" in c.get("/").text and any(e["call_id"] == "P9-000" for e in c.get("/api/events").json())


def test_provider_choke_point_every_attempt_and_ledger_1to1(tmp_path, monkeypatch):
    """every Client attempt (success, provider error, retry) is one request event with the same id as its ledger row."""
    import asyncio
    from zen.live import events as E
    from zen.live.complete import check
    from zen.providers.base import LLMRequest, Message, ProviderError, make_client
    monkeypatch.setenv("ZEN_LIVE_DIR", str(tmp_path)); E._seen_sys.clear()
    c = make_client("mock-author", ledger_path=tmp_path / "api_ledger.jsonl", cache=False)
    req = LLMRequest(system="S" * 50, messages=[Message(role="user", content="hello")], stage="v3_caller", max_tokens=50, metadata={"ref": "x"})
    asyncio.run(c.complete(req))
    n = [0]; orig = c.p._call

    async def flaky(r):
        n[0] += 1
        if n[0] == 1: raise ProviderError("HTTP 503: try later", retryable=True, status=503)
        return await orig(r)
    monkeypatch.setattr(c.p, "_call", flaky)      # the client's own backoff (1 s) runs unchanged
    asyncio.run(c.complete(req))
    rows = [json.loads(l) for l in (tmp_path / "api_ledger.jsonl").read_text().splitlines()]
    ev = [e for e in E.read(tmp_path) if e["type"] == "request"]
    assert len(rows) == 3 and len(ev) == 3 and [r["live_req_id"] for r in rows] == [e["payload"]["req_id"] for e in ev]
    assert ev[1]["payload"]["error"]["status"] == 503 and ev[1]["payload"]["error"]["traceback"]
    assert ev[0]["payload"]["request"]["system"] == "S" * 50 and ev[2]["payload"]["request"]["system"] is None   # repeat -> hash only
    assert ev[0]["payload"]["request"]["messages"][0]["content"] == "hello" and "usage" in ev[0]["payload"] and "assumed" in ev[0]["payload"]["cost"]
    rep = check(tmp_path); assert [c_["ok"] for c_ in rep["checks"] if c_["name"] == "ledger_rows_map_to_request_events"] == [True]
    with open(tmp_path / "api_ledger.jsonl", "a") as f:          # a model call that bypassed the writer
        f.write(json.dumps({"ts": rows[-1]["ts"], "ref": "ghost", "stage": "v3_agent"}) + "\n")
    rep = check(tmp_path); assert not rep["ok"] and rep["checks"][0]["detail"]["n_unmatched"] == 1


def test_only_client_calls_providers():
    """the provider layer is the one choke point: Provider._call is invoked only from Client.complete, HTTP only via adapters._post."""
    hits = []
    for f in list((ROOT / "src").rglob("*.py")) + list((ROOT / "scripts").glob("*.py")):
        t = f.read_text(errors="ignore")
        for m in re.finditer(r"\._call\(", t):
            line = t[:m.start()].count("\n") + 1
            hits.append(f"{f.relative_to(ROOT)}:{line}")
    assert hits == ["src/zen/providers/base.py:" + hits[0].split(":")[1]] and len(hits) == 1, hits
    post = [str(f.relative_to(ROOT)) for f in (ROOT / "src").rglob("*.py") if re.search(r"httpx\.(AsyncClient|Client|post)\(", f.read_text(errors="ignore"))]
    # live/selfcheck.py is the viewer's loopback self-test client (check_loopback enforced); it never talks to a model
    assert sorted(post) == ["src/zen/live/selfcheck.py", "src/zen/providers/adapters.py"], post


def test_completeness_flags_missing_attempt(tmp_path):
    from zen.live.complete import check
    from zen.live.replay import convert
    run = _fake_run(tmp_path); convert(run)
    lines = [l for l in (run / "live/events.jsonl").read_text().splitlines() if '"gate_fail"' not in l]
    (run / "live/events.jsonl").write_text("\n".join(lines) + "\n")
    rep = check(run); bad = {c["name"] for c in rep["checks"] if not c["ok"]}
    assert "stored_attempts_have_events" in bad and "recorded_live" in bad


def test_watch_dashboard_reads_stream(tmp_path):
    import asyncio
    from zen.live.replay import convert
    from zen.live.watch import make_app
    run = _fake_run(tmp_path); convert(run); app = make_app(run)

    async def go():
        async with app.run_test() as pilot:
            await pilot.pause(1.2)
            assert "P9-000" in app.st and app.usd == 0.5 and app.complete.startswith("INCOMPLETE")
    asyncio.run(go())


def test_server_serves_many_clients_at_once(tmp_path):
    """3 open live streams (3 tabs) + /healthz, / and /api/events answer within 2 s; a new event reaches all 3; streams close when
    the clients go. Runs in a subprocess: the real server needs loopback sockets, which this test process's network guard blocks."""
    import os, subprocess
    from zen.live.replay import convert
    run = _fake_run(tmp_path); convert(run)
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    p = subprocess.run([sys.executable, "-m", "zen.live.selfcheck", str(run), "--tabs", "3"], env=env, cwd=ROOT, capture_output=True, text=True, timeout=120)
    r = json.loads(p.stdout.strip().splitlines()[-1])
    assert p.returncode == 0 and r["ok"], (r, p.stderr[-2000:])
    assert r["streams_active_while_open"] >= 3 and r["event_reached_tabs"] == 3 and r["answer_s"] < 2 and r["streams_active_after"] == 0


def test_privacy_guard_v2_scope(tmp_path, monkeypatch):
    """privacy-guard/2: injected material (system, tools) is blocked; model-written call content in messages is logged only."""
    from zen.privacy import prod_index as PI
    from zen.providers.base import LLMRequest, Message
    priv = tmp_path / "priv"; priv.mkdir(); (priv / "a.jsonl").write_text(json.dumps({"t": "one two three four five six seven eight nine"}) + "\n")
    monkeypatch.setenv("ZEN_PRIVATE_PROD_DIR", str(priv)); PI.reset()
    phrase = "one two three four five six seven eight nine"
    assert PI.check_request(LLMRequest(system="x " + phrase, messages=[], stage="v3_caller"))            # injected: refused
    r = LLMRequest(system="clean", messages=[Message(role="user", content="AGENT: " + phrase)], stage="v3_caller")
    assert PI.check_request(r) == [] and PI.note_request(r)                                               # model-written: noted
    monkeypatch.setenv("ZEN_PRIVACY_GUARD_SCOPE", "all"); assert PI.check_request(r)
    PI.reset()

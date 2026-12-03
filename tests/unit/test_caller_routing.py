"""caller-routing/1 (owner 2026-12-03, item 3): the caller sees only caller-side beats and no agent-behaviour style lines."""
import asyncio, sys
from pathlib import Path
from types import SimpleNamespace
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))
from zen.engine import v3 as V
from zen.engine.storyline import TEXT

AGENT_PHRASES = ("the agent fills", "agent's own", "recogniser", "agent retries", "retries the same call", "fills the wait", "the system makes it", "the system applies")


def test_agent_side_beats_are_not_shown_and_caller_side_ones_are():
    for k in V.AGENT_SIDE_BEATS:
        assert V.caller_line({"kind": k, "line": TEXT[k]}) is None
    seen = {k: V.caller_line({"kind": k, "line": TEXT[k].split(";")[0], "slot": "booking_id"}) for k in TEXT}
    for k, line in seen.items():
        if k in V.AGENT_SIDE_BEATS: continue
        assert line, k
        assert not any(p in line.lower() for p in AGENT_PHRASES), (k, line)
    assert "booking id" in V.caller_line({"kind": "stt_confusion", "slot": "booking_id", "line": TEXT["stt_confusion"]})


def test_style_slice_drops_agent_behaviour_lines():
    from zen.linguistics import guidance as G
    for lang in ("hi-IN", "ta-IN"):
        raw = G.for_customer(lang, "automotive", [], None, english_terms=[]).text
        out = V.caller_style_lines(raw)
        assert "phone agent" not in out.lower() and "the agent says" not in out.lower()
        assert len(out.splitlines()) > 0 and len(out) <= 1500
        assert any("phone agent" in l.lower() for l in raw.splitlines())      # the source does contain them (that was the bug)


def test_caller_request_has_no_agent_side_beat():
    class FakeClient:
        def __init__(self): self.req = None
        async def complete(self, req): self.req = req; return SimpleNamespace(text="ठीक है")
    sit = SimpleNamespace(language="hi-IN"); rec = SimpleNamespace(requests=[]); side = {}
    for kind in ("filler_wait", "retry", "tool_fault"):
        fc = FakeClient(); c = V.Caller(fc, sit, {"plan_id": "T-1"}, rec, side, "style", view={})
        asyncio.run(c.say({"kind": kind, "line": TEXT[kind]}, 1))
        msg = fc.req.messages[0].content
        assert "YOUR CURRENT CONCERN" not in msg and not any(p in msg.lower() for p in AGENT_PHRASES), (kind, msg[:200])
    fc = FakeClient(); c = V.Caller(fc, sit, {"plan_id": "T-1"}, rec, side, "style", view={})
    asyncio.run(c.say({"kind": "gives_key_early", "line": TEXT["gives_key_early"].format(slot="the number")}, 1))
    assert "YOUR CURRENT CONCERN" in fc.req.messages[0].content


def test_hangup_nudge_does_not_leak_agent_side_beat():
    assert V.caller_line({"kind": "tool_fault", "line": TEXT["tool_fault"]}) is None

"""zen-v3/1 mechanics (owner 2026-11-29): beats verified by code, the STT channel applies planted confusions, fault kinds mapped."""
import asyncio, sys
from pathlib import Path
from types import SimpleNamespace as N

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "src"))


def test_verify_beats():
    from zen.engine.v3 import verify
    ev = [N(type="tool_error", tool_name="get_booking"), N(type="no_input", tool_name=None)]
    assert verify({"kind": "tool_fault", "tool": "get_booking"}, "", ev, 0)
    assert verify({"kind": "silence"}, "", ev, 0) and verify({"kind": "silence"}, "", ev, 2)   # beat-verify/2: event plants, whole call
    assert not verify({"kind": "silence"}, "", ev[:1], 0)
    assert verify({"kind": "gives_key_early", "value": "BK-1042"}, "mera booking BK-1042 hai", [], 0)
    assert not verify({"kind": "stt_confusion", "value": "CUST-6540"}, "CUST dash ... 6540", [], 0)       # beat-verify/3 (amendment 26): the caller's words never verify a confusion
    assert verify({"kind": "stt_confusion", "value": "CUST-6540"}, "CUST dash ... 6540", [], 0, applied=True)   # only an applied corruption does
    assert verify({"kind": "temporal_request"}, "kal shaam ko aa sakta hoon", [], 0)
    assert not verify({"kind": "temporal_request"}, "haan ji", [], 0)


def test_channel_applies_planted_confusion_once():
    from zen.engine.v3 import Channel
    side = {}; ch = Channel("hi-IN", [], {"stt_confusion:booking_id": {"clean": "BK-1042", "heard": "BK-1024"}}, ["latin"] * 5, side)
    ch.armed = "stt_confusion:booking_id"
    h, note = asyncio.run(ch.realise("मेरा booking BK-1042 है", "hi-IN", [], {}))
    assert "BK-1024" in h and "confusion" in note and side["planted_applied"]
    h2, _ = asyncio.run(ch.realise("BK-1042", "hi-IN", [], {}))
    assert "BK-1042" in h2                                     # only the planted turn is confused


def test_v3_profile_and_runner_dispatch():
    import os
    os.environ["ZEN_PROFILE"] = "zen-v3"
    from zen.simulation.opening import profile
    assert profile()["generator"] == "engine_v3"


def test_blind_two_judges_rule():
    src = (ROOT / "scripts/blind_preference.py").read_text()
    assert "ZEN_BLIND_JUDGES" in src and "all judges stable AND agreeing" in src

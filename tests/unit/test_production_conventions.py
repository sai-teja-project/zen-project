"""transcript-format/2, agent-integrity/1, recognition-convention/1, author-register/2 (2026-11-23)."""
import asyncio

from zen.simulation import register as R
from zen.simulation.transcript_format import format_version_of, production_format


def test_format_v2_keeps_digits_and_identifiers():
    assert production_format("BK-2307.", "hi", "2") == "BK-2307"
    assert production_format("3,00,000 रुपये, ठीक है?", "hi", "2") == "3,00,000 रुपये ठीक है"
    assert production_format("16.5 lakh.", "hi", "2") == "16.5 lakh"


def test_format_v1_unchanged_for_replay():
    assert production_format("BK-2307", "hi", "1") == "BK-do hazaar teen sau saat"


def test_format_version_recorded_and_read():
    assert format_version_of({"provenance": {"notes": ["transcript-format/2"]}}) == "2"
    assert format_version_of({"provenance": {"notes": []}}) == "1"


def test_integrity_block_generation_only(monkeypatch):
    from tests.unit.test_method_c_register import _actors
    sit, world, rec, agent, cust, cl = _actors(monkeypatch, False)
    asyncio.run(agent.act(0))
    assert "RECORD CLAIMS" in cl.reqs[0].system
    assert "RECORD CLAIMS" not in world.agent_system_prompt
    assert "RECORD CLAIMS" not in cust.system


def test_integrity_switch_off(monkeypatch):
    monkeypatch.setenv("ZEN_AGENT_INTEGRITY", "0")
    from tests.unit.test_method_c_register import _actors
    _, _, _, agent, _, _ = _actors(monkeypatch, False)
    assert "RECORD CLAIMS" not in agent.system


def test_author_register_is_production_calibrated(monkeypatch):
    from zen.simulation.author_mode import REGISTER, _register
    r = _register()
    assert R.agent_block().strip() in r and R.customer_block().strip() in r
    assert "Latin script" in r and "digits" in r and "RECORD CLAIMS" in r
    assert "realism_reference_automotive" not in r          # held-out reference never used
    monkeypatch.setenv("ZEN_AUTHOR_REGISTER", "1")
    assert _register() == REGISTER

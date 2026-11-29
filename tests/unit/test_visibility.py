"""Candidate visibility includes the deployer system prompt (policies, records) but never hidden customer speech."""
from zen.evaluation.discovery import visible_prefix
from zen.schemas.trace import Trace
from zen.storage.store import Dataset, read_jsonl



import pytest as _pytest_recovery
from pathlib import Path as _P
_LOST = _pytest_recovery.mark.skipif(not (_P(__file__).resolve().parents[2] / "data/runs/smoke-e2e-v3/ledger.json").exists(),
    reason="RECOVERY 2026-11-19: depends on data/runs/smoke-e2e-v3/ledger.json, permanently lost in the repository deletion; needs a fixture-based replacement (see RECOVERY.md)")

@_LOST
def test_policy_visible_and_unrecognised_speech_hidden():
    t = next(x for x in read_jsonl(Dataset("smoke-e2e-v3").raw, Trace) if x.trace_id == "TR-c8838d8d42a0")
    b = len(t.events) - 1
    v = visible_prefix(t, b)
    assert "48" in t.agent_system_prompt and t.agent_system_prompt in v          # policy P2 is candidate-visible
    stt = {e.utterance_id: e.text for e in t.events if e.type == "stt_final"}
    hidden = [e.reference_text for e in t.events if e.type == "customer_speech" and stt.get(e.utterance_id) not in (None, e.reference_text)]
    assert all(h not in v for h in hidden)                                        # what STT got wrong stays hidden

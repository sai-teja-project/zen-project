"""spend-guard/1 (owner, 2026-11-27): no-spend mode refuses every provider call; real runs need a run id and a budget."""
import asyncio
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]


def test_no_spend_mode_refuses_provider_calls(monkeypatch):
    monkeypatch.setenv("ZEN_NO_SPEND", "1")
    from zen.providers.base import LLMRequest, Message, NoSpendError, make_client
    cl = make_client("litellm-sonnet", cache=False)
    with pytest.raises(NoSpendError):
        asyncio.run(cl.complete(LLMRequest(system="x", messages=[Message(role="user", content="hi")], stage="t", max_tokens=5)))


def test_mock_still_runs_in_no_spend_mode(monkeypatch):
    monkeypatch.setenv("ZEN_NO_SPEND", "1")
    from zen.providers.base import LLMRequest, Message, make_client
    r = asyncio.run(make_client("mock-author", cache=False).complete(LLMRequest(system="x", messages=[Message(role="user", content="hi")], stage="t", max_tokens=5)))
    assert r is not None


def test_real_run_needs_run_id_and_budget(tmp_path):
    p = subprocess.run([sys.executable, str(REPO / "scripts/v2_run.py"), str(tmp_path / "o"), "--calls", "1", "--profile", "zen-v2-single"],
                       capture_output=True, text=True, timeout=120)
    assert p.returncode != 0 and "--run-id and --budget-usd" in (p.stderr + p.stdout)
    assert not (tmp_path / "o" / "api_ledger.jsonl").exists()


def test_rescore_script_sets_no_spend_before_imports():
    src = (REPO / "scripts/v2_rescore.py").read_text()
    assert src.index('os.environ["ZEN_NO_SPEND"] = "1"') < src.index("import v2_run")
    import importlib.util  # importing v2_run no longer runs a batch
    assert 'if __name__ == "__main__":' in (REPO / "scripts/v2_run.py").read_text()

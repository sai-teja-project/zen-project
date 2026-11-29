"""A non-automotive domain package runs through the unchanged core: spec -> plan -> author (tool loop, signed sandbox)
-> validate -> review -> discover -> realised business path -> ledger -> export. Mock models: this proves software
portability only, not domain understanding or generation quality."""
import json, shutil
import pytest
from zen.engine import runner as R
from zen.engine.ledger import RunLedger
from zen.engine.spec import DatasetSpec, validate_spec
from zen.environment import session as S
from zen.storage.store import Dataset

NAME = "unit-fixture-library"


@pytest.fixture
def clean(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "SESS_DIR", tmp_path / "s"); monkeypatch.setattr(S, "KEY_FILE", tmp_path / "k")
    for p in (R.RUNS / NAME, Dataset(NAME).dir):
        shutil.rmtree(p, ignore_errors=True)
    yield
    for p in (R.RUNS / NAME, Dataset(NAME).dir):
        shutil.rmtree(p, ignore_errors=True)


def test_unknown_domain_is_rejected():
    s = DatasetSpec.model_validate(dict(name="x", industry="no_such_domain", languages={"hi-IN": 1.0}, budget={"max_tokens": 1}))
    assert validate_spec(s) and "no domain package" in validate_spec(s)[0]


def test_fixture_domain_runs_end_to_end(clean):
    spec = DatasetSpec.model_validate(dict(
        name=NAME, industry="fixture_library", scenarios=["LIB-ARCH-RENEW"], languages={"hi-IN": 1.0},
        mode_shares={"naturalistic": 1.0}, evaluation=[], author={"profile": "mock-author", "mode": "tool_assisted"},
        reviewer={"profile": "mock-reviewer", "mutation_gate": "off"}, round_size=2,
        business={"min_realised_per_scenario": 1, "min_full_compositions": 0, "min_realised_per_transition": 0},
        budget={"max_tokens": 10**9, "max_calls_accepted": 2, "max_attempts": 4}, exploration=0.0))
    assert validate_spec(spec) == []
    out = R.run(spec, NAME)
    assert out["accepted"] >= 1
    led = RunLedger(R.RUNS / NAME / "ledger.json")
    real = led.business()["realised"]["scenarios"]
    assert real.get("LIB-01-S1", 0) >= 1                       # realised from the fixture's own receipts
    assert "LIB-01-S2" not in real                             # mock never renews: not credited
    assert (R.RUNS / NAME / "export" / "coverage.json").exists()

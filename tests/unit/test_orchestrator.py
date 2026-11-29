"""Autonomous batch runner end to end with mock providers (no network): runs, gates, retries, refuses handoff."""
import json
import shutil

import pytest
import yaml

from zen import orchestrator as O
from zen.environment import session as S
from zen.sampling.sampler import Sampler
from zen.storage.store import Dataset, append_jsonl

EXP = "unit-orch"


@pytest.fixture
def exp(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "SESS_DIR", tmp_path / "s"); monkeypatch.setattr(S, "KEY_FILE", tmp_path / "k")
    d = O.ROOT / "data" / "experiments" / EXP
    for prof in ("mock-author", "mock-author-tamper", "mock-reviewer"):
        shutil.rmtree(O.ROOT / "data" / "cache" / prof, ignore_errors=True)
    for p in (d, Dataset(EXP).dir):
        shutil.rmtree(p, ignore_errors=True)
    s = Sampler(seed=5, cfg=yaml.safe_load(open("configs/sampling/automotive_all.yaml")))
    cfgs = [s.sample_one(scenario_id="AUT-ARCH-BOOKING-CANCEL", language=l) for l in ("hi-IN", "ta-IN", "hi-IN", "ta-IN")]
    append_jsonl(Dataset(EXP).configs, cfgs)
    d.mkdir(parents=True, exist_ok=True)
    (d / "batches.json").write_text(json.dumps({"batches": [[c.config_id for c in cfgs[:2]], [c.config_id for c in cfgs[2:]]]}))
    yield cfgs
    for p in (d, Dataset(EXP).dir):
        shutil.rmtree(p, ignore_errors=True)


def test_batch_runs_end_to_end_and_gates_next(exp):
    assert O.run_batch(EXP, 1, "mock-author", "mock-reviewer", 10**9) == "AWAITING_REVIEW"
    rep = json.loads((O.Run(EXP, 1).dir / "REPORT.json").read_text())["summary"]
    assert rep["accepted"] == 2 and rep["logic"] == {"natural": 2}
    assert (O.Run(EXP, 1).dir / "spoken.html").exists()
    assert O.run_batch(EXP, 2, "mock-author", "mock-reviewer", 10**9) == "REFUSED"      # not approved yet
    O.approve(EXP, 1, "tester")
    assert O.run_batch(EXP, 2, "mock-author", "mock-reviewer", 10**9) == "AWAITING_REVIEW"


def test_tampering_author_is_retried_once_and_stopped(exp):
    out = O.run_batch(EXP, 1, "mock-author-tamper", "mock-reviewer", 10**9)
    log = [json.loads(l) for l in (O.Run(EXP, 1).dir / "run.log").read_text().splitlines()]
    v = next(r for r in log if r["step"] == "validate")
    assert len(v["hard_violations"]) == 2 and len(v["retry"]) == 2
    acc = next(r for r in log if r["step"] == "accepted")
    assert acc["accepted"] == 0 and len(acc["hard_after_retry"]) == 2 and out == "STOPPED"


def test_handoff_author_is_refused(exp):
    assert O.run_batch(EXP, 1, "subagent-exp9-hita", "mock-reviewer", 10**9) == "REFUSED"

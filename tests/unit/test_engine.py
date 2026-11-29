"""Autonomous engine with mock providers (infrastructure only; says nothing about generation quality)."""
import json
import os
import random
import shutil
import tempfile
from pathlib import Path

import pytest

from zen import orchestrator as O
from zen.engine import runner as R
from zen.engine.feasibility import feasibility
from zen.engine.ledger import RunLedger
from zen.engine.planner import plan_round
from zen.engine.spec import DatasetSpec, validate_spec
from zen.environment import session as S
from zen.storage.store import Dataset

SCN = ["AUT-ARCH-BOOKING-CANCEL", "AUT-ARCH-DELIVERY-BLOCKED", "AUT-ARCH-RESCHEDULE"]


def spec(name, **kw):
    base = dict(name=name, scenarios=SCN, languages={"hi-IN": 0.5, "ta-IN": 0.5},
                evaluation=[{"sub_axis": "A05.S01", "min_validated": 2}, {"sub_axis": "A07.S03", "min_validated": 1},
                            {"sub_axis": "A03.S03", "min_validated": 1}],   # A03.S03 is unsupported on purpose
                author={"profile": "mock-author", "mode": "tool_assisted"},
                # mock models cannot write meaningful mutants; the gate itself is tested in test_mutation_gate.py
                reviewer={"profile": "mock-reviewer", "mutation_gate": "off"},
                round_size=3, budget={"max_tokens": 10**9, "max_calls_accepted": 6, "max_attempts": 12}, exploration=0.0)
    base.update(kw); return DatasetSpec.model_validate(base)


@pytest.fixture
def clean(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "SESS_DIR", tmp_path / "s"); monkeypatch.setattr(S, "KEY_FILE", tmp_path / "k")
    names = []
    def mk(n):
        names.append(n)
        for p in (R.RUNS / n, Dataset(n).dir):
            shutil.rmtree(p, ignore_errors=True)
        for prof in ("mock-author", "mock-author-tamper", "mock-reviewer"):
            shutil.rmtree(O.ROOT / "data" / "cache" / prof, ignore_errors=True)
        return n
    yield mk
    os.environ.pop("ZEN_ENGINE_CRASH_AFTER", None)
    for n in names:
        for p in (R.RUNS / n, Dataset(n).dir):
            shutil.rmtree(p, ignore_errors=True)


def test_spec_and_feasibility_report_unsupported_target():
    s = spec("unit-eng-f")
    assert validate_spec(s) == []
    f = {t["sub_axis"]: t["status"] for t in feasibility(s)["targets"]}
    assert f["A03.S03"] == "infeasible" and f["A05.S01"] == "feasible"
    bad = spec("unit-eng-f", evaluation=[{"sub_axis": "A04.S01.V07"}])
    assert any("not variants" in p for p in validate_spec(bad))


def test_planner_moves_to_under_covered_target():
    s = spec("unit-eng-p", evaluation=[{"sub_axis": "A07.S03", "min_validated": 3}], mode_shares={"naturalistic": 1.0},
             business={"min_calls_per_scenario": 0, "min_distinct_outcomes_per_scenario": 0})
    led = RunLedger(Path(tempfile.mkdtemp()) / "l.json")
    picks = plan_round(s, led, 3, random.Random(1))
    assert picks[0]["scenario"] == "AUT-ARCH-RESCHEDULE"          # temporal understanding is realised in reschedule calls
    # once A07.S03 is satisfied, the planner no longer chases it
    led.d["accepted"] = [{"trace_id": f"T{i}", "scenario": "AUT-ARCH-RESCHEDULE", "language": "hi-IN", "mode": "naturalistic", "direction": "outbound",
                          "family": f"F{i}", "outcome": "completed", "tool_path": "-", "verified_sub_axes": ["A07.S03"]} for i in range(3)]
    assert all("score 0.00" in p["why"] or p["scenario"] != "AUT-ARCH-RESCHEDULE" for p in plan_round(s, led, 3, random.Random(1))[:1])


def test_end_to_end_autonomous_run(clean):
    n = clean("unit-eng-e2e")
    out = R.run(spec(n), n)
    led = RunLedger(R.RUNS / n / "ledger.json")
    assert out["accepted"] >= 1 and out["status"] in ("max_accepted", "coverage_satisfied", "max_attempts")
    assert "A03.S03" in out["infeasible"]
    disc = [x for f in (R.RUNS / n).glob("discovery_r*.json") for x in json.loads(f.read_text())]
    assert any(x["verified"] for x in disc)                                         # discovery + verification ran
    # integrity (2026-11-19): with the measurement gate OFF nothing is qualified, so no coverage is awarded and nothing
    # is exported as a qualified item (previously deterministically verified items counted)
    assert led.evaluation()["parents_per_sub_axis"].get("A05.S01", 0) == 0
    ex = R.RUNS / n / "export"
    for f in ("traces.md", "coverage.json", "cost.json", "checkpoints_candidate.jsonl", "checkpoints_hidden.jsonl"):
        assert (ex / f).exists()
    cand = (ex / "checkpoints_candidate.jsonl").read_text()
    assert "assertions" not in cand                                                # hidden data never in candidate input
    assert json.loads((ex / "cost.json").read_text())["total"]["requests"] > 0


def test_invalid_author_rejected_with_bounded_retry(clean):
    n = clean("unit-eng-bad")
    out = R.run(spec(n, author={"profile": "mock-author-tamper", "mode": "tool_assisted"}, scenarios=["AUT-ARCH-BOOKING-CANCEL"]), n, max_rounds=1)
    led = RunLedger(R.RUNS / n / "ledger.json")
    assert out["accepted"] == 0 and all("authoritative_observation_violated" in a["errors"] for a in led.d["attempts"])
    from zen.storage.store import read_jsonl
    per = {}
    for a in read_jsonl(Dataset(n).attempts):
        per[a["config_id"]] = per.get(a["config_id"], 0) + 1
    assert max(per.values()) <= 2                                                  # bounded: one retry per config


def test_budget_exhaustion_stops(clean):
    n = clean("unit-eng-budget")
    out = R.run(spec(n, budget={"max_tokens": 1, "max_calls_accepted": 50, "max_attempts": 50}), n)
    assert out["status"] == "budget_tokens" and out["rounds"] == 1


def test_resume_after_interruption(clean):
    n = clean("unit-eng-resume")
    os.environ["ZEN_ENGINE_CRASH_AFTER"] = "author"
    with pytest.raises(RuntimeError):
        R.run(spec(n), n)
    led = RunLedger(R.RUNS / n / "ledger.json"); inflight = list(led.d["inflight"])
    assert inflight and led.d["rounds"] == 0
    from zen.storage.store import read_jsonl
    authored_before = len(list(read_jsonl(Dataset(n).attempts)))
    os.environ.pop("ZEN_ENGINE_CRASH_AFTER")
    R.run(spec(n), n, max_rounds=1)
    led = RunLedger(R.RUNS / n / "ledger.json")
    assert led.d["rounds"] == 1 and {a["config_id"] for a in led.d["attempts"]} == set(inflight)
    assert len(list(read_jsonl(Dataset(n).attempts))) == authored_before            # nothing re-authored

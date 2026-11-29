"""Author x reviewer comparison runner with mock providers (no network): freeze, author, separate vs combined arms."""
import json
import shutil

import pytest

from zen import orchestrator as O
from zen.engine import compare as C
from zen.environment import session as S
from zen.storage.store import Dataset

NAME = "unit-compare"


def _spec(**kw):
    d = dict(name=NAME, languages=["hi-IN", "ta-IN"], base=[{"scenario": "AUT-ARCH-BOOKING-CANCEL"}],
             authors=["mock-author", "mock-author-tamper"],
             arms=[{"name": "A", "profile": "mock-reviewer", "mode": "separate"},
                   {"name": "B", "profile": "mock-reviewer", "mode": "combined"}], max_usd=1.0, max_tokens=10**9)
    d.update(kw); return C.CompareSpec.model_validate(d)


@pytest.fixture
def clean(tmp_path, monkeypatch):
    monkeypatch.setattr(S, "SESS_DIR", tmp_path / "s"); monkeypatch.setattr(S, "KEY_FILE", tmp_path / "k")
    def rm():
        shutil.rmtree(C.EXP / NAME, ignore_errors=True)
        for a in ("mock-author", "mock-author-tamper"):
            shutil.rmtree(Dataset(f"{NAME}--{a}").dir, ignore_errors=True)
    rm(); yield; rm()


def test_freeze_is_matched_and_immutable(clean):
    sp = _spec(); f = C.freeze(sp)
    cfgs = json.loads((C.EXP / NAME / "configs.json").read_text())
    assert f["n_configs"] == 2 and {c["language"] for c in cfgs} == {"hi-IN", "ta-IN"}
    assert len({c["family_id"] for c in cfgs}) == 1                     # same underlying configuration
    assert C.freeze(sp)["sha256"] == f["sha256"]                        # re-freeze is a no-op
    cfgs[0]["customer"]["name"] = "tampered"; (C.EXP / NAME / "configs.json").write_text(json.dumps(cfgs))
    with pytest.raises(SystemExit):
        C.run(sp)


def test_run_compares_authors_and_arms(clean):
    sp = _spec(); C.freeze(sp); rep = C.run(sp)
    good, bad = rep["authors"]["mock-author"], rep["authors"]["mock-author-tamper"]
    assert good["accepted"] == 2 and good["first_attempt_accepted"] == 2
    assert set(good["arms"]) == {"A", "B"} and good["arms"]["B"]["reviewed"] == 2
    assert good["arm_agreement"]["A vs B"]["traces"] == 2
    assert bad["retried"] == 2 and bad["accepted"] == 0 and bad["failures"]  # tampering author: retried once, all rejected
    assert all(a.endswith("-R2") or not a.endswith("-R3") for f in bad["failures"] for a in [f["trace_id"]])


def test_budget_skips_model_steps(clean):
    sp = _spec(max_tokens=0); C.freeze(sp); rep = C.run(sp)
    assert rep["skipped_for_budget"] and not rep["authors"]

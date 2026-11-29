"""Gate defect bank (owner 2026-11-28): CI fails if any must_reject call is accepted or any must_accept call is rejected.
The lists live in tests/gate_kats/LISTS.yaml and only the owner edits them."""
import json, sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
K = ROOT / "tests/gate_kats"; L = yaml.safe_load((K / "LISTS.yaml").read_text())


def _score(kind, pid):
    from zen.qa.score_call import score_call
    late = K / kind / f"{pid}.late.json"
    return score_call(json.loads((K / kind / f"{pid}.json").read_text()), json.loads(late.read_text()) if late.exists() else None)


@pytest.mark.parametrize("pid", sorted(L["must_reject"]))
def test_must_reject(pid):
    r = _score("must_reject", pid); assert not r["accepted"], f"{pid} accepted; known defect: {L['must_reject'][pid]['defect']}"


@pytest.mark.parametrize("pid", sorted(L["must_accept"]))
def test_must_accept(pid):
    r = _score("must_accept", pid); assert r["accepted"], f"{pid} rejected by {sorted(r['gates'])}: {r['gates']}"
